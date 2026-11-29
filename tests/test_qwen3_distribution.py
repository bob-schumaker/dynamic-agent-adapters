from __future__ import annotations

from importlib.metadata import requires

import dynamic_agent_adapters


def test_qwen3_factories_are_exported_by_the_adapter_package() -> None:
    assert callable(dynamic_agent_adapters.create_qwen3_mlx_local_adapter)
    assert callable(dynamic_agent_adapters.create_qwen3_mlx_local_async_adapter)
    assert dynamic_agent_adapters.PINNED_QWEN3_MLX_MODEL_ID


def test_mlx_runtime_is_an_optional_platform_scoped_extra() -> None:
    requirements = [
        requirement.lower().replace('"', "'").replace("(", "").replace(")", "")
        for requirement in (requires("dynamic-agent-adapters") or [])
    ]

    assert any(
        requirement.startswith("mlx-lm")
        and "extra == 'mlx'" in requirement
        and "sys_platform == 'darwin'" in requirement
        for requirement in requirements
    )
