# LFM3 Family Adapter Implementation Tasks

## Status and authority

- State: approved for execution (2026-12-01); ADP-M2.1 and ADP-M3 are gated
  on DAR milestones.
- Scope: one pre-M5 ADP-M2 final mapping recheck and ADP-M3 fake-backed
  adapter implementation. ADP-M4 live qualification is separately gated and
  is not authorized by this list.
- Inputs: approved [spec](spec.md), [plan](plan.md), discovery/design
  [tasks](tasks.md), and the committed DAR plan at
  `../dynamic-agent-runner/specs/multimodal-model-adapter-contracts/plan.md`.
- Contract authority: use DAR's public generation and decision contracts once
  implemented, tested, versioned, and consumable. Do not create local clones.
- Host contract: the host owns the in-process runtime, processor/codec
  lifetimes, memory/time enforcement, and evidence of cooperative
  responsiveness. DAR signals cancellation, revokes invocation media access,
  suppresses late results, and owns staged publication and DAR-owned cleanup.
  This contract does not promise forced interruption of trusted inference.
- Availability: all six profiles currently remain unresolved and unavailable.
  This task list must not change that status absent the separate ADP-M4
  qualification evidence and approved release decision.

## Pre-M5 mapping checkpoint

### ADP-M2.1 — Recheck all six profiles against implemented DAR contracts

- Status: complete (2026-12-01). The final six-profile witness is recorded in
  the [plan](plan.md). It maps each
  row to implemented package-root contracts, validators, lifecycle behavior,
  and tests, finds no generic semantic or authority gap, and leaves all six
  profiles unresolved/unavailable pending ADP-M4 evidence. DAR verification
  on the upstream-based candidate: focused contract/compatibility suite — 369
  passed; full suite — 3196 passed, 1 skipped, 7 deselected; Ruff, docs,
  package build, and diff checks passed. Candidate wheel identity and digest
  are recorded in the plan; GitHub publication and adapter installation/pinning
  remain gated.

- Spec: FR-001–010; AC-001–009.
- Plan: ADP-M2 final mapping recheck; DAR-M5 dependency.
- Depends on: DAR-M2, DAR-M3, and DAR-M4 implemented, exported, and covered by
  their contract-test results; this task must finish before DAR-M5 exits.
- Evidence: update the six-row ADP-M2 matrix against actual public export
  candidates, validators, lifecycle behavior, and contract-test evidence.
  Record every matching type/variant, evidence limitation, and unsupported
  combination. Any contract-semantic or authority gap returns to DAR for spec
  reconciliation; do not infer availability or runtime qualification.
- Validation: documentary comparison with DAR source exports and recorded
  contract-test results; confirm that all six rows preserve known semantics and
  identify no unresolved generic gap. This check does not install a package,
  modify adapter source, or qualify a profile.
- Acceptance: DAR owner records that this consumer witness has no semantic or
  authority gap. DAR-M5 may then finish packaging and hand off its immutable
  artifact. Actual package installation and adapter consumption happen later
  in ADP-M3.1.

## ADP-M3 hard entry gates

The following gates apply to ADP-M3.1 through ADP-M3.7; ADP-M2.1 is governed
by its own dependency above:

1. DAR-M2, DAR-M3, and DAR-M4 are implemented and tested; DAR-M5 provides an
   immutable, consumable distribution/source revision with the public exports
   and contract tests required by the approved contract.
2. Adapter maintainers install/build that exact DAR distribution in this
   repository environment and verify its identity, version, provenance,
   public exports, and contract tests. Update `pyproject.toml`,
   `poetry.lock`, and `.github/workflows/ci.yml` together to the selected
   immutable DAR pin. A sibling checkout or unexported source is insufficient.
3. Reconcile the committed six-profile provisional mapping against the
   implemented DAR exports and validators. Resolve any contract-semantic or
   authority mismatch with the DAR owner and update approved artifacts before
   implementation. Profile-specific runtime/media/cooperative-lifecycle
   unknowns remain availability blockers, not reasons to invent support.
4. The user approved this implementation task list on 2026-12-01. Each code
   behavior follows focused RED/GREEN/REFACTOR: record the intended failure,
   observe it, implement the minimum behavior, and record the passing result.

Refresh the dependency only with the repository's verified Poetry 2.5.2
workflow once the immutable DAR revision exists; discover the exact command
from that package configuration. Do not guess a revision, version, or lock
entry.

## Sequenced implementation

### ADP-M3.1 — Verify and pin the consumable DAR package

- Status: package-export probe complete; dependency pin/CI handoff pending the
  approved runner candidate becoming available from GitHub. Added
  `tests/test_dar_public_contract_exports.py`. The test fails against the
  currently pinned DAR distribution, which lacks all eight required exports,
  and passes against the installed candidate wheel. The candidate distribution
  metadata and wheel digest are recorded in the [plan](plan.md).
- Spec: FR-004/005/007; AC-008.
- Plan: ADP-M3 hard dependency gate; DAR-M5.
- Files: `pyproject.toml`, `poetry.lock`, `.github/workflows/ci.yml`,
  `tests/test_dar_public_contract_exports.py`.
- Tests first: add or adapt a package-level check proving the installed
  distribution exposes the approved public contracts; observe failure against
  the current pin before updating it.
- Acceptance: installed package metadata identifies the immutable DAR
  distribution; required types are imported only through public exports; DAR
  contract tests pass in the adapter environment; CI uses the same pin; no
  sibling-source/private import path is used.
- Validation: exact dependency refresh command discovered from project config;
  `poetry install --with dev --with docs`; focused
  `tests/test_dar_public_contract_exports.py`; record
  `poetry show dynamic-agent-runner` and provenance. Do not proceed if a gate
  fails.

### ADP-M3.2 — Add explicit family identity, profile definitions, and denial

- Depends on: ADP-M3.1.
- Spec: FR-001/002/003/009/011; AC-001/002/006/008/009.
- Plan: ADP-M2 six-row mapping; ADP-M3 family surface.
- Components/files: proposed `src/dynamic_agent_adapters/lfm3/` family
  namespace and public exports in `src/dynamic_agent_adapters/__init__.py`;
  focused `tests/test_lfm3_profile_contracts.py`.
- Tests first: fake-backed tests for exactly six profile IDs, exact checkpoint
  and material identity, descriptor/capability declarations, unavailable
  profile behavior, mismatched identity, and zero-dispatch denial.
- Acceptance: six explicit profile definitions exist; none advertises runtime
  availability; no model-name guessing, fallback, or cross-profile
  substitution; unsupported requests fail before calling the host object.
- Validation: focused pytest RED/GREEN; installed-wheel import check; assert
  importing the base package does not import optional runtimes.

### ADP-M3.3 — Implement text generation and VL generation mappings

- Depends on: ADP-M3.2.
- Spec: FR-003/004/006/007; AC-002/005/006/008/009.
- Plan: ADP-M2 rows for `LFM3-1.7B` and `LFM3-VL-2B`.
- Components/files: family generation modules and fake-backed
  `tests/test_lfm3_generation_adapters.py`.
- Tests first: exact text-input/text-output mapping; then VL text→text,
  text+image→text, and text+video→text only when the pinned evidence and
  implemented DAR variants encode those exact combinations. Cover receiver
  resolver binding, image/video bounds, source precision, malformed results,
  cancellation signal, late-result suppression, and cleanup.
- Acceptance: text profile is text→text only. VL combinations are admitted
  individually; image+video or other combinations are denied unless the
  approved mapping is explicitly revised with source evidence. Video timestamp
  precision is not promoted beyond source-supported 100 ms. Host-loaded
  runtime/processor objects are neither reloaded nor unloaded by the adapter.
- Validation: focused pytest RED/GREEN and DAR-owned integration-path checks;
  no model runtime import or execution in fake tests.

### ADP-M3.4 — Implement audio and omni final-output mappings

- Depends on: ADP-M3.2.
- Spec: FR-003/004/006/007/009; AC-002/004/005/006/009.
- Plan: ADP-M2 rows for `LFM3-Audio-2B` and `LFM3-Omni-2B`.
- Components/files: profile-specific audio/omni generation modules and
  `tests/test_lfm3_generation_adapters.py`; narrowly scoped optional extras
  only after backend requirements are evidence-backed.
- Tests first: separate exact capability-variant cases for text→text,
  text→audio, text→text+audio, text+audio→text for Audio-2B where supported;
  omni only for source-backed combinations represented in its committed row.
  Assert final mono float PCM 24 kHz publication where declared, publisher
  rejection/atomic cleanup, and processor/codec identity association.
- Acceptance: no streaming or interleaving claims; no unproven Cartesian
  product of modalities and outputs; unsupported rates/layouts/formats and
  combinations reject before dispatch. Preserve source constraints rejecting
  custom stopping criteria and non-inert `max_time`; cancellation remains
  cooperative and host-owned.
- Validation: focused fake tests and DAR-owned output publication integration
  checks; optional runtime remains unimported by base package and fake tests.

### ADP-M3.5 — Implement d1 and d1-Omni typed decision mappings

- Depends on: ADP-M3.2.
- Spec: FR-003/005/006/007; AC-002/003/006/008/009.
- Plan: ADP-M2 d1 rows and lossless semantic requirements.
- Components/files: decision mapping modules and focused
  `tests/test_lfm3_decision_adapters.py`.
- Tests first: one focused failing case per answer discriminant and malformed
  boundary: `noul` probabilities, exclusive choice/normalized score vector,
  independent option selection, ordinal rating, nullable text/date/numeric
  extraction and estimate intervals, spatial boxes with presence/localization
  confidence/count/lower-bound/`boxes.at_least`, and abstention/parse/found
  distinctions. Cover source part identity and bounds.
- Acceptance: preserve question and answer order, units, option order, score
  semantics, calibration identity, half-open Unicode code-point spans into the
  exact rendered JSON/text part, central-quantile intervals, and normalized
  canonical spatial coordinates against one unambiguous image. Do not turn
  missing, malformed, parse failure, no-match, or abstention into a string or
  one another. d1-2B has no returned media timestamp/evidence; do not emit
  `VideoRegionEvidence`. d1-Omni explicitly rejects video and exposes no audio
  interval/evidence; do not manufacture `AudioIntervalEvidence`. Ambiguous
  source-part association rejects.
- Validation: focused pytest RED/GREEN through DAR result validation; finite,
  out-of-bounds, wrong-kind, wrong-unit, malformed and incomplete values fail
  closed with redacted errors.

### ADP-M3.6 — Verify shared lifecycle, errors, and optional dependency seams

- Depends on: ADP-M3.3, ADP-M3.4, and ADP-M3.5.
- Spec: FR-006/007/008/009/010; AC-005/006/008/009.
- Plan: ADP-M3 lifecycle/evidence exit criteria.
- Components/files: all family modules, package exports, optional dependency
  declarations, docs, and `tests/test_lfm3_profile_contracts.py`.
- Tests first: fake tests for identity/capability denial, invocation-scoped
  one-use media resolution, cancellation/deadline signaling, late result
  discard, staged output rollback, cleanup on every terminal path, redacted
  failures, and package import without extras.
- Acceptance: adapter uses only approved DAR public APIs and caller-supplied
  exact runtime/processor bindings; never downloads, loads, prepares or
  unloads model materials; never starts services; no unpinned executable code;
  no weights bundled. DAR retains admission, limits, deadlines, publication,
  tracing, validation, revocation, and cleanup authority. No claim of forced
  interruption or runtime memory reclamation.
- Validation: focused pytest, package import checks in base and selected extra
  environments, then complete existing adapter regression suite.

### ADP-M3.7 — Document implementation evidence and compatibility limits

- Depends on: ADP-M3.2 through ADP-M3.6.
- Spec: FR-002/003/009/010; AC-001/005/006/007/008/009.
- Plan: ADP-M3 evidence/exit; ADP-M4 qualification handoff.
- Components/files: family documentation and proposed
  `specs/lfm3-family-adapter/compatibility-matrix.md`.
- Tests first: documentation/package assertions where existing conventions
  require them; establish failing evidence links/metadata assertions before
  changing their behavior.
- Acceptance: record all six exact profile IDs, pinned checkpoint/source
  revisions, proposed material roles, candidate backend/dependency revisions
  from ADP-M1, representative fake modality fixtures, normalized output shapes,
  and exact unsupported combinations. Label host-loaded material identities,
  effective runtime limits, and runtime cleanup/cancellation behavior as unknown
  until ADP-M4 supplies evidence. Record only fake/contract-level cleanup
  evidence in ADP-M3. Keep all six unavailable until ADP-M4 has independent
  passing qualification records; distinguish contract conformance from runtime
  qualification.
- Validation: `poetry run make -C docs html`, `poetry run ruff check src tests`,
  and scaffold check below; inspect rendered docs and matrix against the
  approved mapping.

## Review-to-readiness — 2026-12-01

Council's system-design triad (Ada, Feynman, Torvalds) reviewed both proposed
implementation task lists. They agreed that the package handoff needed explicit
ordering: DAR-M5 makes the immutable artifact available, then ADP-M3.1 consumes
it; adapter consumption does not gate DAR-M5 completion. The task now separates
ADP-M3 fake/contract evidence from ADP-M4 host runtime and loaded-material
qualification. Per-task dependencies and test modules are explicit. Ponytail's
independent pass found no remaining blocker after these edits. All six profiles
remain unavailable pending their separate qualification evidence.

## ADP-M3 exit gate

Record each focused RED reason and corresponding GREEN result. Then require all
six explicit definitions, fake-backed DAR integration coverage, installed
wheel/import checks, all existing adapter regressions, strict docs/scaffold
checks, and synchronized immutable DAR pins. Fake success proves contract
translation only. ADP-M3 does not mark any profile available and does not
authorize ADP-M4 live qualification.

Known repository validation commands (run only after task approval and hard
gates):

```bash
poetry install --with dev --with docs
poetry build
poetry run pytest -q
poetry run ruff check src tests
poetry run python scripts/check_repo_scaffold.py
poetry run make -C docs html
```

Confirm collection for each named focused pytest module before RED and record
the exact test IDs in the implementation evidence. CI's installed-wheel path and
existing adapter regressions remain required. Live-model commands are
intentionally absent; ADP-M4 must define them from separately reviewed runtime
and host evidence.

## Approval

The user approved this list on 2026-12-01. ADP-M2.1 and ADP-M3 remain gated
on the DAR dependencies above; ADP-M4 qualification is not authorized.
