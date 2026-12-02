from __future__ import annotations

from dataclasses import replace
import subprocess
import sys

import pytest
from dynamic_agent_runner import ModelAdapterContractError, ModelModality

from dynamic_agent_adapters.lfm3 import (
    LFM3_PROFILES,
    LFM3ProfileUnavailableError,
    get_lfm3_profile,
    require_available_profile,
)


EXPECTED = {
    "lfm3-1.7b": ("LiquidAI/LFM3-1.7B", "1da06bec6a819da10b54c67e5c90972b46d81871"),
    "lfm3-vl-2b": ("LiquidAI/LFM3-VL-2B", "23387beda43c60310348e83e25f78f33c3140d3a"),
    "lfm3-audio-2b": ("LiquidAI/LFM3-Audio-2B", "2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1"),
    "lfm3-omni-2b": ("LiquidAI/LFM3-Omni-2B", "c01718a568e53ae936e6b5e1ff5ab2de7d7f388b"),
    "d1-2b": ("LiquidAI/d1-2B", "a6bce774e6dde338dcc3036ceb5d91f78bf4c19e"),
    "d1-omni-2b": ("LiquidAI/d1-Omni-2B", "51918b53052eacfd24062f99f13556c3c56fcf63"),
}


def test_six_exact_profiles_have_pinned_identity_and_are_unavailable() -> None:
    assert set(LFM3_PROFILES) == set(EXPECTED)
    for profile_id, (model_id, revision) in EXPECTED.items():
        profile = get_lfm3_profile(profile_id)
        identity = profile.descriptor.identity
        assert (profile.model_id, profile.revision) == (model_id, revision)
        assert (identity.profile_id, identity.model_id, identity.model_revision) == (
            profile_id,
            model_id,
            revision,
        )
        assert profile.available is False
        assert profile.descriptor.profile.permitted_uses == frozenset({"workflow"})
        assert profile.descriptor.profile.variants


def test_base_package_exports_profiles_without_importing_model_runtimes() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys, dynamic_agent_adapters as a; "
            "assert len(a.LFM3_PROFILES) == 6; "
            "assert not any(n == 'transformers' or n.startswith(('transformers.', 'mlx', 'torch')) for n in sys.modules)",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_capability_rows_are_exact_and_do_not_infer_cross_modal_combinations() -> None:
    vl = get_lfm3_profile("lfm3-vl-2b").descriptor.profile.variants
    combos = {variant.input_modalities for variant in vl}
    assert combos == {
        frozenset({ModelModality.TEXT}),
        frozenset({ModelModality.TEXT, ModelModality.IMAGE}),
        frozenset({ModelModality.TEXT, ModelModality.VIDEO}),
    }
    assert all(variant.output_modalities == frozenset({ModelModality.TEXT}) for variant in vl)

    d1_omni = get_lfm3_profile("d1-omni-2b").descriptor.profile.variants
    assert all(ModelModality.VIDEO not in variant.input_modalities for variant in d1_omni)
    assert all(variant.operation.value == "decision" for variant in d1_omni)


def test_all_profile_input_sets_match_the_committed_evidence_matrix() -> None:
    expected = {
        "lfm3-1.7b": [{"text"}],
        "lfm3-vl-2b": [{"text"}, {"text", "image"}, {"text", "video"}],
        "lfm3-audio-2b": [{"text"}, {"text", "audio"}],
        "lfm3-omni-2b": [
            {"text"}, {"text", "image"}, {"text", "video"},
            {"text", "audio"}, {"image", "audio"}, {"video", "audio"},
            {"text", "image", "audio"}, {"text", "video", "audio"},
        ],
        "d1-2b": [
            {"text"}, {"json"}, {"text", "image"}, {"json", "image"},
            {"text", "video"}, {"json", "video"},
        ],
        "d1-omni-2b": [
            {"text"}, {"json"}, {"text", "image"}, {"json", "image"},
            {"text", "audio"}, {"json", "audio"},
        ],
    }
    for profile_id, expected_sets in expected.items():
        variants = get_lfm3_profile(profile_id).descriptor.profile.variants
        actual = {
            frozenset(modality.value for modality in variant.input_modalities)
            for variant in variants
        }
        assert actual == {frozenset(row) for row in expected_sets}


def test_runtime_and_calibration_material_identities_are_pinned() -> None:
    expected_runtime = {
        "lfm3-1.7b": "transformers==5.23.0",
        "lfm3-vl-2b": "transformers==5.23.0",
        "lfm3-audio-2b": "transformers==5.20.2",
        "lfm3-omni-2b": "transformers==5.20.2",
        "d1-2b": "transformers==5.23.0",
        "d1-omni-2b": "transformers==5.23.0",
    }
    expected_calibration = {
        "d1-2b": "e534464458f485d800fe6cc896ac241590bbc8cd54f5af08f7b3064b0d884d69",
        "d1-omni-2b": "182270f679ee9b8ead5d2d3f37ea5f297839126baaced22e4cd57d48cfaf1772",
    }
    expected_weights = {
        "lfm3-1.7b": "afc5313fabef0a3f4be1bd39fe569cb53f491e20df3e92ff3ea11d0c546899a3",
        "lfm3-vl-2b": "b803268e6ab5d9d6ddbe01c0836423cb3ed111b9d4c495b401cd079018e60cde",
        "lfm3-audio-2b": "953d3ab17a5812ade08691f17308c53b24325dd4568d692887da3d5412a61538",
        "lfm3-omni-2b": "2f752eb7fce92ebb0ec85a824e49cec756564a42734ac31e59da608cae20a48f",
        "d1-2b": "0c82af4f0534d55a89215321e769c7cfc1155889e8d0a98e5f94decee539fff1",
        "d1-omni-2b": "c911f2a6cd9ab872682975c2ec4d51e30af7f8465fe000c4140deae6dfe4e653",
    }
    for profile_id, runtime in expected_runtime.items():
        profile = get_lfm3_profile(profile_id)
        assert profile.runtime_candidate == runtime
        assert profile.descriptor.identity.runtime_id == runtime
        materials = profile.descriptor.materials
        material_digests = {material.role: material.digest for material in materials}
        expected = {}
        if profile_id in expected_calibration:
            expected["calibration"] = expected_calibration[profile_id]
        if profile_id in expected_weights:
            expected["weights"] = expected_weights[profile_id]
        assert material_digests == expected
        assert all(material.revision == profile.revision for material in materials)


def test_unknown_names_and_mismatched_identity_fail() -> None:
    with pytest.raises(ModelAdapterContractError, match="unknown LFM3 profile"):
        get_lfm3_profile("LiquidAI/LFM3-whatever")
    profile = get_lfm3_profile("lfm3-1.7b")
    with pytest.raises(ModelAdapterContractError, match="identity mismatch"):
        require_available_profile(
            profile, object(), model_id=profile.model_id, revision="wrong", runtime_id=profile.runtime_candidate
        )


def test_unavailable_and_counterfeit_profiles_are_denied_before_host_call() -> None:
    class HostRuntime:
        called = False

        def __getattr__(self, name: str) -> object:
            self.called = True
            raise AssertionError("host runtime must not be inspected or called")

    runtime = HostRuntime()
    profile = get_lfm3_profile("lfm3-1.7b")
    with pytest.raises(LFM3ProfileUnavailableError, match="pending qualification"):
        require_available_profile(
            profile,
            runtime,
            model_id=profile.model_id,
            revision=profile.revision,
            runtime_id=profile.runtime_candidate,
        )
    assert runtime.called is False

    counterfeit = replace(profile, available=True)
    with pytest.raises(ModelAdapterContractError, match="invalid LFM3 profile"):
        require_available_profile(
            counterfeit,
            runtime,
            model_id=counterfeit.model_id,
            revision=counterfeit.revision,
            runtime_id=counterfeit.runtime_candidate,
        )
