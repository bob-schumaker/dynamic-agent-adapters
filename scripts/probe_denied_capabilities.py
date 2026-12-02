"""Verify representative denied modality combinations fail before host dispatch.

This is an adapter-boundary qualification probe. It uses inert host bindings;
it does not load weights, initialize a runtime, or infer model behavior.
"""

from __future__ import annotations

from dynamic_agent_adapters.lfm3.decision import LFM3DecisionAdapter
from dynamic_agent_adapters.lfm3.generation import LFM3GenerationAdapter
from dynamic_agent_adapters.lfm3.profiles import get_lfm3_profile
from dynamic_agent_runner import (
    ModelAdapterContractError,
    ModelDecisionQuestion,
    ModelDecisionRequest,
    ModelGenerationRequest,
    ModelInputPart,
    ModelMediaInputReference,
    ModelModality,
)


class _NeverCalled:
    calls = 0

    def __getattr__(self, name: str):
        def record_call(*args, **kwargs):
            self.calls += 1
            raise AssertionError(f"host method {name} must not be called")

        return record_call


class _Context:
    checks = 0

    def raise_if_cancelled(self) -> None:
        self.checks += 1


def _media_part(modality: ModelModality, index: int) -> ModelInputPart:
    media_type = {
        ModelModality.IMAGE: "image/png",
        ModelModality.VIDEO: "video/mp4",
        ModelModality.AUDIO: "audio/wav",
    }[modality]
    reference = ModelMediaInputReference(
        f"synthetic-{index}",
        modality,
        media_type,
        1,
        "a" * 64,
        pixel_count=1 if modality is ModelModality.IMAGE else None,
        duration_ms=1 if modality in {ModelModality.VIDEO, ModelModality.AUDIO} else None,
        frame_count=1 if modality is ModelModality.VIDEO else None,
    )
    return ModelInputPart(f"media-{index}", "media", media=reference)


def _generation_case(profile_id: str, modalities: tuple[ModelModality, ...]) -> dict:
    profile = get_lfm3_profile(profile_id)
    host = _NeverCalled()
    adapter = LFM3GenerationAdapter(
        profile,
        model=host,
        processor=host,
        codec=host if profile_id in {"lfm3-audio-2b", "lfm3-omni-2b"} else None,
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
    parts = [ModelInputPart("prompt", "text", text="synthetic")]
    parts.extend(_media_part(modality, index) for index, modality in enumerate(modalities))
    request = ModelGenerationRequest(profile.descriptor.identity, tuple(parts), "text")
    context = _Context()
    try:
        adapter._generate_profile_call(request, context)
    except ModelAdapterContractError as error:
        if str(error) != "LFM3 generation capability is unsupported":
            raise
    else:
        raise AssertionError(f"{profile_id} accepted denied {modalities!r} input")
    if host.calls or context.checks:
        raise AssertionError(f"{profile_id} dispatched before capability rejection")
    return {
        "profile": profile_id,
        "operation": "generation",
        "denied_media": tuple(item.value for item in modalities),
        "rejected_before_context_or_host": True,
        "host_calls": host.calls,
        "profile_available": profile.available,
    }


def _decision_case(profile_id: str, modality: ModelModality) -> dict:
    profile = get_lfm3_profile(profile_id)
    host = _NeverCalled()
    calibration = profile.descriptor.materials[0]
    adapter = LFM3DecisionAdapter(
        profile,
        host,
        model_id=profile.model_id,
        revision=profile.revision,
        runtime_id=profile.runtime_candidate,
        processor_model_id=profile.model_id,
        processor_revision=profile.revision,
        calibration_digest=calibration.digest,
    )
    request = ModelDecisionRequest(
        profile.descriptor.identity,
        (
            ModelInputPart("state", "text", text="synthetic"),
            _media_part(modality, 0),
        ),
        (ModelDecisionQuestion("q", "Is this supported?", (), frozenset({"probability"})),),
        mode="typed_answers",
    )
    context = _Context()
    try:
        adapter._decide_profile_call(request, context=context)
    except ModelAdapterContractError as error:
        if str(error) != "model capability request is unsupported":
            raise
    else:
        raise AssertionError(f"{profile_id} accepted denied {modality.value} input")
    if host.calls or context.checks:
        raise AssertionError(f"{profile_id} dispatched before capability rejection")
    return {
        "profile": profile_id,
        "operation": "decision",
        "denied_media": (modality.value,),
        "rejected_before_context_or_host": True,
        "host_calls": host.calls,
        "profile_available": profile.available,
    }


def main() -> None:
    cases = (
        _generation_case("lfm3-1.7b", (ModelModality.IMAGE,)),
        _generation_case("lfm3-vl-2b", (ModelModality.IMAGE, ModelModality.VIDEO)),
        _generation_case("lfm3-audio-2b", (ModelModality.IMAGE,)),
        _generation_case("lfm3-omni-2b", (ModelModality.IMAGE, ModelModality.VIDEO)),
        _decision_case("d1-2b", ModelModality.AUDIO),
        _decision_case("d1-omni-2b", ModelModality.VIDEO),
    )
    print({"probe": "denied-capabilities", "cases": cases})


if __name__ == "__main__":
    main()
