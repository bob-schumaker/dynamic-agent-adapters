Dynamic Agent Adapters
======================

Reusable model and provider integrations use Dynamic Agent Runner's public
adapter contracts. DAR remains responsible for execution policy, material
verification, generation limits, and host lifecycle.

Compatibility
-------------

Package version 0.1.0 declares DAR >=0.1.29,<0.2.0 and Python >=3.13,
<3.14.1 or >3.14.1,<3.15. Checked DAR tags through 0.1.29 lack some adapter
contract modules, so this is not yet a verified released-version range. CI
uses a wheel built from active DAR source; declared-index install verification
waits for a compatible DAR artifact. Tests use fake model and provider
boundaries.
See the repository's ``MIGRATION.md`` for import moves and the release boundary.

Development
-----------

Run the standard install, build, pytest, Ruff, and documentation commands
documented in the repository README. Author documentation in ``docs/files/``;
``make -C docs html`` regenerates the Sphinx input before building HTML.

OpenAI-compatible external adapter
-----------------------------------

Install the adapter package beside a supported DAR version. Use
``OpenAICompatibleExternalConfig`` and
``create_openai_compatible_external_adapter`` from the
``dynamic_agent_adapters`` package, then pass the adapter through DAR's public
model-adapter facade. The caller owns endpoint startup and shutdown; adapter
health requires the exact configured service model.

The package README contains the full composition example. The adapter does not
provide dynamic model discovery, service lifecycle, streaming, or embeddings.

Decision adapters
-----------------

Typed decision adapters are available under
``dynamic_agent_adapters.decision_adapters`` for Jev-Style, Julia 1, Kev,
Laya-MLX, LiteLLM, and Von. They implement DAR's decision request/result
contracts. The host remains responsible for selection, material verification,
model loading, approval, and execution limits.

Native external wrappers
------------------------

The adapter package provides external protocol wrappers for host-created Apple
Foundation Models, llama.cpp, and sync/async MLX adapters. The MLX wrappers use
DAR's public metadata and health helpers. Those helpers are present in current
DAR source but are not verified in the checked release tags. DAR continues to
own native runtime execution and local material policy.

Qwen3 MLX adapter
-----------------

Install the optional ``mlx`` extra to use the Qwen3 MLX codec. It provides
``create_qwen3_mlx_local_adapter`` and an async variant for a caller-loaded
model/tokenizer pair with the pinned model identity. DAR retains generic model
execution and tool policy.

The manual model-interface matrix is an explicit opt-in at
``scripts/run_live_model_interface_matrix.py``. Automated tests use fake model
components and do not load MLX or make network calls.
