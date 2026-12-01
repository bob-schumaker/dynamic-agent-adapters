# Dynamic Agent Adapters

Source repository: [bob-schumaker/dynamic-agent-adapters](https://github.com/bob-schumaker/dynamic-agent-adapters).

Model and provider adapters built on Dynamic Agent Runner's public contracts.
DAR owns execution policy, material verification, limits, and lifecycle controls.

## Development

Use Python `>=3.13,<3.14.1 || >3.14.1,<3.15` and Poetry 2.5.2.

```sh
poetry install --with dev --with docs
poetry build
poetry run pytest -q
poetry run ruff check src tests
make -C docs html
poetry run python scripts/check_repo_scaffold.py
```

The default scaffold check requires `poetry.lock`, as CI does. In an
unpublished local staging checkout before dependencies resolve from configured
indexes, run `poetry run python scripts/check_repo_scaffold.py --staging`.

Author documentation in `docs/files/`. The docs build regenerates
`docs/source/*.rst` with Python's standard library and builds HTML with the
declared Sphinx dependency.

## Compatibility and releases

Version 0.1.0 declares DAR `>=0.1.29,<0.2.0`, but the lower bound is not
verified against a released artifact. Checked DAR tags through 0.1.29 lack
some current adapter contract modules. CI builds and tests against a wheel from
the active DAR `develop` source; that is development integration evidence, not
a released-version compatibility claim. Use local wheels until the compatible
DAR release and clean install are available.

Adapter-specific optional dependencies and supported runtime versions are
documented with each adapter. Ordinary tests use fake model/provider boundaries.

This package follows semantic versioning. Public import moves are documented in
the [migration guide](MIGRATION.md). T014 removed the former entry points from
current DAR source after destination acceptance; use a DAR release within the
supported range for installed-package compatibility.

CI builds a DAR validation wheel from its active `develop` source, installs it
beside the adapter wheel, and runs the suite against those distributions. This
is development-branch evidence, not a released-version compatibility claim;
declared-index verification waits for the compatible DAR artifact under
T005b-index. Package metadata retains the DAR version range. To attach a
release wheel, push a `v<version>` tag matching `pyproject.toml` after the CI
matrix passes.

## OpenAI-compatible external adapter

Install this distribution beside a compatible DAR release, then compose the
adapter through DAR's public external adapter facade. The caller owns the
service lifecycle and endpoint. Configuration identifies one service model;
health checks require that exact identity. Credentials are supplied explicitly
when the endpoint requires them.

```python
from dynamic_agent_adapters import (
    OpenAICompatibleExternalConfig,
    create_openai_compatible_external_adapter,
)
from dynamic_agent_runner import run_agent_workflow

adapter = create_openai_compatible_external_adapter(
    OpenAICompatibleExternalConfig(
        adapter_id="ollama.workstation",
        base_url="http://127.0.0.1:11434/v1",
        model_alias="local-model",
        service_model_id="qwen3:8b",
        canonical_model_id="ollama/qwen3:8b",
    )
)

result = run_agent_workflow(
    package_directory="path/to/agent-package",
    prompt="Run the workflow for this request.",
    model_adapter=adapter,
)
```

The adapter supports synchronous and asynchronous fakeable transports. It does
not start services, discover models from arbitrary repositories, or handle
streaming, embeddings, or provider-family certification. DAR remains responsible
for execution policy, material verification, approvals, and lifecycle controls.

## Decision adapters

Typed decision adapters are importable from
`dynamic_agent_adapters.decision_adapters`. The supported modules cover
Jev-Style, Julia 1, Kev, Laya-MLX, LiteLLM, and Von. Each maps DAR's public
`DecisionModelRequest`/`DecisionModelResult` contracts to one provider or
already host-loaded engine. Host selection, model material verification,
loading, approval, and execution limits remain DAR/host responsibilities.

For example, import `Julia1DecisionAdapter` from
`dynamic_agent_adapters.decision_adapters.julia1_decision_adapter`. Runtime
dependencies for each backend are optional and are documented with the adapter
release compatibility matrix.

## Native external wrappers

`create_apple_foundation_external_adapter`,
`create_llama_cpp_external_adapter`, `create_mlx_external_adapter`, and
`create_mlx_async_external_adapter` in `dynamic_agent_adapters.native_external`
wrap host-created native adapters through DAR's external-adapter facade. The
MLX wrappers use DAR's public metadata and health helpers and require DAR
`>=0.1.29,<0.2.0`; those helpers are present in current DAR source but are not
verified in the checked release tags. The declared-index compatibility floor
remains open under the repository-split packaging gate.

## Qwen3 MLX tool codec

The optional `mlx` extra installs `mlx-lm` for callers using the opt-in Qwen3
MLX adapter. Install `dynamic-agent-adapters[mlx]`, then import
`create_qwen3_mlx_local_adapter` or its async variant from
`dynamic_agent_adapters`. The helper requires the caller-loaded model and
tokenizer plus the pinned model identity in `MLXLocalModelConfig`; DAR retains
tool validation, dispatch, approval, and continuation behavior.

The deterministic tests use fake tokenizers and generation functions. The
manual compatibility matrix in `scripts/run_live_model_interface_matrix.py`
remains opt-in and requires `DAR_RUN_LIVE_MODEL_INTERFACE_MATRIX=1`; no live
model qualification ran as part of the repository split.
