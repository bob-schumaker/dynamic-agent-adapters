"""Exact identity and capability declarations for the six LFM3 checkpoints.

All six profiles are admitted for owner-approved local use. Their qualification
records retain known semantic misses and bounds that have not been established.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from dynamic_agent_runner import (
    ModelAdapterContractError,
    ModelAdapterDescriptor,
    ModelAdapterIdentity,
    ModelAdapterLimits,
    ModelMaterialIdentity,
    ModelCapabilityProfile,
    ModelCapabilityVariant,
    ModelModality,
    ModelOperation,
)


class LFM3ProfileUnavailableError(RuntimeError):
    """Raised before dispatch when a profile has not been admitted for use."""


@dataclass(frozen=True)
class LFM3Profile:
    profile_id: str
    model_id: str
    revision: str
    runtime_candidate: str
    descriptor: ModelAdapterDescriptor
    available: bool


_LIMITS = ModelAdapterLimits()
_CALIBRATION_MATERIALS = {
    "d1-2b": (
        ModelMaterialIdentity(
            role="calibration",
            revision="a6bce774e6dde338dcc3036ceb5d91f78bf4c19e",
            digest="e534464458f485d800fe6cc896ac241590bbc8cd54f5af08f7b3064b0d884d69",
        ),
    ),
    "d1-omni-2b": (
        ModelMaterialIdentity(
            role="calibration",
            revision="51918b53052eacfd24062f99f13556c3c56fcf63",
            digest="182270f679ee9b8ead5d2d3f37ea5f297839126baaced22e4cd57d48cfaf1772",
        ),
    ),
}
_WEIGHTS_MATERIALS = {
    "lfm3-1.7b": (
        ModelMaterialIdentity(
            role="weights",
            revision="1da06bec6a819da10b54c67e5c90972b46d81871",
            digest="afc5313fabef0a3f4be1bd39fe569cb53f491e20df3e92ff3ea11d0c546899a3",
        ),
    ),
    "lfm3-vl-2b": (
        ModelMaterialIdentity(
            role="weights",
            revision="23387beda43c60310348e83e25f78f33c3140d3a",
            digest="b803268e6ab5d9d6ddbe01c0836423cb3ed111b9d4c495b401cd079018e60cde",
        ),
    ),
    "lfm3-audio-2b": (
        ModelMaterialIdentity(
            role="weights",
            revision="2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1",
            digest="953d3ab17a5812ade08691f17308c53b24325dd4568d692887da3d5412a61538",
        ),
    ),
    "lfm3-omni-2b": (
        ModelMaterialIdentity(
            role="weights",
            revision="c01718a568e53ae936e6b5e1ff5ab2de7d7f388b",
            digest="2f752eb7fce92ebb0ec85a824e49cec756564a42734ac31e59da608cae20a48f",
        ),
    ),
    "d1-2b": (
        ModelMaterialIdentity(
            role="weights",
            revision="a6bce774e6dde338dcc3036ceb5d91f78bf4c19e",
            digest="0c82af4f0534d55a89215321e769c7cfc1155889e8d0a98e5f94decee539fff1",
        ),
    ),
    "d1-omni-2b": (
        ModelMaterialIdentity(
            role="weights",
            revision="51918b53052eacfd24062f99f13556c3c56fcf63",
            digest="c911f2a6cd9ab872682975c2ec4d51e30af7f8465fe000c4140deae6dfe4e653",
        ),
    ),
}


def _variant(operation: ModelOperation, inputs: set[ModelModality], output: str,
             outputs: set[ModelModality], *, answer_kinds: set[str] | None = None,
             output_formats: set[str] | None = None) -> ModelCapabilityVariant:
    return ModelCapabilityVariant(
        operation=operation,
        input_modalities=frozenset(inputs),
        output_mode=output,
        output_modalities=frozenset(outputs),
        limits=_LIMITS,
        answer_kinds=frozenset(answer_kinds or ()),
        output_formats=frozenset(output_formats or ()),
    )


_TEXT = {ModelModality.TEXT}
_GEN = ModelOperation.GENERATION
_DEC = ModelOperation.DECISION
_TEXT_OUT = {ModelModality.TEXT}
_AUDIO_OUT = {ModelModality.AUDIO}
_TEXT_AUDIO_OUT = {ModelModality.TEXT, ModelModality.AUDIO}
_PCM24_MONO_F32 = "audio/pcm;rate=24000;channels=1;format=float32le"
_DECISION_KINDS = {
    "probability", "choice", "score_vector", "option_selection",
    "ordinal_rating", "text_extraction", "date_extraction",
    "numeric_estimate", "spatial", "abstention",
}

_DEFINITIONS = (
    ("lfm3-1.7b", "LiquidAI/LFM3-1.7B", "1da06bec6a819da10b54c67e5c90972b46d81871", "transformers==5.23.0", (
        _variant(_GEN, _TEXT, "text", _TEXT_OUT),
    )),
    ("lfm3-vl-2b", "LiquidAI/LFM3-VL-2B", "23387beda43c60310348e83e25f78f33c3140d3a", "transformers==5.23.0", (
        _variant(_GEN, _TEXT, "text", _TEXT_OUT),
        _variant(_GEN, _TEXT | {ModelModality.IMAGE}, "text", _TEXT_OUT),
        _variant(_GEN, _TEXT | {ModelModality.VIDEO}, "text", _TEXT_OUT),
    )),
    ("lfm3-audio-2b", "LiquidAI/LFM3-Audio-2B", "2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1", "transformers==5.20.2", (
        _variant(_GEN, _TEXT, "text", _TEXT_OUT),
        _variant(_GEN, _TEXT, "audio", _AUDIO_OUT, output_formats={_PCM24_MONO_F32}),
        _variant(_GEN, _TEXT, "text+audio", _TEXT_AUDIO_OUT, output_formats={_PCM24_MONO_F32}),
        _variant(_GEN, _TEXT | {ModelModality.AUDIO}, "text", _TEXT_OUT),
    )),
    ("lfm3-omni-2b", "LiquidAI/LFM3-Omni-2B", "c01718a568e53ae936e6b5e1ff5ab2de7d7f388b", "transformers==5.20.2", (
        _variant(_GEN, _TEXT, "text", _TEXT_OUT),
        _variant(_GEN, _TEXT, "audio", _AUDIO_OUT, output_formats={_PCM24_MONO_F32}),
        _variant(_GEN, _TEXT, "text+audio", _TEXT_AUDIO_OUT, output_formats={_PCM24_MONO_F32}),
        _variant(_GEN, _TEXT | {ModelModality.IMAGE}, "text", _TEXT_OUT),
        _variant(_GEN, _TEXT | {ModelModality.VIDEO}, "text", _TEXT_OUT),
        _variant(_GEN, _TEXT | {ModelModality.AUDIO}, "text", _TEXT_OUT),
        _variant(_GEN, {ModelModality.IMAGE, ModelModality.AUDIO}, "text", _TEXT_OUT),
        _variant(_GEN, {ModelModality.VIDEO, ModelModality.AUDIO}, "text", _TEXT_OUT),
        _variant(_GEN, _TEXT | {ModelModality.IMAGE, ModelModality.AUDIO}, "text", _TEXT_OUT),
        _variant(_GEN, _TEXT | {ModelModality.VIDEO, ModelModality.AUDIO}, "text", _TEXT_OUT),
    )),
    ("d1-2b", "LiquidAI/d1-2B", "a6bce774e6dde338dcc3036ceb5d91f78bf4c19e", "transformers==5.23.0", (
        _variant(_DEC, _TEXT, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, {ModelModality.JSON}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, _TEXT | {ModelModality.IMAGE}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, {ModelModality.JSON, ModelModality.IMAGE}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, _TEXT | {ModelModality.VIDEO}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, {ModelModality.JSON, ModelModality.VIDEO}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
    )),
    ("d1-omni-2b", "LiquidAI/d1-Omni-2B", "51918b53052eacfd24062f99f13556c3c56fcf63", "transformers==5.23.0", (
        _variant(_DEC, _TEXT, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, {ModelModality.JSON}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, _TEXT | {ModelModality.IMAGE}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, {ModelModality.JSON, ModelModality.IMAGE}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, _TEXT | {ModelModality.AUDIO}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
        _variant(_DEC, {ModelModality.JSON, ModelModality.AUDIO}, "typed_answers", set(), answer_kinds=_DECISION_KINDS),
    )),
)


def _make_profile(profile_id: str, model_id: str, revision: str,
                  runtime: str, variants: tuple[ModelCapabilityVariant, ...]) -> LFM3Profile:
    descriptor = ModelAdapterDescriptor(
        identity=ModelAdapterIdentity(
            adapter_id="dynamic-agent-adapters.lfm3",
            profile_id=profile_id,
            model_id=model_id,
            model_revision=revision,
            runtime_id=runtime,
        ),
        profile=ModelCapabilityProfile(
            permitted_uses=frozenset({"workflow"}), variants=variants,
        ),
        materials=(
            _CALIBRATION_MATERIALS.get(profile_id, ())
            + _WEIGHTS_MATERIALS.get(profile_id, ())
        ),
        contract_version="0.1.21",
    )
    return LFM3Profile(
        profile_id, model_id, revision, runtime, descriptor, available=True
    )


LFM3_PROFILES = MappingProxyType({
    profile_id: _make_profile(profile_id, model_id, revision, runtime, variants)
    for profile_id, model_id, revision, runtime, variants in _DEFINITIONS
})


def get_lfm3_profile(profile_id: str) -> LFM3Profile:
    """Return one exact profile; unknown names never use family-name matching."""
    try:
        return LFM3_PROFILES[profile_id]
    except KeyError as exc:
        raise ModelAdapterContractError("unknown LFM3 profile") from exc


def require_available_profile(profile: LFM3Profile, runtime: Any,
                               *, model_id: str, revision: str,
                               runtime_id: str) -> Any:
    """Check exact declared identity and availability before returning host runtime."""
    if (
        not isinstance(profile, LFM3Profile)
        or LFM3_PROFILES.get(profile.profile_id) is not profile
    ):
        raise ModelAdapterContractError("invalid LFM3 profile")
    expected = profile.descriptor.identity
    if (model_id, revision, runtime_id) != (
        expected.model_id, expected.model_revision, expected.runtime_id
    ):
        raise ModelAdapterContractError("LFM3 host binding identity mismatch")
    if not profile.available:
        raise LFM3ProfileUnavailableError(
            f"LFM3 profile {profile.profile_id} is unavailable"
        )
    return runtime
