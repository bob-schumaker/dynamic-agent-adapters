"""Fake-testable generation mappings for the four LFM3 generation profiles.

Runtime, processor, decoder, and codec instances are supplied by the host. This
module imports no model framework and never loads or unloads caller-owned assets.
"""

from __future__ import annotations

import math
import struct
from collections.abc import Mapping
from typing import Any, Callable

from dynamic_agent_runner import (
    ModelAdapterContractError,
    ModelGenerationRequest,
    ModelGenerationResult,
    ModelMediaInputReference,
    ModelMediaOutputHandle,
    ModelModality,
)

from .profiles import (
    LFM3_PROFILES,
    LFM3Profile,
    LFM3ProfileUnavailableError,
    get_lfm3_profile,
)

_GENERATION_PROFILES = frozenset(
    {"lfm3-1.7b", "lfm3-vl-2b", "lfm3-audio-2b", "lfm3-omni-2b"}
)


class _CancellationStoppingCriteria:
    """Poll the host cancellation/deadline signal between text tokens.

    This duck-types the Transformers stopping-criteria protocol so the base
    adapter does not import a framework. The checker's exception is deferred
    until ``generate`` returns, allowing the runtime to stop at its next
    cooperative generation boundary.
    """

    def __init__(self, context: Any) -> None:
        self._context = context
        self._error: Exception | None = None

    def __call__(self, *_args: Any, **_kwargs: Any) -> bool:
        try:
            self._context.raise_if_cancelled()
        except Exception as error:
            self._error = error
            return True
        return False

    def raise_if_cancelled(self) -> None:
        if self._error is not None:
            raise self._error


class _CancellationStreamer:
    """Poll cancellation at streamed text-token or audio-frame boundaries."""

    def __init__(self, context: Any) -> None:
        self._context = context
        self._prompt_seen = False
        self._error: Exception | None = None

    def put(self, _value: Any) -> None:
        if not self._prompt_seen:
            self._prompt_seen = True
            return
        try:
            self._context.raise_if_cancelled()
        except Exception as error:
            self._error = error
            raise

    def end(self) -> None:
        return None

    def raise_if_cancelled(self) -> None:
        if self._error is not None:
            raise self._error


class LFM3GenerationAdapter:
    """Map one exact profile's admitted parts to a preloaded processor/model.

    A host supplied ``media_decoder`` must decode opaque receiver bytes and
    return a typed payload. Images return an image object; audio returns
    ``{"waveform": <1-D float32 NumPy array>, "sample_rate": 16000,
    "channels": 1, "dtype": "float32"}``; video returns decoded ``frames``,
    100 ms ``timestamps_ms``, source ``fps``, ``frames_indices``, and
    ``total_num_frames``.
    """

    def __init__(
        self,
        profile: LFM3Profile | str,
        *,
        model: Any,
        processor: Any,
        codec: Any = None,
        media_decoder: Callable[[Any, bytes], Any] | None = None,
        model_id: str | None = None,
        revision: str | None = None,
        runtime_id: str | None = None,
        processor_model_id: str | None = None,
        processor_revision: str | None = None,
        codec_model_id: str | None = None,
        codec_revision: str | None = None,
    ) -> None:
        if isinstance(profile, str):
            profile = get_lfm3_profile(profile)
        if (
            not isinstance(profile, LFM3Profile)
            or profile.profile_id not in _GENERATION_PROFILES
            or LFM3_PROFILES.get(profile.profile_id) is not profile
        ):
            raise ModelAdapterContractError("LFM3 generation profile is invalid")
        identity = profile.descriptor.identity
        if (model_id, revision, runtime_id) != (
            identity.model_id,
            identity.model_revision,
            identity.runtime_id,
        ):
            raise ModelAdapterContractError("LFM3 host binding identity mismatch")
        if (processor_model_id, processor_revision) != (
            identity.model_id,
            identity.model_revision,
        ):
            raise ModelAdapterContractError("LFM3 processor association mismatch")
        if model is None or processor is None:
            raise ModelAdapterContractError("LFM3 host runtime binding is invalid")
        if profile.profile_id in {"lfm3-audio-2b", "lfm3-omni-2b"} and codec is None:
            raise ModelAdapterContractError("LFM3 audio codec binding is required")
        if profile.profile_id in {"lfm3-audio-2b", "lfm3-omni-2b"} and (
            codec_model_id,
            codec_revision,
        ) != (identity.model_id, identity.model_revision):
            raise ModelAdapterContractError("LFM3 codec association mismatch")
        self.profile = profile
        self.identity = identity
        self._model = model
        self._processor = processor
        self._codec = codec
        self._media_decoder = media_decoder

    def generate(
        self, request: ModelGenerationRequest, *, context: Any
    ) -> ModelGenerationResult:
        if not self.profile.available:
            raise LFM3ProfileUnavailableError(
                f"LFM3 profile {self.profile.profile_id} is unavailable pending qualification"
            )
        return self._generate_profile_call(request, context)

    def _generate_profile_call(
        self, request: ModelGenerationRequest, context: Any
    ) -> ModelGenerationResult:
        if (
            not isinstance(request, ModelGenerationRequest)
            or request.identity != self.identity
        ):
            raise ModelAdapterContractError("LFM3 generation request identity mismatch")
        variant = self._variant(request)
        context.raise_if_cancelled()
        inputs = self._prepare_inputs(request, context)
        context.raise_if_cancelled()
        raw = self._run_model(inputs, request.output_mode, context)
        context.raise_if_cancelled()
        result = self._normalize_result(
            raw, inputs, context, variant, request.output_mode
        )
        context.raise_if_cancelled()
        return result

    def _prepare_inputs(self, request: ModelGenerationRequest, context: Any) -> Any:
        text_parts = [part.text for part in request.input_parts if part.kind == "text"]
        media_parts = [
            part.media for part in request.input_parts if part.kind == "media"
        ]
        if len(text_parts) > 1 or (
            not text_parts and self.profile.profile_id != "lfm3-omni-2b"
        ):
            raise ModelAdapterContractError("LFM3 input text parts are unsupported")
        media_modalities = {reference.modality for reference in media_parts}
        if not text_parts and media_modalities not in (
            {ModelModality.IMAGE, ModelModality.AUDIO},
            {ModelModality.VIDEO, ModelModality.AUDIO},
        ):
            raise ModelAdapterContractError("LFM3 media-only input is unsupported")
        content: list[dict[str, Any]] = (
            [{"type": "text", "text": text_parts[0]}] if text_parts else []
        )
        video_metadata: list[dict[str, Any]] = []
        for reference in media_parts:
            context.raise_if_cancelled()
            if self._media_decoder is None:
                raise ModelAdapterContractError(
                    "LFM3 media decoder binding is required"
                )
            payload = self._media_decoder(
                reference, context.input_resolver.resolve(reference)
            )
            context.raise_if_cancelled()
            modality = reference.modality
            if modality is ModelModality.IMAGE:
                content.append({"type": "image", "image": payload})
            elif modality is ModelModality.VIDEO:
                frames, metadata = _validated_video(payload, reference)
                content.append({"type": "video", "video": frames})
                video_metadata.append(metadata)
            elif modality is ModelModality.AUDIO:
                content.append({"type": "audio", "audio": _validated_audio(payload)})
            else:
                raise ModelAdapterContractError("LFM3 input modality is unsupported")

        conversation = [{"role": "user", "content": content}]
        template_options: dict[str, Any] = (
            {"enable_thinking": False}
            if self.profile.profile_id in {"lfm3-1.7b", "lfm3-vl-2b"}
            else {}
        )
        if video_metadata:
            template_options["processor_kwargs"] = {
                "videos_kwargs": {"video_metadata": video_metadata}
            }
        return self._processor.apply_chat_template(
            conversation,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
            **template_options,
        )

    def _run_model(self, inputs: Any, mode: str, context: Any) -> Any:
        max_new_tokens = context.effective_limits.max_output_tokens
        if (
            not isinstance(max_new_tokens, int)
            or isinstance(max_new_tokens, bool)
            or max_new_tokens <= 0
        ):
            raise ModelAdapterContractError(
                "LFM3 output token limit is unavailable or invalid"
            )
        model_device = getattr(self._model, "device", None)
        move_inputs = getattr(inputs, "to", None)
        if model_device is not None and callable(move_inputs):
            inputs = move_inputs(model_device)
        generation_options: dict[str, Any] = {"max_new_tokens": max_new_tokens}
        if self.profile.profile_id in {"lfm3-audio-2b", "lfm3-omni-2b"}:
            cancellation_streamer = _CancellationStreamer(context)
            generation_options.update(
                generation_mode={
                    "text": "text",
                    "audio": "audio",
                    "text+audio": "interleaved",
                }[mode],
                return_dict_in_generate=True,
                streamer=cancellation_streamer,
                audio_streamer=cancellation_streamer,
            )
            try:
                return self._model.generate(**inputs, **generation_options)
            finally:
                cancellation_streamer.raise_if_cancelled()
        cancellation_criteria = _CancellationStoppingCriteria(context)
        try:
            return self._model.generate(
                **inputs,
                **generation_options,
                stopping_criteria=[cancellation_criteria],
            )
        finally:
            cancellation_criteria.raise_if_cancelled()

    def _normalize_result(
        self, raw: Any, inputs: Any, context: Any, variant: Any, mode: str
    ) -> ModelGenerationResult:
        if mode == "text":
            text = self._decode_text(raw, inputs)
            return ModelGenerationResult(self.identity, text=text)
        if mode == "audio":
            return ModelGenerationResult(
                self.identity,
                media_outputs=(self._publish_audio(raw, context),),
            )
        if mode == "text+audio":
            text = self._decode_text(raw, inputs)
            handle = self._publish_audio(raw, context)
            return ModelGenerationResult(
                self.identity, text=text, media_outputs=(handle,)
            )
        raise ModelAdapterContractError("LFM3 output mode is unsupported")

    def _variant(self, request: ModelGenerationRequest) -> Any:
        return match_generation_variant(self.profile, request)

    def _decode_text(self, raw: Any, inputs: Any) -> str:
        sequences = getattr(raw, "sequences", raw)
        continuation = _slice_suffix(sequences, _sequence_length(inputs["input_ids"]))
        if self.profile.profile_id in {"lfm3-vl-2b", "lfm3-omni-2b"}:
            decoded = self._processor.post_process_image_text_to_text(
                continuation, skip_special_tokens=True
            )
        else:
            decoded = self._processor.batch_decode(
                continuation, skip_special_tokens=True
            )
        if (
            not isinstance(decoded, (list, tuple))
            or len(decoded) != 1
            or not isinstance(decoded[0], str)
        ):
            raise ModelAdapterContractError("LFM3 generated text is malformed")
        return decoded[0]

    def _publish_audio(self, raw: Any, context: Any) -> Any:
        codes = getattr(raw, "audio_codes", None)
        lengths = getattr(raw, "audio_lengths", None)
        if codes is None or lengths is None or self._codec is None:
            raise ModelAdapterContractError("LFM3 generated audio is malformed")
        try:
            frame_count = _first_scalar(lengths)
        except (IndexError, TypeError, ValueError, OverflowError) as exc:
            raise ModelAdapterContractError(
                "LFM3 generated audio is malformed"
            ) from exc
        if type(frame_count) is not int or frame_count <= 0:
            raise ModelAdapterContractError("LFM3 generated audio is malformed")
        decoded = self._codec.decode(
            _slice_frames(codes, frame_count), return_dict=True
        )
        context.raise_if_cancelled()
        waveform = _flatten_waveform(decoded)
        if not waveform:
            raise ModelAdapterContractError("LFM3 generated audio is malformed")
        content = struct.pack(f"<{len(waveform)}f", *waveform)
        handle = context.output_publisher.stage(
            modality=ModelModality.AUDIO,
            media_type="audio/pcm;rate=24000;channels=1;format=float32le",
            content=content,
            sample_count=len(waveform),
            duration_ms=math.ceil(len(waveform) * 1000 / 24000),
        )
        if (
            not isinstance(handle, ModelMediaOutputHandle)
            or handle.modality is not ModelModality.AUDIO
            or handle.sample_count != len(waveform)
        ):
            raise ModelAdapterContractError("LFM3 audio publication is malformed")
        return handle


def match_generation_variant(
    profile: LFM3Profile, request: ModelGenerationRequest
) -> Any:
    """Pure exact-row lookup, available for contract checks before qualification."""
    if (
        not isinstance(profile, LFM3Profile)
        or LFM3_PROFILES.get(profile.profile_id) is not profile
        or not isinstance(request, ModelGenerationRequest)
    ):
        raise ModelAdapterContractError("LFM3 generation request is invalid")
    if request.identity != profile.descriptor.identity:
        raise ModelAdapterContractError("LFM3 generation request identity mismatch")
    modalities = _request_modalities(profile, request)
    variant = next(
        (
            item
            for item in profile.descriptor.profile.variants
            if _matches_variant(item, modalities, request.output_mode)
        ),
        None,
    )
    if variant is None:
        raise ModelAdapterContractError("LFM3 generation capability is unsupported")
    if variant.output_formats and request.output_format not in variant.output_formats:
        raise ModelAdapterContractError("LFM3 audio output format is unsupported")
    return variant


def _request_modalities(
    profile: LFM3Profile, request: ModelGenerationRequest
) -> frozenset[ModelModality]:
    text_count = sum(part.kind == "text" for part in request.input_parts)
    if text_count == 0 and profile.profile_id == "lfm3-omni-2b":
        modalities = {
            part.media.modality for part in request.input_parts if part.kind == "media"
        }
    elif text_count == 1:
        modalities = {ModelModality.TEXT} | {
            part.media.modality for part in request.input_parts if part.kind == "media"
        }
    else:
        raise ModelAdapterContractError("LFM3 input text parts are unsupported")
    return frozenset(modalities)


def _matches_variant(
    variant: Any, modalities: frozenset[ModelModality], mode: str
) -> bool:
    return (
        variant.operation.value == "generation"
        and variant.input_modalities == modalities
        and variant.output_mode == mode
    )


def _validated_audio(payload: Any) -> Any:
    if (
        not isinstance(payload, Mapping)
        or payload.get("sample_rate") != 16000
        or type(payload.get("channels")) is not int
        or payload.get("channels") != 1
        or payload.get("dtype") != "float32"
    ):
        raise ModelAdapterContractError("LFM3 audio input must be mono 16 kHz")
    waveform = payload.get("waveform")
    if waveform is None:
        raise ModelAdapterContractError("LFM3 audio input is malformed")
    if (
        getattr(waveform, "ndim", None) != 1
        or str(getattr(waveform, "dtype", "")).split(".")[-1] != "float32"
        or not callable(getattr(waveform, "tolist", None))
    ):
        raise ModelAdapterContractError("LFM3 audio input is malformed")
    samples = waveform.tolist()
    if not isinstance(samples, (list, tuple)) or not samples:
        raise ModelAdapterContractError("LFM3 audio input is malformed")
    if any(not _is_finite_float32_sample(sample) for sample in samples):
        raise ModelAdapterContractError("LFM3 audio input is malformed")
    return waveform


def _is_finite_float32_sample(sample: Any) -> bool:
    if not isinstance(sample, int | float) or isinstance(sample, bool):
        return False
    try:
        value = float(sample)
    except (OverflowError, ValueError):
        return False
    return math.isfinite(value) and abs(value) <= 3.4028234663852886e38


def _validated_video(
    payload: Any, reference: ModelMediaInputReference
) -> tuple[list[Any], dict[str, Any]]:
    if (
        not isinstance(payload, Mapping)
        or not isinstance(reference, ModelMediaInputReference)
        or reference.modality is not ModelModality.VIDEO
        or reference.duration_ms is None
        or reference.frame_count is None
    ):
        raise ModelAdapterContractError("LFM3 video input is malformed")
    frames = payload.get("frames")
    times = payload.get("timestamps_ms")
    fps = payload.get("fps")
    indices = payload.get("frames_indices")
    total_frames = payload.get("total_num_frames")
    if (
        not isinstance(frames, (list, tuple))
        or not frames
        or not isinstance(times, (list, tuple))
        or len(frames) != len(times)
        or len(frames) > reference.frame_count
        or not isinstance(indices, (list, tuple))
        or len(indices) != len(frames)
        or not isinstance(fps, int | float)
        or isinstance(fps, bool)
        or not math.isfinite(fps)
        or fps <= 0
        or not isinstance(total_frames, int)
        or isinstance(total_frames, bool)
        or total_frames <= 0
    ):
        raise ModelAdapterContractError("LFM3 video input is malformed")
    previous_time = -1
    previous_index = -1
    normalized_indices: list[int] = []
    for index, timestamp in zip(indices, times, strict=True):
        if (
            not isinstance(timestamp, int)
            or isinstance(timestamp, bool)
            or timestamp < 0
            or timestamp % 100
            or timestamp <= previous_time
        ):
            raise ModelAdapterContractError("LFM3 video timestamp precision is invalid")
        if (
            not isinstance(index, int)
            or isinstance(index, bool)
            or index < 0
            or index >= total_frames
            or index <= previous_index
        ):
            raise ModelAdapterContractError("LFM3 video frame metadata is invalid")
        if abs(index * 1000 / fps - timestamp) > 50:
            raise ModelAdapterContractError("LFM3 video timestamp metadata is inconsistent")
        if timestamp > reference.duration_ms:
            raise ModelAdapterContractError("LFM3 video input exceeds declared duration")
        normalized_indices.append(index)
        previous_time = timestamp
        previous_index = index
    return list(frames), {
        "fps": float(fps),
        "frames_indices": normalized_indices,
        "total_num_frames": total_frames,
    }


def _sequence_length(value: Any) -> int:
    try:
        return int(value.shape[-1])
    except (AttributeError, TypeError, ValueError):
        return len(value[0])


def _slice_suffix(value: Any, start: int) -> Any:
    try:
        return value[:, start:]
    except TypeError:
        return [row[start:] for row in value]


def _slice_frames(value: Any, frame_count: int) -> Any:
    try:
        return value[..., :frame_count]
    except TypeError:
        return [[row[:frame_count] for row in batch] for batch in value]


def _first_scalar(value: Any) -> Any:
    try:
        return value.reshape(-1)[0].item()
    except AttributeError:
        return value[0]


def _flatten_waveform(output: Any) -> list[float]:
    values = getattr(output, "audio_values", None)
    if values is None:
        raise ModelAdapterContractError("LFM3 decoded audio is malformed")
    try:
        values = values[0].tolist()
    except AttributeError:
        values = values[0]
    try:
        waveform = [float(value) for value in values]
    except (TypeError, ValueError, OverflowError) as exc:
        raise ModelAdapterContractError("LFM3 decoded audio is malformed") from exc
    if any(not math.isfinite(value) for value in waveform):
        raise ModelAdapterContractError("LFM3 decoded audio is malformed")
    return waveform
