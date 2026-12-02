# LFM3 Runtime Qualification Record

## Status

- ADP-M4 was approved by the user on 2026-12-01.
- Qualification has not started: required local checkpoint material is absent
  and host acceptance of the LFM Open License has not been confirmed.
- No checkpoint was downloaded or loaded, no model code was executed, and no
  profile availability was changed.
- All six profiles remain unavailable. AC-005 and AC-007 are not satisfied.

## Host preflight — 2026-12-01

- Adapter source revision: `127fe687c0e2cb57d588f5f168894aa2b90f323a`.
- Host: macOS 27.2.1, Apple M3 Pro, 14-core GPU, Metal supported, 36 GB
  unified memory.
- Adapter Poetry interpreter: Python 3.13.18, arm64.
- Runtime packages in that environment: Torch, Transformers, MLX, mlx-lm,
  and Liquid Audio are not installed. DAR 0.1.21 is installed at the adapter's
  pinned candidate revision.
- No `HF_HOME`, `HF_HUB_CACHE`, `HUGGINGFACE_HUB_CACHE`, or
  `TRANSFORMERS_CACHE` override is configured. The default Hugging Face Hub
  cache contains none of the six `LiquidAI` profile directories. No matching
  LFM3 directories were found under the Personal or Repos workspace roots.
- `system_profiler` reports 36 GB unified memory. Model fit and sustained
  memory pressure remain untested.

This preflight only enumerated package metadata, environment variables, and
cache directory names. It did not import optional runtimes or inspect model
contents. PyTorch's current MPS documentation requires an MPS-enabled Apple
device and macOS 15 or later; this host meets those documented platform
prerequisites, but no PyTorch installation is present to verify backend
availability ([MPS backend](https://docs.pytorch.org/docs/stable/notes/mps.html),
[macOS installation](https://docs.pytorch.org/get-started/)).

## Per-profile qualification status

| Profile | Pinned checkpoint revision | Runtime candidate | Local material | Qualification |
| --- | --- | --- | --- | --- |
| `lfm3-1.7b` | `1da06bec6a819da10b54c67e5c90972b46d81871` | Transformers `5.26.0.dev0` | Not found | Not started |
| `lfm3-vl-2b` | `23387beda43c60310348e83e25f78f33c3140d3a` | Transformers `5.26.0.dev0` | Not found | Not started |
| `lfm3-audio-2b` | `2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1` | Transformers `5.20.2` | Not found | Not started |
| `lfm3-omni-2b` | `c01718a568e53ae936e6b5e1ff5ab2de7d7f388b` | Transformers `5.20.2` | Not found | Not started |
| `d1-2b` | `a6bce774e6dde338dcc3036ceb5d91f78bf4c19e` | Transformers `5.23.0` | Not found | Not started |
| `d1-omni-2b` | `51918b53052eacfd24062f99f13556c3c56fcf63` | Transformers `5.23.0` | Not found | Not started |

## Entry prerequisites

1. Provide locally available snapshots for the exact six pinned revisions, or
   an explicitly configured local cache containing those snapshots. ADP-M4 does
   not download or acquire materials.
2. The host/license owner confirms the applicable LFM Open License terms have
   been accepted and the host is entitled to perform local qualification.
3. Record host memory, processor/codec identities, executable code revisions,
   platform/runtime versions, and reproducible dependency locks before model
   invocation.
4. Run each profile's source-backed synthetic modality cases and record the
   observed normalized outputs, bounds, cooperative cancellation behavior,
   cleanup/publication behavior, errors, and failures. Audio and omni require
   final audio-output evidence; d1 profiles require typed-result and calibration
   evidence.
5. Change no profile to available unless its independent qualification passes
   and the release decision is recorded.

The exact opt-in command remains undetermined until the admitted local material
and host binding are identified. Never use a remote-loading path as a fallback.
