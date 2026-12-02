"""Run offline synthetic audio-input probes through Audio and Omni adapters.

Run in the hash-locked Transformers 5.20.2 Python environment with host MPS
access. The exact checkpoint comes from the local Hugging Face snapshot.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import os
import wave
from pathlib import Path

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
    ModelAdapterContractError,
    ModelAdapterLimits,
    ModelGenerationRequest,
    ModelInputPart,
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
            if reference.reference_id != "synthetic-440hz-tone":
                raise ModelAdapterContractError("probe audio reference is not bound")
            return self.payload

    def __init__(self, payload: bytes) -> None:
        self.input_resolver = self._Resolver(payload)

    def raise_if_cancelled(self) -> None:
        return None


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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=tuple(_SNAPSHOTS))
    args = parser.parse_args()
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

    payload = _tone_wav()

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
        "synthetic-440hz-tone",
        ModelModality.AUDIO,
        "audio/wav",
        len(payload),
        hashlib.sha256(payload).hexdigest(),
        duration_ms=1000,
    )
    adapter = LFM3GenerationAdapter(
        profile=profile,
        model=model,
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
    request = ModelGenerationRequest(
        profile.descriptor.identity,
        (
            ModelInputPart(
                "prompt",
                "text",
                text="In one short sentence, identify the sound in the audio. Do not explain your reasoning.",
            ),
            ModelInputPart("audio", "media", media=reference),
        ),
        "text",
    )
    torch.manual_seed(0)
    result = adapter._generate_profile_call(
        request, _ProbeContext(payload)
    )
    if not result.text:
        raise SystemExit("audio-input adapter returned no final text")
    print(
        {
            "profile": args.profile,
            "checkpoint_revision": revision,
            "runtime": f"torch=={torch.__version__}; transformers=={__import__('transformers').__version__}",
            "device": str(model.device),
            "dtype": str(next(model.parameters()).dtype),
            "synthetic_input": "1 s mono 16 kHz 440 Hz sine",
            "output": result.text,
            "profile_available": profile.available,
            "host_model_retained": model is adapter._model,
        }
    )


if __name__ == "__main__":
    main()
