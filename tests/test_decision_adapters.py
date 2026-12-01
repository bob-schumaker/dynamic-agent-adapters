from __future__ import annotations

import pytest

from dynamic_agent_adapters.decision_adapters.julia1_decision_adapter import (
    Julia1DecisionAdapter,
)
from dynamic_agent_adapters.decision_adapters.kev_decision_adapter import (
    KevDecisionAdapter,
)
from dynamic_agent_adapters.decision_adapters.laya_mlx_decision_adapter import (
    LayaMLXDecisionAdapter,
)
from dynamic_agent_adapters.decision_adapters.von_decision_adapter import (
    VonDecisionAdapter,
)
from dynamic_agent_runner.decision_models import (
    DecisionModelBinding,
    DecisionModelContractError,
    DecisionModelIdentity,
    DecisionModelProfile,
    DecisionModelUse,
    DecisionMode,
)


IDENTITY = DecisionModelIdentity(
    profile_id="local.test.v1",
    adapter_id="test-adapter",
    model_id="test-model",
    model_revision="revision-1",
    runtime_id="test-runtime",
)


def profile(**overrides: object) -> DecisionModelProfile:
    values: dict[str, object] = {
        "identity": IDENTITY,
        "max_input_bytes": 1024,
        "max_input_tokens": 100,
        "max_questions": 4,
        "max_options_per_question": 4,
        "max_result_bytes": 1024,
        "supported_modes": frozenset({DecisionMode.CHOICE, DecisionMode.SCORES}),
    }
    values.update(overrides)
    return DecisionModelProfile(**values)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "adapter",
    [
        pytest.param(Julia1DecisionAdapter(object()), id="julia1"),
        pytest.param(
            VonDecisionAdapter(object(), lambda **_kwargs: object()), id="von"
        ),
        pytest.param(LayaMLXDecisionAdapter(object()), id="laya-mlx"),
        pytest.param(KevDecisionAdapter(object(), tokenizer=object()), id="kev-qwen"),
    ],
)
def test_dms16_adapters_bind_only_to_exact_workflow_decision_profiles(adapter) -> None:
    identity = adapter.identity
    binding = DecisionModelBinding(
        profile(identity=identity),
        adapter,
        permitted_uses=frozenset({DecisionModelUse.WORKFLOW_DECISION}),
    )
    assert binding.profile.identity == identity

    with pytest.raises(DecisionModelContractError, match="unsupported use"):
        DecisionModelBinding(
            profile(identity=identity),
            adapter,
            permitted_uses=frozenset({DecisionModelUse.CONTEXT_RETENTION}),
        )

    wrong_identity = DecisionModelIdentity(
        profile_id=identity.profile_id,
        adapter_id=identity.adapter_id,
        model_id=identity.model_id,
        model_revision=identity.model_revision,
        runtime_id=identity.runtime_id + ":wrong",
    )
    with pytest.raises(DecisionModelContractError, match="identity"):
        DecisionModelBinding(
            profile(identity=wrong_identity),
            adapter,
            permitted_uses=frozenset({DecisionModelUse.WORKFLOW_DECISION}),
        )


@pytest.mark.parametrize(
    "adapter",
    [
        pytest.param(Julia1DecisionAdapter(object()), id="julia1"),
        pytest.param(
            VonDecisionAdapter(object(), lambda **_kwargs: object()), id="von"
        ),
        pytest.param(LayaMLXDecisionAdapter(object()), id="laya-mlx"),
    ],
)
def test_dms16_runtime_identity_binds_to_shared_optional_extra_lock(adapter) -> None:
    assert adapter.identity.runtime_id.endswith(
        "#6b723941863f3c9fd72db50dc359d3e4ffa78092e1402e6e48328374766b924a"
    )
