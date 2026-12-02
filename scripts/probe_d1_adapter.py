"""Run offline synthetic text decisions through the LFM3 d1 adapter.

Run inside the hash-locked Transformers 5.23.0 Python environment with host MPS
access. The checkpoint is loaded from its exact local snapshot; neither this
adapter nor the probe resolves model material remotely.
"""

from __future__ import annotations

import os
from io import BytesIO
from hashlib import sha256
from pathlib import Path
from typing import Any

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch
from PIL import Image
from transformers import AutoConfig, AutoModel, AutoProcessor

from dynamic_agent_runner import (
    ModelAdapterContractError,
    ModelDecisionQuestion,
    ModelDecisionRequest,
    ModelInputPart,
    ModelMediaInputReference,
    ModelModality,
)
from dynamic_agent_adapters.lfm3.decision import LFM3DecisionAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile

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


class _ProbeContext:
    def __init__(self, image_payload: bytes | None = None) -> None:
        self.image_payload = image_payload

    class _Resolver:
        def __init__(self, image_payload: bytes | None) -> None:
            self.image_payload = image_payload

        def resolve(self, reference: ModelMediaInputReference) -> bytes:
            if reference.reference_id != "synthetic-red-image" or self.image_payload is None:
                raise ModelAdapterContractError("probe media reference is not bound")
            return self.image_payload

    @property
    def input_resolver(self):
        return self._Resolver(self.image_payload)

    def raise_if_cancelled(self) -> None:
        return None


class _SystemOneHostRuntime:
    """Host-owned, preloaded SystemOne engine bound to a checkpoint model."""

    def __init__(self, model: Any, engine: Any) -> None:
        if engine.model is not model:
            raise ModelAdapterContractError("d1 engine is not bound to the host model")
        self.model = model
        self.engine = engine

    def decide(self, request: ModelDecisionRequest, *, context: Any) -> dict[str, Any]:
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
            state_part.text if state_part.kind == "text" else state_part.json_value
        ) if state_part is not None else None
        questions: dict[str, dict[str, str]] = {}
        for question in request.questions:
            if question.answer_kinds == frozenset({"probability"}) and not question.options:
                questions[question.question_id] = {
                    "type": "noul",
                    "instructions": question.text,
                }
            elif question.answer_kinds == frozenset({"choice", "score_vector"}) and question.options:
                questions[question.question_id] = {
                    "type": "choice",
                    "instructions": question.text,
                    "criteria": dict(question.options),
                }
            elif question.answer_kinds == frozenset({"text_extraction"}) and not question.options:
                questions[question.question_id] = {
                    "type": "text",
                    "instructions": question.text,
                }
            else:
                raise ModelAdapterContractError("unsupported synthetic probe question")
        media = []
        for part in media_parts:
            if part.media.modality is not ModelModality.IMAGE:
                raise ModelAdapterContractError(
                    "this host probe supports only a synthetic image input"
                )
            payload = context.input_resolver.resolve(part.media)
            with Image.open(BytesIO(payload)) as decoded:
                media.append(decoded.convert("RGB").copy())
        raw = self.engine.system_one(state, questions, media=media or None)
        context.raise_if_cancelled()
        return raw


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=tuple(_SNAPSHOTS))
    parser.add_argument("--image", action="store_true", help="include a synthetic red image")
    parser.add_argument(
        "--extract-text",
        action="store_true",
        help="probe typed text extraction and source-span mapping",
    )
    args = parser.parse_args()
    if args.image and args.extract_text:
        parser.error("choose either image classification or text extraction")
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
    calibration_path = snapshot / "calibration.json"
    calibration_digest = sha256(calibration_path.read_bytes()).hexdigest()
    if calibration_digest != profile.descriptor.materials[0].digest:
        raise SystemExit("local calibration material does not match the profile")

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
    if args.image:
        processor = AutoProcessor.from_pretrained(
            snapshot,
            config=config,
            trust_remote_code=True,
            local_files_only=True,
        )
    # Force the checkpoint facade's lazy engine construction under host control
    # before exposing the preloaded runtime to the adapter.
    engine = model.engine
    if processor is not None:
        engine.processor = processor
    runtime = _SystemOneHostRuntime(model, engine)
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
    state_text = (
        "Please classify the dominant color in this image."
        if args.image
        else "The credited mathematician is Ada Lovelace."
        if args.extract_text
        else "Please refund my purchase because the order arrived damaged."
    )
    input_parts = [ModelInputPart("state", "text", text=state_text)]
    image_payload = None
    if args.image:
        with BytesIO() as buffer:
            Image.new("RGB", (64, 64), (255, 0, 0)).save(buffer, format="PNG")
            image_payload = buffer.getvalue()
        image_reference = ModelMediaInputReference(
            "synthetic-red-image",
            ModelModality.IMAGE,
            "image/png",
            len(image_payload),
            sha256(image_payload).hexdigest(),
            pixel_count=4096,
        )
        input_parts.append(
            ModelInputPart("image", "media", media=image_reference)
        )
    question = (
        ModelDecisionQuestion(
            "name",
            "What person's name is written in the state?",
            (),
            frozenset({"text_extraction"}),
        )
        if args.extract_text
        else ModelDecisionQuestion(
            "color",
            "Which color dominates the image?",
            (("red", "red"), ("blue", "blue")),
            frozenset({"choice", "score_vector"}),
        )
        if args.image
        else ModelDecisionQuestion(
            "refund",
            "Is this a refund request?",
            (),
            frozenset({"probability"}),
        )
    )
    request = ModelDecisionRequest(
        profile.descriptor.identity,
        tuple(input_parts),
        (question,),
        mode="typed_answers",
    )
    torch.manual_seed(0)
    result = adapter._decide_profile_call(
        request, context=_ProbeContext(image_payload)
    )
    answer = result.answers[0]
    expected_digest = profile.descriptor.materials[0].digest
    if args.image:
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
        calibration_digest = None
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
    if not passed or profile.available:
        raise SystemExit(
            "d1 adapter result did not preserve its qualification contract: "
            f"kind={answer.kind!r}, calibration={calibration_digest!r}, "
            f"scores={locals().get('scores', None)!r}, "
            f"available={profile.available!r}"
        )
    print(
        {
            "profile": args.profile,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "raw_answer_kind": (
                "choice" if args.image else "text" if args.extract_text else "noul"
            ),
            "modalities": "text+image" if args.image else "text",
            "answer_kind": answer.kind,
            "scores": scores if args.image else None,
            "probability": answer.measure.value
            if answer.kind == "probability"
            else None,
            "calibration_digest": calibration_digest,
            "extracted_text": answer.value
            if answer.kind == "text_extraction"
            else None,
            "found_probability": answer.found_probability
            if answer.kind == "text_extraction"
            else None,
            "evidence": (
                {
                    "part_id": evidence[0].part_id,
                    "start": evidence[0].start,
                    "end": evidence[0].end,
                }
                if args.extract_text and evidence
                else None
            ),
            "host_model_retained": model is runtime.engine.model,
            "profile_available": profile.available,
        }
    )


if __name__ == "__main__":
    main()
