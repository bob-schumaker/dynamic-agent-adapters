# LFM3 Family Profile Feasibility Matrix

Date: 2026-12-01. Evidence source: read-only ADP-M1 documentary inspection.
This matrix records initial candidate behavior and unresolved questions; it is
not runtime qualification or an availability declaration. Current ADP-M4
runtime evidence and selected candidates are recorded in
[`qualification.md`](qualification.md). All six profiles remain unavailable
pending their independent qualification and release decisions.

## Immutable profile evidence

| Profile | Approved operation and modalities | Pinned checkpoint | Initial M1 runtime candidate | Source-backed result shape | Disposition |
| --- | --- | --- | --- | --- | --- |
| [`LFM3-1.7B`](profile-feasibility/profiles/lfm3-1.7b.md) | Generation: text → text | `1da06bec6a819da10b54c67e5c90972b46d81871` | Transformers `5.26.0.dev0`, `b14a23de89c5278fa4ae80bc356e6820de3a11e0` | Generated continuation text; no typed decision or media output | Unresolved: runtime/dependency/platform fit, host object identity, license entitlement, and cooperative cancellation/cleanup evidence |
| [`LFM3-VL-2B`](profile-feasibility/profiles/lfm3-vl-2b.md) | Generation: text/image/video → text | `23387beda43c60310348e83e25f78f33c3140d3a` | Transformers `5.26.0.dev0`, `b14a23de89c5278fa4ae80bc356e6820de3a11e0` | Generated text; images use patch/grid tensors; video uses sampled frames and timestamps rounded to 0.1 seconds | Unresolved: runtime/media decoder fit, host association, timestamp preservation, media bounds, and cooperative cancellation/cleanup evidence |
| [`LFM3-Audio-2B`](profile-feasibility/profiles/lfm3-audio-2b.md) | Generation: text/audio → final text and/or audio | `2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1` | Transformers `5.20.2`, `18329f1065382e54db698e242cf98bd3f3e5a766` | Final text; standalone decoded audio is mono float at 24 kHz; bundled codec uses 12 codebooks | Unresolved: dependency/platform and codec fit, file/size limits, host association, and cancellation; source rejects custom `stopping_criteria` and `max_time` |
| [`LFM3-Omni-2B`](profile-feasibility/profiles/lfm3-omni-2b.md) | Generation: text/image/video/audio → final text and/or audio | `c01718a568e53ae936e6b5e1ff5ab2de7d7f388b` | Transformers `5.20.2`, `18329f1065382e54db698e242cf98bd3f3e5a766` | Final text and/or decoded mono 24 kHz audio; video timestamps derive from sampled frame indices | Unresolved: dependency/media/codec fit, unrestricted modality combinations and bounds, host association, and cancellation; source rejects custom `stopping_criteria` and `max_time` |
| [`d1-2B`](profile-feasibility/profiles/d1-2b.md) | Decision: text/JSON state, image/video → typed answers | `a6bce774e6dde338dcc3036ceb5d91f78bf4c19e` | Transformers `5.23.0`, `52b080b6416a7897e2af90febeb4dfad22b84d19` | `noul`, choice/multiple choice, ordinal score, text/date/number extraction, and spatial box outputs | Unresolved: host object/lazy-engine association, runtime fit, source-part mapping/offset units, calibration semantics, and sync-call cancellation/cleanup |
| [`d1-Omni-2B`](profile-feasibility/profiles/d1-omni-2b.md) | Decision: text/JSON state, image/audio → typed answers; video intentionally excluded | `51918b53052eacfd24062f99f13556c3c56fcf63` | Transformers `5.23.0`, `52b080b6416a7897e2af90febeb4dfad22b84d19` | Same d1 typed answer families; audio input has no returned audio interval/evidence type | Unresolved: host object/lazy-engine association, runtime fit, source-part mapping/offset units, calibration semantics, and sync-call cancellation/cleanup |

Each linked profile record contains the immutable checkpoint/runtime source
register, public API signatures, license scope, repository Python/platform
comparison, host-supplied object requirements, modality combinations, shapes,
limits, lifecycle facts, and per-unknown owner. SHA values pin source evidence;
they do not prove that the candidate runtime executes these checkpoints.

## DAR owner review and cross-profile blockers

The DAR maintainer reviewed all six profile records on 2026-12-01 and accepts
their operation/modality and typed-answer facts as inputs to DAR-M1 design.
The following remain blockers; none is resolved by static source inspection:

1. **Runtime convergence:** profile sources yield three candidate Transformers
   revisions (5.20.2, 5.23.0, and 5.26.0.dev0). No common dependency lock,
   processor compatibility matrix, wheel/platform set, or six-profile runtime
   has been established. Keep these as per-profile candidates; do not claim one
   compatible family runtime.
2. **Host material identity and license:** actual loaded model, tokenizer,
   processor, codec, calibration, executable-code, and runtime objects/digests
   plus their checkpoint association are host-owned and unverified. License
   acceptance/entitlement is also a host responsibility.
3. **Cancellation and resource lifecycle:** text/VL Transformers sources expose
   cooperative generation stopping, not forced interruption of an in-flight
   forward/kernel. Audio/Omni reject `stopping_criteria` and non-inert
   `max_time`; d1 exposes synchronous calls with no cancellation contract. The
   DAR contract bounds invocation inputs/outputs, signals cancellation, revokes
   invocation media access, suppresses late results, and cleans invocation-owned
   state. The host owns runtime memory/time enforcement and cooperative
   responsiveness; DAR does not promise forced interruption. Runtime evidence
   must establish that a profile meets the declared lifecycle for availability;
   documentary inspection alone does not qualify any profile.
4. **Media bounds and representation:** file/container coverage, decoded input
   byte/clip limits, worst-case tensors, generated output size/duration, and
   cleanup of partial media are not consistently specified by the sources.
   Use receiver-configured bounds and keep unproved combinations unavailable.
5. **d1 evidence mapping:** preserve separate probability, confidence, found,
   ordinal score, calibration, numeric interval, spatial-box and text-span
   meanings. Current source spans may be relative to rendered JSON/state and do
   not carry a stable DAR source-part identity. Video timestamps are formatted
   to tenths of seconds, and d1-Omni has no audio-evidence interval. These need
   explicit lossless mapping decisions or remain unsupported; do not infer a
   richer answer kind.
6. **Intentional d1-Omni scope:** the upstream checkpoint card describes video
   input, but the approved adapter target table declares text/JSON, image, and
   audio only. Video remains unsupported in this adapter profile unless the
   user approves a spec change.

The DAR review disposition is **accepted as discovery evidence; no runtime is
selected, no profile is available or qualified, and no six-profile support
claim is made**. D1.2 must settle generic material/cancellation boundaries and
typed answer representation. ADP-M2 must map each profile to that frozen design
and preserve the blockers above. Any change to approved modality scope or
acceptance behavior returns to spec reconciliation and user approval before
source work.

## Documentary validation

- Reviewed all six immutable checkpoint records and the exact candidate
  Transformers source revisions; each row remains explicitly unresolved.
- Confirmed that profile-specific unknowns have an assigned host/runtime,
  DAR, adapter, or license owner in the linked records.
- Confirmed the d1-Omni video exclusion matches the approved adapter target
  table despite the broader upstream card.
- No package install/import, model or processor execution, weight/media
  download, inference, test, qualification, or source implementation occurred.
