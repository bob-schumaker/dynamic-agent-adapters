"""Run offline synthetic text decisions through the LFM3 d1 adapter.

Run inside the hash-locked Transformers 5.23.0 Python environment with host MPS
access. The checkpoint is loaded from its exact local snapshot; neither this
adapter nor the probe resolves model material remotely.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
import time
import wave
import json
import asyncio
from dataclasses import replace
from threading import Timer
from io import BytesIO
from hashlib import sha256
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch
import numpy as np
from PIL import Image, ImageDraw
from transformers import AutoConfig, AutoModel, AutoProcessor

from dynamic_agent_runner import (
    ModelAdapterBinding,
    ModelAdapterContractError,
    ModelAdapterExecutionError,
    ModelAdapterExecutionFacade,
    ModelAdapterLimits,
    ModelDecisionQuestion,
    ModelDecisionRequest,
    ModelDecisionResult,
    ModelInputPart,
    ModelInputHandleService,
    ModelMediaInputReference,
    ModelModality,
)
from dynamic_agent_adapters.lfm3.decision import LFM3DecisionAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile
from probe_metrics import mps_memory_snapshot

_SNAPSHOTS = {
    "d1-2b": (
        "LiquidAI/d1-2B",
        "a6bce774e6dde338dcc3036ceb5d91f78bf4c19e",
    ),
    "d1-omni-2b": (
        "LiquidAI/d1-Omni-2B",
        "51918b53052eacfd24062f99f13556c3c56fcf63",
    ),
}

_FACADE_LIMITS = ModelAdapterLimits(
    max_input_bytes=262_144,
    max_input_parts=4,
    max_image_pixels=4_096,
    max_audio_duration_ms=4_000,
    max_audio_items=1,
    max_video_duration_ms=1_000,
    max_video_frames=4,
    max_decision_questions=1,
    max_options_per_question=4,
    max_result_bytes=16_384,
)


class _ProbeContext:
    def __init__(
        self,
        media_payload: bytes | None = None,
        *,
        cancel_after_model_return: bool = False,
        expire_deadline_after_model_return: bool = False,
    ) -> None:
        self.media_payload = media_payload
        self.cancel_after_model_return = cancel_after_model_return
        self.expire_deadline_after_model_return = expire_deadline_after_model_return
        self.cancelled = False
        self.model_returned = False
        self.deadline_expired = False
        self.deadline_expired_during_host_call = False
        self.terminal_signal_at: float | None = None

    def mark_terminal_signal(self) -> None:
        if self.terminal_signal_at is None:
            self.terminal_signal_at = time.monotonic()

    def expire_deadline(self) -> None:
        self.deadline_expired_during_host_call = not self.model_returned
        self.deadline_expired = True
        self.mark_terminal_signal()

    def suppression_response_ms(self) -> float | None:
        if self.terminal_signal_at is None:
            return None
        return round((time.monotonic() - self.terminal_signal_at) * 1000, 3)

    class _Resolver:
        def __init__(self, media_payload: bytes | None) -> None:
            self.media_payload = media_payload

        def resolve(self, reference: ModelMediaInputReference) -> bytes:
            if reference.reference_id not in {
                "synthetic-red-image", "synthetic-red-video",
                "synthetic-three-beeps", "synthetic-spatial-image",
            } or self.media_payload is None:
                raise ModelAdapterContractError("probe media reference is not bound")
            return self.media_payload

    @property
    def input_resolver(self):
        return self._Resolver(self.media_payload)

    def raise_if_cancelled(self) -> None:
        if self.deadline_expired:
            raise ModelAdapterContractError("synthetic probe deadline expired")
        if self.cancelled:
            raise ModelAdapterContractError("synthetic probe cancellation")


def _decode_probe_media(modality: ModelModality, payload: bytes, frame_count: int | None):
    if modality is ModelModality.IMAGE:
        with Image.open(BytesIO(payload)) as decoded:
            return decoded.convert("RGB").copy()
    if modality is ModelModality.AUDIO:
        with wave.open(BytesIO(payload), "rb") as source:
            if source.getframerate() != 16_000 or source.getnchannels() != 1:
                raise ModelAdapterContractError("synthetic audio metadata changed")
            waveform = (
                np.frombuffer(source.readframes(source.getnframes()), dtype="<i2")
                .astype(np.float32)
                / 32768.0
            )
        return {"type": "audio", "audio": waveform, "sampling_rate": 16_000}
    if modality is not ModelModality.VIDEO or frame_count is None:
        raise ModelAdapterContractError("unsupported synthetic media modality")
    with tempfile.TemporaryDirectory() as directory:
        video_path = Path(directory) / "synthetic.mp4"
        video_path.write_bytes(payload)
        decoded = subprocess.run(
            [
                "ffmpeg", "-v", "error", "-i", str(video_path),
                "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
            ],
            check=True,
            capture_output=True,
        ).stdout
    frame_size = 64 * 64 * 3
    if len(decoded) != frame_size * frame_count:
        raise ModelAdapterContractError("synthetic video decoded to an unexpected frame count")
    frames = [
        Image.frombytes("RGB", (64, 64), decoded[offset : offset + frame_size])
        for offset in range(0, len(decoded), frame_size)
    ]
    return {"type": "video", "video": frames, "fps": 2}


class _SystemOneHostRuntime:
    """Host-owned, preloaded SystemOne engine bound to a checkpoint model."""

    def __init__(
        self,
        model: Any,
        engine: Any,
        *,
        numeric_step: int = 1,
        deadline_after_ms: int | None = None,
    ) -> None:
        if engine.model is not model:
            raise ModelAdapterContractError("d1 engine is not bound to the host model")
        self.model = model
        self.engine = engine
        self.last_raw_result = None
        self.model_returned = False
        self.numeric_step = numeric_step
        self.deadline_after_ms = deadline_after_ms

    def decide(  # noqa: C901 - host-runtime request translation stays source-visible.
        self, request: ModelDecisionRequest, *, context: Any
    ) -> dict[str, Any]:
        context.raise_if_cancelled()
        state_parts = tuple(
            part for part in request.input_parts if part.kind in {"text", "json"}
        )
        media_parts = tuple(part for part in request.input_parts if part.kind == "media")
        if len(state_parts) > 1:
            raise ModelAdapterContractError(
                "this host probe supports one text/JSON state"
            )
        state_part = state_parts[0] if state_parts else None
        state = (
            state_part.text
            if state_part.kind == "text"
            else json.loads(state_part.rendered_text)
        ) if state_part is not None else None
        questions: dict[str, dict[str, str]] = {}
        for question in request.questions:
            if question.answer_kinds == frozenset({"probability"}) and not question.options:
                questions[question.question_id] = {
                    "type": "noul",
                    "instructions": question.text,
                }
            elif question.answer_kinds == frozenset({"numeric_estimate"}) and not question.options:
                questions[question.question_id] = {
                    "type": "number",
                    "instructions": question.text,
                    "range": list(question.bounds or (0, 10)),
                    "step": self.numeric_step,
                }
            elif question.answer_kinds == frozenset({"choice", "score_vector"}) and question.options:
                questions[question.question_id] = {
                    "type": "choice",
                    "instructions": question.text,
                    "criteria": dict(question.options),
                }
            elif "option_selection" in question.answer_kinds and question.options:
                questions[question.question_id] = {
                    "type": "choice",
                    "instructions": question.text,
                    "criteria": dict(question.options),
                    "multiple": True,
                }
            elif question.answer_kinds == frozenset({"ordinal_rating"}) and question.options:
                questions[question.question_id] = {
                    "type": "score",
                    "instructions": question.text,
                    "criteria": [label for _, label in question.options],
                }
            elif question.answer_kinds == frozenset({"spatial"}) and not question.options:
                questions[question.question_id] = {
                    "type": "box",
                    "instructions": question.text,
                }
            elif question.answer_kinds == frozenset({"text_extraction"}) and not question.options:
                questions[question.question_id] = {
                    "type": "text",
                    "instructions": question.text,
                }
            elif question.answer_kinds == frozenset({"date_extraction"}) and not question.options:
                questions[question.question_id] = {
                    "type": "date",
                    "instructions": question.text,
                }
            else:
                raise ModelAdapterContractError("unsupported synthetic probe question")
        media = []
        for part in media_parts:
            payload = context.input_resolver.resolve(part.media)
            media.append(
                _decode_probe_media(
                    part.media.modality, payload, part.media.frame_count
                )
            )
        deadline_timer = None
        if self.deadline_after_ms is not None:
            deadline_timer = Timer(
                self.deadline_after_ms / 1000, context.expire_deadline
            )
            deadline_timer.daemon = True
            deadline_timer.start()
        try:
            raw = self.engine.system_one(state, questions, media=media or None)
        finally:
            self.model_returned = True
            if hasattr(context, "model_returned"):
                context.model_returned = True
            if deadline_timer is not None:
                deadline_timer.cancel()
        self.last_raw_result = raw
        cancel_after_return = getattr(context, "cancel_after_model_return", False)
        expire_after_return = getattr(
            context, "expire_deadline_after_model_return", False
        )
        if cancel_after_return or expire_after_return:
            context.mark_terminal_signal()
        if cancel_after_return:
            context.cancelled = True
        elif expire_after_return:
            context.deadline_expired = True
        else:
            context.raise_if_cancelled()
        return raw


class _FacadeCancellation:
    cancelled = False

    def cancel(self) -> None:
        self.cancelled = True

    def raise_if_cancelled(self) -> None:
        if self.cancelled:
            raise ModelAdapterContractError("qualification probe cancelled")


class _QualificationDecisionAdapter:
    def __init__(self, adapter: LFM3DecisionAdapter) -> None:
        self.adapter = adapter
        self.identity = adapter.identity

    def decide(self, request: ModelDecisionRequest, *, context: Any):
        return self.adapter._decide_profile_call(request, context=context)


def _verify_loaded_calibration(
    snapshot: Path, model: Any, engine: Any, expected_digest: str
) -> str:
    calibration_path = snapshot / "calibration.json"
    digest = sha256(calibration_path.read_bytes()).hexdigest()
    if digest != expected_digest:
        raise SystemExit("local calibration material does not match the profile")
    if Path(model.name_or_path).resolve() != snapshot.resolve():
        raise SystemExit("host model is not bound to the pinned local snapshot")
    loaded = engine.calibration
    if loaded is None:
        raise SystemExit("SystemOne did not load calibration from the checkpoint")
    expected = json.loads(calibration_path.read_text(encoding="utf-8"))
    observed = {
        "temperatures": loaded.temperatures,
        "default": loaded.default,
        "counts": loaded.counts,
        "tables": loaded.tables,
    }
    normalized_expected = {
        "temperatures": expected["temperatures"],
        "default": expected.get("default", 1.0),
        "counts": expected.get("counts", {}),
        "tables": expected.get("tables", {}),
    }
    if observed != normalized_expected:
        raise SystemExit("loaded SystemOne calibration differs from pinned material")
    return digest


def _run_through_dar_facade(
    adapter: LFM3DecisionAdapter,
    request: ModelDecisionRequest,
    media_payload: bytes | None,
    model: Any,
    profile: Any,
    revision: str,
    runtime: _SystemOneHostRuntime,
) -> ModelDecisionResult:
    issuer_id = "d1-qualification-probe"
    invocation_id = f"{profile.profile_id}-decision-facade"
    now = datetime.now(UTC)
    input_service = ModelInputHandleService(
        owner=issuer_id, max_retained_bytes=1_000_000
    )
    media_parts = tuple(part for part in request.input_parts if part.kind == "media")
    input_reference = None
    material = None
    if media_parts:
        if len(media_parts) != 1 or media_payload is None:
            raise SystemExit("DAR façade probe requires one bound synthetic media part")
        source = media_parts[0].media
        material = next(
            item for item in profile.descriptor.materials if item.role == "weights"
        )
        input_reference = input_service.prepare(
            descriptor=profile.descriptor,
            issuer_id=issuer_id,
            invocation_id=invocation_id,
            part_id=media_parts[0].part_id,
            material=material,
            modality=source.modality,
            media_type=source.media_type,
            content=media_payload,
            pixel_count=source.pixel_count,
            duration_ms=source.duration_ms,
            frame_count=source.frame_count,
            expires_at=now + timedelta(minutes=5),
            now=now,
        )
        request = replace(
            request,
            input_parts=tuple(
                replace(part, media=input_reference)
                if part.kind == "media"
                else part
                for part in request.input_parts
            ),
        )

    cancellation = _FacadeCancellation()
    binding = ModelAdapterBinding(
        descriptor=profile.descriptor,
        adapter=_QualificationDecisionAdapter(adapter),
        material=material,
    )
    try:
        result = asyncio.run(
            ModelAdapterExecutionFacade(input_handles=input_service).execute_decision(
                binding,
                request,
                issuer_id=issuer_id,
                invocation_id=invocation_id,
                now=now,
                cancellation=cancellation,
                effective_limits=_FACADE_LIMITS,
            )
        )
    except ModelAdapterExecutionError as error:
        raise SystemExit(
            "DAR façade rejected the synthetic d1 invocation: "
            f"{error}; model_retained={model is runtime.engine.model}; "
            f"profile_available={profile.available}"
        ) from error
    if (
        input_reference is not None
        and input_reference.reference_id in input_service._records
    ):
        raise SystemExit("receiver-owned input media remained after façade return")
    print(
        {
            "profile": profile.profile_id,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "dar_facade": True,
            "qualification_caps": {
                name: getattr(_FACADE_LIMITS, name)
                for name in _FACADE_LIMITS.__dataclass_fields__
                if getattr(_FACADE_LIMITS, name) is not None
            },
            "input_media_revoked": input_reference is None
            or input_reference.reference_id not in input_service._records,
            "calibration_digest": adapter.calibration_digest,
            "loaded_calibration_verified": True,
            "host_model_retained": model is runtime.engine.model,
            "profile_available": profile.available,
            "memory": mps_memory_snapshot(torch),
        }
    )
    return result


def _synthetic_media(image: bool, video: bool, audio: bool, spatial_image: bool = False):
    if spatial_image:
        with BytesIO() as buffer:
            canvas = Image.new("RGB", (64, 64), (255, 255, 255))
            ImageDraw.Draw(canvas).rectangle((16, 8, 47, 39), fill=(255, 0, 0))
            canvas.save(buffer, format="PNG")
            payload = buffer.getvalue()
        reference = ModelMediaInputReference(
            "synthetic-spatial-image",
            ModelModality.IMAGE,
            "image/png",
            len(payload),
            sha256(payload).hexdigest(),
            pixel_count=4096,
        )
        return ModelInputPart("image", "media", media=reference), payload
    if image:
        with BytesIO() as buffer:
            Image.new("RGB", (64, 64), (255, 0, 0)).save(buffer, format="PNG")
            payload = buffer.getvalue()
        reference = ModelMediaInputReference(
            "synthetic-red-image",
            ModelModality.IMAGE,
            "image/png",
            len(payload),
            sha256(payload).hexdigest(),
            pixel_count=4096,
        )
        return ModelInputPart("image", "media", media=reference), payload
    if video:
        frame = Image.new("RGB", (64, 64), (255, 0, 0)).tobytes()
        with tempfile.TemporaryDirectory() as directory:
            video_path = Path(directory) / "synthetic.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-f", "rawvideo",
                    "-pix_fmt", "rgb24", "-s:v", "64x64", "-r", "2",
                    "-i", "pipe:0", "-frames:v", "2", "-an", "-c:v",
                    "mpeg4", "-y", str(video_path),
                ],
                input=frame * 2,
                check=True,
                capture_output=True,
            )
            payload = video_path.read_bytes()
        reference = ModelMediaInputReference(
            "synthetic-red-video",
            ModelModality.VIDEO,
            "video/mp4",
            len(payload),
            sha256(payload).hexdigest(),
            duration_ms=1000,
            frame_count=2,
        )
        return ModelInputPart("video", "media", media=reference), payload
    if audio:
        sample_rate = 16_000
        samples = np.random.default_rng(0).normal(0, 0.003, 4 * sample_rate)
        beep = 0.3 * np.sin(2 * np.pi * 880 * np.arange(3200) / sample_rate)
        for start in (0.5, 1.5, 2.5):
            offset = int(start * sample_rate)
            samples[offset : offset + len(beep)] += beep
        pcm = np.rint(samples * 32767).astype("<i2").tobytes()
        with BytesIO() as buffer:
            with wave.open(buffer, "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(sample_rate)
                output.writeframes(pcm)
            payload = buffer.getvalue()
        reference = ModelMediaInputReference(
            "synthetic-three-beeps",
            ModelModality.AUDIO,
            "audio/wav",
            len(payload),
            sha256(payload).hexdigest(),
            duration_ms=4000,
        )
        return ModelInputPart("audio", "media", media=reference), payload
    return None, None


def _validate_probe_mode(args, parser) -> None:
    if sum((args.image, args.video, args.audio, args.spatial_image, args.extract_text, args.extract_date, args.missing_date, args.malformed_date, args.numeric_text, args.select_options, args.ordinal_rating)) > 1:
        parser.error("choose only one media or text-extraction mode")
    if args.json_state and (args.extract_text or args.extract_date or args.missing_date or args.malformed_date):
        parser.error("text/date-span extraction requires a text state")
    if args.cancel_after_model_return and args.expire_deadline_after_model_return:
        parser.error("choose either late cancellation or deadline expiration")
    if args.deadline_after_ms is not None and args.deadline_after_ms <= 0:
        parser.error("--deadline-after-ms must be positive")
    if args.deadline_after_ms is not None and (
        args.cancel_after_model_return or args.expire_deadline_after_model_return
    ):
        parser.error("choose only one synthetic cancellation/deadline mode")
    if args.count_beeps and not args.audio:
        parser.error("--count-beeps requires --audio")
    if args.numeric_text and args.json_state:
        parser.error("the invoice probe uses a text state")
    if args.video and args.profile != "d1-2b":
        parser.error("only d1-2b declares video input")
    if args.audio and args.profile != "d1-omni-2b":
        parser.error("only d1-omni-2b declares audio input")


def _probe_question(args) -> ModelDecisionQuestion:
    if args.spatial_image:
        return ModelDecisionQuestion(
            "rectangle",
            (
                "Return the full bounding box of the solid red rectangle, with its top, "
                "bottom, left, and right edges as normalized coordinates from 0 to 1."
            ),
            (),
            frozenset({"spatial"}),
        )
    if args.ordinal_rating:
        return ModelDecisionQuestion(
            "severity", "Rate the severity of the incident.", (
                ("low", "Low"),
                ("medium", "Medium"),
                ("high", "High"),
            ),
            frozenset({"ordinal_rating"}),
        )
    if args.select_options:
        return ModelDecisionQuestion(
            "actions", "Which actions are listed as completed?", (
                ("backup", "Back up the files"),
                ("encrypt", "Encrypt the archive"),
                ("email_password", "Email the archive password"),
                ("public_upload", "Upload the archive publicly"),
            ),
            frozenset({"choice", "option_selection"}),
        )
    if args.extract_date or args.missing_date or args.malformed_date:
        return ModelDecisionQuestion(
            "date",
            "What is the invoice date?" if args.extract_date else (
                "What date is stated on the invoice? Extract the date text even if it is invalid."
                if args.malformed_date else (
                    "What date is stated on the invoice? If no date is present, "
                    "report that it is missing."
                )
            ),
            (),
            frozenset({"date_extraction"}),
        )
    if args.extract_text:
        return ModelDecisionQuestion(
            "name", "What person's name is written in the state?", (),
            frozenset({"text_extraction"}),
        )
    if args.numeric_text:
        return ModelDecisionQuestion(
            "count", "How many bolts are listed?", (),
            frozenset({"numeric_estimate"}), units=("bolts",),
            bounds=(0, args.numeric_upper_bound),
        )
    if args.audio:
        if args.json_state and not args.count_beeps:
            return ModelDecisionQuestion(
                "speech", "Does someone speak in the recording?", (),
                frozenset({"probability"}),
            )
        return ModelDecisionQuestion(
            "beeps", "How many beeps are there?", (),
            frozenset({"numeric_estimate"}), units=("beeps",), bounds=(0, 10),
        )
    if args.image or args.video:
        subject = "video" if args.video else "image"
        return ModelDecisionQuestion(
            "color", f"Which color dominates the {subject}?",
            (("red", "red"), ("blue", "blue")),
            frozenset({"choice", "score_vector"}),
        )
    return ModelDecisionQuestion(
        "refund", "Is this a refund request?", (), frozenset({"probability"})
    )


def _state_text(args) -> str:
    if args.video:
        return "Please classify the dominant color in this video."
    if args.audio:
        return "The user attached an audio recording."
    if args.image:
        return "Please classify the dominant color in this image."
    if args.spatial_image:
        return "A red rectangle is present in the image."
    if args.extract_text:
        return "The credited mathematician is Ada Lovelace."
    if args.extract_date or args.missing_date or args.malformed_date:
        return (
            "Invoice date: 2026-12-02."
            if args.extract_date
            else (
                "Invoice date: thirty-second of Smarch, 2026."
                if args.malformed_date
                else "Invoice number 31415.\nTotal due: $42.00."
            )
        )
    if args.select_options:
        return (
            "Completed actions: back up the files; encrypt the archive. "
            "Not completed: email the archive password; upload the archive publicly."
        )
    if args.ordinal_rating:
        return "The outage affects every customer and prevents all purchases."
    if args.numeric_text:
        return "Shipment 91\nContains 42 bolts"
    return "Please refund my purchase because the order arrived damaged."


def _state_input(args, state_text: str):
    if args.json_state:
        value = {"request": state_text}
        return ModelInputPart(
            "state", "json", json_value=value,
            rendered_text=json.dumps(value, ensure_ascii=False, separators=(",", ":")),
        )
    return ModelInputPart("state", "text", text=state_text)


def _raw_answer_kind(args) -> str:
    if args.spatial_image:
        return "box"
    if any((args.image, args.video)):
        return "choice"
    if args.audio:
        return "noul" if args.json_state and not args.count_beeps else "number"
    if args.numeric_text:
        return "number"
    if args.extract_date or args.missing_date or args.malformed_date:
        return "date"
    if args.select_options:
        return "choice"
    if args.ordinal_rating:
        return "score"
    if args.extract_text:
        return "text"
    return "noul"


def _validate_date_answer(args, answer, state_text: str) -> bool:
    if args.missing_date:
        return (
            answer.kind == "date_extraction"
            and answer.value is None
            and answer.parse_state == "missing"
            and not answer.evidence
        )
    if args.malformed_date:
        return (
            answer.kind == "date_extraction"
            and answer.value is None
            and answer.parse_state == "parse_failed"
            and answer.raw_text is not None
            and bool(answer.evidence)
            and state_text[answer.evidence[0].start : answer.evidence[0].end]
            == answer.raw_text
        )
    evidence = answer.evidence
    return (
        answer.kind == "date_extraction"
        and answer.value == "2026-12-02"
        and answer.found_probability is not None
        and answer.found_probability > 0.5
        and len(evidence) == 1
        and evidence[0].part_id == "state"
        and state_text[evidence[0].start : evidence[0].end] == answer.raw_text
    )


def _modalities(args) -> str:
    state_modality = "json" if args.json_state else "text"
    if args.video:
        return f"{state_modality}+video"
    if args.audio:
        return f"{state_modality}+audio"
    if args.image or args.spatial_image:
        return f"{state_modality}+image"
    return state_modality


def _validate_answer(args, answer, state_text: str, expected_digest: str):
    calibration_digest = None
    scores = None
    evidence = None
    if args.spatial_image:
        regions = answer.regions if answer.kind == "spatial" else ()
        box = regions[0].box if len(regions) == 1 else None
        observed_edges = (
            (box.x, box.y, box.x + box.width, box.y + box.height)
            if box is not None
            else ()
        )
        expected_edges = (0.25, 0.125, 0.75, 0.625)
        passed = (
            answer.kind == "spatial"
            and box is not None
            and box.part_id == "image"
            and all(
                abs(observed - expected) <= 0.1
                for observed, expected in zip(
                    observed_edges, expected_edges, strict=True
                )
            )
        )
    elif any((args.image, args.video)):
        calibration_digest = (
            answer.calibration_basis.digest if answer.kind == "score_vector" else None
        )
        scores = {score.option_id: score.value for score in answer.scores}
        passed = (
            answer.kind == "score_vector"
            and answer.score_semantics == "calibrated_probability"
            and scores.get("red", 0.0) > scores.get("blue", 0.0)
            and calibration_digest == expected_digest
        )
    elif args.extract_text:
        evidence = answer.evidence
        passed = (
            answer.kind == "text_extraction"
            and answer.value == "Ada Lovelace"
            and answer.found_probability is not None
            and answer.found_probability > 0.5
            and len(evidence) == 1
            and evidence[0].part_id == "state"
            and state_text[evidence[0].start : evidence[0].end] == answer.value
        )
    elif args.extract_date or args.missing_date or args.malformed_date:
        evidence = answer.evidence
        passed = _validate_date_answer(args, answer, state_text)
    elif args.select_options:
        passed = (
            answer.kind == "option_selection"
            and answer.option_ids == ("backup", "encrypt")
        )
    elif args.ordinal_rating:
        passed = (
            answer.kind == "ordinal_rating"
            and answer.value == 2
            and answer.levels == ("Low", "Medium", "High")
            and len(answer.distribution) == 3
        )
    elif args.numeric_text:
        passed = (
            answer.kind == "numeric_estimate"
            and answer.value == 42
            and answer.unit == "bolts"
        )
    elif args.audio and args.json_state and not args.count_beeps:
        calibration_digest = (
            answer.measure.calibration_basis.digest
            if answer.kind == "probability"
            else None
        )
        passed = (
            answer.kind == "probability"
            and answer.measure.kind == "calibrated_probability"
            and answer.measure.value < 0.5
            and calibration_digest == expected_digest
        )
    elif args.audio:
        passed = answer.kind == "numeric_estimate" and answer.value == 3
    else:
        calibration_digest = (
            answer.measure.calibration_basis.digest
            if answer.kind == "probability"
            else None
        )
        passed = (
            answer.kind == "probability"
            and answer.measure.kind == "calibrated_probability"
            and answer.measure.value > 0.5
            and calibration_digest == expected_digest
        )
    return passed, calibration_digest, scores, evidence


def _run_adapter(adapter, request, context, args, profile, revision, model, runtime):
    try:
        result = adapter._decide_profile_call(request, context=context)
    except ModelAdapterContractError as error:
        deadline_expired = context.deadline_expired and "deadline" in str(error)
        cancelled = context.cancelled and "cancellation" in str(error)
        if (
            not (
                args.cancel_after_model_return
                or args.expire_deadline_after_model_return
                or args.deadline_after_ms is not None
            )
            or not (cancelled or deadline_expired)
            or not context.model_returned
        ):
            raise
        if args.deadline_after_ms is not None and not context.deadline_expired_during_host_call:
            raise SystemExit("deadline did not expire during the host call") from error
        print(
            {
                "profile": args.profile,
                "checkpoint_revision": revision,
                "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
                "device": str(model.device),
                "dtype": str(next(model.parameters()).dtype),
                "cancelled_after_model_return": cancelled,
                "deadline_expired_after_model_return": (
                    deadline_expired and not context.deadline_expired_during_host_call
                ),
                "deadline_expired_during_host_call": context.deadline_expired_during_host_call,
                "suppression_response_ms": context.suppression_response_ms(),
                "adapter_result_suppressed": True,
                "host_model_retained": model is runtime.engine.model,
                "profile_available": profile.available,
            }
        )
        return None
    if (
        args.cancel_after_model_return
        or args.expire_deadline_after_model_return
        or args.deadline_after_ms is not None
    ):
        raise SystemExit("requested late terminal signal did not occur")
    return result


def main() -> None:  # noqa: C901 - manual model probe setup and dispatch.
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=tuple(_SNAPSHOTS))
    parser.add_argument("--image", action="store_true", help="include a synthetic red image")
    parser.add_argument("--spatial-image", action="store_true", help="probe a synthetic image region")
    parser.add_argument("--video", action="store_true", help="include a synthetic red video")
    parser.add_argument("--audio", action="store_true", help="include synthetic three-beep audio")
    parser.add_argument("--json-state", action="store_true", help="use structured JSON state input")
    parser.add_argument(
        "--count-beeps",
        action="store_true",
        help="use a numeric beep-count question for d1-Omni audio",
    )
    parser.add_argument(
        "--numeric-text",
        action="store_true",
        help="probe a typed numeric estimate from synthetic inventory text",
    )
    parser.add_argument(
        "--numeric-upper-bound",
        type=int,
        default=100,
        help="upper bound for the synthetic numeric estimate probe (default: 100)",
    )
    parser.add_argument(
        "--numeric-step",
        type=int,
        default=1,
        help="step for the synthetic numeric estimate grid (default: 1)",
    )
    parser.add_argument(
        "--cancel-after-model-return",
        action="store_true",
        help="cancel after the synchronous host runtime returns and before adapter mapping",
    )
    parser.add_argument(
        "--expire-deadline-after-model-return",
        action="store_true",
        help="expire the deadline after the host model returns and before adapter mapping",
    )
    parser.add_argument(
        "--deadline-after-ms",
        type=int,
        help="expire a synthetic deadline during the synchronous host call",
    )
    parser.add_argument(
        "--extract-text",
        action="store_true",
        help="probe typed text extraction and source-span mapping",
    )
    parser.add_argument(
        "--extract-date",
        action="store_true",
        help="probe typed date extraction and source-span mapping",
    )
    parser.add_argument(
        "--missing-date",
        action="store_true",
        help="probe missing-date status on a synthetic invoice without a date",
    )
    parser.add_argument(
        "--malformed-date",
        action="store_true",
        help="probe parse-failed status for an explicitly invalid synthetic date",
    )
    parser.add_argument(
        "--select-options",
        action="store_true",
        help="probe typed independent option selection",
    )
    parser.add_argument(
        "--ordinal-rating",
        action="store_true",
        help="probe typed ordinal rating",
    )
    parser.add_argument(
        "--dar-facade",
        action="store_true",
        help="run one bounded decision through DAR admission and media lifecycle",
    )
    args = parser.parse_args()
    _validate_probe_mode(args, parser)
    if args.dar_facade and any(
        (
            args.cancel_after_model_return,
            args.expire_deadline_after_model_return,
            args.deadline_after_ms is not None,
        )
    ):
        parser.error("--dar-facade currently covers successful bounded calls only")
    if args.numeric_upper_bound <= 0 or args.numeric_step <= 0:
        parser.error("numeric estimate upper bound and step must be positive")
    if (args.numeric_upper_bound != 100 or args.numeric_step != 1) and not args.numeric_text:
        parser.error("numeric estimate bounds apply only to --numeric-text")
    model_id, revision = _SNAPSHOTS[args.profile]
    snapshot = (
        Path.home()
        / ".cache/huggingface/hub"
        / ("models--" + model_id.replace("/", "--"))
        / "snapshots"
        / revision
    )
    if not snapshot.is_dir():
        raise SystemExit(f"pinned local snapshot is missing: {model_id}@{revision}")

    profile = get_lfm3_profile(args.profile)
    calibration_digest = profile.descriptor.materials[0].digest

    config = AutoConfig.from_pretrained(
        snapshot, trust_remote_code=True, local_files_only=True
    )
    model = AutoModel.from_pretrained(
        snapshot,
        config=config,
        trust_remote_code=True,
        dtype=torch.bfloat16,
        local_files_only=True,
    ).to("mps")
    processor = None
    if any((args.image, args.video, args.audio, args.spatial_image)):
        processor = AutoProcessor.from_pretrained(
            snapshot,
            config=config,
            trust_remote_code=True,
            local_files_only=True,
        )
    # Force the checkpoint facade's lazy engine construction under host control
    # before exposing the preloaded runtime to the adapter.
    engine = model.engine
    calibration_digest = _verify_loaded_calibration(
        snapshot, model, engine, calibration_digest
    )
    if processor is not None:
        engine.processor = processor
    runtime = _SystemOneHostRuntime(
        model,
        engine,
        numeric_step=args.numeric_step,
        deadline_after_ms=None if args.dar_facade else args.deadline_after_ms,
    )
    adapter = LFM3DecisionAdapter(
        profile,
        runtime,
        model_id=profile.model_id,
        revision=profile.revision,
        runtime_id=profile.runtime_candidate,
        processor_model_id=profile.model_id,
        processor_revision=profile.revision,
        calibration_digest=calibration_digest,
    )
    state_text = _state_text(args)
    input_parts = [_state_input(args, state_text)]
    media_part, media_payload = _synthetic_media(
        args.image, args.video, args.audio, args.spatial_image
    )
    if media_part is not None:
        input_parts.append(media_part)
    question = _probe_question(args)
    request = ModelDecisionRequest(
        profile.descriptor.identity,
        tuple(input_parts),
        (question,),
        mode="typed_answers",
    )
    torch.manual_seed(0)
    context = _ProbeContext(
        media_payload,
        cancel_after_model_return=args.cancel_after_model_return,
        expire_deadline_after_model_return=args.expire_deadline_after_model_return,
    )
    if args.dar_facade:
        result = _run_through_dar_facade(
            adapter,
            request,
            media_payload,
            model,
            profile,
            revision,
            runtime,
        )
    else:
        result = _run_adapter(
            adapter, request, context, args, profile, revision, model, runtime
        )
    if result is None:
        return
    answer = result.answers[0]
    expected_digest = profile.descriptor.materials[0].digest
    passed, calibration_digest, scores, evidence = _validate_answer(
        args, answer, state_text, expected_digest
    )
    if any((not passed, profile.available)):
        raise SystemExit(
            "d1 adapter result did not preserve its qualification contract: "
            f"kind={answer.kind!r}, calibration={calibration_digest!r}, "
            f"scores={locals().get('scores', None)!r}, "
            f"probability={answer.measure.value if answer.kind == 'probability' else None!r}, "
            f"numeric_estimate={answer.value if answer.kind == 'numeric_estimate' else None!r}, "
            f"raw_host_result={runtime.last_raw_result!r}, "
            f"available={profile.available!r}"
        )
    print(
        {
            "profile": args.profile,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "raw_answer_kind": _raw_answer_kind(args),
            "modalities": _modalities(args),
            "answer_kind": answer.kind,
            "scores": scores if any((args.image, args.video)) else None,
            "probability": answer.measure.value
            if answer.kind == "probability"
            else None,
            "calibration_digest": calibration_digest,
            "pinned_calibration_material": expected_digest,
            "loaded_calibration_verified": True,
            "dar_facade": args.dar_facade,
            "numeric_estimate": answer.value
            if answer.kind == "numeric_estimate"
            else None,
            "numeric_unit": answer.unit
            if answer.kind == "numeric_estimate"
            else None,
            "extracted_text": answer.value
            if answer.kind == "text_extraction"
            else None,
            "extracted_date": answer.value
            if answer.kind == "date_extraction"
            else None,
            "selected_option_ids": answer.option_ids
            if answer.kind == "option_selection"
            else None,
            "spatial_regions": answer.regions
            if answer.kind == "spatial"
            else None,
            "ordinal_value": answer.value
            if answer.kind == "ordinal_rating"
            else None,
            "ordinal_levels": answer.levels
            if answer.kind == "ordinal_rating"
            else None,
            "ordinal_distribution": tuple(
                (item.option_id, item.value) for item in answer.distribution
            )
            if answer.kind == "ordinal_rating"
            else None,
            "date_raw_text": answer.raw_text
            if answer.kind == "date_extraction"
            else None,
            "date_parse_state": answer.parse_state
            if answer.kind == "date_extraction"
            else None,
            "found_probability": answer.found_probability
            if answer.kind in {"text_extraction", "date_extraction"}
            else None,
            "evidence": (
                {
                    "part_id": evidence[0].part_id,
                    "start": evidence[0].start,
                    "end": evidence[0].end,
                }
                if (args.extract_text or args.extract_date or args.malformed_date) and evidence
                else None
            ),
            "host_model_retained": model is runtime.engine.model,
            "profile_available": profile.available,
        }
    )


if __name__ == "__main__":
    main()
