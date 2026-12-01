# Migration guide

## Install with DAR

Adapter 0.1.x currently declares Dynamic Agent Runner
`>=0.1.29,<0.2.0` on Python 3.13 and 3.14. That range is not verified against
a released DAR artifact: checked tags through 0.1.29 lack some required
contract modules. During development, validate with the sibling wheels built
from the current DAR and adapter sources. A released install command belongs
here after the compatible DAR package and declared-index checks are complete.

Optional provider dependencies remain opt-in. For Qwen3 MLX, install
`dynamic-agent-adapters[mlx]` on a supported Apple Silicon environment.

## Move imports

For consumers moving off the legacy DAR paths, change imports as follows:

| Previous import | Adapter import |
| --- | --- |
| `dynamic_agent_runner.openai_compatible_external` | `dynamic_agent_adapters.openai_compatible_external` |
| OpenAI-compatible root exports | `dynamic_agent_adapters` |
| `dynamic_agent_runner.workflow_host.<name>_decision_adapter` | `dynamic_agent_adapters.decision_adapters.<name>_decision_adapter` |
| `dynamic_agent_runner.create_apple_foundation_external_adapter`, `create_llama_cpp_external_adapter`, and MLX external factories | `dynamic_agent_adapters.native_external` |
| Qwen3 MLX codec and factories | `dynamic_agent_adapters` |

The decision adapter module names are `jevstyle`, `julia1`, `kev`, `laya_mlx`,
`litellm`, and `von`. See the package README for usage examples.

DAR continues to own generic execution protocols, host policy, verified model
materials, approvals, and lifecycle controls. Pass adapter instances through
DAR's public execution facade; do not depend on private DAR runtime modules.

## Release boundary

This is a versioned import move. T014 removed the former adapter modules and
exports from current DAR source after the repository-split acceptance and
destination checks passed. Historical DAR releases may still contain the old
paths; use only a DAR release verified against the adapter's declared
contracts. There is no adapter-to-DAR compatibility shim.

Qwen3 tests use fake model components. The manual model-interface matrix is
opt-in; this guide does not claim live model qualification.
