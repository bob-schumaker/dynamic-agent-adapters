"""Enumerate undeclared modality/output combinations before host dispatch.

This is an adapter-boundary qualification probe. It uses inert host bindings;
it does not load weights, initialize a runtime, or infer model behavior.
"""

from __future__ import annotations

from itertools import combinations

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
    def __init__(self) -> None:
        self.calls = 0

    def __getattr__(self, name: str):
        def record_call(*args, **kwargs):
            self.calls += 1
            raise AssertionError(f"host method {name} must not be called")

        return record_call


class _Context:
    def __init__(self) -> None:
        self.checks = 0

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


def _input_parts(modalities: frozenset[ModelModality]) -> tuple[ModelInputPart, ...]:
    parts: list[ModelInputPart] = []
    if ModelModality.TEXT in modalities:
        parts.append(ModelInputPart("text-state", "text", text="synthetic"))
    if ModelModality.JSON in modalities:
        parts.append(
            ModelInputPart(
                "json-state",
                "json",
                json_value={"state": "synthetic"},
                rendered_text='{"state":"synthetic"}',
            )
        )
    media_modalities = tuple(
        modality
        for modality in (ModelModality.IMAGE, ModelModality.VIDEO, ModelModality.AUDIO)
        if modality in modalities
    )
    parts.extend(_media_part(modality, index) for index, modality in enumerate(media_modalities))
    return tuple(parts)


def _modality_subsets(
    modalities: tuple[ModelModality, ...], *, minimum: int = 1
) -> tuple[frozenset[ModelModality], ...]:
    return tuple(
        frozenset(subset)
        for size in range(minimum, len(modalities) + 1)
        for subset in combinations(modalities, size)
    )


def _generation_profile(profile_id: str) -> dict:  # noqa: C901 - matrix execution/report boundary.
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
    media = (ModelModality.IMAGE, ModelModality.VIDEO, ModelModality.AUDIO)
    candidate_inputs = tuple(
        frozenset({ModelModality.TEXT}) | subset
        for subset in _modality_subsets(media, minimum=0)
    )
    if profile_id == "lfm3-omni-2b":
        candidate_inputs += _modality_subsets(media)
    supported_pairs = {
        (variant.input_modalities, variant.output_mode)
        for variant in profile.descriptor.profile.variants
    }
    output_modes = tuple(
        sorted({variant.output_mode for variant in profile.descriptor.profile.variants})
    )
    denied_pairs = tuple(
        (modalities, output_mode)
        for modalities in candidate_inputs
        for output_mode in output_modes
        if (modalities, output_mode) not in supported_pairs
    )
    for modalities, output_mode in denied_pairs:
        request = ModelGenerationRequest(
            profile.descriptor.identity,
            _input_parts(modalities),
            output_mode,
        )
        context = _Context()
        try:
            adapter._generate_profile_call(request, context)
        except ModelAdapterContractError as error:
            if str(error) not in {
                "LFM3 generation capability is unsupported",
                "LFM3 input text parts are unsupported",
            }:
                raise
        else:
            raise AssertionError(
                f"{profile_id} accepted undeclared {modalities!r}/{output_mode!r}"
            )
        if host.calls or context.checks:
            raise AssertionError(f"{profile_id} dispatched before capability rejection")
    format_cases = 0
    for variant in profile.descriptor.profile.variants:
        if not variant.output_formats:
            continue
        for invalid_format in (None, "application/octet-stream"):
            request = ModelGenerationRequest(
                profile.descriptor.identity,
                _input_parts(variant.input_modalities),
                variant.output_mode,
                output_format=invalid_format,
            )
            context = _Context()
            try:
                adapter._generate_profile_call(request, context)
            except ModelAdapterContractError as error:
                if str(error) != "LFM3 audio output format is unsupported":
                    raise
            else:
                raise AssertionError(
                    f"{profile_id} accepted undeclared output format {invalid_format!r}"
                )
            if host.calls or context.checks:
                raise AssertionError(f"{profile_id} dispatched before format rejection")
            format_cases += 1
    if profile.available:
        raise AssertionError(f"{profile_id} became available during probe")
    return {
        "profile": profile_id,
        "operation": "generation",
        "denied_input_output_pairs": len(denied_pairs),
        "supported_pairs_skipped": len(supported_pairs),
        "invalid_output_formats_rejected": format_cases,
        "rejected_before_context_or_host": True,
        "host_calls": host.calls,
        "profile_available": profile.available,
    }


def _decision_profile(profile_id: str) -> dict:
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
    modalities = (
        ModelModality.TEXT,
        ModelModality.JSON,
        ModelModality.IMAGE,
        ModelModality.VIDEO,
        ModelModality.AUDIO,
    )
    supported_sets = {
        variant.input_modalities for variant in profile.descriptor.profile.variants
    }
    denied_sets = tuple(
        candidate
        for candidate in _modality_subsets(modalities)
        if candidate not in supported_sets
    )
    question = ModelDecisionQuestion(
        "q", "Is this supported?", (), frozenset({"probability"})
    )
    for candidate in denied_sets:
        request = ModelDecisionRequest(
            profile.descriptor.identity,
            _input_parts(candidate),
            (question,),
            mode="typed_answers",
        )
        context = _Context()
        try:
            adapter._decide_profile_call(request, context=context)
        except ModelAdapterContractError as error:
            if str(error) != "model capability request is unsupported":
                raise
        else:
            raise AssertionError(f"{profile_id} accepted undeclared {candidate!r}")
        if host.calls or context.checks:
            raise AssertionError(f"{profile_id} dispatched before capability rejection")
    if profile.available:
        raise AssertionError(f"{profile_id} became available during probe")
    return {
        "profile": profile_id,
        "operation": "decision",
        "denied_modality_sets": len(denied_sets),
        "supported_modality_sets_skipped": len(supported_sets),
        "rejected_before_context_or_host": True,
        "host_calls": host.calls,
        "profile_available": profile.available,
    }


def main() -> None:
    cases = (
        _generation_profile("lfm3-1.7b"),
        _generation_profile("lfm3-vl-2b"),
        _generation_profile("lfm3-audio-2b"),
        _generation_profile("lfm3-omni-2b"),
        _decision_profile("d1-2b"),
        _decision_profile("d1-omni-2b"),
    )
    print({"probe": "denied-capabilities", "cases": cases})


if __name__ == "__main__":
    main()
