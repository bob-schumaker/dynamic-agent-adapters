"""Run an offline synthetic probe through the LFM3 text generation adapter.

Run inside a separately prepared, hash-locked Transformers environment with
host MPS access. Only the two text-generation profiles are accepted here.
"""

from __future__ import annotations

import argparse
import os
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
    ModelAdapterLimits,
    ModelGenerationRequest,
    ModelInputPart,
    ModelMediaInputReference,
    ModelModality,
)
from dynamic_agent_adapters.lfm3.generation import LFM3GenerationAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile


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


class _ProbeContext:
    effective_limits = ModelAdapterLimits(max_output_tokens=24)

    class _Resolver:
        def resolve(self, _reference: ModelMediaInputReference) -> bytes:
            return b"synthetic image payload"

    input_resolver = _Resolver()

    def raise_if_cancelled(self) -> None:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=tuple(_SNAPSHOTS))
    parser.add_argument("--video", action="store_true", help="probe the VL video row")
    args = parser.parse_args()
    if args.video and args.profile != "lfm3-vl-2b":
        parser.error("--video is supported only for lfm3-vl-2b")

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
            (ModelInputPart("prompt", "text", text="Reply with the single word OK."),),
            "text",
        )
    else:
        if args.video:
            media_ref = ModelMediaInputReference(
                "synthetic-video", ModelModality.VIDEO, "video/test", 4,
                "a" * 64, duration_ms=1000, frame_count=4,
            )

            def decode_video(_reference, _data):
                return {
                    "frames": [Image.new("RGB", (64, 64), (255, 0, 0)) for _ in range(4)],
                    "timestamps_ms": [0, 100, 200, 300],
                    "fps": 10.0,
                    "frames_indices": [0, 1, 2, 3],
                    "total_num_frames": 4,
                }

            bindings["media_decoder"] = decode_video
            text = "Describe the video."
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
                "RGB", (64, 64), (255, 0, 0)
            )
            text = "What color is this image? Answer with one word."
        request = ModelGenerationRequest(
            profile.descriptor.identity,
            (
                ModelInputPart("prompt", "text", text=text),
                ModelInputPart("media", "media", media=media_ref),
            ),
            "text",
        )

    adapter = LFM3GenerationAdapter(**bindings)
    torch.manual_seed(0)
    # This host probe exercises translation without changing the profile's
    # release-gated availability flag.
    result = adapter._generate_profile_call(request, _ProbeContext())
    print(
        {
            "profile": args.profile,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "output": result.text,
        }
    )


if __name__ == "__main__":
    main()
