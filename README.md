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

The default scaffold check requires the committed `poetry.lock`, as CI does.
Runner is resolved from the immutable GitHub revision recorded in
`pyproject.toml` and `poetry.lock`.

Author documentation in `docs/files/`. The docs build regenerates
`docs/source/*.rst` with Python's standard library and builds HTML with the
declared Sphinx dependency.

## Compatibility and releases

Version 0.1.0 pins DAR commit
`f4a1836c3665e6bd487c01b29c9e7713d2c4621d` (package version 0.1.21). That
revision provides the generation and typed-decision contracts consumed by the
LFM3 family adapter. CI builds and tests against the same pinned revision.

Adapter-specific optional dependencies and supported runtime versions are
documented with each adapter. Ordinary tests use fake model/provider boundaries.

This package follows semantic versioning. Public import moves are documented in
the [migration guide](MIGRATION.md). T014 removed the former entry points from
DAR after destination acceptance. Update the Git revision and lock together
when changing the runner source.

CI checks out the same immutable DAR revision declared in the package metadata,
builds its wheel, and runs the adapter suite against that distribution. The
wheel metadata carries the direct GitHub dependency. To attach a release wheel,
push a `v<version>` tag matching `pyproject.toml` after the CI matrix passes.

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
MLX wrappers use the public metadata and health helpers from the pinned DAR
source revision.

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

## LFM3 family adapter

`dynamic_agent_adapters.lfm3` exposes six exact LFM3 profile declarations,
generation and decision adapters, and a pure d1 typed-answer mapper. The
profiles record pinned checkpoint revisions and explicit capability variants.
All six remain unavailable: host runtime, processor/codec identity, cooperative
cancellation, and runtime limits have not passed ADP-M4 qualification. Calls
for unavailable generation profiles fail before inspecting the supplied
runtime. The base package imports no Transformers, MLX, or model weights.

The [LFM3 compatibility matrix](specs/lfm3-family-adapter/compatibility-matrix.md)
records fake-backed contract coverage and unresolved qualification evidence.
The host owns the in-process model runtime and time/working-set enforcement;
DAR signals cooperative cancellation, revokes invocation media access,
suppresses late results, validates outputs, and cleans DAR-owned invocation
state. No forced interruption or runtime memory reclamation is promised.
