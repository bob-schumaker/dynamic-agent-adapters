from __future__ import annotations

import asyncio
from pathlib import Path
import sys
import threading
from types import SimpleNamespace

import pytest

from dynamic_agent_adapters.qwen3_mlx_tools import (
    PINNED_QWEN3_MLX_MODEL_ID,
    Qwen3MLXToolCodec,
    create_qwen3_mlx_local_adapter,
    create_qwen3_mlx_local_async_adapter,
)
from dynamic_agent_runner.artifacts import load_runtime_manifest
from dynamic_agent_runner.executor import execute_workflow, execute_workflow_async
from dynamic_agent_runner.errors import ModelExecutionError
from dynamic_agent_runner.mlx_models import MLXLocalModelConfig
from dynamic_agent_runner.models import LoadedAgentWorkflow, ToolDefinition
from dynamic_agent_runner.openai_client import OpenAIModelRequest
from dynamic_agent_runner.registry import (
    InMemoryToolRegistry,
    RegisteredTool,
    ToolResult,
)


class FakeQwen3Tokenizer:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def apply_chat_template(
        self,
        conversation: list[dict[str, object]],
        *,
        tools: list[dict[str, object]] | None = None,
        add_generation_prompt: bool,
        tokenize: bool,
    ) -> str:
        self.calls.append(
            {
                "conversation": conversation,
                "tools": tools,
                "add_generation_prompt": add_generation_prompt,
                "tokenize": tokenize,
            }
        )
        return "<native-qwen3-prompt>"


def write_mlx_model(path: Path) -> None:
    path.mkdir()
    (path / "config.json").write_text("{}", encoding="utf-8")
    (path / "tokenizer.model").write_text("", encoding="utf-8")
    (path / "weights.npz").write_bytes(b"")


def request() -> OpenAIModelRequest:
    return OpenAIModelRequest(
        model="qwen3",
        messages=({"role": "user", "content": "Hello"},),
        tools=(
            {
                "type": "function",
                "function": {
                    "name": "search_repo",
                    "description": "Find a repository item.",
                    "parameters": {
                        "type": "object",
                        "properties": {"query": {"type": "string"}},
                        "required": ["query"],
                    },
                },
            },
        ),
    )


def workflow() -> LoadedAgentWorkflow:
    return LoadedAgentWorkflow(
        runtime_manifest=load_runtime_manifest(
            {
                "format_version": 1,
                "package_type": "dynamic_agent_design",
                "package_id": "qwen3-adapter-test",
                "entrypoint": "analyze",
                "packaging": {"mode": "hybrid_bundle"},
                "runtime": {
                    "execution_policy": {
                        "model": "qwen3",
                        "tool_use_completion": {
                            "run_again": "required",
                            "stop_on_tool": "disabled",
                            "final_output": "default",
                        },
                    }
                },
                "nodes": [
                    {
                        "id": "analyze",
                        "kind": "llm_step",
                        "prompt": {"user_template": "Question: {prompt}"},
                        "available_tools": ["search_repo"],
                    }
                ],
                "edges": [],
                "tools": [{"id": "search_repo"}],
            }
        )
    )


def test_qwen3_helper_owns_native_envelope_codec_for_pinned_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    model_path = tmp_path / "model"
    write_mlx_model(model_path)
    prompts: list[str] = []

    def generate(
        _model: object, _tokenizer: object, *, prompt: str, **_kwargs: object
    ) -> str:
        prompts.append(prompt)
        return '<tool_call>{"name":"search_repo","arguments":{"query":"agents"}}</tool_call>'

    monkeypatch.setitem(sys.modules, "mlx_lm", SimpleNamespace(generate=generate))
    tokenizer = FakeQwen3Tokenizer()
    adapter = create_qwen3_mlx_local_adapter(
        MLXLocalModelConfig(
            model_aliases=("qwen3",),
            model_path=model_path,
            expected_model_id=PINNED_QWEN3_MLX_MODEL_ID,
        ),
        model=object(),
        tokenizer=tokenizer,
        platform_system=lambda: "Darwin",
    )

    response = adapter.create_response(request())

    assert prompts == ["<native-qwen3-prompt>"]
    assert adapter.capabilities["tool_calling"] is True
    assert tokenizer.calls[0]["tools"] == list(request().tools)
    assert response.tool_calls[0].name == "search_repo"
    assert response.tool_calls[0].arguments == '{"query":"agents"}'
    with pytest.raises(ValueError, match="pinned Qwen3 model ID"):
        create_qwen3_mlx_local_adapter(
            MLXLocalModelConfig(
                model_aliases=("other",),
                model_path=model_path,
                expected_model_id="other",
            ),
            model=object(),
            tokenizer=tokenizer,
        )


def test_qwen3_async_helper_owns_native_envelope_codec_for_pinned_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    model_path = tmp_path / "model"
    write_mlx_model(model_path)
    monkeypatch.setitem(
        sys.modules,
        "mlx_lm",
        SimpleNamespace(
            generate=lambda *_args, **_kwargs: (
                '<tool_call>{"name":"search_repo","arguments":{"query":"agents"}}</tool_call>'
            )
        ),
    )
    adapter = create_qwen3_mlx_local_async_adapter(
        MLXLocalModelConfig(
            model_aliases=("qwen3",),
            model_path=model_path,
            expected_model_id=PINNED_QWEN3_MLX_MODEL_ID,
        ),
        model=object(),
        tokenizer=FakeQwen3Tokenizer(),
        platform_system=lambda: "Darwin",
    )

    response = asyncio.run(adapter.create_response(request()))

    assert adapter.capabilities["tool_calling"] is True
    assert response.tool_calls[0].name == "search_repo"


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("tool_choice", ["auto", "required", "none"])
def test_qwen3_helper_rejects_unsupported_tool_choice_before_generation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    asynchronous: bool,
    tool_choice: str,
) -> None:
    model_path = tmp_path / "model"
    write_mlx_model(model_path)
    calls: list[object] = []
    monkeypatch.setitem(
        sys.modules,
        "mlx_lm",
        SimpleNamespace(
            generate=lambda *_args, **_kwargs: calls.append(object()) or "no"
        ),
    )
    factory = (
        create_qwen3_mlx_local_async_adapter
        if asynchronous
        else create_qwen3_mlx_local_adapter
    )
    adapter = factory(
        MLXLocalModelConfig(
            model_aliases=("qwen3",),
            model_path=model_path,
            expected_model_id=PINNED_QWEN3_MLX_MODEL_ID,
        ),
        model=object(),
        tokenizer=FakeQwen3Tokenizer(),
        platform_system=lambda: "Darwin",
    )
    req = OpenAIModelRequest(
        model="qwen3",
        messages=request().messages,
        tools=request().tools,
        tool_choice=tool_choice,
    )
    with pytest.raises(ModelExecutionError, match="omitted DAR tool_choice"):
        asyncio.run(
            adapter.create_response(req)
        ) if asynchronous else adapter.create_response(req)
    assert calls == []


@pytest.mark.parametrize("asynchronous", [False, True])
def test_execute_workflow_runs_pinned_qwen3_tool_call_through_registry(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    asynchronous: bool,
) -> None:
    model_path = tmp_path / "model"
    write_mlx_model(model_path)
    generations = [
        '<tool_call>{"name":"search_repo","arguments":{"query":"agents"}}</tool_call>',
        "final answer",
    ]
    monkeypatch.setitem(
        sys.modules,
        "mlx_lm",
        SimpleNamespace(generate=lambda *_args, **_kwargs: generations.pop(0)),
    )
    tokenizer = FakeQwen3Tokenizer()
    factory = (
        create_qwen3_mlx_local_async_adapter
        if asynchronous
        else create_qwen3_mlx_local_adapter
    )
    adapter = factory(
        MLXLocalModelConfig(
            model_aliases=("qwen3",),
            model_path=model_path,
            expected_model_id=PINNED_QWEN3_MLX_MODEL_ID,
        ),
        model=object(),
        tokenizer=tokenizer,
        platform_system=lambda: "Darwin",
    )
    handler_calls: list[object] = []
    registry = InMemoryToolRegistry(
        [
            RegisteredTool(
                ToolDefinition.from_mapping(
                    {
                        "id": "search_repo",
                        "input_schema": {
                            "type": "object",
                            "properties": {"query": {"type": "string"}},
                            "required": ["query"],
                        },
                    }
                ),
                lambda arguments: (
                    handler_calls.append(arguments)
                    or ToolResult(
                        tool_id="search_repo",
                        success=True,
                        output={"raw": "secret raw"},
                        model_output={"summary": "agents found"},
                    )
                ),
            )
        ]
    )

    if asynchronous:
        result = asyncio.run(
            execute_workflow_async(
                workflow(),
                prompt="How?",
                tool_registry=registry,
                model_adapter=adapter,
            )
        )
    else:
        result = execute_workflow(
            workflow(),
            prompt="How?",
            tool_registry=registry,
            model_adapter=adapter,
        )

    assert result.final_result == "final answer"
    assert handler_calls == [{"query": "agents"}]
    assistant_call, tool_result = tokenizer.calls[1]["conversation"][-2:]
    assert assistant_call["role"] == "assistant"
    assert assistant_call["tool_calls"][0]["function"] == {
        "name": "search_repo",
        "arguments": '{"query":"agents"}',
    }
    assert tool_result["role"] == "tool"
    assert tool_result["name"] == "search_repo"
    assert tool_result["content"] == '{"summary": "agents found"}'


@pytest.mark.parametrize(
    "generated",
    [
        '<tool_call>{"name":"lookup","name":"other","arguments":{}}</tool_call>',
        '<tool_call>{"name":"lookup","arguments":{}}</tool_call><tool_call>{"name":"lookup","arguments":{}}</tool_call>',
    ],
)
def test_qwen3_codec_rejects_ambiguous_native_tool_envelopes(generated: str) -> None:
    with pytest.raises(ValueError):
        Qwen3MLXToolCodec(FakeQwen3Tokenizer()).decode(generated)


@pytest.mark.parametrize(
    "generated",
    [
        'prose <tool_call>{"name":"lookup","arguments":{}}</tool_call>',
        '<tool_call>{"name":"lookup","arguments":{}}</tool_call> trailing',
    ],
)
def test_qwen3_codec_uses_one_native_tool_envelope_when_prose_surrounds_it(
    generated: str,
) -> None:
    result = Qwen3MLXToolCodec(FakeQwen3Tokenizer()).decode(generated)
    assert result.tool_call is not None
    assert result.tool_call.name == "lookup"


def test_qwen3_helper_serializes_concurrent_generation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    model_path = tmp_path / "model"
    write_mlx_model(model_path)
    started = threading.Event()
    release = threading.Event()
    active = 0
    maximum = 0
    guard = threading.Lock()

    def generate(*_args: object, **_kwargs: object) -> str:
        nonlocal active, maximum
        with guard:
            active += 1
            maximum = max(maximum, active)
            started.set()
        release.wait(timeout=2)
        with guard:
            active -= 1
        return "done"

    monkeypatch.setitem(sys.modules, "mlx_lm", SimpleNamespace(generate=generate))
    adapter = create_qwen3_mlx_local_adapter(
        MLXLocalModelConfig(
            model_aliases=("qwen3",),
            model_path=model_path,
            expected_model_id=PINNED_QWEN3_MLX_MODEL_ID,
        ),
        model=object(),
        tokenizer=FakeQwen3Tokenizer(),
        platform_system=lambda: "Darwin",
    )
    responses: list[object] = []
    threads = [
        threading.Thread(
            target=lambda: responses.append(adapter.create_response(request()))
        )
        for _ in range(2)
    ]
    threads[0].start()
    assert started.wait(timeout=1)
    threads[1].start()
    release.set()
    for thread in threads:
        thread.join(timeout=2)
    assert len(responses) == 2
    assert maximum == 1
