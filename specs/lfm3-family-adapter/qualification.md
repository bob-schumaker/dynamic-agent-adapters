# LFM3 Runtime Qualification Record

## Status

- ADP-M4 was approved by the user on 2026-12-01.
- The user confirmed LFM Open License acceptance and explicitly authorized
  downloading the six exact pinned snapshots into the Hugging Face cache.
- Qualification has not started: the snapshots are absent and available disk
  space is below the required download size.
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
- The host platform supports PyTorch's documented MPS prerequisites. PyTorch
  2.15.0 was installed into isolated `/private/tmp/adp-m4-torch-2.15` using
  Python 3.13.18; the repository environment and dependency files were not
  changed.
- No `HF_HOME`, `HF_HUB_CACHE`, `HUGGINGFACE_HUB_CACHE`, or
  `TRANSFORMERS_CACHE` override is configured. The default Hugging Face Hub
  cache contains none of the six `LiquidAI` profile directories. No matching
  LFM3 directories were found under the Personal or Repos workspace roots.
- `system_profiler` reports 36 GB unified memory. Model fit and sustained
  memory pressure remain untested.

The cache preflight only enumerated package metadata, environment variables,
and cache directory names. The later MPS check imported PyTorch but did not
import Transformers/MLX, inspect checkpoint contents, or execute checkpoint
code. PyTorch's current MPS documentation requires an MPS-enabled Apple
device and macOS 15 or later; this host meets those platform prerequisites
([MPS backend](https://docs.pytorch.org/docs/stable/notes/mps.html),
[macOS installation](https://docs.pytorch.org/get-started/)).

The isolated Torch check reported `mps_built=True`, `mps_available=False` and
failed to allocate an MPS tensor inside the sandbox. Repeating the same check
outside the sandbox reported `mps_available=True`; a 4×4 MPS matrix
multiplication completed with result sum 64. This confirms host GPU access, not
LFM3 compatibility or model qualification. The isolated smoke environment does
not include NumPy and is not a profile dependency lock.

On 2026-12-01 the user confirmed the license was accepted and authorized
host-side downloads of the six exact pinned revisions into the Hugging Face
cache. `hf download --dry-run` resolved all six commit pins and reported an
aggregate payload of approximately 24 GB. The default cache has none of the
six model directories; the data volume has only 10 GiB free and there is no
alternate mounted volume. No model download was started. Resume only when the
cache volume has enough free space for the complete payload plus operating
headroom. Do not remove other cached models or user files without explicit
approval for the specific cleanup operation.

## Candidate runtime package preflight — 2026-12-01

Using only the isolated `/private/tmp/adp-m4-torch-2.15` environment, the
candidate Transformers distributions `5.20.2`, `5.23.0`, and the exact
`5.26.0.dev0` source revision `b14a23de89c5278fa4ae80bc356e6820de3a11e0`
were installed in turn. Each imported with PyTorch `2.15.0`; `AutoModel` and
`AutoProcessor` imported, and a 4×4 MPS matrix multiplication completed with
result sum 64 outside the sandbox. The development candidate was installed
from its pinned Git commit. No repository dependency files were changed.

This checks candidate package installation/import and host MPS access only. It
does not qualify any checkpoint, model class, processor, media decoder, codec,
model fit, dependency lock, cancellation, cleanup, or publication behavior.
The pinned candidate versions remain candidates pending per-profile execution
against the admitted exact local materials.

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

1. The six exact pinned snapshots must be present in the configured local
   cache. The user authorized host-side downloads for these pins; the adapter
   itself does not download, resolve, or fall back to remote materials.
2. The host/license owner confirms acceptance and entitlement under the
   applicable LFM Open License; the user confirmed license acceptance on
   2026-12-01.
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
