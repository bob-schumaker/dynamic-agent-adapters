"""External protocol wrappers for public DAR native model adapters."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from dynamic_agent_runner.apple_foundation_models import (
    AppleFoundationModelAsyncAdapter,
    AppleFoundationModelConfig,
    preflight_apple_foundation_models,
)
from dynamic_agent_runner.errors import ModelExecutionError
from dynamic_agent_runner.external_adapter import (
    AsyncNativeExternalAdapter,
    ExternalAdapterValidationError,
    ExternalModelAdapterHealth,
    NativeExternalAdapter,
    build_external_adapter_descriptor,
    validate_external_adapter_timeout,
)
from dynamic_agent_runner.local_models import (
    LlamaCppLocalModelAdapter,
    LlamaCppLocalModelConfig,
    llama_cpp_configuration_fingerprint,
)
from dynamic_agent_runner.mlx_models import (
    AsyncMLXLocalModelAdapter,
    MLXLocalModelAdapter,
)


def create_mlx_external_adapter(
    native_adapter: MLXLocalModelAdapter,
    *,
    adapter_id: str,
    health_timeout_seconds: float = 30.0,
) -> NativeExternalAdapter:
    """Project one public DAR MLX adapter using DAR's public metadata seam."""

    from dynamic_agent_runner.mlx_models import (
        describe_mlx_external_adapter,
        probe_mlx_external_adapter,
    )

    metadata = describe_mlx_external_adapter(native_adapter)
    descriptor = build_external_adapter_descriptor(
        adapter_id=adapter_id,
        provider_id="mlx",
        model_alias=metadata.model_alias,
        canonical_model_id=metadata.canonical_model_id,
        execution_modes=frozenset({"sync"}),
        capabilities=metadata.capabilities,
        response_formats=metadata.response_formats,
    )
    return NativeExternalAdapter(
        native_adapter,
        descriptor,
        health_probe=lambda: probe_mlx_external_adapter(native_adapter),
        health_timeout_seconds=validate_external_adapter_timeout(
            health_timeout_seconds
        ),
    )


def create_mlx_async_external_adapter(
    native_adapter: AsyncMLXLocalModelAdapter,
    *,
    adapter_id: str,
    health_timeout_seconds: float = 30.0,
) -> AsyncNativeExternalAdapter:
    """Project one public DAR async MLX adapter using DAR's public metadata seam."""

    from dynamic_agent_runner.mlx_models import (
        describe_mlx_external_adapter,
        probe_mlx_external_adapter,
    )

    metadata = describe_mlx_external_adapter(native_adapter)
    descriptor = build_external_adapter_descriptor(
        adapter_id=adapter_id,
        provider_id="mlx",
        model_alias=metadata.model_alias,
        canonical_model_id=metadata.canonical_model_id,
        execution_modes=frozenset({"async"}),
        capabilities=metadata.capabilities,
        response_formats=metadata.response_formats,
    )
    return AsyncNativeExternalAdapter(
        native_adapter,
        descriptor,
        health_probe=lambda: probe_mlx_external_adapter(native_adapter),
        health_timeout_seconds=validate_external_adapter_timeout(
            health_timeout_seconds
        ),
    )


def create_apple_foundation_external_adapter(
    native_adapter: AppleFoundationModelAsyncAdapter,
    *,
    adapter_id: str,
    health_timeout_seconds: float = 30.0,
) -> AsyncNativeExternalAdapter:
    aliases = tuple(getattr(native_adapter, "models", ()))
    if len(aliases) != 1:
        raise ExternalAdapterValidationError(
            "Apple external adapter requires exactly one model alias"
        )
    bound_client = getattr(native_adapter, "__dict__", {}).get("_client")
    config = getattr(getattr(bound_client, "responses", None), "_config", None)
    native_capabilities = getattr(native_adapter, "capabilities", {})
    structured = bool(native_capabilities.get("structured_output", True))
    identity = {
        "alias": aliases[0],
        "provider": "apple-foundation-models",
        "sdk_profile": "system-model",
        "capability_profile": {"structured_output": structured},
    }
    canonical_model_id = "apple/" + hashlib.sha256(
        json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    capabilities = {"text_generation"} | ({"structured_output"} if structured else set())
    descriptor = build_external_adapter_descriptor(
        adapter_id=adapter_id,
        provider_id="apple-foundation-models",
        model_alias=aliases[0],
        canonical_model_id=canonical_model_id,
        execution_modes=frozenset({"async"}),
        capabilities=frozenset(capabilities),
        response_formats=frozenset({"text", "json_schema"} if structured else {"text"}),
    )

    def health() -> ExternalModelAdapterHealth:
        if callable(getattr(native_adapter, "health", None)):
            return native_adapter.health()
        try:
            preflight_apple_foundation_models(
                config or AppleFoundationModelConfig(model_aliases=aliases)
            )
            return ExternalModelAdapterHealth("ready")
        except ModelExecutionError:
            return ExternalModelAdapterHealth("unavailable", "native_unavailable")
        except Exception:
            return ExternalModelAdapterHealth("failed", "native_health_failed")

    return AsyncNativeExternalAdapter(
        native_adapter,
        descriptor,
        health_probe=health,
        health_timeout_seconds=validate_external_adapter_timeout(health_timeout_seconds),
    )


def create_llama_cpp_external_adapter(
    native_adapter: LlamaCppLocalModelAdapter,
    *,
    adapter_id: str,
    health_timeout_seconds: float = 30.0,
) -> NativeExternalAdapter:
    aliases = tuple(getattr(native_adapter, "models", ()))
    if len(aliases) != 1:
        raise ExternalAdapterValidationError(
            "llama.cpp external adapter requires exactly one model alias"
        )
    config = getattr(native_adapter, "_config", None)
    if not isinstance(config, LlamaCppLocalModelConfig):
        raise ExternalAdapterValidationError("llama.cpp adapter configuration is unavailable")
    resolved_path = getattr(native_adapter, "_resolved_model_path", None)
    material_identity = getattr(resolved_path, "as_posix", lambda: str(config.model_path))()
    canonical_model_id = "llama.cpp/" + hashlib.sha256(
        json.dumps(
            {
                "material": material_identity,
                "sha256": config.expected_model_sha256,
                "configuration": llama_cpp_configuration_fingerprint(config),
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode()
    ).hexdigest()
    capabilities = {"text_generation", "structured_output"}
    if (config.model_kwargs or {}).get("chat_format") == "chatml-function-calling":
        capabilities.add("tool_calling")
    descriptor = build_external_adapter_descriptor(
        adapter_id=adapter_id,
        provider_id="llama.cpp",
        model_alias=aliases[0],
        canonical_model_id=canonical_model_id,
        execution_modes=frozenset({"sync"}),
        capabilities=frozenset(capabilities),
        response_formats=frozenset({"text", "json_schema"}),
    )

    def health() -> ExternalModelAdapterHealth:
        if callable(getattr(native_adapter, "health", None)):
            return native_adapter.health()
        path = getattr(native_adapter, "_resolved_model_path", None) or config.model_path
        if not isinstance(path, Path) or not path.exists():
            return ExternalModelAdapterHealth("unavailable", "material_unavailable")
        if getattr(native_adapter, "_backend", None) is None:
            return ExternalModelAdapterHealth("unavailable", "runtime_unavailable")
        return ExternalModelAdapterHealth("ready")

    return NativeExternalAdapter(
        native_adapter,
        descriptor,
        health_probe=health,
        health_timeout_seconds=validate_external_adapter_timeout(health_timeout_seconds),
    )
