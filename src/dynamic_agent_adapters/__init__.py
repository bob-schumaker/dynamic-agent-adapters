"""Model and provider adapters built on Dynamic Agent Runner contracts."""

from dynamic_agent_adapters.openai_compatible_external import (
    AsyncOpenAICompatibleExternalAdapter,
    OpenAICompatibleAsyncTransport,
    OpenAICompatibleExternalAdapter,
    OpenAICompatibleExternalConfig,
    OpenAICompatibleSyncTransport,
    create_async_openai_compatible_external_adapter,
    create_openai_compatible_external_adapter,
    validate_external_base_url,
)
from dynamic_agent_adapters.native_external import (
    create_apple_foundation_external_adapter,
    create_llama_cpp_external_adapter,
    create_mlx_async_external_adapter,
    create_mlx_external_adapter,
)
from dynamic_agent_adapters.lfm3 import (
    LFM3DecisionAdapter,
    LFM3GenerationAdapter,
    LFM3_PROFILES,
    LFM3Profile,
    LFM3ProfileUnavailableError,
    get_lfm3_profile,
    map_d1_answers,
    match_generation_variant,
    require_available_profile,
)
from dynamic_agent_adapters.qwen3_mlx_tools import (
    PINNED_QWEN3_MLX_MODEL_ID,
    Qwen3MLXBackend,
    Qwen3MLXToolCodec,
    create_qwen3_mlx_local_adapter,
    create_qwen3_mlx_local_async_adapter,
)

__all__ = [
    "AsyncOpenAICompatibleExternalAdapter",
    "OpenAICompatibleAsyncTransport",
    "OpenAICompatibleExternalAdapter",
    "OpenAICompatibleExternalConfig",
    "OpenAICompatibleSyncTransport",
    "PINNED_QWEN3_MLX_MODEL_ID",
    "LFM3GenerationAdapter",
    "LFM3DecisionAdapter",
    "LFM3_PROFILES",
    "LFM3Profile",
    "LFM3ProfileUnavailableError",
    "Qwen3MLXBackend",
    "Qwen3MLXToolCodec",
    "create_async_openai_compatible_external_adapter",
    "create_apple_foundation_external_adapter",
    "create_llama_cpp_external_adapter",
    "create_mlx_async_external_adapter",
    "create_mlx_external_adapter",
    "create_openai_compatible_external_adapter",
    "create_qwen3_mlx_local_adapter",
    "create_qwen3_mlx_local_async_adapter",
    "get_lfm3_profile",
    "map_d1_answers",
    "match_generation_variant",
    "require_available_profile",
    "validate_external_base_url",
]
