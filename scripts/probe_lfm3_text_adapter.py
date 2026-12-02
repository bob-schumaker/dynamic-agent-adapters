"""Run an offline synthetic probe through the LFM3 text generation adapter.

Run inside a separately prepared, hash-locked Transformers environment with
host MPS access. Only the two text-generation profiles are accepted here.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import time
from io import BytesIO
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch
from PIL import Image
from transformers import (
    AutoConfig,
    AutoModelForCausalLM,
    AutoModelForImageTextToText,
    AutoProcessor,
)
from dynamic_agent_runner import (
    ModelAdapterBinding,
    ModelAdapterContractError,
    ModelAdapterExecutionError,
    ModelAdapterExecutionFacade,
    ModelAdapterLimits,
    ModelGenerationRequest,
    ModelInputHandleService,
    ModelInputPart,
    ModelMediaInputReference,
    ModelModality,
)
from dynamic_agent_adapters.lfm3.generation import LFM3GenerationAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile
from probe_metrics import mps_memory_snapshot


_SNAPSHOTS = {
    "lfm3-1.7b": (
        "LiquidAI/LFM3-1.7B",
        "1da06bec6a819da10b54c67e5c90972b46d81871",
    ),
    "lfm3-vl-2b": (
        "LiquidAI/LFM3-VL-2B",
        "23387beda43c60310348e83e25f78f33c3140d3a",
    ),
}
_IMAGE_COLORS = {
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
}
_SAMPLING_PRESETS = {
    "general": {
        "do_sample": True,
        "temperature": 0.1,
        "top_k": 50,
        "repetition_penalty": 1.1,
    },
    "math-stem": {
        "do_sample": True,
        "temperature": 1.0,
        "top_p": 0.95,
        "top_k": 20,
    },
}


def _run_and_report(adapter, request, context, model, captured, profile_id, revision):
    try:
        result = adapter._generate_profile_call(request, context)
    except ModelAdapterContractError as error:
        if (
            context.cancel_after_checks is None
            and not context.cancel_after_generation_return
        ) or "cancellation" not in str(error):
            raise
        expected_tokens = (
            captured.get("generated_tokens", 0) > 0
            if context.cancel_after_generation_return
            else captured.get("generated_tokens") == 1
        )
        if not expected_tokens:
            raise SystemExit(
                "cooperative cancellation generated "
                f"{captured.get('generated_tokens', 'an unknown number of')} "
                f"tokens before the stop check completed ({captured})"
            ) from error
        print(
            {
                "profile": profile_id,
                "checkpoint_revision": revision,
                "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
                "device": str(model.device),
                "dtype": str(next(model.parameters()).dtype),
                "cancelled": True,
                "generated_tokens_before_stop": captured["generated_tokens"],
                "context_checks": context.check_count,
                "cancelled_after_model_return": context.cancel_after_generation_return,
                "cancellation_response_ms": context.cancellation_response_ms(),
                "adapter_result_suppressed": True,
                "host_model_retained": model is adapter._model,
                "memory": mps_memory_snapshot(torch),
            }
        )
        return
    if context.cancel_after_checks is not None:
        raise SystemExit("requested cancellation did not occur")
    print(
        {
            "profile": profile_id,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "output": result.text,
            "generated_tokens": captured.get("generated_tokens"),
            "sampling_preset": captured.get("sampling_preset"),
            "memory": mps_memory_snapshot(torch),
        }
    )


class _FacadeCancellation:
    cancelled = False
    cancelled_at: float | None = None

    def cancel(self) -> None:
        self.cancelled_at = time.monotonic()
        self.cancelled = True

    def cancellation_response_ms(self) -> float | None:
        if self.cancelled_at is None:
            return None
        return round((time.monotonic() - self.cancelled_at) * 1000, 3)

    def raise_if_cancelled(self) -> None:
        if self.cancelled:
            raise ModelAdapterContractError("synthetic probe cancellation")


class _QualificationAdapter:
    def __init__(self, adapter, cancellation, cancel_after_return: bool) -> None:
        self.adapter = adapter
        self.cancellation = cancellation
        self.cancel_after_return = cancel_after_return

    def generate(self, request, *, context):
        result = self.adapter._generate_profile_call(request, context)
        if self.cancel_after_return:
            self.cancellation.cancel()
        return result


def _run_through_dar_facade(  # noqa: C901 - qualification execution/report boundary.
    adapter, request, model, profile, revision, args, captured
):
    limits = ModelAdapterLimits(
        max_input_bytes=16_384,
        max_input_parts=4,
        max_image_pixels=4096,
        max_video_duration_ms=1_000,
        max_video_frames=4,
        max_output_tokens=args.output_tokens,
        max_output_bytes=16_384,
        max_result_bytes=16_384,
    )
    descriptor = profile.descriptor
    invocation_id = f"{args.profile}-text-facade"
    issuer_id = "lfm3-qualification-probe"
    material = None
    input_service = None
    input_reference = None
    media_parts = tuple(part for part in request.input_parts if part.kind == "media")
    if media_parts:
        if len(media_parts) != 1 or media_parts[0].media.modality not in {
            ModelModality.IMAGE, ModelModality.VIDEO
        }:
            raise SystemExit("DAR façade media probe supports one image or video")
        modality = media_parts[0].media.modality
        material = next(
            item for item in descriptor.materials if item.role == "weights"
        )
        now = datetime.now(UTC)
        input_service = ModelInputHandleService(
            owner=issuer_id, max_retained_bytes=1_000_000
        )
        if modality is ModelModality.IMAGE:
            media_bytes = BytesIO()
            Image.new("RGB", (64, 64), _IMAGE_COLORS[args.image_color]).save(
                media_bytes, format="PNG"
            )
            content = media_bytes.getvalue()
        else:
            content = b"synthetic-video-payload"
        input_reference = input_service.prepare(
            descriptor=descriptor,
            issuer_id=issuer_id,
            invocation_id=invocation_id,
            part_id=media_parts[0].part_id,
            material=material,
            modality=modality,
            media_type=media_parts[0].media.media_type,
            content=content,
            pixel_count=4096 if modality is ModelModality.IMAGE else None,
            duration_ms=1_000 if modality is ModelModality.VIDEO else None,
            frame_count=4 if modality is ModelModality.VIDEO else None,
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
        descriptor=descriptor,
        adapter=_QualificationAdapter(
            adapter, cancellation, args.cancel_after_model_return
        ),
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
                binding,
                request,
                issuer_id=issuer_id,
                invocation_id=invocation_id,
                now=now if input_service is not None else datetime.now(UTC),
                cancellation=cancellation,
                deadline_monotonic=deadline_monotonic,
                effective_limits=limits,
            )
        )
    except ModelAdapterExecutionError as error:
        if args.deadline_after_ms is not None:
            if "deadline" not in str(error):
                raise
            if captured.get("generated_tokens", 0) <= 0:
                raise SystemExit("deadline expired without observing generated tokens") from error
            if (
                input_service is not None
                and input_reference is not None
                and input_reference.reference_id in input_service._records
            ):
                raise SystemExit("expired media input remained in receiver storage") from error
            print(
                {
                    "profile": args.profile,
                    "checkpoint_revision": revision,
                    "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
                    "device": str(model.device),
                    "dtype": str(next(model.parameters()).dtype),
                    "deadline_after_ms": args.deadline_after_ms,
                    "deadline_expired": True,
                    "generated_tokens_before_stop": captured["generated_tokens"],
                    "deadline_response_ms": round(
                        (time.monotonic() - deadline_monotonic) * 1000, 3
                    ),
                    "adapter_result_suppressed": True,
                    "host_model_retained": model is adapter._model,
                    "input_media_revoked": input_reference is None
                    or input_reference.reference_id not in input_service._records,
                    "profile_available": profile.available,
                    "memory": mps_memory_snapshot(torch),
                }
            )
            return
        if not args.cancel_after_model_return or "cancelled" not in str(error):
            raise
        if captured.get("generated_tokens", 0) <= 0:
            raise SystemExit("late cancellation occurred without generated tokens") from error
        if (
            input_service is not None
            and input_reference is not None
            and input_reference.reference_id in input_service._records
        ):
            raise SystemExit("cancelled media input remained in receiver storage") from error
        print(
            {
                "profile": args.profile,
                "checkpoint_revision": revision,
                "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
                "device": str(model.device),
                "dtype": str(next(model.parameters()).dtype),
                "cancelled_after_adapter_return": True,
                "cancellation_response_ms": cancellation.cancellation_response_ms(),
                "adapter_result_suppressed": True,
                "generated_tokens_before_stop": captured["generated_tokens"],
                "host_model_retained": model is adapter._model,
                "qualification_caps": {
                    "output_tokens": limits.max_output_tokens,
                    "output_bytes": limits.max_output_bytes,
                },
                "input_media_revoked": input_reference is None
                or input_reference.reference_id not in input_service._records,
                "profile_available": profile.available,
                "memory": mps_memory_snapshot(torch),
            }
        )
        return
    if args.cancel_after_model_return:
        raise SystemExit("requested post-return cancellation did not occur")
    if (
        input_service is not None
        and input_reference is not None
        and input_reference.reference_id in input_service._records
    ):
        raise SystemExit("media input remained in receiver storage")
    print(
        {
            "profile": args.profile,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "output": result.text,
            "input_tokens": captured.get("input_tokens"),
            "generated_tokens": captured.get("generated_tokens"),
            "sampling_preset": captured.get("sampling_preset"),
            "qualification_caps": {
                "input_bytes": limits.max_input_bytes,
                "output_tokens": limits.max_output_tokens,
            },
            "dar_facade": True,
            "input_media_revoked": input_reference is None
            or input_reference.reference_id not in input_service._records,
            "profile_available": profile.available,
            "memory": mps_memory_snapshot(torch),
        }
    )


class _ProbeContext:
    def __init__(
        self,
        cancel_after_checks: int | None = None,
        *,
        cancel_after_generation_return: bool = False,
        output_tokens: int = 24,
    ) -> None:
        self.effective_limits = ModelAdapterLimits(max_output_tokens=output_tokens)
        self.cancel_after_checks = cancel_after_checks
        self.cancel_after_generation_return = cancel_after_generation_return
        self.check_count = 0
        self.cancelled = False
        self.cancelled_at: float | None = None

    class _Resolver:
        def resolve(self, reference: ModelMediaInputReference) -> bytes:
            if reference.modality is ModelModality.VIDEO:
                return b"synthetic-video-payload"
            return b"synthetic image payload"

    input_resolver = _Resolver()

    def cancellation_response_ms(self) -> float | None:
        if self.cancelled_at is None:
            return None
        return round((time.monotonic() - self.cancelled_at) * 1000, 3)

    def mark_cancelled(self) -> None:
        if self.cancelled_at is None:
            self.cancelled_at = time.monotonic()
        self.cancelled = True

    def raise_if_cancelled(self) -> None:
        self.check_count += 1
        if (
            self.cancelled
            or self.cancel_after_checks is not None
            and self.check_count >= self.cancel_after_checks
        ):
            self.mark_cancelled()
            raise ModelAdapterContractError("synthetic probe cancellation")


def _parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=tuple(_SNAPSHOTS))
    parser.add_argument("--video", action="store_true", help="probe the VL video row")
    parser.add_argument(
        "--prompt",
        help="override the synthetic prompt for semantic qualification",
    )
    parser.add_argument(
        "--output-tokens",
        type=int,
        default=24,
        help="temporary generation cap for semantic diagnostics",
    )
    parser.add_argument(
        "--enable-thinking",
        action="store_true",
        help=(
            "diagnostic-only chat-template override for LFM3-1.7B/VL; the "
            "adapter default remains unchanged"
        ),
    )
    parser.add_argument(
        "--sampling-preset",
        choices=tuple(_SAMPLING_PRESETS),
        help="diagnostic-only checkpoint sampling preset; default uses runtime config",
    )
    parser.add_argument(
        "--text-only",
        action="store_true",
        help="use the VL text-to-text row instead of its default image row",
    )
    parser.add_argument(
        "--image-color",
        choices=tuple(_IMAGE_COLORS),
        default="red",
        help="solid synthetic color for the VL image row",
    )
    parser.add_argument(
        "--dar-facade",
        action="store_true",
        help="route the selected text, image, or video row through DAR with qualification caps",
    )
    parser.add_argument(
        "--cancel-after-checks",
        type=int,
        help=(
            "cancel during generation after this many context checks "
            "(use 3 for text or 5 for image/video)"
        ),
    )
    parser.add_argument(
        "--cancel-after-model-return",
        action="store_true",
        help="signal cancellation after the model returns but before adapter normalization",
    )
    parser.add_argument("--deadline-after-ms", type=int)
    args = parser.parse_args()
    if args.output_tokens <= 0:
        parser.error("--output-tokens must be positive")
    if args.video and args.profile != "lfm3-vl-2b":
        parser.error("--video is supported only for lfm3-vl-2b")
    if args.video and args.text_only:
        parser.error("--video and --text-only are mutually exclusive")
    if args.image_color != "red" and (args.profile != "lfm3-vl-2b" or args.video or args.text_only):
        parser.error("--image-color applies only to the VL image row")
    if args.dar_facade and args.cancel_after_checks is not None:
        parser.error("the DAR façade probe supports post-return cancellation only")
    if args.deadline_after_ms is not None and not args.dar_facade:
        parser.error("--deadline-after-ms requires --dar-facade")
    if args.deadline_after_ms is not None and args.deadline_after_ms <= 0:
        parser.error("--deadline-after-ms must be positive")
    if args.deadline_after_ms is not None and args.cancel_after_model_return:
        parser.error("choose either a deadline or post-return cancellation")
    if args.cancel_after_checks is not None and args.cancel_after_model_return:
        parser.error("choose either token-level or post-return cancellation")
    return args


def main() -> None:  # noqa: C901 - qualification probe setup and dispatch.
    args = _parse_args()
    model_id, revision = _SNAPSHOTS[args.profile]
    repo_cache_name = "models--" + model_id.replace("/", "--")
    snapshot = (
        Path.home()
        / ".cache/huggingface/hub"
        / repo_cache_name
        / "snapshots"
        / revision
    )
    if not snapshot.is_dir():
        raise SystemExit(f"pinned local snapshot is missing: {model_id}@{revision}")

    config = AutoConfig.from_pretrained(
        snapshot, trust_remote_code=True, local_files_only=True
    )
    processor = AutoProcessor.from_pretrained(
        snapshot, trust_remote_code=True, local_files_only=True
    )
    model_class = (
        AutoModelForCausalLM
        if args.profile == "lfm3-1.7b"
        else AutoModelForImageTextToText
    )
    model = model_class.from_pretrained(
        snapshot,
        config=config,
        trust_remote_code=True,
        dtype=torch.bfloat16,
        local_files_only=True,
    ).to("mps")

    profile = get_lfm3_profile(args.profile)
    context = _ProbeContext(
        args.cancel_after_checks,
        cancel_after_generation_return=args.cancel_after_model_return,
        output_tokens=args.output_tokens,
    )
    captured = {}
    original_generate = model.generate

    def recording_generate(**kwargs):
        captured["generate_called"] = True
        captured["sampling_preset"] = args.sampling_preset
        if args.sampling_preset is not None:
            kwargs.update(_SAMPLING_PRESETS[args.sampling_preset])
        output = original_generate(**kwargs)
        sequences = getattr(output, "sequences", output)
        input_ids = kwargs.get("input_ids")
        sequence_shape = getattr(sequences, "shape", None)
        input_shape = getattr(input_ids, "shape", None)
        captured["sequence_shape"] = sequence_shape
        captured["input_shape"] = input_shape
        captured["input_tokens"] = int(input_shape[-1]) if input_shape is not None else None
        if sequence_shape is not None and input_shape is not None:
            captured["generated_tokens"] = int(
                sequence_shape[-1] - input_shape[-1]
            )
        if context.cancel_after_generation_return and not args.dar_facade:
            context.mark_cancelled()
        return output

    model.generate = recording_generate
    bindings = {
        "profile": profile,
        "model": model,
        "processor": processor,
        "model_id": profile.model_id,
        "revision": profile.revision,
        "runtime_id": profile.runtime_candidate,
        "processor_model_id": profile.model_id,
        "processor_revision": profile.revision,
    }
    if args.profile == "lfm3-1.7b":
        request = ModelGenerationRequest(
            profile.descriptor.identity,
            (ModelInputPart(
                "prompt", "text",
                text=args.prompt or "Reply with the single word OK.",
            ),),
            "text",
        )
    elif args.text_only:
        request = ModelGenerationRequest(
            profile.descriptor.identity,
            (ModelInputPart(
                "prompt", "text",
                text=args.prompt or "Reply with the single word OK.",
            ),),
            "text",
        )
    else:
        if args.video:
            media_ref = ModelMediaInputReference(
                "synthetic-video", ModelModality.VIDEO, "video/test", 4,
                "a" * 64, duration_ms=1000, frame_count=4,
            )

            def decode_video(_reference, data):
                if data != b"synthetic-video-payload":
                    raise ModelAdapterContractError("synthetic video input changed")
                return {
                    "frames": [Image.new("RGB", (64, 64), (255, 0, 0)) for _ in range(4)],
                    "timestamps_ms": [0, 100, 200, 300],
                    "fps": 10.0,
                    "frames_indices": [0, 1, 2, 3],
                    "total_num_frames": 4,
                }

            bindings["media_decoder"] = decode_video
            text = args.prompt or "Describe the video."
        else:
            media_ref = ModelMediaInputReference(
                "synthetic-image",
                ModelModality.IMAGE,
                "image/png",
                4,
                "a" * 64,
                pixel_count=4096,
            )
            bindings["media_decoder"] = lambda _reference, _data: Image.new(
                "RGB", (64, 64), _IMAGE_COLORS[args.image_color]
            )
            text = args.prompt or (
                "Is this image mostly red, blue, or green? Answer with one color."
            )
        request = ModelGenerationRequest(
            profile.descriptor.identity,
            (
                ModelInputPart("prompt", "text", text=text),
                ModelInputPart("media", "media", media=media_ref),
            ),
            "text",
        )

    adapter = LFM3GenerationAdapter(**bindings)
    if args.enable_thinking:
        original_prepare = adapter._prepare_inputs

        def prepare_with_thinking(request, execution_context):
            original_template = adapter._processor.apply_chat_template

            def apply_with_thinking(*template_args, **template_kwargs):
                template_kwargs["enable_thinking"] = True
                return original_template(*template_args, **template_kwargs)

            adapter._processor.apply_chat_template = apply_with_thinking
            try:
                return original_prepare(request, execution_context)
            finally:
                adapter._processor.apply_chat_template = original_template

        adapter._prepare_inputs = prepare_with_thinking
    torch.manual_seed(0)
    # This host probe exercises translation without changing the profile's
    # release-gated availability flag.
    if args.dar_facade:
        _run_through_dar_facade(
            adapter, request, model, profile, revision, args, captured
        )
    else:
        _run_and_report(
            adapter,
            request,
            context,
            model,
            captured,
            args.profile,
            revision,
        )


if __name__ == "__main__":
    main()
