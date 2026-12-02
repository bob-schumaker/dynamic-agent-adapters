# LFM3 Family Adapter Implementation Tasks

## Status and authority

- State: ADP-M2.1/ADP-M3.1 and fake-backed ADP-M3.2–3.7 implementation and
  verification are complete. AC-009 is closed by owner and no longer blocks
  ADP-M3 exit. ADP-M4 was separately approved on 2026-12-01; its preflight is
  recorded in [`qualification.md`](qualification.md). ADP-M4 execution is
  authorized; M4.0–M4.1 setup and M4.2–M4.4 evidence/availability review are
  complete. On 2026-12-02, the owner approved all six profiles for initial
  local inclusion; observed failures and unqualified bounds remain documented
  limitations.
- Scope: one pre-M5 ADP-M2 final mapping recheck and ADP-M3 fake-backed
  adapter implementation, followed by the separately approved ADP-M4
  qualification tasks below. See [`qualification.md`](qualification.md) for
  current material and host evidence.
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
- Availability: all six profiles are enabled for initial local use by owner
  decision (2026-12-02). Individual semantic misses and unqualified production
  bounds are accepted limitations, not claims of complete qualification.
- Regression recheck (2026-12-02): the adapter full suite passed **331 tests**
  against the current adapter source and a temporary installed wheel built from
  the current DAR checkout. The runner full suite passed **3063 tests**, with
  3 skipped and 7 deselected, when run against runner `src/` with its declared
  test dependency NLTK 3.10.3 installed into a temporary target. Because the
  shared group venv contains the older pinned Git DAR package, the runner-source
  recheck used a temporary wheel; no project dependency files changed for that
  recheck.
- Locked-package recheck (2026-12-02): after installing the adapter's declared
  dev/docs groups into the shared Poetry environment, DAR resolved to the
  locked 0.1.21 source revision `dce4129baa7fa61013c4c73776670a829f984932`.
  `env -u VIRTUAL_ENV poetry run python -m pytest -q` passed **331 tests**
  against that installed distribution and the current adapter source. This
  establishes fake-backed suite compatibility with the declared pin; it does
  not replace canonical host qualification, which used a local DAR 0.3.0 wheel
  for effective host-limit and staged-output behavior. No project files
  changed during environment setup.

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
  are recorded in the plan. The candidate branch is published and the adapter
  consumes the immutable source revision recorded under ADP-M3.1.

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

The following entry gates were applied to ADP-M3.1 through ADP-M3.7;
ADP-M2.1 is governed by its own dependency above. Gates 1–3 are now satisfied
and recorded under ADP-M3.1; gate 4 governs the remaining behavior slices:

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

### AC-009 owner closure — 2026-12-01

The owner closed AC-009 for the completed implementation. Some historical
pre-implementation RED/GREEN records were not captured and cannot be
reconstructed truthfully after implementation. Preserve that evidence gap in
the task history; do not claim the missing evidence exists. Per the owner's
direction, AC-009 no longer blocks ADP-M3 exit. This disposition does not
qualify any runtime or profile. New behavior continues to follow test-first
development under repository policy.

Refresh the dependency only with the repository's verified Poetry 2.5.2
workflow. The selected immutable revision and lock provenance are recorded
under ADP-M3.1; do not guess or substitute a revision.

## Sequenced implementation

### ADP-M3.1 — Verify and pin the consumable DAR package

- Status: complete (2026-12-01). Added
  `tests/test_dar_public_contract_exports.py`. It failed against the old DAR
  pin, then passed against the candidate wheel and installed immutable Git
  revision. At this checkpoint, `pyproject.toml`, `poetry.lock`, and CI used
  `f4a1836c3665e6bd487c01b29c9e7713d2c4621d`. M4.4 later advanced all three
  pins to `dce4129baa7fa61013c4c73776670a829f984932`; current install evidence
  is recorded in the M4.4 section below. Poetry 2.5.2 reports DAR 0.1.21;
  installed `direct_url.json` confirmed the requested and resolved commit,
  including the cooperative-cancellation classification fix. Distribution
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
- Validation: `env -u VIRTUAL_ENV poetry update dynamic-agent-runner`,
  `env -u VIRTUAL_ENV poetry install --with dev --with docs`, focused export
  test, `poetry show dynamic-agent-runner`, and installed `direct_url.json`.
  Result: DAR 0.1.21 at the exact requested/resolved SHA; export test 1 passed.

### ADP-M3.2 — Add explicit family identity, profile definitions, and denial

- Status: implementation present; profile/import tests pass, including exact
  six-profile capability rows and unavailable-profile denial. The aggregate
  focused suite passes 71 tests. No behavior-level RED was recorded before
  coding for this slice; the missing historical evidence is covered by the
  owner-closure disposition above and is not an exit blocker.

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

- Status: implementation present; exact row, media declaration, identity,
  continuation slicing, effective output-token forwarding, cancellation
  checkpoints, and unavailable-profile denial pass fake-backed tests. Public
  generation remains unavailable. The DAR facade rejection path is tested;
  complete historical AC-009 evidence was not recorded; owner closure above
  accepts the gap for this implementation.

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

- Status: implementation present; exact rows, audio/video validation,
  processor/codec identity, audio normalization/publication shape, and
  unavailable-profile checks pass in the generation tests. DAR output media
  type matches the declared format. Added strict positive-integer audio frame
  length validation with test-first evidence below. ADP-M4 qualification
  remains separately gated; AC-009's historical evidence gap is owner-closed.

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

- Status: mapper and 22 focused fake tests are present. Typed result validation,
  exact identity, answer ordering, Unicode span binding, extraction states,
  probabilities, ordinal values, spatial answers, and d1-Omni video denial are
  covered. Exclusive-choice ties fail closed; pinned calibration JSON digests
  appear in d1 profile materials and calibrated answer variants. Exact
  capability-row validation, wrong-input rejection, and host-identity checks
  pass. Historical AC-009 evidence remains incomplete for this slice and is
  covered by the owner-closure disposition above.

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

- Status: fake-backed lifecycle integration complete. Installed-wheel import
  stays runtime-independent; facade tests verify unavailable generation and
  decision profiles fail before host calls with redacted errors. Synthetic
  test-only admission exercises the real LFM3 translation through DAR's public
  facade: one-use image resolution and revocation, final audio publication,
  cancellation after codec decode, cancellation after publisher staging and
  rollback, and suppression of text returned after cancellation. Test fixtures
  restore all six profiles to unavailable. No runtime was loaded or qualified;
  no forced interruption or host runtime cleanup claim is made.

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

- Status: compatibility matrix, README, and Sphinx prose are present. Generated
  docs were refreshed; strict Sphinx and scaffold checks pass, and the rendered
  output contains current availability and lifecycle limits. The final review
  is complete; AC-009's historical evidence gap is owner-closed.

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
- Validation: `env -u VIRTUAL_ENV poetry run python scripts/build_docs.py`,
  `env -u VIRTUAL_ENV poetry run python -m sphinx -W -b html docs/source docs/build/html`,
  `env -u VIRTUAL_ENV poetry run ruff check src tests`, and scaffold check;
  inspect rendered docs and matrix against the approved mapping.

## Review-to-readiness — 2026-12-01

Council's system-design triad (Ada, Feynman, Torvalds) reviewed both proposed
implementation task lists. They agreed that the package handoff needed explicit
ordering: DAR-M5 makes the immutable artifact available, then ADP-M3.1 consumes
it; adapter consumption does not gate DAR-M5 completion. The task now separates
ADP-M3 fake/contract evidence from ADP-M4 host runtime and loaded-material
qualification. Per-task dependencies and test modules are explicit. Ponytail's
independent pass found no remaining blocker after these edits. All six profiles
remain unavailable pending their separate qualification evidence.

## Latest implementation validation — 2026-12-01

- Focused LFM3 profile/generation/decision plus installed DAR export tests:
  84 passed (including exact profile, malformed audio, and facade lifecycle
  checks).
- Full adapter regression suite: 321 passed.
- Ruff, repository scaffold check, docs source generation, and strict Sphinx
  build passed. `poetry build` produced sdist and wheel.
- The installed wheel imports the public LFM3 adapters without importing
  Torch, Transformers, or MLX.
- The pinned DAR install reports exact requested/resolved revision
  `f4a1836c3665e6bd487c01b29c9e7713d2c4621d` in `direct_url.json`.
- These results establish fake-backed contract behavior, packaging, and
  documentation only. They do not establish missing historical
  pre-implementation RED/GREEN evidence; AC-009 is closed by owner under the
  disposition above. ADP-M4 is separately gated and no runtime was loaded or
  qualified.

### New behavior RED/GREEN record

- Behavior: reject malformed audio frame lengths without truncation or raw
  conversion/index errors, before codec dispatch.
- RED: `env -u VIRTUAL_ENV poetry run python -m pytest -q
  tests/test_lfm3_generation_adapters.py -k 'malformed_frame_lengths or
  empty_frame_length'` — 5 failed, 2 passed. Fractional, boolean, nonnumeric,
  NaN, and empty values reached codec dispatch or leaked conversion/index
  errors; zero and negative values were already rejected.
- GREEN: the same focused command — 7 passed. Ruff on the touched source and
  test files passed.
- This record satisfies test-first sequencing for this new behavior only; it
  does not backfill the earlier historical evidence gap.

### Adapter translation follow-up RED/GREEN — 2026-12-01

- Runtime identity RED: changed the focused profile assertion to expect the
  evidence-selected Transformers `5.23.0`; it failed because both source
  profiles still advertised `5.26.0.dev0`. GREEN: profile identity update;
  focused profile assertion passed.
- Input/template/device RED: new tests failed for omitted `enable_thinking`,
  declared Omni media-only input, and processor tensors not moved to model
  device. GREEN: the adapter supports only the declared no-text Omni pairs,
  disables thinking for the two failing text checkpoints, and moves
  processor-produced batches to the bound device.
- Video RED: a probe using exact Omni/VL APIs failed because the adapter sent
  frame dictionaries without `video_metadata`; a one-frame fixture also
  confirmed the model's temporal patch requirement. GREEN: the decoder contract
  now carries source fps, frame indices/count, timestamps, and frames; metadata
  is validated and forwarded as `videos_kwargs.video_metadata`.
- Audio RED: exact Omni processor probe rejected the prior Python-list
  waveform. GREEN: host decoder arrays remain typed through validation and
  incompatible untyped waveforms fail closed. The selected pinned Transformers
  runtime provides NumPy; the base adapter package still imports no optional
  runtime at module import.
- Focused GREEN: `env -u VIRTUAL_ENV poetry run python -m pytest -q
  tests/test_lfm3_profile_contracts.py tests/test_lfm3_generation_adapters.py`
  passed before the final full regression run.
- Host GREEN: offline 5.23.0 probes returned `OK`, `Red`, and the expected red
  video summary; offline 5.20.2 Omni probes produced partial red-scene outputs
  for both media-only variants. These are synthetic adapter-path checks, not
  complete profile acceptance or lifecycle evidence.

### Follow-up validation — 2026-12-01

- `env -u VIRTUAL_ENV poetry run python -m pytest -q` — 326 passed.
- `env -u VIRTUAL_ENV poetry run ruff check src tests scripts` — passed.
- Repository scaffold check, docs source generation, strict Sphinx, package
  build, and `git diff --check` — passed.
- Opt-in offline host probes passed for LFM3-1.7B text, VL image/video, Audio
  final PCM generation, and Omni image+audio/video+audio media-only cases. Their runtime identity,
  exact commands, and output limits are recorded in `qualification.md`.
- The probes do not complete M4.2 for Audio, d1, resource bounds, or all
  declared combinations. M4.3 lifecycle and M4.4 release decision remain open;
  all six profiles are approved by owner for initial local inclusion, with
  known limitations recorded.

## ADP-M3 exit gate

Require all six explicit definitions, fake-backed DAR integration coverage,
installed wheel/import checks, all existing adapter regressions, strict
docs/scaffold checks, and synchronized immutable DAR pins. AC-009 is closed by
owner and is not an ADP-M3 exit blocker. Fake success proves contract
translation only. ADP-M3 does not mark any profile available or satisfy the
separate ADP-M4 qualification gate.

## ADP-M4 — Local runtime qualification

ADP-M4 was separately approved by the user on 2026-12-01. Qualification may
begin only after M4.0's local-material and host/license entry gate passes. These
tasks use only exact local snapshot revisions; the user explicitly authorized
host-side downloads of those pins into the Hugging Face cache. The exact
snapshots are now present and verified. The adapter itself must not download or
remotely fall back. Do not change profile availability before M4.4 records its
evidence and release decision. Ordinary pytest/CI remains fake-only.

- [x] M4.0 [entry gate] Admit the six exact local checkpoint snapshots and
  confirm host/license acceptance.
  - Spec: FR-010; AC-001/005/007.
  - Plan: ADP-M4 entry/exit gate.
  - Depends on: user-approved ADP-M4 and ADP-M3 exit evidence.
  - Evidence: each exact pinned revision is present locally, with material
    identity recorded in the host's private record; the host/license owner
    confirms acceptance and entitlement under the applicable LFM Open License
    terms. The user confirmed license acceptance on 2026-12-01. Record only
    approved identifiers in repository evidence; do not commit private host
    paths or credentials. All six exact snapshots were downloaded to the
    default Hugging Face cache after the user approved pruning eight detached
    revisions; the prune freed 22.7 GB. The snapshots passed `hf cache verify`
    with `--fail-on-missing-files --fail-on-extra-files`: LFM3-1.7B 24 files,
    VL 19, Audio 30, Omni 29, d1 42, and d1-Omni 47.
  - Validation: compare local snapshot identities with the six pinned values
    in `qualification.md` and record the owner's acceptance confirmation.
    Complete: all identities and file inventories matched their pinned
    revisions and the user confirmed license acceptance. No code was loaded or
    executed during M4.0. Later processor probes are recorded separately under
    M4.1. Keep every profile unavailable pending M4.1–M4.4.
- [x] M4.1 [qualification setup] Freeze per-runtime dependencies and exact
  host-loaded object bindings.
  - Status: complete (2026-12-01). Three hash-checked candidate locks are recorded in
    `runtime-locks/`; all six snapshots, model classes, and processors loaded
    offline. d1 processors require AutoConfig-first registration. All models
    moved to MPS in BF16; Audio and Omni codec objects loaded on CPU in BF16.
    Source manifests and parameter counts are recorded in `qualification.md`.
    Each model, processor, and any required codec was loaded together in the
    same process from its pinned local snapshot; exact classes, revisions, and
    devices are recorded. The d1-Omni decision profile correctly has no codec.
    The 5.26.0.dev0 lock failed controlled generation probes for LFM3 and VL;
    the already-hashed 5.23.0 lock is now the active candidate for those two
    profiles and passed identical direct-answer probes.
  - Spec: FR-003/007; AC-005/007/008.
  - Plan: ADP-M4 per-profile evidence.
  - Depends on: M4.0.
  - Evidence: per profile, record Python/platform, runtime and reproducible
    dependency lock, hardware/device, checkpoint and executable-code digests,
    and the already-loaded model/processor/tokenizer/codec objects required by
    its source-backed invocation. No adapter-owned loader is introduced.
  - Validation: reproduce imports in the pinned environment, verify that the
    host-provided objects are associated with the admitted local material, and
    record exact commands and outputs. The six offline load probes passed on
    MPS in BF16; corresponding lock and source-manifest hashes are recorded in
    `qualification.md`. This does not prove adapter invocation or lifecycle
    behavior.
- [x] M4.2 [qualification] Exercise each profile's declared synthetic
  modality cases against its exact local material.
  - Status: evidence collection complete (2026-12-02). Every declared
    modality/output variant has an exact local invocation, with expected and
    observed results, bounds, and representative fit recorded. The four Omni
    combined-media variants now use a non-silent synthetic spoken-color WAV:
    media-only image+audio transcribes the spoken phrase, media-only
    video+audio identifies it as voiceover, and both text+media variants
    return the spoken `Blue` despite red visual input. This replaces the
    earlier silent-audio-only witness for those combinations. Known semantic
    misses, unsupported bounds, and production-decoder gaps are captured as
    observed outcomes and limitations; the owner approved inclusion despite
    individual semantic misses and incomplete production-bound evidence.
    Controlled A/B probes isolated LFM3-1.7B incoherent
    text and repeated VL output to Transformers 5.26.0.dev0. Under 5.23.0,
    the 1.7B adapter returns the expected arithmetic value `42` for two
    prompts and `Paris` for a factual prompt; one number-only prompt included
    extra explanation, and a diagnostic replay with the checkpoint card's
    recommended general sampling settings returned the same text. Rechecking
    both prompts through the published DAR candidate preserved the formatting
    miss and returned the incorrect value `39` for a stricter single-integer
    prompt. These semantic failures remain open. A 2026-12-02 host-MPS recheck
    reproduced the duplicate output and confirmed that continuation slicing
    preserves it unchanged. A controlled template-flag A/B on the same prompt
    showed that the profile-default `enable_thinking=False` returns the
    duplicate answer in 10 tokens even with a 96-token ceiling; enabling
    thinking reaches the correct final `42` after 62 tokens, but only with a
    model-generated reasoning preamble and `</think>` delimiter. At the normal
    24-token cap the enabled response is incomplete. The probe repeats the
    expected result through a checked-in diagnostic option; production mapping
    remains unchanged. The pinned card's Math & STEM sampling preset also
    returned the same duplicate answer with thinking disabled; combined with
    thinking enabled, the final answer followed a 53-token reasoning preamble,
    so the documented preset does not resolve the default-cap output issue.
    VL returns the matching `Red`,
    `Blue`, and `Green` answers for synthetic solid-color images, with the
    blue/green cases also passing through DAR's receiver-owned image resolver;
    VL video also returns the expected synthetic description. These remain
    smoke cases, not broad semantic acceptance. An opt-in 5.23.0 MPS/BF16
    thinking-enabled VL image probe used all 24 output tokens on an
    explanatory preamble and did not reach the color; the default
    thinking-disabled template returns the expected color. The recheck found
    and fixed a direct-probe resolver fixture that supplied image bytes to the video
    decoder; the exact video probe now passes. Omni image+audio and
    video+audio rows, both with and without text, now pass through
    processor/model translation with meaningful spoken audio and visual
    inputs. One controlled semantic case is recorded in `qualification.md`;
    broad audiovisual integration remains unqualified. The probes are reproducible offline
    scripts and their results are in `qualification.md`. They exposed and
    fixed stale 5.26 runtime identity, thinking-template defaults, CPU tensors
    reaching an MPS model, unsupported media-only input mapping, missing video
    frame-clock forwarding, and decoder waveform lists rejected by the pinned
    processor. Audio and Omni standalone and combined text+audio output both
    pass through the real adapter and codec, staging finite 24 kHz waveforms
    through an in-memory probe publisher. Both d1 adapters now pass synthetic
    text `noul`, text+image choice, text/date extraction, independent option
    selection, ordinal rating, and bounded numeric-estimate requests through
    exact locally
    loaded checkpoints, host-prepared SystemOne engines, and the adapter
    mapper. A separate no-weight adapter-boundary probe enumerates undeclared
    input-modality/output-mode pairs for all six profiles and rejects each
    before execution-context checks or host dispatch; exact counts are in
    `qualification.md`. Both d1 profiles also pass JSON-state `noul` through
    their host-bound SystemOne paths. Their JSON+image cases return calibrated
    red/blue choices;
    d1-2B JSON+video returns the expected red choice and d1-Omni JSON+audio
    returns the expected low speech probability. d1-Omni returns four beeps
    from a JSON-state input and three from text state even when their natural
    language content and audio are identical; the raw JSON interval is `[3, 4]`
    through the current DAR façade. State-representation stability
    remains open. The d1-2B numeric probe returns `42` under `[0, 100]`/step 1
    and `[0, 200]`/step 2. With `[0, 1000]`/step 10, it instead returns `100`
    from SystemOne's raw result despite the same 101 grid values; the adapter
    preserves that value. The broader-range semantic miss remains open.
    Calibration digests match pinned material; typed extraction
    spans map to the exact
    source part and character range. d1-2B text+video returns a calibrated
    red/blue score vector; d1-Omni text+audio returns the expected typed count
    of three beeps. Every declared modality/output variant now has at least one
    exact adapter invocation. Missing and invalid audio output formats are
    rejected for every declared audio-output mode before host dispatch.
    d1-Omni numeric `42` passes on `[0, 100]`/step 1 and `[0, 200]`/step 2,
    but the same state returns `10` on `[0, 1000]`/step 10 and `7.874` on
    `[0, 1000]`/step 2; the adapter preserves both raw values. The broad-range
    semantic miss remains open.
    d1-2B passes the synthetic spatial rectangle through DAR when all four
    normalized edges are checked within 0.1. d1-Omni fails this stricter check:
    its right edge is 0.490 instead of 0.750 despite an explicit normalized
    full-box instruction; the earlier component-wise ±0.2 check was too loose.
    Broader spatial localization remains unqualified for d1-Omni. Both profiles
    now also pass
    a synthetic missing-date extraction through the DAR façade, returning
    `parse_state="missing"`, no value, no evidence, and zero found probability;
    calibration identity was verified. Both also pass one explicitly invalid
    date as `parse_state="parse_failed"` with high found probability and a
    source-matching evidence span, and a valid date as `parse_state="parsed"`
    with the exact normalized value and source span. Malformed request shapes,
    other malformed date forms, other d1 answer kinds, and complete semantic/
    bounds cases remain open. All six profiles now have a successful
    representative one-inference MPS snapshot; fit at larger effective bounds,
    concurrent load, and sustained memory pressure remain unqualified.
    Extended Audio/Omni `text+audio` probes exercised 384 output tokens: Audio
    generated 1,935,360 bytes/483,840 samples/20,160 ms and was admitted at an
    exact temporary duration cap of 20,160 ms; it was rejected at the default
    20,000 ms cap before publication. Omni published 337,920 bytes/84,480
    samples/3,520 ms under the same cap. Both outputs were read back and
    verified. The Audio text ended mid-repetition; Omni stopped much earlier,
    so neither probe establishes complete speech quality or a model maximum.
    These are host-specific test caps, not production limits; exact results
    and commands are in `qualification.md`.
    One LFM3-1.7B MPS/BF16 call also completed at the exact 16,384-byte
    temporary total-input cap (4,106 tokenizer input tokens) and reached the
    24-token output cap; memory observations are recorded in
    `qualification.md`. This is one text-only bound point, not broader fit or
    production-limit qualification.
    The VL synthetic video path also completed at its temporary four-frame
    and 1,000 ms caps through DAR, producing the expected description in 21
    tokens and revoking its input handle. Its MPS snapshot and exact command
    are recorded in `qualification.md`; the fixture decoder does not qualify
    production video decoding or other video bounds.
    The VL image row also passed through DAR at the exact temporary 4,096-pixel
    cap, returning the expected color in two generated tokens and revoking its
    receiver handle. Its host snapshot is recorded; this is not broad image or
    production memory qualification.
    The d1 probe now includes `--dar-facade` for bounded decision admission,
    exact weights-bound input handles, and receiver revocation. Its fake-backed
    smoke check passes text, image resolution/revocation, and rejection of an
    oversized text request before host dispatch; an exact-total-input boundary
    request is admitted and one extra byte is rejected. Exact d1 weight
    material digests are recorded in `qualification.md`. Exact MPS/BF16
    façade probes now pass for d1-2B text, image, video, and bounded numeric
    decisions, and d1-Omni image, audio, and bounded numeric decisions,
    including loaded calibration equality and media-handle revocation. The d1-Omni
    audio probe required a 262,144-byte temporary input cap to admit its
    4-second WAV; the original 65,536-byte cap rejected it before dispatch.
    Current-façade MPS reruns also reproduce d1-2B's incorrect `100` estimate
    for 42 bolts at `[0, 1000]`/step 10 and d1-Omni's `4` count with `[3, 4]`
    interval for identical audio when state is JSON rather than text. The raw
    typed outputs are preserved; these semantic blockers remain open.
    These representative rows do not close broad semantic or production-bound
    qualification.
    DAR's generation request boundary now has a focused regression check:
    exactly the effective total input-byte limit is admitted, while one byte
    over is rejected before adapter dispatch. This verifies the generic runner
    boundary only; it does not establish an LFM3 production limit or model fit.
    Parallel fake-adapter checks admit exact text output-byte and result-byte
    limits and reject one byte over for each before returning a result.
    LFM3-Audio and Omni text+audio input now both execute through the exact
    local adapter path using a generated 440 Hz
    tone; their outputs and exact commands are recorded in `qualification.md`.
    The Audio description did not match the pure tone, and Omni's result is only
    approximate, so this is invocation evidence rather than semantic acceptance.
    A separate 1.44-second locally synthesized English phrase is transcribed
    exactly by both Audio and Omni when the user text explicitly requests
    transcription; both exact speech probes are recorded in `qualification.md`.
    This does not qualify open-ended sound understanding, and the Audio
    checkpoint README's recommended ASR system-role prompt is not represented
    by the current user-text-only generation request.
    Both audio-input rows also pass through DAR's receiver-owned resolver with
    `--dar-facade`; exact weights-bound handles are revoked after completion.
    This proves receiver resolution/revocation for the one-second WAV under
    temporary qualification caps only.
    A repeat exact-phrase call for each profile also completed at the measured
    1,440 ms temporary audio-duration cap using the 50,180-byte WAV, returned
    the expected transcript, revoked its handle, and retained the host model.
    Per-profile MPS snapshots and commands are in `qualification.md`. These
    remain synthetic single-case measurements, not production sound limits.
  - Spec: FR-002–007; AC-001–005/007.
  - Plan: ADP-M4 per-profile evidence and profile feasibility records.
  - Depends on: M4.1.
  - Evidence: expected and observed normalized outputs, supported and denied
    modality combinations, effective input/output bounds, and model fit for
    each profile. Audio and omni include final audio-output evidence where
    advertised; both d1 profiles prove typed answer and calibration/evidence
    semantics.
  - Validation: use local synthetic inputs only; record exact invocation
    commands, outputs, failures, and environment. Do not use user media or
    remote inference.
- [x] M4.3 [qualification] Verify cooperative lifecycle and publication
  behavior for every profile.
  - Status: complete (2026-12-02). Lifecycle evidence is recorded for all six
    profiles within the approved host-owned in-process runtime boundary. All
    six profiles have exact local cancellation
    evidence. LFM3-1.7B/VL stop through Transformers stopping criteria; Audio
    and Omni stop through their custom runtime's text/audio streamer callbacks
    after one generated text token; separate audio-output probes stop on the
    first generated audio frame before publication. The synchronous d1-2B and
    d1-Omni paths suppress
    returned typed results when cancellation arrives after the host model call
    and before adapter mapping. In all six probes the host model remains
    bound. Twenty fresh-process d1 probes per profile armed a synthetic
    deadline immediately around the synchronous `SystemOne` host call. All
    forty calls returned uninterrupted and had their late results suppressed.
    Median expiry-to-suppression was 45.290 ms (d1-2B, range 34.014–179.779 ms)
    and 249.668 ms (d1-Omni, range 204.205–422.306 ms). These samples do not
    establish tail guarantees or forced inference interruption. Exact commands and status are in
    `qualification.md`. Three focused DAR façade tests
    pass for staged-audio discard on cancellation, late-result suppression, and
    redacted cleanup failures; they use synthetic adapters and do not establish rollback for
    text/VL host paths. Exact Audio and Omni `audio` and `text+audio` outputs
    now publish through canonical descriptors under host effective limits.
    Cancellation-after-stage probes discard each of the four outputs, retain
    the host model, and leave the profiles unavailable. Single-run cancellation
    timings are in `qualification.md`, not response guarantees. The
    unpublished candidate wheel based on the public DAR 0.1.21 branch also
    passes cancellation-after-stage probes for all four Audio/Omni output
    variants; each discards output and retains the host runtime. Repeated
    deadline observations are recorded but do not establish tail guarantees.
    DAR-owned media revocation and staged-output rollback are evidenced;
    retaining host-owned models is expected. Forced interruption, runtime-memory
    reclamation, runtime disposal, and tail guarantees are outside the approved
    boundary and are not additional acceptance requirements. Exact LFM3-1.7B
    and VL image rows also suppress a late result through the DAR façade
    after adapter return. The VL image input uses a material-bound receiver
    handle that is revoked after cancellation. The VL video row now also
    resolves a receiver-owned, weights-bound synthetic video payload through
    DAR; success and post-return cancellation both revoke it. Its probe-local
    decoder supplies four source-clocked frames, so this does not establish a
    production video decoder. Production-bound qualification remains open.
    Five fresh-process cooperative cancellation samples are recorded for each
    LFM3 generation profile in `qualification.md` (median 41.530 ms 1.7B,
    49.304 ms VL, and 0.065 ms each Audio/Omni). These are token-boundary
    observations, not general response guarantees. Audio/Omni post-stage DAR
    rollback measured 0.962 ms and 0.735 ms. Post-return DAR suppression
    measured 0.264 ms and 0.423 ms for 1.7B/VL. These are host observations,
    not latency guarantees. d1 post-return deadline suppression measured
    0.106 ms and 0.125 ms. Twenty fresh-process 100 ms synthetic deadlines per
    d1 profile expired during synchronous SystemOne calls and suppressed late
    results; the medians and ranges are recorded above. One-run 100 ms DAR
    deadlines also stop
    generation after one event for all four LFM3 profiles, suppress results,
    retain models, and revoke receiver media handles; observed post-deadline
    rejection intervals were 191.135 ms (1.7B text), 236.751 ms (VL image),
    166.462 ms (VL video), 134.289 ms (Audio), and 176.599 ms (Omni). These
    synthetic measurements are not guarantees. Twenty fresh-process samples
    per LFM3 deadline path are recorded in `qualification.md` (observed
    medians: 113.033 ms 1.7B text, 234.776 ms VL image, 169.005 ms VL video,
    120.039 ms Audio, 140.120 ms Omni). These do not establish a hard deadline
    or tail bound; neither is promised by the approved lifecycle contract.
    Runner revision `ffa94c08` defines the final context check as the last
    cooperative cancellation observation before publication. Tests confirm
    that cancellation detected before this check discards staged output,
    while a signal racing at promotion entry or immediately after commit leaves
    the completed result readable. Tail characterization and host-runtime
    reclamation are outside the approved lifecycle contract.
    Audio and Omni text+audio-input invocations also complete through DAR's
    receiver-owned audio resolver and revoke the input handle after success;
    this complements output rollback evidence but does not qualify cancellation
    or deadline cleanup during inference. Post-return synthetic cancellation
    suppresses each completed adapter result and revokes the same input handle;
    these one-run probes do not measure cancellation response during generation.
    Runner commit `0d76b335` corrected host effective-limit fallback for
    admission; `eabc9c30` also binds those effective limits into output staging.
    On 2026-12-02, rebuilt the isolated DAR 0.3.0 wheel from `eabc9c30` and
    reran canonical-descriptor MPS/BF16 façade probes for 1.7B text, VL
    text/image/video, and Audio/Omni `audio` and `text+audio` output. The
    Audio/Omni input probes imported current runner source directly. All passed
    under qualification-only host caps. VL and audio-input media handles were
    revoked; generated audio bytes were read back and verified. All six
    profiles are approved by owner for initial local inclusion despite the
    recorded limitations. An earlier stale
    same-version wheel lacked the admission fix, and the first current-source
    audio-output probe exposed the missing publisher-limit propagation; both
    environment and runner defects are now addressed. This closes canonical
    host-limit façade evidence for the four generation profiles; M4.2 semantic,
    modality, and bound qualification remains open.
  - Spec: FR-008; AC-005/007.
  - Plan: ADP-M4 lifecycle evidence and the approved DAR host/runtime boundary.
  - Depends on: M4.1 and M4.2.
  - Evidence: cancellation/deadline signaling, cooperative response,
    late-result suppression, DAR-owned media revocation and staged-output
    rollback, host-runtime retention, and permitted final-output publication.
    Host owns runtime disposal. Do not claim forced interruption of trusted
    in-process inference, runtime-memory reclamation, or tail-latency bounds.
  - Validation: record exact checks and host observations for each profile;
    failed or indeterminate DAR-owned cleanup keeps that profile unavailable.
- [x] M4.4 [release gate] Reconcile the compatibility matrix and record each
  profile's availability decision.
  - Status: complete (2026-12-02). Runner candidate
    `dce4129baa7fa61013c4c73776670a829f984932` is now published as a
    fast-forward on the DAR candidate branch. Its `0.1.21` wheel passed the
    full runner suite (3,196 passed, 4 skipped, 7 deselected) and Ruff. The
    adapter's `pyproject.toml`, `poetry.lock`, and CI now pin this exact SHA;
    Poetry's installed `direct_url.json` records matching requested and
    resolved revisions, and the adapter suite passes 331 tests with Ruff.
    The wheel SHA-256 and commands are recorded in `qualification.md`.
    Representative canonical MPS/BF16
    façade probes passed for text, VL video, Audio audio output, Omni
    text+audio output, and one d1-Omni typed audio decision. Post-return and
    in-call deadline suppression are recorded for both d1 profiles.
    Cancellation-after-stage discarded staged output for all
    four Audio/Omni output variants. M4.2 records all observed semantic and
    bounds outcomes; M4.3 lifecycle evidence is complete. On 2026-12-02 the
    owner approved all six profiles for initial local inclusion with these
    recorded limitations. Exact commit, digest, probe
    outputs, and limitations are in `qualification.md` and the
    [compatibility matrix](compatibility-matrix.md).
  - Spec: AC-001/005/007/008.
  - Plan: ADP-M4 exit/evidence.
  - Depends on: M4.0–M4.3.
  - Evidence: link each profile to its complete qualification record and
    record an explicit qualification outcome and owner release disposition.
    The 2026-12-02 owner decision approves initial local inclusion despite the
    recorded semantic failures and incomplete production-bound evidence.
    Reconcile `pyproject.toml` and `poetry.lock` with the consumable DAR artifact used for qualification;
    an isolated wheel from local runner source does not prove the declared
    upstream dependency can install and support the qualified path.
  - Validation: check the compatibility matrix against all six records and
    ensure the declared DAR source matches the validated artifact, the profile's
    current inclusion status matches the owner decision, and the documented
    limitations remain visible.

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

The user approved this implementation list on 2026-12-01 and separately
approved ADP-M4 on 2026-12-01. DAR dependency gates passed and ADP-M2.1/
ADP-M3.1 and fake-backed M3.2–3.7 work are complete. The user closed AC-009 by
owner on 2026-12-01; the historical evidence gap is documented and is no longer
an ADP-M3 exit item. ADP-M4 is authorized; its qualification tasks remain
incomplete until local materials, host/license acceptance, per-profile evidence,
and release decisions are recorded.
