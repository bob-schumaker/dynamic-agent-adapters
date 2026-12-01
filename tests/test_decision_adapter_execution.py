from __future__ import annotations

from types import SimpleNamespace

import pytest

from dynamic_agent_adapters.decision_adapters import jevstyle_decision_adapter
from dynamic_agent_runner.artifacts import load_runtime_manifest
from dynamic_agent_runner.decision_models import (
    DecisionExecutionLimits,
    DecisionModelBinding,
)
from dynamic_agent_runner.errors import WorkflowExecutionError
from dynamic_agent_runner.executor import execute_workflow
from dynamic_agent_runner import ModelResponse
from dynamic_agent_runner.models import LoadedAgentWorkflow
from dynamic_agent_runner.openai_client import OpenAIModelRequest
from dynamic_agent_runner.workflow_host.model_execution_binding import (
    ModelExecutionBinding,
)


class FinalTextAdapter:
    models = ("gpt-test",)

    def create_response(self, _request: OpenAIModelRequest) -> ModelResponse:
        return ModelResponse(content="selected")


def decision_workflow(profile_id: str) -> LoadedAgentWorkflow:
    return LoadedAgentWorkflow(
        runtime_manifest=load_runtime_manifest(
            {
                "format_version": 1,
                "package_type": "dynamic_agent_design",
                "package_id": "decision-adapter-test",
                "entrypoint": "decide",
                "packaging": {"mode": "hybrid_bundle"},
                "runtime": {"execution_policy": {"model": "gpt-test"}},
                "nodes": [
                    {
                        "id": "decide",
                        "kind": "decision_step",
                        "decision_subtype": "decision_model",
                        "decision_profile": profile_id,
                        "context_from": "prompt",
                        "question": {
                            "id": "route-choice",
                            "text": "Choose a route.",
                            "options": [
                                {"id": "left", "label": "Left"},
                                {"id": "right", "label": "Right"},
                            ],
                        },
                    },
                    *[
                        {
                            "id": target,
                            "kind": "llm_step",
                            "prompt": {"user_template": target},
                        }
                        for target in ("left", "right")
                    ],
                ],
                "edges": [
                    {
                        "source": "decide",
                        "target": target,
                        "edge_kind": "branch",
                        "condition": target,
                    }
                    for target in ("left", "right")
                ],
            }
        )
    )


def jevstyle_binding(
    engine: object, *, limits: DecisionExecutionLimits | None = None
) -> DecisionModelBinding:
    profile = jevstyle_decision_adapter.JEVSTYLE_V3_GGUF_PROFILE
    execution_binding = ModelExecutionBinding(
        logical_model_id=profile.identity.model_id,
        runner_contract_id="jevstyle-gguf-v1",
        runner_contract_version="1",
        loader_profile_contract_id="jevstyle-gguf-loader-v1",
        loader_profile_contract_version="1",
        material_lock_digest="a" * 64,
        capability_requirements_digest="b" * 64,
        runner_capability_id="jevstyle-gguf-runner-v1",
        runner_capability_version="1",
        runner_capability_digest="c" * 64,
    )
    candidate = jevstyle_decision_adapter.JevStyleModelCandidate(
        backend=jevstyle_decision_adapter.JevStyleBackend.GGUF,
        profile=profile,
        execution_binding=execution_binding,
        materials_admitted=True,
        resource_admitted=True,
        load_engine=lambda _binding: engine,
    )
    selected = jevstyle_decision_adapter.load_jevstyle_v3_binding(
        jevstyle_decision_adapter.JevStyleMachineConfiguration(
            "darwin", "arm64", False
        ),
        (candidate,),
    )
    return DecisionModelBinding(
        profile=selected.profile,
        adapter=selected.adapter,
        execution_limits=limits or DecisionExecutionLimits(),
        permitted_uses=selected.permitted_uses,
    )


def test_jevstyle_binding_runs_through_the_workflow_decision_host() -> None:
    class Engine:
        def decide(self, _state: object, _question: object) -> dict[str, object]:
            return {"answer": "right", "probabilities": {"left": 0.1, "right": 0.9}}

    binding = jevstyle_binding(Engine())
    profile_id = binding.profile.identity.profile_id
    result = execute_workflow(
        decision_workflow(profile_id),
        prompt="choose the right branch",
        model_adapter=FinalTextAdapter(),
        decision_model_bindings={profile_id: binding},
    )

    assert result.final_result == "selected"
    assert [execution.node_id for execution in result.state.executions] == [
        "decide",
        "right",
    ]


@pytest.mark.parametrize(
    ("limits", "message"),
    [
        (DecisionExecutionLimits(max_input_bytes=1), "bounded request"),
        (DecisionExecutionLimits(deadline_monotonic=0.0), "deadline"),
        (
            DecisionExecutionLimits(cancellation=SimpleNamespace(cancelled=True)),
            "cancelled",
        ),
    ],
)
def test_jevstyle_binding_obeys_workflow_host_limits(
    limits: DecisionExecutionLimits, message: str
) -> None:
    class Engine:
        calls = 0

        def decide(self, _state: object, _question: object) -> dict[str, object]:
            self.calls += 1
            raise AssertionError("host-rejected request reached the model")

    engine = Engine()
    binding = jevstyle_binding(engine, limits=limits)
    profile_id = binding.profile.identity.profile_id

    with pytest.raises(WorkflowExecutionError, match=message):
        execute_workflow(
            decision_workflow(profile_id),
            prompt="private decision context",
            model_adapter=FinalTextAdapter(),
            decision_model_bindings={profile_id: binding},
        )

    assert engine.calls == 0


def test_jevstyle_engine_errors_are_redacted_by_the_workflow_host() -> None:
    class Engine:
        def decide(self, _state: object, _question: object) -> dict[str, object]:
            raise RuntimeError("private model payload")

    binding = jevstyle_binding(Engine())
    profile_id = binding.profile.identity.profile_id

    with pytest.raises(WorkflowExecutionError, match="adapter failed") as error:
        execute_workflow(
            decision_workflow(profile_id),
            prompt="private decision context",
            model_adapter=FinalTextAdapter(),
            decision_model_bindings={profile_id: binding},
        )

    assert "private model payload" not in str(error.value)
