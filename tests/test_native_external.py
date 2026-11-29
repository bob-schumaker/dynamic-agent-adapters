from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from dynamic_agent_adapters.native_external import (
    create_apple_foundation_external_adapter,
    create_llama_cpp_external_adapter,
    create_mlx_async_external_adapter,
    create_mlx_external_adapter,
)
from dynamic_agent_runner.external_adapter import (
    ExternalAdapterValidationError,
    ExternalModelAdapterFacade,
    ExternalModelAdapterHealth,
)
from dynamic_agent_runner.local_models import (
    LlamaCppLocalModelAdapter,
    LlamaCppLocalModelConfig,
)
from dynamic_agent_runner.mlx_models import (
    AsyncMLXLocalModelAdapter,
    MLXLocalModelAdapter,
    MLXLocalModelConfig,
)
from dynamic_agent_runner.openai_client import ModelResponse, OpenAIModelRequest


def request(model: str) -> OpenAIModelRequest:
    return OpenAIModelRequest(model=model, messages=({"role": "user", "content": "hi"},))


class FakeApple:
    models = ("apple-test",)
    capabilities = {"structured_output": True}

    async def create_response(self, _request: OpenAIModelRequest) -> ModelResponse:
        return ModelResponse(content="apple")

    def health(self) -> ExternalModelAdapterHealth:
        return ExternalModelAdapterHealth("ready")


class FakeLlamaBackend:
    def create_chat_completion(self, **_kwargs: object) -> object:
        return {"choices": [{"message": {"content": "llama"}}]}


class FakeMLXBackend:
    def generate(self, _request: OpenAIModelRequest, **_kwargs: object) -> str:
        return "mlx"


def _mlx_adapters(
    tmp_path: Path,
) -> tuple[MLXLocalModelAdapter, AsyncMLXLocalModelAdapter]:
    model_path = tmp_path / "mlx-model"
    model_path.mkdir()
    for name in ("config.json", "tokenizer.model", "weights.npz"):
        (model_path / name).write_bytes(b"fixture")
    config = MLXLocalModelConfig(model_aliases=("mlx-test",), model_path=model_path)
    return (
        MLXLocalModelAdapter(
            config, backend=FakeMLXBackend(), platform_system=lambda: "Darwin"
        ),
        AsyncMLXLocalModelAdapter(
            config, backend=FakeMLXBackend(), platform_system=lambda: "Darwin"
        ),
    )


def test_apple_wrapper_runs_through_dar_facade() -> None:
    adapter = create_apple_foundation_external_adapter(FakeApple(), adapter_id="apple.test")
    result = asyncio.run(ExternalModelAdapterFacade(adapter).create_response_async(request("apple-test")))
    assert result.content == "apple"
    assert adapter.describe().execution_modes == frozenset({"async"})


def test_apple_wrapper_rejects_ambiguous_aliases() -> None:
    class MultiAlias(FakeApple):
        models = ("one", "two")

    with pytest.raises(ExternalAdapterValidationError):
        create_apple_foundation_external_adapter(MultiAlias(), adapter_id="apple.test")


def test_llama_wrapper_runs_sync_and_async_through_dar_facade(tmp_path: Path) -> None:
    path = tmp_path / "model.gguf"
    path.write_bytes(b"fake")
    native = LlamaCppLocalModelAdapter(
        LlamaCppLocalModelConfig(model_aliases=("llama-test",), model_path=path, allow_network=False),
        backend=FakeLlamaBackend(),
    )
    adapter = create_llama_cpp_external_adapter(native, adapter_id="llama.test")
    facade = ExternalModelAdapterFacade(adapter)
    assert facade.create_response(request("llama-test")).content == "llama"
    assert asyncio.run(facade.create_response_async(request("llama-test"))).content == "llama"


def test_llama_wrapper_rejects_ambiguous_aliases(tmp_path: Path) -> None:
    path = tmp_path / "model.gguf"
    path.write_bytes(b"fake")
    native = LlamaCppLocalModelAdapter(
        LlamaCppLocalModelConfig(model_aliases=("one", "two"), model_path=path),
        backend=FakeLlamaBackend(),
    )
    with pytest.raises(ExternalAdapterValidationError):
        create_llama_cpp_external_adapter(native, adapter_id="llama.test")


def test_mlx_wrappers_use_public_dar_metadata_and_health_helpers(
    tmp_path: Path,
) -> None:
    native, async_native = _mlx_adapters(tmp_path)
    sync_adapter = create_mlx_external_adapter(native, adapter_id="mlx.sync")
    async_adapter = create_mlx_async_external_adapter(
        async_native, adapter_id="mlx.async"
    )

    assert (
        ExternalModelAdapterFacade(sync_adapter)
        .create_response(request("mlx-test"))
        .content
        == "mlx"
    )
    assert (
        asyncio.run(
            ExternalModelAdapterFacade(async_adapter).create_response_async(
                request("mlx-test")
            )
        ).content
        == "mlx"
    )
    assert sync_adapter.describe().model_alias == "mlx-test"
    assert sync_adapter.health() == ExternalModelAdapterHealth("ready")
    assert async_adapter.describe().execution_modes == frozenset({"async"})
