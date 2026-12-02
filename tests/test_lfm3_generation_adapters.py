from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from dataclasses import replace

import pytest

from dynamic_agent_runner import (
    ModelAdapterContractError,
    ModelAdapterExecutionError,
    ModelAdapterExecutionFacade,
    ModelAdapterLimits,
    ModelAdapterDescriptor,
    ModelCapabilityProfile,
    ModelAdapterBinding,
    ModelGenerationRequest,
    ModelInputPart,
    ModelMediaInputReference,
    ModelMediaOutputHandle,
    ModelModality,
)

from dynamic_agent_adapters.lfm3.generation import (
    LFM3GenerationAdapter,
    _validated_audio,
    _validated_video,
    match_generation_variant,
)
from dynamic_agent_adapters.lfm3.profiles import (
    LFM3ProfileUnavailableError,
    get_lfm3_profile,
)


class FakeModel:
    def __init__(self):
        self.calls = []

    def generate(self, **kwargs):
        self.calls.append(kwargs)
        return kwargs.get("result")


class FakeProcessor:
    def __init__(self):
        self.calls = []
        self.decoded = []

    def apply_chat_template(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        return {}

    def batch_decode(self, values, **kwargs):
        self.decoded.append((values, kwargs))
        return ["completion"]

    def post_process_image_text_to_text(self, values, **kwargs):
        self.decoded.append((values, kwargs))
        return ["completion"]


class FakeContext:
    def __init__(self, limits=None):
        self.effective_limits = limits or ModelAdapterLimits(max_output_tokens=5)
        self.cancelled = False

    def raise_if_cancelled(self):
        if self.cancelled:
            raise ModelAdapterContractError("cancelled")


def adapter(profile_id, *, model=None, processor=None):
    profile = get_lfm3_profile(profile_id)
    return LFM3GenerationAdapter(
        profile,
        model=model or FakeModel(),
        processor=processor or FakeProcessor(),
        codec=object() if profile_id in {"lfm3-audio-2b", "lfm3-omni-2b"} else None,
        model_id=profile.model_id,
        revision=profile.revision,
        runtime_id=profile.runtime_candidate,
        processor_model_id=profile.model_id,
        processor_revision=profile.revision,
        codec_model_id=profile.model_id
        if profile_id in {"lfm3-audio-2b", "lfm3-omni-2b"}
        else None,
        codec_revision=profile.revision
        if profile_id in {"lfm3-audio-2b", "lfm3-omni-2b"}
        else None,
    )


def request(profile_id, modalities, output_mode, output_format=None):
    profile = get_lfm3_profile(profile_id)
    parts = [ModelInputPart("prompt", "text", text="describe this")]
    for modality in modalities:
        media = ModelMediaInputReference(
            f"media-{modality.value}",
            modality,
            f"{modality.value}/test",
            5,
            "a" * 64,
            **(
                {"pixel_count": 10}
                if modality is ModelModality.IMAGE
                else {"duration_ms": 1000, "frame_count": 1}
                if modality is ModelModality.VIDEO
                else {"duration_ms": 1000}
            ),
        )
        parts.append(ModelInputPart(f"part-{modality.value}", "media", media=media))
    return ModelGenerationRequest(
        profile.descriptor.identity, tuple(parts), output_mode, output_format
    )


@pytest.mark.parametrize(
    ("profile_id", "media", "mode", "output_format"),
    [
        ("lfm3-1.7b", (), "text", None),
        ("lfm3-vl-2b", (ModelModality.IMAGE,), "text", None),
        ("lfm3-vl-2b", (ModelModality.VIDEO,), "text", None),
        ("lfm3-audio-2b", (), "text", None),
        (
            "lfm3-audio-2b",
            (),
            "audio",
            "audio/pcm;rate=24000;channels=1;format=float32le",
        ),
        (
            "lfm3-audio-2b",
            (),
            "text+audio",
            "audio/pcm;rate=24000;channels=1;format=float32le",
        ),
        ("lfm3-audio-2b", (ModelModality.AUDIO,), "text", None),
        ("lfm3-omni-2b", (ModelModality.IMAGE,), "text", None),
        ("lfm3-omni-2b", (ModelModality.VIDEO,), "text", None),
        ("lfm3-omni-2b", (ModelModality.AUDIO,), "text", None),
    ],
)
def test_exact_declared_rows_match_without_runtime_dispatch(
    profile_id, media, mode, output_format
):
    candidate = request(profile_id, media, mode, output_format)
    assert (
        match_generation_variant(get_lfm3_profile(profile_id), candidate).output_mode
        == mode
    )


def test_unsupported_modality_products_and_audio_formats_reject():
    vl = get_lfm3_profile("lfm3-vl-2b")
    with pytest.raises(ModelAdapterContractError, match="capability"):
        match_generation_variant(
            vl,
            request("lfm3-vl-2b", (ModelModality.IMAGE, ModelModality.VIDEO), "text"),
        )
    audio_request = request("lfm3-audio-2b", (), "audio", "audio/wav")
    with pytest.raises(ModelAdapterContractError, match="output format"):
        match_generation_variant(get_lfm3_profile("lfm3-audio-2b"), audio_request)


def test_unqualified_profiles_never_call_host_objects():
    model, processor = FakeModel(), FakeProcessor()
    target = adapter("lfm3-1.7b", model=model, processor=processor)
    candidate = request("lfm3-1.7b", (), "text")
    with pytest.raises(LFM3ProfileUnavailableError, match="unavailable"):
        target.generate(candidate, context=FakeContext())
    assert not model.calls
    assert not processor.calls


def test_dar_execution_facade_redacts_unavailable_adapter_and_prevents_dispatch():
    model, processor = FakeModel(), FakeProcessor()
    target = adapter("lfm3-1.7b", model=model, processor=processor)
    request_value = request("lfm3-1.7b", (), "text")
    profile = target.profile.descriptor.profile
    # Synthetic limits only let DAR admission reach the unavailable adapter gate.
    descriptor = ModelAdapterDescriptor(
        identity=target.identity,
        profile=ModelCapabilityProfile(
            permitted_uses=profile.permitted_uses,
            variants=tuple(
                replace(
                    variant,
                    limits=ModelAdapterLimits(max_input_parts=2, max_input_bytes=4096),
                )
                for variant in profile.variants
            ),
        ),
        materials=target.profile.descriptor.materials,
        contract_version=target.profile.descriptor.contract_version,
    )
    binding = ModelAdapterBinding(descriptor=descriptor, adapter=target)
    with pytest.raises(
        ModelAdapterExecutionError, match="adapter invocation failed"
    ) as error:
        asyncio.run(
            ModelAdapterExecutionFacade().execute_generation(
                binding,
                request_value,
                issuer_id="host-a",
                invocation_id="invocation-1",
                now=datetime(2026, 12, 1, tzinfo=UTC),
                cancellation=FakeContext(),
            )
        )
    assert "unavailable pending qualification" not in str(error.value)
    assert not model.calls
    assert not processor.calls


def test_wrong_host_material_identity_rejects_during_binding():
    profile = get_lfm3_profile("lfm3-1.7b")
    with pytest.raises(ModelAdapterContractError, match="identity"):
        LFM3GenerationAdapter(
            profile,
            model=FakeModel(),
            processor=FakeProcessor(),
            model_id=profile.model_id,
            revision="other",
            runtime_id=profile.runtime_candidate,
            processor_model_id=profile.model_id,
            processor_revision=profile.revision,
        )


def test_counterfeit_available_profile_rejects_during_binding():
    profile = replace(get_lfm3_profile("lfm3-1.7b"), available=True)
    model, processor = FakeModel(), FakeProcessor()
    with pytest.raises(ModelAdapterContractError, match="profile"):
        LFM3GenerationAdapter(
            profile,
            model=model,
            processor=processor,
            model_id=profile.model_id,
            revision=profile.revision,
            runtime_id=profile.runtime_candidate,
            processor_model_id=profile.model_id,
            processor_revision=profile.revision,
        )
    assert not model.calls
    assert not processor.calls


def test_processor_and_codec_material_associations_are_exact():
    profile = get_lfm3_profile("lfm3-audio-2b")
    base = {
        "profile": profile,
        "model": FakeModel(),
        "processor": FakeProcessor(),
        "codec": object(),
        "model_id": profile.model_id,
        "revision": profile.revision,
        "runtime_id": profile.runtime_candidate,
        "processor_model_id": profile.model_id,
        "processor_revision": profile.revision,
        "codec_model_id": profile.model_id,
        "codec_revision": profile.revision,
    }
    with pytest.raises(ModelAdapterContractError, match="processor association"):
        LFM3GenerationAdapter(**(base | {"processor_revision": "other"}))
    with pytest.raises(ModelAdapterContractError, match="codec association"):
        LFM3GenerationAdapter(**(base | {"codec_revision": "other"}))


@pytest.mark.parametrize("profile_id", ["lfm3-1.7b", "lfm3-vl-2b"])
def test_private_text_normalizer_drops_prompt_prefix(profile_id):
    target = adapter(profile_id)
    result = target._decode_text([[10, 11, 12, 13]], {"input_ids": [[10, 11]]})
    assert result == "completion"
    assert target._processor.decoded[0][0] == [[12, 13]]


@pytest.mark.parametrize(
    ("profile_id", "mode"),
    [
        ("lfm3-1.7b", "text"),
        ("lfm3-vl-2b", "text"),
        ("lfm3-audio-2b", "text"),
        ("lfm3-audio-2b", "audio"),
        ("lfm3-audio-2b", "text+audio"),
        ("lfm3-omni-2b", "text"),
        ("lfm3-omni-2b", "audio"),
        ("lfm3-omni-2b", "text+audio"),
    ],
)
def test_private_generation_dispatch_requires_and_passes_output_token_limit(
    profile_id, mode
):
    target = adapter(profile_id)
    context = FakeContext(ModelAdapterLimits(max_output_tokens=23))
    target._run_model({"input_ids": [[1, 2]]}, mode, context)
    assert target._model.calls[0]["max_new_tokens"] == 23
    assert "max_time" not in target._model.calls[0]


def test_private_generation_dispatch_rejects_missing_output_token_limit():
    target = adapter("lfm3-1.7b")
    with pytest.raises(ModelAdapterContractError, match="output token limit"):
        target._run_model(
            {"input_ids": [[1, 2]]},
            "text",
            FakeContext(ModelAdapterLimits()),
        )
    assert not target._model.calls


def test_video_requires_source_precision_timestamps():
    reference = ModelMediaInputReference(
        "video-1",
        ModelModality.VIDEO,
        "video/mp4",
        100,
        "a" * 64,
        duration_ms=1000,
        frame_count=2,
    )
    assert (
        _validated_video({"frames": [object()], "timestamps_ms": [100]}, reference)[0][
            "timestamp"
        ]
        == 0.1
    )
    for timestamp in (101, -100, 100.0):
        with pytest.raises(ModelAdapterContractError, match="timestamp precision"):
            _validated_video(
                {"frames": [object()], "timestamps_ms": [timestamp]}, reference
            )


def test_audio_input_requires_explicit_mono_16khz_declaration():
    waveform = [0.0, 0.1]
    assert (
        _validated_audio(
            {
                "waveform": waveform,
                "sample_rate": 16000,
                "channels": 1,
                "dtype": "float32",
            }
        )
        is waveform
    )
    with pytest.raises(ModelAdapterContractError, match="mono 16 kHz"):
        _validated_audio(
            {
                "waveform": waveform,
                "sample_rate": 48000,
                "channels": 1,
                "dtype": "float32",
            }
        )


@pytest.mark.parametrize(
    "samples",
    [
        [],
        [[0.1, 0.2]],
        [float("nan")],
        [float("inf")],
        ["not-a-sample"],
        [10**400],
    ],
)
def test_audio_input_rejects_empty_nonflat_or_nonfinite_samples(samples):
    with pytest.raises(ModelAdapterContractError, match="audio input"):
        _validated_audio(
            {
                "waveform": samples,
                "sample_rate": 16000,
                "channels": 1,
                "dtype": "float32",
            }
        )


def test_audio_input_rejects_non_float32_array_dtype():
    class Array:
        ndim = 1
        dtype = "float64"

        def tolist(self):
            return [0.1]

    with pytest.raises(ModelAdapterContractError, match="audio input"):
        _validated_audio(
            {
                "waveform": Array(),
                "sample_rate": 16000,
                "channels": 1,
                "dtype": "float32",
            }
        )


@pytest.mark.parametrize(
    ("payload", "duration_ms", "frame_count"),
    [
        ({"frames": [object()], "timestamps_ms": [200]}, 100, 1),
        ({"frames": [object(), object()], "timestamps_ms": [0, 100]}, 1000, 1),
    ],
)
def test_video_input_respects_receiver_duration_and_frame_count(
    payload, duration_ms, frame_count
):
    reference = ModelMediaInputReference(
        "video-1",
        ModelModality.VIDEO,
        "video/mp4",
        100,
        "a" * 64,
        duration_ms=duration_ms,
        frame_count=frame_count,
    )
    with pytest.raises(ModelAdapterContractError, match="video input"):
        _validated_video(payload, reference)


def test_cancellation_after_processor_preparation_prevents_model_dispatch():
    context = FakeContext()

    class CancelingProcessor(FakeProcessor):
        def apply_chat_template(self, *args, **kwargs):
            result = super().apply_chat_template(*args, **kwargs)
            context.cancelled = True
            return result

    model = FakeModel()
    target = adapter("lfm3-1.7b", model=model, processor=CancelingProcessor())
    with pytest.raises(ModelAdapterContractError, match="cancelled"):
        target._generate_profile_call(request("lfm3-1.7b", (), "text"), context)
    assert not model.calls


def test_text_result_normalization_preserves_only_final_text():
    target = adapter("lfm3-1.7b")
    result = target._normalize_result(
        [[1, 2]],
        {"input_ids": [[1]]},
        FakeContext(),
        match_generation_variant(
            get_lfm3_profile("lfm3-1.7b"), request("lfm3-1.7b", (), "text")
        ),
        "text",
    )
    assert result.identity == target.identity
    assert result.text == "completion"
    assert result.media_outputs == ()


def test_audio_result_normalization_stages_bounded_final_pcm():
    class Codec:
        def decode(self, codes, **kwargs):
            return type("Decoded", (), {"audio_values": [[0.25, -0.25]]})()

    class Publisher:
        def __init__(self):
            self.staged = []

        def stage(self, **kwargs):
            self.staged.append(kwargs)
            return ModelMediaOutputHandle(
                "audio-output",
                "audio",
                kwargs["media_type"],
                len(kwargs["content"]),
                "a" * 64,
                sample_count=kwargs["sample_count"],
                duration_ms=kwargs["duration_ms"],
            )

    class Context(FakeContext):
        output_publisher = Publisher()

    profile = get_lfm3_profile("lfm3-audio-2b")
    target = LFM3GenerationAdapter(
        profile,
        model=FakeModel(),
        processor=FakeProcessor(),
        codec=Codec(),
        model_id=profile.model_id,
        revision=profile.revision,
        runtime_id=profile.runtime_candidate,
        processor_model_id=profile.model_id,
        processor_revision=profile.revision,
        codec_model_id=profile.model_id,
        codec_revision=profile.revision,
    )
    raw = type("Raw", (), {"audio_codes": [[[1, 2]]], "audio_lengths": [2]})()
    variant = match_generation_variant(
        profile,
        request(
            "lfm3-audio-2b",
            (),
            "audio",
            "audio/pcm;rate=24000;channels=1;format=float32le",
        ),
    )
    context = Context()
    result = target._normalize_result(raw, {}, context, variant, "audio")
    assert result.text is None
    assert result.media_outputs[0].sample_count == 2
    assert result.media_outputs[0].media_type == (
        "audio/pcm;rate=24000;channels=1;format=float32le"
    )
    staged = context.output_publisher.staged[0]
    assert staged["content"] == b"\x00\x00\x80>\x00\x00\x80\xbe"
    assert staged["duration_ms"] == 1


@pytest.mark.parametrize("frame_count", [1.5, True, "invalid", float("nan"), 0, -1])
def test_audio_result_rejects_malformed_frame_lengths_before_codec_dispatch(frame_count):
    target = adapter("lfm3-audio-2b")
    raw = type("Raw", (), {"audio_codes": [[[1, 2]]], "audio_lengths": [frame_count]})()

    with pytest.raises(ModelAdapterContractError, match="audio"):
        target._publish_audio(raw, FakeContext())


def test_audio_result_rejects_empty_frame_length_before_codec_dispatch():
    target = adapter("lfm3-audio-2b")
    raw = type("Raw", (), {"audio_codes": [[[1, 2]]], "audio_lengths": []})()

    with pytest.raises(ModelAdapterContractError, match="audio"):
        target._publish_audio(raw, FakeContext())
