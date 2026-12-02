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
from transformers import AutoConfig, AutoModelForMultimodalLM, AutoProcessor
from dynamic_agent_runner import (
    ModelAdapterLimits,
    ModelGenerationRequest,
    ModelInputPart,
    ModelMediaOutputHandle,
    ModelModality,
)
from dynamic_agent_adapters.lfm3.generation import LFM3GenerationAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile

_MODEL = "LiquidAI/LFM3-Audio-2B"
_REVISION = "2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1"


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
    parser.parse_args()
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
        directory,
        trust_remote_code=True,
        local_files_only=True,
        fix_mistral_regex=True,
    )
    model = AutoModelForMultimodalLM.from_pretrained(
        directory,
        config=config,
        trust_remote_code=True,
        dtype=torch.bfloat16,
        local_files_only=True,
    ).to("mps")
    profile = get_lfm3_profile("lfm3-audio-2b")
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
        "audio",
        "audio/pcm;rate=24000;channels=1;format=float32le",
    )
    torch.manual_seed(0)
    result = adapter._generate_profile_call(request, _ProbeContext())
    output = result.media_outputs[0]
    print(
        {
            "checkpoint_revision": _REVISION,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "audio_bytes": output.size_bytes,
            "sample_count": output.sample_count,
            "duration_ms": output.duration_ms,
        }
    )


if __name__ == "__main__":
    main()
