# LFM3 Family Adapter Discovery and Design Tasks

## Status and authority

- State: ADP-M1 complete; ADP-M2 unblocked by the available DAR D1.2 design freeze.
- Mode: guided. T1.1–T1.7 and T2.1–T2.3 are complete; implementation remains gated.
- Source: [approved specification](spec.md) and [coordinated plan](plan.md).
- The user confirmed DAR AC-008 and approved both coordinated plans on
  2026-12-01, then approved this discovery/design task list. The approval does
  not authorize source implementation.
- Scope: ADP-M1 read-only feasibility, followed by provisional ADP-M2 mapping
  after DAR D1.2 design freeze. Adapter maintainer owns these tasks; the
  host/runtime owner supplies provenance clarifications and the DAR maintainer
  owns generic contract decisions.

## Evidence rules and no-code boundary

Record each profile's ADP-M1 evidence in its own
`specs/lfm3-family-adapter/profile-feasibility/profiles/<profile-id>.md` file,
using the common evidence fields below. T1.7 consolidates the reviewed six-row
matrix and links the profile records in
`specs/lfm3-family-adapter/profile-feasibility.md`.
Record provisional ADP-M2 evidence in
the ADP-M2 section of `specs/lfm3-family-adapter/plan.md`, using its required
six-row mapping. These are proposed evidence destinations, not existing or
completed evidence.

Each ADP-M1 row must record: exact checkpoint ID and immutable revision;
immutable official card, runtime and executable processor/codec source links;
candidate runtime version and public API signatures; model/code licenses;
Python/platform/hardware constraints; host-supplied runtime/processor
association; operation, modality combinations, input/output shapes and limits;
cancellation/deadline and cleanup behavior documented by the runtime; and a
source-backed feasible, unavailable, incompatible, or unresolved disposition.
Use citations and structural examples, not private media or host paths. Mark
undocumented behavior unknown; a card claim or static source reading does not
prove runtime behavior or qualify a profile.

Only documentation and source inspection plus planning-record edits are in
scope when these tasks are approved. Do not change source, tests, dependencies,
lockfiles, CI, exports, availability claims, or release metadata. Do not install
or import optional runtimes, execute model/processor code, download weights,
load models, invoke models/services/tools, or run qualification. Reading
official documentation and source is permitted; mutable links alone are not
immutable evidence. Do not create an adapter-local contract substitute.

Validation below is documentary inspection, not pytest, runtime execution, or
a live acceptance protocol. Future execution commands are unknown until source
feasibility and mapping are resolved; discovering them does not authorize
running them. No test, installation, qualification, or release task is included.

## ADP-M1 — Read-only profile/runtime feasibility

- [x] T1.1 [P] [discovery] Establish text-profile feasibility for
  `LiquidAI/LFM3-1.7B`.
  - Spec: FR-002/003/007/008/009/010; AC-001/005/007.
  - Plan: ADP-M1 text-generation row; Scope and ownership.
  - Depends on: user approval of this task list.
  - Evidence: complete `profile-feasibility/profiles/lfm3-1.7b.md` for text
    input → text output, including reproducible local runtime candidacy and
    its exact caller-loaded invocation API; apply every common evidence field
    above.
  - Validation: compare each claim with the pinned official source; every
    field has a citation or explicit unknown and disposition. No runtime
    compatibility or availability claim follows from inspection alone.

- [x] T1.2 [P] [discovery] Establish vision/video-profile feasibility for
  `LiquidAI/LFM3-VL-2B`.
  - Spec: FR-002/003/004/006/007/008/009; AC-001/002/005/007.
  - Plan: ADP-M1 VL generation row.
  - Depends on: user approval of this task list.
  - Evidence: complete `profile-feasibility/profiles/lfm3-vl-2b.md` with all common
    fields; identify image layouts, video frame/timestamp/sampling semantics,
    processor associations, permitted text/image/video combinations and text
    output shape, with bounds or explicit unknowns.
  - Validation: check every modality and combination independently against
    pinned sources; distinguish documented rejection from undocumented support.

- [x] T1.3 [P] [discovery] Establish audio-profile feasibility for
  `LiquidAI/LFM3-Audio-2B`.
  - Spec: FR-002/003/004/006/007/008/009; AC-004/005/007.
  - Plan: ADP-M1 audio generation row; final standalone output scope.
  - Depends on: user approval of this task list.
  - Evidence: complete `profile-feasibility/profiles/lfm3-audio-2b.md` with all
    common fields; distinguish text/audio inputs and final text-only,
    audio-only or
    combined standalone outputs; record codec identity, formats, rates,
    channels/layouts, limits and unsupported combinations. Identify whether
    final outputs are accessible without requiring deferred streaming or
    interleaving.
  - Validation: source-check each output mode and codec association separately;
    text success/card claims cannot stand in for audio-runtime evidence.

- [x] T1.4 [P] [discovery] Establish omni-generation feasibility for
  `LiquidAI/LFM3-Omni-2B`.
  - Spec: FR-002/003/004/006/007/008/009; AC-002/004/005/007.
  - Plan: ADP-M1 omni generation row.
  - Depends on: user approval of this task list.
  - Evidence: complete `profile-feasibility/profiles/lfm3-omni-2b.md` with all
    common fields; enumerate text/image/video/audio input combinations, video timing,
    processor/codec associations, audio formats/rates/layouts, final text/audio
    modes and per-mode limits. Keep evidence distinct from the VL/audio rows.
  - Validation: compare the exact omni checkpoint/runtime sources with each
    claim; do not infer capability or feasibility from another family member.

- [x] T1.5 [P] [discovery] Establish d1 vision/video decision semantics and
  runtime feasibility for `LiquidAI/d1-2B`.
  - Spec: FR-002/003/005/006/007/008/009; AC-003/005/007/008.
  - Plan: ADP-M1 d1 decision row; required answer-unit checks.
  - Depends on: user approval of this task list.
  - Evidence: complete `profile-feasibility/profiles/d1-2b.md` with all common
    fields; record text/JSON-state, image/video input semantics and source-backed
    answer kinds. For each exposed kind, capture answer shape, source-part
    identity, span offset units, numeric interval units/bounds, spatial
    coordinate reference/normalization, video timestamps and score/probability/
    calibration meaning, or explicitly record not applicable/unknown.
  - Validation: compare representative source examples and definitions without
    executing them; identify every semantic requirement DAR-M1 must preserve.
    Never substitute a string for an unsupported typed result.

- [x] T1.6 [P] [discovery] Establish d1 omni decision semantics and runtime
  feasibility for `LiquidAI/d1-Omni-2B`.
  - Spec: FR-002/003/005/006/007/008/009; AC-003/005/007/008.
  - Plan: ADP-M1 d1-Omni decision row; required answer-unit checks.
  - Depends on: user approval of this task list.
  - Evidence: complete `profile-feasibility/profiles/d1-omni-2b.md` with all
    common fields and T1.5's answer-semantic fields; record text/JSON-state,
    image and
    audio combinations, audio interval/time units, processor associations and
    supported typed results. Explicitly retain video as unsupported unless an
    approved spec change establishes otherwise.
  - Validation: cite this exact checkpoint/runtime's definitions for each
    answer and modality; do not infer video or score calibration from d1-2B.

- [x] T1.7 [design checkpoint] Review the complete feasibility matrix and
  deliver its semantic evidence to the DAR contract owner.
  - Spec: FR-003/005/007/008; AC-001/003/005/007/008.
  - Plan: ADP-M1 exit/evidence; Approval and completion gates 2–3.
  - Depends on: T1.1–T1.6.
  - Evidence: dated six-row review in `profile-feasibility.md`, linking each
    profile-specific record, with each unknown resolved or explicitly assigned
    a blocking disposition and owner;
    cite the exact modality/answer-semantic evidence consumed by DAR-M1 and
    record the DAR maintainer's review disposition. Keep unavailable profiles
    visible; no substitution or all-six support claim.
  - Validation: inspect all six rows for complete provenance, reproducibility,
    Python/platform fit, lifecycle limitations and typed semantic coverage.
    DAR-M1 exit is blocked until the relevant modality and answer-semantic
    evidence is supplied and any generic design gaps are resolved. Unavailable
    runtimes or security/compatibility gaps must be escalated and reconciled
    before any later implementation-task approval.
  - Completion: [profile feasibility matrix](profile-feasibility.md) records
    all six pinned candidate rows and the DAR maintainer's unresolved/blocking
    disposition. No profile is declared available or qualified.

## Provisional ADP-M2 — Mapping after the DAR D1.2 design freeze

- [x] T2.1 [design] Map four generation profiles to the provisionally frozen
  DAR design.
  - Spec: FR-001/003/004/006/007/009/011; AC-002/004/006/008.
  - Plan: ADP-M2 provisional mapping; Architecture and affected surfaces.
  - Depends on: T1.7 and the dated DAR D1.2 provisional design freeze, which
    is available. Plan approval alone is insufficient; any newly identified
    contract-semantic or authority gap must be resolved or returned to DAR.
  - Evidence: four rows in the plan's ADP-M2 matrix, naming exact proposed
    public type/module names and capability fields from the frozen design;
    operation/modalities/output modes; runtime input/output translation;
    invocation-bound media access/publication; declared input/output bounds,
    cancellation signaling, access revocation, late-result suppression,
    invocation-owned cleanup and error mapping; host-owned runtime memory/time
    enforcement and cooperative responsiveness; unsupported combinations and
    open gaps. Name
    proposed family namespace/constructors, source/test paths and narrow
    optional extras as design choices only, with evidence for their constraints.
  - Validation: inspect each proposed mapping against the frozen DAR design and
    its own ADP-M1 row. Check final audio publication and partial-failure
    cleanup explicitly; preserve host object lifetime and DAR authority. Do not
    claim DAR can force-stop trusted in-process inference. Keep
    runtime/media feasibility unknowns as explicit availability blockers when
    they do not change the mapped contract semantics.
    Label names as design targets, not verified implemented exports.

- [x] T2.2 [design] Map both d1 profiles to the provisionally frozen DAR
  decision design.
  - Spec: FR-001/003/005/006/007/009/011; AC-002/003/006/008.
  - Plan: ADP-M2 provisional mapping and lossless semantic requirements.
  - Depends on: T2.1 and the same D1.2 provisional design freeze.
  - Evidence: two rows in the same ADP-M2 matrix with T2.1's applicable fields;
    exact proposed typed-answer/evidence types and fields; source-part identity,
    span offsets, intervals, coordinates, timestamps and score/calibration
    semantics; proposed constructors/source/test paths and optional extras.
  - Validation: inspect every source-backed answer kind against its proposed
    DAR representation, including units and malformed-result behavior. Record
    unsupported forms explicitly; a lossy or guessed mapping blocks the task
    and returns to the DAR owner for spec/plan reconciliation.

- [x] T2.3 [design checkpoint] Review the provisional six-profile mapping
  and close the discovery/design slice.
  - Spec: AC-001/005/007/008/009; Dependencies and assumptions.
  - Plan: ADP-M2 provisional exit; Approval and completion gates 2–4.
  - Depends on: T2.1–T2.2.
  - Evidence: dated adapter/DAR owner review in the plan's ADP-M2 record,
    covering all six rows, resolved semantic/authority issues and remaining
    feasibility limitations with owners. The adapter maintainer reconciles
    adapter-owned spec/plan changes in this repository; the DAR maintainer
    owns DAR changes. Record required reconciliations and the next user
    implementation-task approval gate.
  - Validation: documentary cross-check of spec, both plans, ADP-M1 evidence
    and the D1.2 candidate design. DAR D1.3 accepts the mapping or reopens an
    affected design decision. No known contract-semantic or authority gap may
    remain before DAR-M1 closes and DAR-M2 source work starts. Unresolved
    runtime feasibility/qualification blockers do not by themselves block the
    mapping when the profile is explicitly unavailable or unresolved. Do not
    present provisional mapping as final conformance,
    runtime qualification, implemented exports or feature completion.

## Handoff boundaries

This task list ends at the reviewed provisional ADP-M2 mapping. The plan's
final ADP-M2 recheck against implemented DAR-M2/M3/M4 exports, validators,
lifecycle and test results remains required before DAR-M5 exit; it is outside
this discovery/design task list. Design names are not that final consumer
witness for DAR AC-008.

After this slice, reconcile evidence-driven artifact changes and obtain user
approval of a separate implementation task list. DAR-M1 through DAR-M4 and
DAR-M5's consumable immutable distribution remain hard adapter source-entry
gates. AC-009's historical evidence gap was later closed by owner for the
completed implementation; no RED/GREEN result is claimed for this discovery
task. Runtime qualification and release remain separate later gates.

## Initial review-to-readiness record — 2026-12-01

- Council used the `system-design` triad (Ada, Feynman, Torvalds) in independent
  first passes followed by a challenge round. All agreed T1.1–T1.6 investigate
  separate profiles and need no serial dependencies; the common evidence schema
  is already defined above, while T1.7 still waits for all six. The six profile
  records now have separate destinations and T1.7 consolidates their matrix.
- Ponytail review confirmed the unnecessary dependency chain and found the
  lists otherwise keep discovery documentary and implementation gated. No
  requirements, acceptance criteria, or contract scope changed, so the approved
  spec remains unchanged. The coordinated plan remains approved for task-list
  creation; at that review this list awaited user approval. Approval and
  execution state are recorded below.
- Review was documentary only. No tests, installations, runtime execution,
  qualification, or implementation were performed.

## Approval record — 2026-12-01

The user approved this discovery/design task list. Implementation tasks and
source changes remain gated on a later reconciled task list and approval.

## ADP-M1 execution record — 2026-12-01

T1.1–T1.6 produced six immutable-source profile records, and T1.7 reviewed them
in [`profile-feasibility.md`](profile-feasibility.md). All six remain
unresolved; candidate runtime revisions are not selected or qualified. Runtime
convergence, host object/material identity, media bounds, cancellation/cleanup,
and d1 evidence mapping remain assigned blockers. No install, import, model or
processor execution, download, inference, test, qualification, or source change
occurred. At this record, T2.1–T2.3 awaited the dated DAR D1.2 provisional
design freeze; that design is now available and ADP-M2 is unblocked.

## Post-discovery review-to-readiness — 2026-12-01

Council's system-design triad (Ada, Feynman, Torvalds) reviewed the executed
ADP-M1 records and remaining task sequence. It agreed the six records establish
source-backed facts but do not qualify runtimes. Ponytail found stale approval
wording and a possible dead-end where unresolved runtime feasibility could be
mistaken for a mapping semantic gap. The plan and T2.1–T2.3 now distinguish the
D1.2 provisional design freeze, the later DAR-M1 mapping review, and profile
availability/qualification blockers from generic contract or authority gaps.
All six profiles remain unresolved, and any contract-semantic gap still blocks
the checkpoint and returns to DAR. No approved target modality or acceptance
criterion changed; implementation remains separately gated.

## ADP-M2 provisional mapping checkpoint — 2026-12-01

T2.1 and T2.2 map all six profiles to the candidate public types in the DAR
D1.2 design record. The six-row matrix and the DAR owner's D1.3 review are in
[the coordinated plan](plan.md).
All known answer meanings are represented or explicitly unavailable where source
part identity, timestamp, audio interval, or combination support cannot be
proven. T2.3 records no generic contract-semantic or authority gap requiring
reopening D1.2. All profiles remain unresolved and unavailable pending host,
runtime, media-bound, and cooperative lifecycle evidence. The review is not
final AC-008 conformance evidence or runtime qualification. No source, tests,
installation, or model execution occurred.
