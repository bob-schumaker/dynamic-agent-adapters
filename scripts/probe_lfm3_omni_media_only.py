"""Run offline synthetic Omni media-only probes against its pinned snapshot.

Run inside a separately prepared, hash-locked Transformers 5.20.2 environment
with host MPS access. This script never resolves remote model material.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import os
from pathlib import Path
import wave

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
    def __init__(self, audio_payload: bytes) -> None:
        self.effective_limits = ModelAdapterLimits(max_output_tokens=24)
        self.input_resolver = self._Resolver(audio_payload)

    class _Resolver:
        def __init__(self, audio_payload: bytes) -> None:
            self.audio_payload = audio_payload

        def resolve(self, reference: ModelMediaInputReference) -> bytes:
            if reference.modality is ModelModality.AUDIO:
                return self.audio_payload
            return b"synthetic media"

    def raise_if_cancelled(self) -> None:
        return None


def _silent_wav() -> bytes:
    stream = io.BytesIO()
    with wave.open(stream, "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(16_000)
        output.writeframes(b"\0\0" * 16_000)
    return stream.getvalue()


def _wav_details(payload: bytes) -> tuple[int, np.ndarray]:
    with wave.open(io.BytesIO(payload), "rb") as source:
        if source.getnchannels() != 1 or source.getframerate() != 16_000:
            raise ValueError("synthetic Omni audio must be mono 16 kHz WAV")
        samples = np.frombuffer(
            source.readframes(source.getnframes()), dtype="<i2"
        ).astype(np.float32) / 32768.0
        duration_ms = round(source.getnframes() * 1000 / source.getframerate())
    return duration_ms, samples


def main() -> None:  # noqa: C901 - local model probe setup and dispatch.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "case",
        choices=(
            "image-audio", "video-audio",
            "text-image-audio", "text-video-audio",
        ),
    )
    parser.add_argument("--audio-wav", type=Path, help="local mono 16 kHz WAV fixture")
    parser.add_argument("--prompt", help="text prompt paired with the media")
    args = parser.parse_args()
    audio_payload = args.audio_wav.read_bytes() if args.audio_wav else _silent_wav()
    audio_duration_ms, audio_samples = _wav_details(audio_payload)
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
    else:
        modalities = (ModelModality.VIDEO, ModelModality.AUDIO)

    def media_reference(modality: ModelModality) -> ModelMediaInputReference:
        if modality is ModelModality.AUDIO:
            return ModelMediaInputReference(
                "synthetic-audio",
                modality,
                "audio/wav",
                len(audio_payload),
                hashlib.sha256(audio_payload).hexdigest(),
                duration_ms=audio_duration_ms,
            )
        if modality is ModelModality.VIDEO:
            return ModelMediaInputReference(
                "synthetic-video", modality, "video/test", 4, "a" * 64,
                duration_ms=1000, frame_count=4,
            )
        return ModelMediaInputReference(
            "synthetic-image", modality, "image/test", 4, "a" * 64,
            pixel_count=4096,
        )

    references = tuple(media_reference(modality) for modality in modalities)

    def decode(reference: ModelMediaInputReference, _content: bytes):
        if reference.modality is ModelModality.IMAGE:
            return Image.new("RGB", (64, 64), (255, 0, 0))
        if reference.modality is ModelModality.AUDIO:
            return {
                "waveform": audio_samples,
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
                "prompt",
                "text",
                text=args.prompt or "Describe the visual content briefly.",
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
    result = adapter._generate_profile_call(request, _ProbeContext(audio_payload))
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
