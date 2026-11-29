# Qwen3 adapter source history

The Qwen3 codec, compatibility matrix support, and adapter-owned spec history
are preserved in the `history/qwen3` branch of this repository. The branch was
created by path-filtering a disposable clone of the pinned DAR history; the
adapter repository's existing `main` history was not rewritten. No remote was
configured.

- Source: DAR `develop` history at `d4fbc35471bdc8c3ddba78886bdbc41cf4a28b23`.
- Filter tool: `git-filter-repo` `a40bce548d2c`.
- Filtered source paths: `src/dynamic_agent_runner/qwen3_mlx_tools.py`,
  `scripts/run_live_model_interface_matrix.py`,
  `tests/test_model_interface_matrix.py`, `tests/model_interface_matrix.py`,
  and `specs/mlx-local-model-tool-use/`.
- Path mapping: `src/dynamic_agent_runner/` became
  `src/dynamic_agent_adapters/`; script/test/spec paths retained their names.
- Filtered history reference: `history/qwen3`.

Representative preserved implementation history on that reference:

| Filtered commit | Date | Subject |
| --- | --- | --- |
| `f5ab230` | 2026-08-30 | `feat(mlx): add pinned Qwen3 tool codec helper` |
| `da6646e` | 2026-08-30 | `feat(mlx): cover Qwen3 codec in parity matrix` |
| `eb72ba0` | 2026-09-11 | `feat(mlx): bound Qwen competency runs` |
| `47816e2` | 2026-08-30 | `feat(matrix): add gated live interface runner` |
| `77d3495` | 2026-08-30 | `fix(model-interface): stabilize live adapter coverage` |

`git log history/qwen3 -- src/dynamic_agent_adapters/qwen3_mlx_tools.py`,
`git blame history/qwen3 -- src/dynamic_agent_adapters/qwen3_mlx_tools.py`, and
`git log history/qwen3 -- specs/mlx-local-model-tool-use/spec.md` were checked.
The blame attributes the initial codec to Bob Schumaker on 2026-08-30.

The moved Qwen3 test cases originated in mixed `tests/test_mlx_models.py` and
`tests/test_executor.py` files. Those files remain DAR-owned for generic tests;
case-level history is therefore an exception to path filtering and can be
queried from the DAR source history. No whole mixed DAR test module was copied.

Destination verification used the installed adapter wheel and fake model
backends. The manual MLX matrix runner's `--help` was checked; no live model
qualification was run.
