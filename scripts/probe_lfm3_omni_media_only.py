"""Run offline synthetic Omni media-only probes against its pinned snapshot.

Run inside a separately prepared, hash-locked Transformers 5.20.2 environment
with host MPS access. This script never resolves remote model material.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import numpy as np
import torch
from PIL import Image
from transformers import AutoConfig, AutoModelForImageTextToText, AutoProcessor
from dynamic_agent_runner import (
    ModelAdapterLimits,
    ModelGenerationRequest,
    ModelInputPart,
    ModelMediaInputReference,
    ModelModality,
)
from dynamic_agent_adapters.lfm3.generation import LFM3GenerationAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile

_MODEL = "LiquidAI/LFM3-Omni-2B"
_REVISION = "c01718a568e53ae936e6b5e1ff5ab2de7d7f388b"


class _ProbeContext:
    effective_limits = ModelAdapterLimits(max_output_tokens=24)

    class _Resolver:
        def resolve(self, _reference: ModelMediaInputReference) -> bytes:
            return b"synthetic media"

    input_resolver = _Resolver()

    def raise_if_cancelled(self) -> None:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "case",
        choices=(
            "image-audio", "video-audio",
            "text-image-audio", "text-video-audio",
        ),
    )
    args = parser.parse_args()
    directory = (
        Path.home()
        / ".cache/huggingface/hub"
        / f"models--{_MODEL.replace('/', '--')}"
        / "snapshots"
        / _REVISION
    )
    if not directory.is_dir():
        raise SystemExit(f"pinned local snapshot is missing: {_MODEL}@{_REVISION}")

    config = AutoConfig.from_pretrained(
        directory, trust_remote_code=True, local_files_only=True
    )
    processor = AutoProcessor.from_pretrained(
        directory, trust_remote_code=True, local_files_only=True
    )
    model = AutoModelForImageTextToText.from_pretrained(
        directory,
        config=config,
        trust_remote_code=True,
        dtype=torch.bfloat16,
        local_files_only=True,
    ).to("mps")

    profile = get_lfm3_profile("lfm3-omni-2b")
    media_case = args.case.removeprefix("text-")
    if media_case == "image-audio":
        modalities = (ModelModality.IMAGE, ModelModality.AUDIO)
        video = False
    else:
        modalities = (ModelModality.VIDEO, ModelModality.AUDIO)
        video = True
    references = tuple(
        ModelMediaInputReference(
            f"synthetic-{modality.value}",
            modality,
            f"{modality.value}/test",
            4,
            "a" * 64,
            **(
                {"pixel_count": 4096}
                if modality is ModelModality.IMAGE
                else {"duration_ms": 1000, "frame_count": 4 if video else None}
                if modality is ModelModality.VIDEO
                else {"duration_ms": 1000}
            ),
        )
        for modality in modalities
    )

    def decode(reference: ModelMediaInputReference, _content: bytes):
        if reference.modality is ModelModality.IMAGE:
            return Image.new("RGB", (64, 64), (255, 0, 0))
        if reference.modality is ModelModality.AUDIO:
            return {
                "waveform": np.zeros(16000, dtype=np.float32),
                "sample_rate": 16000,
                "channels": 1,
                "dtype": "float32",
            }
        return {
            "frames": [Image.new("RGB", (64, 64), (255, 0, 0)) for _ in range(4)],
            "timestamps_ms": [0, 100, 200, 300],
            "fps": 10.0,
            "frames_indices": [0, 1, 2, 3],
            "total_num_frames": 4,
        }

    adapter = LFM3GenerationAdapter(
        profile=profile,
        model=model,
        processor=processor,
        codec=processor.audio_tokenizer,
        media_decoder=decode,
        model_id=profile.model_id,
        revision=profile.revision,
        runtime_id=profile.runtime_candidate,
        processor_model_id=profile.model_id,
        processor_revision=profile.revision,
        codec_model_id=profile.model_id,
        codec_revision=profile.revision,
    )
    input_parts = []
    if args.case.startswith("text-"):
        input_parts.append(
            ModelInputPart(
                "prompt", "text", text="Describe the visual content briefly."
            )
        )
    input_parts.extend(
        ModelInputPart(f"media-{ref.modality.value}", "media", media=ref)
        for ref in references
    )
    request = ModelGenerationRequest(
        profile.descriptor.identity,
        tuple(input_parts),
        "text",
    )
    torch.manual_seed(0)
    result = adapter._generate_profile_call(request, _ProbeContext())
    if not result.text or profile.available:
        raise SystemExit("Omni media combination failed its adapter probe")
    print(
        {
            "case": args.case,
            "checkpoint_revision": _REVISION,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "output": result.text,
        }
    )


if __name__ == "__main__":
    main()
