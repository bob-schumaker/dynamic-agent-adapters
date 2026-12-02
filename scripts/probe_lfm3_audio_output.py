"""Run an offline synthetic Audio-2B final-audio adapter probe.

Run in a separately prepared, hash-locked Transformers 5.20.2 environment
with host MPS access. The profile's public availability flag is not changed.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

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
    ModelAdapterLimits,
    ModelGenerationRequest,
    ModelInputPart,
    ModelMediaOutputHandle,
    ModelModality,
)
from dynamic_agent_adapters.lfm3.generation import LFM3GenerationAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile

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
    effective_limits = ModelAdapterLimits(max_output_tokens=24)
    output_publisher = _ProbePublisher()

    def raise_if_cancelled(self) -> None:
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=tuple(_PROFILES), nargs="?", default="lfm3-audio-2b")
    parser.add_argument(
        "--output-mode", choices=("audio", "text+audio"), default="audio"
    )
    args = parser.parse_args()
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
                text="The quick brown fox jumps over the lazy dog.",
            ),
        ),
        args.output_mode,
        "audio/pcm;rate=24000;channels=1;format=float32le",
    )
    torch.manual_seed(0)
    result = adapter._generate_profile_call(request, _ProbeContext())
    if (
        not result.media_outputs
        or result.media_outputs[0].sample_count is None
        or (args.output_mode == "text+audio" and not result.text)
        or profile.available
    ):
        raise SystemExit("final audio adapter output failed its probe contract")
    output = result.media_outputs[0]
    print(
        {
            "profile": args.profile,
            "output_mode": args.output_mode,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "audio_bytes": output.size_bytes,
            "sample_count": output.sample_count,
            "duration_ms": output.duration_ms,
            "text": result.text,
        }
    )


if __name__ == "__main__":
    main()
