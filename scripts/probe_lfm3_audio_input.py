"""Run offline synthetic audio-input probes through Audio and Omni adapters.

Run in the hash-locked Transformers 5.20.2 Python environment with host MPS
access. The exact checkpoint comes from the local Hugging Face snapshot.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import io
import os
import time
import wave
from pathlib import Path
from dataclasses import replace
from datetime import UTC, datetime, timedelta

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import numpy as np
import torch
from transformers import (
    AutoConfig,
    AutoModelForImageTextToText,
    AutoModelForMultimodalLM,
    AutoProcessor,
)

from dynamic_agent_runner import (
    ModelAdapterBinding,
    ModelAdapterContractError,
    ModelAdapterExecutionError,
    ModelAdapterExecutionFacade,
    ModelAdapterLimits,
    ModelGenerationRequest,
    ModelInputPart,
    ModelInputHandleService,
    ModelMediaInputReference,
    ModelModality,
)
from dynamic_agent_adapters.lfm3.generation import LFM3GenerationAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile

_SNAPSHOTS = {
    "lfm3-audio-2b": (
        "LiquidAI/LFM3-Audio-2B",
        "2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1",
    ),
    "lfm3-omni-2b": (
        "LiquidAI/LFM3-Omni-2B",
        "c01718a568e53ae936e6b5e1ff5ab2de7d7f388b",
    ),
}


class _ProbeContext:
    effective_limits = ModelAdapterLimits(max_output_tokens=96)

    class _Resolver:
        def __init__(self, payload: bytes) -> None:
            self.payload = payload

        def resolve(self, reference: ModelMediaInputReference) -> bytes:
            if reference.reference_id != "synthetic-audio-input":
                raise ModelAdapterContractError("probe audio reference is not bound")
            return self.payload

    def __init__(self, payload: bytes, cancel_after_checks: int | None = None) -> None:
        self.input_resolver = self._Resolver(payload)
        self.cancel_after_checks = cancel_after_checks
        self.check_count = 0
        self.cancelled_at: float | None = None

    def cancellation_response_ms(self) -> float | None:
        if self.cancelled_at is None:
            return None
        return round((time.monotonic() - self.cancelled_at) * 1000, 3)

    def raise_if_cancelled(self) -> None:
        self.check_count += 1
        if self.cancel_after_checks is not None and self.check_count >= self.cancel_after_checks:
            if self.cancelled_at is None:
                self.cancelled_at = time.monotonic()
            raise ModelAdapterContractError("synthetic probe cancellation")


class _CaptureModel:
    """Expose the host model while recording the output from cooperative stop."""

    def __init__(self, model) -> None:
        self.model = model
        self.generated_tokens = 0

    def __getattr__(self, name):
        return getattr(self.model, name)

    def generate(self, **kwargs):
        class CaptureStreamer:
            def __init__(self, delegate) -> None:
                self.delegate = delegate
                self.prompt_seen = False

            def put(self, value) -> None:
                if self.prompt_seen:
                    self.owner.generated_tokens += 1
                self.prompt_seen = True
                self.delegate.put(value)

            def end(self) -> None:
                self.delegate.end()

        if "streamer" in kwargs:
            streamer = CaptureStreamer(kwargs["streamer"])
            streamer.owner = self
            kwargs["streamer"] = streamer
            kwargs["audio_streamer"] = streamer
        output = self.model.generate(**kwargs)
        sequences = getattr(output, "sequences", output)
        self.generated_tokens = max(
            self.generated_tokens,
            sequences.shape[-1] - kwargs["input_ids"].shape[-1],
        )
        return output


class _FacadeCancellation:
    cancelled = False

    def cancel(self) -> None:
        self.cancelled = True

    def raise_if_cancelled(self) -> None:
        if self.cancelled:
            raise ModelAdapterContractError("synthetic probe cancellation")


class _FacadeAdapter:
    def __init__(self, adapter, cancellation, cancel_after_return: bool) -> None:
        self.adapter = adapter
        self.cancellation = cancellation
        self.cancel_after_return = cancel_after_return

    def generate(self, request, *, context):
        result = self.adapter._generate_profile_call(request, context)
        if self.cancel_after_return:
            self.cancellation.cancel()
        return result


def _run_through_dar_facade(  # noqa: C901 - probe execution and reporting boundary.
    adapter, request, profile, args, captured_model, payload, duration_ms
):
    variant = next(
        row for row in profile.descriptor.profile.variants
        if row.input_modalities == frozenset({ModelModality.TEXT, ModelModality.AUDIO})
        and row.output_mode == "text"
    )
    limits = ModelAdapterLimits(
        max_input_bytes=65_536,
        max_input_parts=4,
        max_audio_duration_ms=duration_ms,
        max_audio_items=1,
        max_output_tokens=96,
        max_output_bytes=16_384,
        max_result_bytes=16_384,
    )
    bounded_variant = replace(variant, limits=limits)
    bounded_profile = replace(
        profile.descriptor.profile,
        variants=tuple(bounded_variant if row is variant else row
                       for row in profile.descriptor.profile.variants),
    )
    descriptor = replace(profile.descriptor, profile=bounded_profile)
    material = next(item for item in descriptor.materials if item.role == "weights")
    issuer_id = "lfm3-qualification-probe"
    invocation_id = f"{args.profile}-audio-dar-facade"
    now = datetime.now(UTC)
    input_service = ModelInputHandleService(
        owner=issuer_id, max_retained_bytes=1_000_000
    )
    original_part = next(part for part in request.input_parts if part.kind == "media")
    input_reference = input_service.prepare(
        descriptor=descriptor,
        issuer_id=issuer_id,
        invocation_id=invocation_id,
        part_id=original_part.part_id,
        material=material,
        modality=ModelModality.AUDIO,
        media_type="audio/wav",
        content=payload,
        duration_ms=duration_ms,
        expires_at=now + timedelta(minutes=5),
        now=now,
    )
    request = replace(
        request,
        identity=descriptor.identity,
        input_parts=tuple(
            replace(part, media=input_reference) if part.kind == "media" else part
            for part in request.input_parts
        ),
    )
    cancellation = _FacadeCancellation()
    binding = ModelAdapterBinding(
        descriptor=descriptor,
        adapter=_FacadeAdapter(adapter, cancellation, args.cancel_after_model_return),
        material=material,
    )
    deadline_monotonic = (
        time.monotonic() + args.deadline_after_ms / 1000
        if args.deadline_after_ms is not None
        else None
    )
    try:
        result = asyncio.run(
            ModelAdapterExecutionFacade(input_handles=input_service).execute_generation(
                binding, request, issuer_id=issuer_id, invocation_id=invocation_id,
                now=now, cancellation=cancellation,
                deadline_monotonic=deadline_monotonic,
            )
        )
    except ModelAdapterExecutionError as error:
        if args.deadline_after_ms is not None:
            if "deadline" not in str(error):
                raise
            if captured_model.generated_tokens <= 0:
                raise SystemExit("deadline expired without observing generated tokens") from error
            if input_reference.reference_id in input_service._records:
                raise SystemExit("expired audio input remained in receiver storage") from error
            print({
                "profile": args.profile,
                "checkpoint_revision": profile.revision,
                "dar_facade": True,
                "deadline_after_ms": args.deadline_after_ms,
                "deadline_expired": True,
                "generated_events_before_stop": captured_model.generated_tokens,
                "deadline_response_ms": round(
                    (time.monotonic() - deadline_monotonic) * 1000, 3
                ),
                "adapter_result_suppressed": True,
                "input_media_revoked": True,
                "profile_available": profile.available,
                "host_model_retained": captured_model.model is adapter._model.model,
            })
            return
        if not args.cancel_after_model_return or "cancelled" not in str(error):
            raise
        if captured_model.generated_tokens <= 0:
            raise SystemExit("late cancellation occurred without generated tokens") from error
        if input_reference.reference_id in input_service._records:
            raise SystemExit("cancelled audio input remained in receiver storage") from error
        print({
            "profile": args.profile,
            "checkpoint_revision": profile.revision,
            "dar_facade": True,
            "cancelled_after_adapter_return": True,
            "adapter_result_suppressed": True,
            "input_media_revoked": True,
            "qualification_only_limits": True,
            "profile_available": profile.available,
            "host_model_retained": captured_model.model is adapter._model.model,
        })
        return
    if args.cancel_after_model_return:
        raise SystemExit("requested post-return cancellation did not occur")
    if input_reference.reference_id in input_service._records:
        raise SystemExit("audio input remained in receiver storage")
    print({
        "profile": args.profile,
        "checkpoint_revision": profile.revision,
        "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
        "device": str(captured_model.model.device),
        "dtype": str(next(captured_model.model.parameters()).dtype),
        "synthetic_input": str(args.audio_wav)
        if args.audio_wav
        else "1 s mono 16 kHz 440 Hz sine",
        "output": result.text,
        "dar_facade": True,
        "input_media_revoked": True,
        "qualification_only_limits": True,
        "profile_available": profile.available,
        "host_model_retained": captured_model.model is adapter._model.model,
    })


def _make_request(profile, args, reference):
    prompt = ModelInputPart(
        "prompt",
        "text",
        text=args.prompt
        or "In one short sentence, identify the sound in the audio. Do not explain your reasoning.",
    )
    input_parts = (prompt,) if args.cancel_audio_output else (
        prompt,
        ModelInputPart("audio", "media", media=reference),
    )
    return ModelGenerationRequest(
        profile.descriptor.identity,
        input_parts,
        "audio" if args.cancel_audio_output else "text",
        (
            "audio/pcm;rate=24000;channels=1;format=float32le"
            if args.cancel_audio_output
            else None
        ),
    )


def _tone_wav() -> bytes:
    sample_rate = 16_000
    samples = np.rint(
        0.2
        * 32767
        * np.sin(2 * np.pi * 440 * np.arange(sample_rate, dtype=np.float32) / sample_rate)
    ).astype("<i2")
    stream = io.BytesIO()
    with wave.open(stream, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(samples.tobytes())
    return stream.getvalue()


def _wav_duration_ms(payload: bytes) -> int:
    with wave.open(io.BytesIO(payload), "rb") as source:
        if source.getframerate() != 16_000 or source.getnchannels() != 1:
            raise ValueError("qualification audio must be mono 16 kHz WAV")
        return round(source.getnframes() * 1000 / source.getframerate())


def main() -> None:  # noqa: C901 - qualification probe setup and dispatch.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=tuple(_SNAPSHOTS))
    parser.add_argument("--cancel-after-checks", type=int)
    parser.add_argument("--dar-facade", action="store_true")
    parser.add_argument("--cancel-after-model-return", action="store_true")
    parser.add_argument("--deadline-after-ms", type=int)
    parser.add_argument("--audio-wav", type=Path, help="local mono 16 kHz WAV fixture")
    parser.add_argument("--prompt", help="text task prompt paired with the audio")
    parser.add_argument(
        "--cancel-audio-output",
        action="store_true",
        help="request audio output and cancel at its first generated frame",
    )
    args = parser.parse_args()
    if args.cancel_audio_output and args.cancel_after_checks is None:
        parser.error("--cancel-audio-output requires --cancel-after-checks")
    if args.cancel_after_model_return and not args.dar_facade:
        parser.error("--cancel-after-model-return requires --dar-facade")
    if args.deadline_after_ms is not None and not args.dar_facade:
        parser.error("--deadline-after-ms requires --dar-facade")
    if args.deadline_after_ms is not None and args.deadline_after_ms <= 0:
        parser.error("--deadline-after-ms must be positive")
    if args.deadline_after_ms is not None and args.cancel_after_model_return:
        parser.error("choose either a deadline or post-return cancellation")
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
    config = AutoConfig.from_pretrained(
        snapshot, trust_remote_code=True, local_files_only=True
    )
    processor_kwargs = {"fix_mistral_regex": True} if args.profile == "lfm3-audio-2b" else {}
    processor = AutoProcessor.from_pretrained(
        snapshot,
        trust_remote_code=True,
        local_files_only=True,
        **processor_kwargs,
    )
    model_class = (
        AutoModelForMultimodalLM
        if args.profile == "lfm3-audio-2b"
        else AutoModelForImageTextToText
    )
    model = model_class.from_pretrained(
        snapshot,
        config=config,
        trust_remote_code=True,
        dtype=torch.bfloat16,
        local_files_only=True,
    ).to("mps")

    payload = args.audio_wav.read_bytes() if args.audio_wav else _tone_wav()
    duration_ms = _wav_duration_ms(payload)
    input_label = (
        str(args.audio_wav)
        if args.audio_wav
        else "1 s mono 16 kHz 440 Hz sine"
    )

    def decode_audio(_reference, content):
        with wave.open(io.BytesIO(content), "rb") as source:
            if source.getnchannels() != 1 or source.getframerate() != 16_000:
                raise ModelAdapterContractError("synthetic WAV metadata changed")
            waveform = (
                np.frombuffer(source.readframes(source.getnframes()), dtype="<i2")
                .astype(np.float32)
                / 32768.0
            )
            return {
                "waveform": waveform,
                "sample_rate": source.getframerate(),
                "channels": source.getnchannels(),
                "dtype": "float32",
            }

    reference = ModelMediaInputReference(
        "synthetic-audio-input",
        ModelModality.AUDIO,
        "audio/wav",
        len(payload),
        hashlib.sha256(payload).hexdigest(),
        duration_ms=duration_ms,
    )
    captured_model = _CaptureModel(model)
    adapter = LFM3GenerationAdapter(
        profile=profile,
        model=captured_model,
        processor=processor,
        codec=processor.audio_tokenizer,
        media_decoder=decode_audio,
        model_id=profile.model_id,
        revision=profile.revision,
        runtime_id=profile.runtime_candidate,
        processor_model_id=profile.model_id,
        processor_revision=profile.revision,
        codec_model_id=profile.model_id,
        codec_revision=profile.revision,
    )
    request = _make_request(profile, args, reference)
    if args.dar_facade:
        if args.cancel_audio_output:
            parser.error("DAR façade audio-input probe currently requires text output")
        _run_through_dar_facade(
            adapter, request, profile, args, captured_model, payload, duration_ms
        )
        return
    torch.manual_seed(0)
    context = _ProbeContext(payload, args.cancel_after_checks)
    try:
        result = adapter._generate_profile_call(request, context)
    except ModelAdapterContractError as error:
        if args.cancel_after_checks is None or "cancellation" not in str(error):
            raise
        if captured_model.generated_tokens != 1:
            raise SystemExit(
                "cooperative cancellation generated "
                f"{captured_model.generated_tokens} tokens before stopping"
            ) from error
        print(
            {
                "profile": args.profile,
                "checkpoint_revision": revision,
                "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
                "device": str(model.device),
                "dtype": str(next(model.parameters()).dtype),
                "cancelled": True,
                "generated_events_before_stop": captured_model.generated_tokens,
                "context_checks": context.check_count,
                "cancellation_response_ms": context.cancellation_response_ms(),
                "adapter_result_suppressed": True,
                "host_model_retained": model is adapter._model.model,
            }
        )
        return
    if args.cancel_after_checks is not None:
        raise SystemExit("requested cancellation did not occur")
    if not result.text:
        raise SystemExit("audio-input adapter returned no final text")
    print(
        {
            "profile": args.profile,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "synthetic_input": input_label,
            "output": result.text,
            "profile_available": profile.available,
            "host_model_retained": model is adapter._model.model,
        }
    )


if __name__ == "__main__":
    main()
