from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from dataclasses import replace

import pytest

from dynamic_agent_runner import (
    ModelAdapterContractError,
    ModelAdapterExecutionError,
    ModelAdapterExecutionFacade,
    ModelAdapterLimits,
    ModelOutputHandleService,
    ModelAdapterDescriptor,
    ModelCapabilityProfile,
    ModelAdapterBinding,
    ModelGenerationRequest,
    ModelInputPart,
    ModelMediaInputReference,
    ModelMediaOutputHandle,
    ModelMaterialIdentity,
    ModelInputHandleService,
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

class FakeFloat32Array:
    ndim = 1
    dtype = "float32"

    def __init__(self, values):
        self.values = values

    def tolist(self):
        return self.values


def adapter(profile_id, *, model=None, processor=None, media_decoder=None):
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
        media_decoder=media_decoder,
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


def test_unavailable_profile_never_calls_host_objects():
    model, processor = FakeModel(), FakeProcessor()
    target = adapter("lfm3-1.7b", model=model, processor=processor)
    candidate = request("lfm3-1.7b", (), "text")
    profile = target.profile
    was_available = profile.available
    object.__setattr__(profile, "available", False)
    try:
        with pytest.raises(LFM3ProfileUnavailableError, match="unavailable"):
            target.generate(candidate, context=FakeContext())
    finally:
        object.__setattr__(profile, "available", was_available)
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
    was_available = target.profile.available
    object.__setattr__(target.profile, "available", False)
    try:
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
    finally:
        object.__setattr__(target.profile, "available", was_available)
    assert "unavailable pending qualification" not in str(error.value)
    assert not model.calls
    assert not processor.calls


def test_dar_facade_resolves_lfm3_media_once_and_revokes_it_after_generation():
    profile = get_lfm3_profile("lfm3-vl-2b")
    now = datetime(2026, 12, 1, tzinfo=UTC)
    material = ModelMaterialIdentity("weights", "fake-revision", "a" * 64)
    limits = ModelAdapterLimits(
        max_input_bytes=1024,
        max_input_parts=3,
        max_image_pixels=4,
        max_output_tokens=5,
        max_output_bytes=128,
    )
    descriptor = ModelAdapterDescriptor(
        identity=profile.descriptor.identity,
        profile=ModelCapabilityProfile(
            permitted_uses=profile.descriptor.profile.permitted_uses,
            variants=tuple(
                replace(variant, limits=limits)
                for variant in profile.descriptor.profile.variants
            ),
        ),
        materials=(material,),
        contract_version=profile.descriptor.contract_version,
    )
    inputs = ModelInputHandleService(
        owner="host-a", max_retained_bytes=1024, clock=lambda: now
    )
    reference = inputs.prepare(
        descriptor=descriptor,
        issuer_id="host-a",
        invocation_id="image-invocation",
        part_id="image-1",
        material=material,
        modality="image",
        media_type="image/png",
        content=b"fake image bytes",
        pixel_count=4,
        expires_at=now + timedelta(minutes=1),
        now=now,
    )
    decoded_payload = object()
    decoded = []

    class Processor(FakeProcessor):
        def apply_chat_template(self, *args, **kwargs):
            super().apply_chat_template(*args, **kwargs)
            return {"input_ids": [[0]]}

    class Model:
        def generate(self, **kwargs):
            return [[0, 1]]

    target = adapter(
        "lfm3-vl-2b",
        model=Model(),
        processor=Processor(),
        media_decoder=lambda ref, content: decoded.append((ref, content))
        or decoded_payload,
    )
    held_resolvers = []
    original_generate = target.generate

    def capture_resolver(request_value, *, context):
        held_resolvers.append(context.input_resolver)
        return original_generate(request_value, context=context)

    target.generate = capture_resolver
    was_available = profile.available
    # This transient test admission reaches the fake-backed adapter path only.
    object.__setattr__(profile, "available", True)
    try:
        result = asyncio.run(
            ModelAdapterExecutionFacade(input_handles=inputs).execute_generation(
                ModelAdapterBinding(
                    descriptor=descriptor, adapter=target, material=material
                ),
                ModelGenerationRequest(
                    identity=profile.descriptor.identity,
                    input_parts=(
                        ModelInputPart("prompt", "text", text="describe"),
                        ModelInputPart("image-1", "media", media=reference),
                    ),
                    output_mode="text",
                ),
                issuer_id="host-a",
                invocation_id="image-invocation",
                now=now,
                cancellation=FakeContext(),
            )
        )
    finally:
        object.__setattr__(profile, "available", was_available)

    assert result.text == "completion"
    assert decoded == [(reference, b"fake image bytes")]
    assert (
        target._processor.calls[0][0][0][0]["content"][1]["image"]
        is decoded_payload
    )
    assert inputs._records == {}
    with pytest.raises(ValueError, match="unavailable"):
        held_resolvers[0].resolve(reference)
    assert profile.available is was_available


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


def test_video_requires_source_precision_timestamps_and_processor_clock():
    reference = ModelMediaInputReference(
        "video-1",
        ModelModality.VIDEO,
        "video/mp4",
        100,
        "a" * 64,
        duration_ms=1000,
        frame_count=2,
    )
    frame = object()
    frames, metadata = _validated_video(
        {
            "frames": [frame],
            "timestamps_ms": [100],
            "fps": 10.0,
            "frames_indices": [1],
            "total_num_frames": 2,
        },
        reference,
    )
    assert frames == [frame]
    assert metadata == {
        "fps": 10.0,
        "frames_indices": [1],
        "total_num_frames": 2,
    }
    for timestamp in (101, -100, 100.0):
        with pytest.raises(ModelAdapterContractError, match="timestamp precision"):
            _validated_video(
                {
                    "frames": [frame],
                    "timestamps_ms": [timestamp],
                    "fps": 10.0,
                    "frames_indices": [1],
                    "total_num_frames": 2,
                },
                reference,
            )


def test_omni_media_only_variant_can_prepare_without_text_prompt():
    profile = get_lfm3_profile("lfm3-omni-2b")
    image = ModelMediaInputReference(
        "image-1", ModelModality.IMAGE, "image/test", 5, "a" * 64,
        pixel_count=10,
    )
    audio = ModelMediaInputReference(
        "audio-1", ModelModality.AUDIO, "audio/test", 5, "b" * 64,
        duration_ms=1000,
    )
    request_value = ModelGenerationRequest(
        profile.descriptor.identity,
        (
            ModelInputPart("image", "media", media=image),
            ModelInputPart("audio", "media", media=audio),
        ),
        "text",
    )

    class Resolver:
        def resolve(self, reference):
            return b"synthetic"

    class Context(FakeContext):
        input_resolver = Resolver()

    target = adapter(
        "lfm3-omni-2b",
        media_decoder=lambda reference, data: {"image": "image"}
        if reference.modality is ModelModality.IMAGE
        else {"waveform": FakeFloat32Array([0.0]), "sample_rate": 16000,
              "channels": 1, "dtype": "float32"},
    )
    assert match_generation_variant(profile, request_value).input_modalities == frozenset(
        {ModelModality.IMAGE, ModelModality.AUDIO}
    )
    target._prepare_inputs(request_value, Context())

    content = target._processor.calls[0][0][0][0]["content"]
    assert [part["type"] for part in content] == ["image", "audio"]


def test_audio_input_requires_explicit_mono_16khz_declaration():
    waveform = FakeFloat32Array([0.0, 0.1])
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
    with pytest.raises(ModelAdapterContractError, match="audio input"):
        _validated_audio(
            {
                "waveform": [0.0, 0.1],
                "sample_rate": 16000,
                "channels": 1,
                "dtype": "float32",
            }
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
        ({"frames": [object()], "timestamps_ms": [200], "fps": 10.0,
          "frames_indices": [2], "total_num_frames": 3}, 100, 1),
        ({"frames": [object(), object()], "timestamps_ms": [0, 100], "fps": 10.0,
          "frames_indices": [0, 1], "total_num_frames": 2}, 1000, 1),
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


@pytest.mark.parametrize(
    "profile_id",
    ["lfm3-1.7b", "lfm3-vl-2b", "lfm3-audio-2b", "lfm3-omni-2b"],
)
def test_generation_polls_cancellation_at_runtime_cooperative_boundaries(profile_id):
    context = FakeContext()

    class CooperativelyStoppingModel(FakeModel):
        def generate(self, **kwargs):
            self.calls.append(kwargs)
            context.cancelled = True
            if profile_id in {"lfm3-audio-2b", "lfm3-omni-2b"}:
                streamer = kwargs["streamer"]
                streamer.put(None)  # the prompt supplied before generation
                with pytest.raises(ModelAdapterContractError, match="cancelled"):
                    streamer.put(None)  # first generated step
            else:
                should_stop = kwargs["stopping_criteria"][0](None, None)
                assert should_stop is True
            return None

    model = CooperativelyStoppingModel()
    target = adapter(profile_id, model=model)

    with pytest.raises(ModelAdapterContractError, match="cancelled"):
        target._generate_profile_call(
            request(profile_id, (), "text"), context
        )

    assert len(model.calls) == 1
    assert model.calls[0]["max_new_tokens"] == context.effective_limits.max_output_tokens
    if profile_id in {"lfm3-audio-2b", "lfm3-omni-2b"}:
        assert model.calls[0]["generation_mode"] == "text"
        assert model.calls[0]["return_dict_in_generate"] is True
        assert "stopping_criteria" not in model.calls[0]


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


def test_audio_result_checks_cancellation_after_codec_decode_before_staging():
    class Publisher:
        staged = []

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

    context = FakeContext()
    publisher = Publisher()
    context.output_publisher = publisher

    class Codec:
        def decode(self, codes, **kwargs):
            context.cancelled = True
            return type("Decoded", (), {"audio_values": [[0.25]]})()

    target = adapter("lfm3-audio-2b")
    target._codec = Codec()
    raw = type("Raw", (), {"audio_codes": [[[1]]], "audio_lengths": [1]})()

    with pytest.raises(ModelAdapterContractError, match="cancelled"):
        target._publish_audio(raw, context)
    assert publisher.staged == []


@pytest.mark.parametrize("cancel_at", ["decode", "stage"])
def test_dar_facade_cleans_audio_publication_on_cooperative_cancellation(
    cancel_at, monkeypatch
):
    profile = get_lfm3_profile("lfm3-audio-2b")
    target = adapter("lfm3-audio-2b")

    class Cancellation:
        cancelled = False

        def raise_if_cancelled(self):
            if self.cancelled:
                raise ValueError("cancelled")

    cancellation = Cancellation()

    class Codec:
        def decode(self, codes, **kwargs):
            if cancel_at == "decode":
                cancellation.cancelled = True
            return type("Decoded", (), {"audio_values": [[0.25]]})()

    class Model:
        def generate(self, **kwargs):
            return type("Raw", (), {"audio_codes": [[[1]]], "audio_lengths": [1]})()

    target._model = Model()
    target._codec = Codec()
    limits = ModelAdapterLimits(
        max_input_bytes=1024,
        max_input_parts=2,
        max_output_tokens=5,
        max_output_bytes=64,
        max_output_audio_samples=8,
        max_output_audio_duration_ms=10,
    )
    descriptor = ModelAdapterDescriptor(
        identity=profile.descriptor.identity,
        profile=ModelCapabilityProfile(
            permitted_uses=profile.descriptor.profile.permitted_uses,
            variants=tuple(
                replace(variant, limits=limits)
                for variant in profile.descriptor.profile.variants
            ),
        ),
        materials=profile.descriptor.materials,
        contract_version=profile.descriptor.contract_version,
    )
    outputs = ModelOutputHandleService(owner="host-a", max_staged_bytes=128)
    staged_handles = []
    if cancel_at == "stage":
        original_stage = ModelOutputHandleService._stage

        def cancel_after_stage(service, *, publisher, **kwargs):
            handle = original_stage(service, publisher=publisher, **kwargs)
            staged_handles.append(handle)
            cancellation.cancelled = True
            return handle

        monkeypatch.setattr(ModelOutputHandleService, "_stage", cancel_after_stage)
    was_available = profile.available
    # Test-only admission exercises the fake adapter path; it does not qualify
    # or persist availability for this profile.
    object.__setattr__(profile, "available", True)
    try:
        with pytest.raises(ModelAdapterExecutionError, match="cancelled"):
            asyncio.run(
                ModelAdapterExecutionFacade(output_handles=outputs).execute_generation(
                    ModelAdapterBinding(descriptor=descriptor, adapter=target),
                    request(
                        "lfm3-audio-2b",
                        (),
                        "audio",
                        "audio/pcm;rate=24000;channels=1;format=float32le",
                    ),
                    issuer_id="host-a",
                    invocation_id="audio-cancel",
                    now=datetime(2026, 12, 1, tzinfo=UTC),
                    cancellation=cancellation,
                )
            )
    finally:
        object.__setattr__(profile, "available", was_available)
    assert outputs._records == {}
    if cancel_at == "stage":
        assert len(staged_handles) == 1
        with pytest.raises(ValueError, match="unavailable"):
            outputs.resolve_published(
                staged_handles[0], invocation_id="audio-cancel"
            )
    assert profile.available is was_available


def test_dar_facade_publishes_lfm3_audio_output_from_the_fake_codec():
    profile = get_lfm3_profile("lfm3-audio-2b")
    target = adapter("lfm3-audio-2b")

    class Model:
        def generate(self, **kwargs):
            return type("Raw", (), {"audio_codes": [[[1, 2]]], "audio_lengths": [2]})()

    class Codec:
        def decode(self, codes, **kwargs):
            return type("Decoded", (), {"audio_values": [[0.25, -0.25]]})()

    target._model = Model()
    target._codec = Codec()
    limits = ModelAdapterLimits(
        max_input_bytes=1024,
        max_input_parts=2,
        max_output_tokens=5,
        max_output_bytes=64,
        max_output_audio_samples=8,
        max_output_audio_duration_ms=10,
    )
    descriptor = ModelAdapterDescriptor(
        identity=profile.descriptor.identity,
        profile=ModelCapabilityProfile(
            permitted_uses=profile.descriptor.profile.permitted_uses,
            variants=tuple(
                replace(variant, limits=limits)
                for variant in profile.descriptor.profile.variants
            ),
        ),
        materials=profile.descriptor.materials,
        contract_version=profile.descriptor.contract_version,
    )
    outputs = ModelOutputHandleService(owner="host-a", max_staged_bytes=128)
    was_available = profile.available
    object.__setattr__(profile, "available", True)
    try:
        result = asyncio.run(
            ModelAdapterExecutionFacade(output_handles=outputs).execute_generation(
                ModelAdapterBinding(descriptor=descriptor, adapter=target),
                request(
                    "lfm3-audio-2b",
                    (),
                    "audio",
                    "audio/pcm;rate=24000;channels=1;format=float32le",
                ),
                issuer_id="host-a",
                invocation_id="audio-success",
                now=datetime(2026, 12, 1, tzinfo=UTC),
                cancellation=FakeContext(),
            )
        )
    finally:
        object.__setattr__(profile, "available", was_available)

    handle = result.media_outputs[0]
    assert outputs.resolve_published(handle, invocation_id="audio-success") == (
        b"\x00\x00\x80>\x00\x00\x80\xbe"
    )
    assert profile.available is was_available


def test_dar_facade_discards_lfm3_result_returned_after_cooperative_cancel():
    profile = get_lfm3_profile("lfm3-1.7b")
    target = adapter("lfm3-1.7b")
    cancellation = FakeContext()

    class Model:
        calls = 0

        def generate(self, **kwargs):
            self.calls += 1
            cancellation.cancelled = True
            return [[0, 1]]

    target._model = Model()
    limits = ModelAdapterLimits(
        max_input_bytes=1024,
        max_input_parts=2,
        max_output_tokens=5,
        max_output_bytes=128,
    )
    descriptor = ModelAdapterDescriptor(
        identity=profile.descriptor.identity,
        profile=ModelCapabilityProfile(
            permitted_uses=profile.descriptor.profile.permitted_uses,
            variants=tuple(
                replace(variant, limits=limits)
                for variant in profile.descriptor.profile.variants
            ),
        ),
        materials=profile.descriptor.materials,
        contract_version=profile.descriptor.contract_version,
    )
    was_available = profile.available
    object.__setattr__(profile, "available", True)
    try:
        with pytest.raises(ModelAdapterExecutionError, match="cancelled"):
            asyncio.run(
                ModelAdapterExecutionFacade().execute_generation(
                    ModelAdapterBinding(descriptor=descriptor, adapter=target),
                    request("lfm3-1.7b", (), "text"),
                    issuer_id="host-a",
                    invocation_id="late-text",
                    now=datetime(2026, 12, 1, tzinfo=UTC),
                    cancellation=cancellation,
                )
            )
    finally:
        object.__setattr__(profile, "available", was_available)
    assert target._model.calls == 1
    assert profile.available is was_available


@pytest.mark.parametrize("profile_id", ["lfm3-1.7b", "lfm3-vl-2b"])
def test_lfm3_text_profiles_disable_thinking_in_chat_template(profile_id):
    target = adapter(profile_id)
    target._prepare_inputs(request(profile_id, [], "text"), FakeContext())
    _, kwargs = target._processor.calls[0]
    assert kwargs["enable_thinking"] is False


def test_processor_tensors_move_to_host_model_device_before_dispatch():
    class BatchInputs(dict):
        moved_to = None

        def to(self, device):
            self.moved_to = device
            return self

    target = adapter("lfm3-vl-2b")
    target._model.device = "mps"
    inputs = BatchInputs(input_ids=[[1, 2]])
    target._run_model(inputs, "text", FakeContext())
    assert inputs.moved_to == "mps"


def test_video_source_clock_reaches_the_processor():
    target = adapter(
        "lfm3-vl-2b",
        media_decoder=lambda _reference, _data: {
            "frames": ["frame"],
            "timestamps_ms": [100],
            "fps": 10.0,
            "frames_indices": [1],
            "total_num_frames": 2,
        },
    )
    class Context(FakeContext):
        class Resolver:
            def resolve(self, _reference):
                return b"video"
        input_resolver = Resolver()

    target._prepare_inputs(
        request("lfm3-vl-2b", [ModelModality.VIDEO], "text"),
        Context(),
    )
    kwargs = target._processor.calls[0][1]
    assert kwargs["processor_kwargs"]["videos_kwargs"]["video_metadata"] == [
        {"fps": 10.0, "frames_indices": [1], "total_num_frames": 2}
    ]
