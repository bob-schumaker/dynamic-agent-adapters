"""Run an offline synthetic Audio-2B final-audio adapter probe.

Run in a separately prepared, hash-locked Transformers 5.20.2 environment
with host MPS access. The profile's public availability flag is not changed.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import os
import time
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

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
    ModelMediaOutputHandle,
    ModelModality,
    ModelOutputHandleService,
)
from dynamic_agent_adapters.lfm3.generation import LFM3GenerationAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile
from probe_metrics import mps_memory_snapshot

_PROFILES = {
    "lfm3-audio-2b": (
        "LiquidAI/LFM3-Audio-2B",
        "2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1",
    ),
    "lfm3-omni-2b": (
        "LiquidAI/LFM3-Omni-2B",
        "c01718a568e53ae936e6b5e1ff5ab2de7d7f388b",
    ),
}
_PROBE_LIMITS = ModelAdapterLimits(
    max_input_bytes=16_384,
    max_input_parts=4,
    max_output_tokens=24,
    max_output_bytes=2_000_000,
    max_output_audio_samples=500_000,
    max_output_audio_duration_ms=20_000,
    max_result_bytes=2_000_000,
)


class _ProbePublisher:
    def stage(
        self,
        *,
        modality: ModelModality,
        media_type: str,
        content: bytes,
        sample_count: int,
        duration_ms: int,
    ) -> ModelMediaOutputHandle:
        return ModelMediaOutputHandle(
            "synthetic-output",
            modality,
            media_type,
            len(content),
            hashlib.sha256(content).hexdigest(),
            sample_count=sample_count,
            duration_ms=duration_ms,
        )


class _ProbeContext:
    def __init__(self, effective_limits: ModelAdapterLimits) -> None:
        self.effective_limits = effective_limits
        self.output_publisher = _ProbePublisher()

    def raise_if_cancelled(self) -> None:
        return None


class _ProbeCancellation:
    cancelled = False
    cancelled_at: float | None = None

    def cancel(self) -> None:
        if self.cancelled_at is None:
            self.cancelled_at = time.monotonic()
        self.cancelled = True

    def cancellation_response_ms(self) -> float | None:
        if self.cancelled_at is None:
            return None
        return round((time.monotonic() - self.cancelled_at) * 1000, 3)

    def raise_if_cancelled(self) -> None:
        if self.cancelled:
            raise ModelAdapterContractError("synthetic probe cancellation")


class _ProbeOutputHandles(ModelOutputHandleService):
    def __init__(self, *, cancellation: _ProbeCancellation | None = None) -> None:
        super().__init__(owner="lfm3-qualification-probe", max_staged_bytes=2_000_000)
        self.cancellation = cancellation
        self.staged_handle: ModelMediaOutputHandle | None = None

    def has_record(self, handle: ModelMediaOutputHandle) -> bool:
        with self._lock:
            return handle.reference_id in self._records

    def _stage(self, **kwargs: Any) -> ModelMediaOutputHandle:
        handle = super()._stage(**kwargs)
        self.staged_handle = handle
        if self.cancellation is not None:
            self.cancellation.cancel()
        return handle


class _QualificationAdapter:
    """Call the exact profile path while preserving its unavailable release flag."""

    def __init__(self, adapter: LFM3GenerationAdapter) -> None:
        self.adapter = adapter

    def generate(self, request: ModelGenerationRequest, *, context: Any):
        return self.adapter._generate_profile_call(request, context)


def _execute_dar_probe(adapter, profile, request, args, revision, model, limits):
    invocation_id = "lfm3-audio-qualification"
    cancellation = _ProbeCancellation()
    output_service = _ProbeOutputHandles(
        cancellation=cancellation if args.cancel_after_stage else None
    )
    facade = ModelAdapterExecutionFacade(output_handles=output_service)
    binding = ModelAdapterBinding(
        descriptor=profile.descriptor,
        adapter=_QualificationAdapter(adapter),
    )
    try:
        result = asyncio.run(
            facade.execute_generation(
                binding,
                request,
                issuer_id="lfm3-qualification-probe",
                invocation_id=invocation_id,
                now=datetime.now(UTC),
                cancellation=cancellation,
                effective_limits=limits,
            )
        )
    except ModelAdapterExecutionError as error:
        if not args.cancel_after_stage or "cancelled" not in str(error):
            raise
        staged = output_service.staged_handle
        if staged is None:
            raise SystemExit("DAR cancellation happened before output staging") from error
        if output_service.has_record(staged):
            raise SystemExit("cancelled DAR output remained in receiver storage") from error
        print(
            {
                "profile": args.profile,
                "output_mode": args.output_mode,
                "checkpoint_revision": revision,
                "dar_facade": True,
                "cancelled_after_stage": True,
                "cancellation_response_ms": cancellation.cancellation_response_ms(),
                "staged_output_discarded": True,
                "host_model_retained": model is adapter._model,
                "qualification_caps": {
                    "output_bytes": limits.max_output_bytes,
                    "audio_samples": limits.max_output_audio_samples,
                    "audio_duration_ms": limits.max_output_audio_duration_ms,
                    "output_tokens": limits.max_output_tokens,
                },
                "profile_available": profile.available,
            }
        )
        return None, None
    return result, (output_service, invocation_id)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=tuple(_PROFILES), nargs="?", default="lfm3-audio-2b")
    parser.add_argument(
        "--output-mode", choices=("audio", "text+audio"), default="audio"
    )
    parser.add_argument(
        "--dar-facade",
        action="store_true",
        help="route through DAR validation and receiver-owned publication",
    )
    parser.add_argument(
        "--cancel-after-stage",
        action="store_true",
        help="cancel after DAR stages the complete audio result; requires --dar-facade",
    )
    parser.add_argument(
        "--prompt",
        default="The quick brown fox jumps over the lazy dog.",
        help="synthetic text to speak",
    )
    parser.add_argument(
        "--output-tokens",
        type=int,
        default=_PROBE_LIMITS.max_output_tokens,
        help="temporary generation token cap for stress probes",
    )
    parser.add_argument(
        "--audio-duration-cap-ms",
        type=int,
        default=_PROBE_LIMITS.max_output_audio_duration_ms,
        help="temporary DAR output-duration cap for stress probes",
    )
    args = parser.parse_args()
    if args.cancel_after_stage and not args.dar_facade:
        parser.error("--cancel-after-stage requires --dar-facade")
    if args.output_tokens <= 0:
        parser.error("--output-tokens must be positive")
    if args.audio_duration_cap_ms <= 0:
        parser.error("--audio-duration-cap-ms must be positive")
    limits = replace(
        _PROBE_LIMITS,
        max_output_tokens=args.output_tokens,
        max_output_audio_duration_ms=args.audio_duration_cap_ms,
    )
    model_id, revision = _PROFILES[args.profile]
    directory = (
        Path.home()
        / ".cache/huggingface/hub"
        / f"models--{model_id.replace('/', '--')}"
        / "snapshots"
        / revision
    )
    if not directory.is_dir():
        raise SystemExit(f"pinned local snapshot is missing: {model_id}@{revision}")

    config = AutoConfig.from_pretrained(
        directory, trust_remote_code=True, local_files_only=True
    )
    processor_kwargs = {"fix_mistral_regex": True} if args.profile == "lfm3-audio-2b" else {}
    processor = AutoProcessor.from_pretrained(
        directory, trust_remote_code=True, local_files_only=True, **processor_kwargs
    )
    model_class = (
        AutoModelForMultimodalLM
        if args.profile == "lfm3-audio-2b"
        else AutoModelForImageTextToText
    )
    model = model_class.from_pretrained(
        directory,
        config=config,
        trust_remote_code=True,
        dtype=torch.bfloat16,
        local_files_only=True,
    ).to("mps")
    profile = get_lfm3_profile(args.profile)
    adapter = LFM3GenerationAdapter(
        profile=profile,
        model=model,
        processor=processor,
        codec=processor.audio_tokenizer,
        model_id=profile.model_id,
        revision=profile.revision,
        runtime_id=profile.runtime_candidate,
        processor_model_id=profile.model_id,
        processor_revision=profile.revision,
        codec_model_id=profile.model_id,
        codec_revision=profile.revision,
    )
    request = ModelGenerationRequest(
        profile.descriptor.identity,
        (
            ModelInputPart(
                "text",
                "text",
                text=args.prompt,
            ),
        ),
        args.output_mode,
        "audio/pcm;rate=24000;channels=1;format=float32le",
    )
    torch.manual_seed(0)
    if args.dar_facade:
        result, publication = _execute_dar_probe(
            adapter, profile, request, args, revision, model, limits
        )
        if result is None:
            return
    else:
        result = adapter._generate_profile_call(request, _ProbeContext(limits))
    if (
        not result.media_outputs
        or result.media_outputs[0].sample_count is None
        or (args.output_mode == "text+audio" and not result.text)
        or profile.available
    ):
        raise SystemExit("final audio adapter output failed its probe contract")
    output = result.media_outputs[0]
    published_content = None
    if args.dar_facade:
        output_service, invocation_id = publication
        published_content = output_service.resolve_published(
            output, invocation_id=invocation_id
        )
    print(
        {
            "profile": args.profile,
            "output_mode": args.output_mode,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "audio_bytes": output.size_bytes,
            "dar_facade": args.dar_facade,
            "published_bytes_verified": (
                len(published_content) if published_content is not None else None
            ),
            "qualification_caps": {
                "output_bytes": limits.max_output_bytes,
                "audio_samples": limits.max_output_audio_samples,
                "audio_duration_ms": limits.max_output_audio_duration_ms,
                "output_tokens": limits.max_output_tokens,
            }
            if args.dar_facade
            else None,
            "sample_count": output.sample_count,
            "duration_ms": output.duration_ms,
            "text": result.text,
            "memory": mps_memory_snapshot(torch),
        }
    )


if __name__ == "__main__":
    main()
