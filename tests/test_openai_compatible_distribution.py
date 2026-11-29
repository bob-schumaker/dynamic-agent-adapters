"""Exercise the adapter distribution through DAR's released external seam."""

from __future__ import annotations

import asyncio
from importlib import import_module

import pytest

from dynamic_agent_runner.external_adapter import ExternalModelAdapterFacade
from dynamic_agent_runner.openai_client import ModelResponse, OpenAIModelRequest


class FakeTransport:
    def __init__(self) -> None:
        self.requests: list[OpenAIModelRequest] = []

    def list_models(self, *, timeout_seconds: float) -> tuple[str, ...]:
        assert timeout_seconds == 30.0
        return ("service-model",)

    def create_response(
        self, request: OpenAIModelRequest, **_: object
    ) -> ModelResponse:
        self.requests.append(request)
        return ModelResponse(content="adapter response")


class FakeAsyncTransport:
    def __init__(self) -> None:
        self.requests: list[OpenAIModelRequest] = []

    async def create_response(
        self, request: OpenAIModelRequest, **_: object
    ) -> ModelResponse:
        self.requests.append(request)
        return ModelResponse(content="adapter response")


@pytest.mark.parametrize("mode", ["sync", "async"])
def test_distribution_factory_invokes_released_dar_facade(mode: str) -> None:
    adapter_module = import_module("dynamic_agent_adapters.openai_compatible_external")
    config = adapter_module.OpenAICompatibleExternalConfig(
        adapter_id="external.distribution-test",
        base_url="http://127.0.0.1:8080/v1",
        model_alias="test-alias",
        service_model_id="service-model",
        canonical_model_id="provider/service-model",
    )
    request = OpenAIModelRequest(
        model="test-alias",
        messages=({"role": "user", "content": "hello"},),
    )
    health_transport = FakeTransport()
    if mode == "sync":
        transport = health_transport
        adapter = adapter_module.create_openai_compatible_external_adapter(
            config, transport=transport
        )
        response = ExternalModelAdapterFacade(adapter).create_response(request)
    else:
        transport = FakeAsyncTransport()
        adapter = adapter_module.create_async_openai_compatible_external_adapter(
            config, transport=transport, health_transport=health_transport
        )
        response = asyncio.run(
            ExternalModelAdapterFacade(adapter).create_response_async(request)
        )
    assert response.content == "adapter response"
    assert len(transport.requests) == 1
    assert transport.requests[0].model == "service-model"
    assert transport.requests[0].messages == request.messages
