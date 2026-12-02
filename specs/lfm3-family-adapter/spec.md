# LFM3 Family Adapter Specification

## Metadata

- Feature slug: `lfm3-family-adapter`
- Mode: guided
- Artifact type: proposed adapter feature specification
- Status: Approved; fake-backed implementation and validation complete.
  AC-009 is closed by owner and does not block ADP-M3 exit. ADP-M4 was
  approved on 2026-12-01; evidence collection is complete. On 2026-12-02,
  the owner approved all six profiles for initial local use with recorded
  semantic misses and unqualified production bounds accepted as limitations.
  This is not a claim of perfect accuracy, general production readiness, or
  qualification outside the documented host and probe conditions.
- Owner: dynamic-agent-adapters model-family boundary
- Date: 2026-11-30
- DAR dependency: `dynamic-agent-runner` spec
  `specs/multimodal-model-adapter-contracts/spec.md`

## Objective

Add one LFM3 family adapter distribution surface that binds each of the six
LFM3 variants to the matching DAR generation or multimodal decision contract.
The package shares family-level setup where semantics align, while each
variant declares its exact modality, output, and runtime capabilities.

## Users and problem

- **Users:** hosts that load approved local LFM3 model materials and compose
  them through DAR.
- **Problem:** the family shares a backbone but its variants have distinct
  modality processors, output forms, and task contracts. Treating them as one
  interchangeable text adapter would lose those differences and overstate
  capability.
- **Success:** callers select one exact model profile; DAR admits requests only
  when that profile supports the requested modality and operation; normalized
  text, media, or typed decision results reach the caller through DAR contracts.

## Target model profiles

These are the six first-release checkpoints described by Liquid AI's LFM3
release materials. Capability declarations must be checked against the exact
checkpoint revision and supported runtime selected during planning.

| Profile | Operation | Inputs | Outputs |
| --- | --- | --- | --- |
| `LiquidAI/LFM3-1.7B` | Generation | Text | Text |
| `LiquidAI/LFM3-VL-2B` | Generation | Text, image, video | Text |
| `LiquidAI/LFM3-Audio-2B` | Generation | Text, audio | Final text and/or audio |
| `LiquidAI/LFM3-Omni-2B` | Generation | Text, image, video, audio | Final text and/or audio |
| `LiquidAI/d1-2B` | Decision | Text/JSON state, image, video | Typed answers |
| `LiquidAI/d1-Omni-2B` | Decision | Text/JSON state, image, audio | Typed answers |

Primary model-family source: [Liquid AI LFM3 overview](https://www.liquid.ai/blog/lfm3).
Checkpoint sources: [LFM3-1.7B](https://huggingface.co/LiquidAI/LFM3-1.7B),
[LFM3-VL-2B](https://huggingface.co/LiquidAI/LFM3-VL-2B),
[LFM3-Audio-2B](https://huggingface.co/LiquidAI/LFM3-Audio-2B),
[LFM3-Omni-2B](https://huggingface.co/LiquidAI/LFM3-Omni-2B),
[d1-2B](https://huggingface.co/LiquidAI/d1-2B), and
[d1-Omni-2B](https://huggingface.co/LiquidAI/d1-Omni-2B).

## Functional requirements

- **[MUST] FR-001 — One family package:** The adapters package provides one
  discoverable LFM3 family namespace and explicit per-variant constructors or
  profiles. This does not require one monolithic class or one loaded model
  instance for all six checkpoints.
- **[MUST] FR-002 — Exact identity:** Every binding declares exact checkpoint
  ID and immutable revision/material identity. No model-name guessing,
  silent checkpoint substitution, or fallback between variants is allowed.
- **[MUST] FR-003 — Capability declaration:** Each profile reports only the
  modalities, output forms, operation, runtime, and limits verified for that
  checkpoint/runtime pair. A shared family label does not imply capability
  parity.
- **[MUST] FR-004 — DAR generation contract:** The text, VL, audio, and omni
  variants conform to the approved DAR generation contract, including safe
  handling of text and receiver-bound media inputs and normalized media outputs
  where supported.
- **[MUST] FR-005 — DAR decision contract:** The d1 variants conform to the
  approved DAR multimodal decision contract. They preserve typed answers and
  answer semantics; they do not stringify boxes, spans, estimates, selections,
  or scores as substitute results.
- **[MUST] FR-006 — Profile-specific preprocessing:** Image/video/audio
  preprocessing and audio codec handling are bound to the selected checkpoint
  and runtime. The adapter rejects unsupported sampling rates, layouts, output
  modes, or media combinations before model execution.
- **[MUST] FR-007 — DAR lifecycle ownership:** The adapter does not bypass DAR
  admission, approval, limits, deadlines, cancellation, tracing, result
  validation, or cleanup. A caller/host-created binding supplies the exact
  already-loaded runtime and processor associated with the admitted checkpoint
  material; this client adapter does not resolve paths, download or load
  arbitrary assets, or claim DAR's workflow-runner material verification for
  caller-owned objects. Where the DAR workflow-host material runner is used,
  its existing sealed binding remains authoritative. The adapter does not start
  services or prepare arbitrary weights.
- **[MUST] FR-008 — Safe model code:** Any executable model/processor code is
  immutable, versioned, and admitted through the host's approved material and
  runtime boundary. The adapter must not enable unpinned remote code loading or
  execute mutable Hub content implicitly.
- **[MUST] FR-009 — Optional dependencies:** Runtime dependencies are declared
  as narrow optional extras and documented per backend. Importing the package
  or using another profile must not require every model runtime or codec.
- **[MUST] FR-010 — No weight redistribution:** The adapter package does not
  bundle LFM3 weights. License acceptance and model-material acquisition remain
  explicit host responsibilities.
- **[SHOULD] FR-011 — Shared family code:** Common identity, capability, and
  DAR-boundary validation is shared only where it reduces duplicated policy;
  variant-specific processors and translations remain separate behind that
  family API.

## Acceptance criteria

- **AC-001:** The package defines exactly the six target profiles listed above,
  each with exact checkpoint identity and a declared runtime/capability set.
  A profile is advertised as available only after it passes its qualification
  criteria; no six-variant support claim is made until all six pass. An
  unqualified or unavailable profile fails explicitly without fallback.
- **AC-002:** For each profile, capability tests prove supported requests are
  translated to the correct DAR generation or decision operation and
  unsupported modalities/answer forms fail before dispatch.
- **AC-003:** d1 response tests preserve typed answer kinds and declared
  probability/calibration semantics; malformed or incomplete results are
  rejected by the DAR boundary.
- **AC-004:** Audio and omni tests cover final standalone text/audio output
  modes and verify processor/codec association with the selected checkpoint;
  no audio support is inferred from text-only success. Interleaved and
  streaming output are deferred.
- **AC-005:** Every selected backend is pinned to a declared, reproducible
  runtime version and one approved checkpoint/material revision per profile.
  The acceptance matrix records, for each profile, the pinned checkpoint,
  processor-code and runtime revisions, representative modality fixture,
  expected normalized output shape, invocation bounds and cleanup evidence,
  plus hardware where qualification depends on it. It also records
  backend-specific unsupported combinations.
- **AC-006:** Fake-backed tests cover identity, capability denial, malformed
  input/output, cancellation/deadline propagation, and redacted failures
  without downloading weights or contacting model services.
- **AC-007:** At least one locally executable, explicitly documented runtime is
  qualified for each of the six profiles before claiming six-variant support.
  Any hardware-specific live qualification is a separately recorded acceptance
  gate, not a unit-test dependency. Owner disposition (2026-12-02): all six
  profiles are approved for initial local inclusion despite individual
  semantic misses and incomplete production-bound coverage. These limitations
  must remain visible; inclusion does not imply a 100% correctness guarantee or
  unbounded/production qualification.
- **AC-008:** The six model profiles and processor-specific implementation
  details remain outside DAR core; the adapter exercises only DAR's approved
  public contracts.
- **AC-009 (closed by owner):** Implementation follows TDD: add focused failing contract tests
  for each acceptance behavior before implementing that behavior, observe the
  expected failure, then make the tests pass.

  **Owner disposition (2026-12-01): Closed by owner.** The historical
  pre-implementation RED evidence for some completed behaviors was not
  recorded and cannot be reconstructed truthfully. The owner accepts that
  evidence gap for this implementation; AC-009 no longer blocks ADP-M3 exit.
  This closure does not claim the missing RED/GREEN evidence exists. Continue
  test-first development for new behavior under repository policy.

## Boundaries

### In scope

- One family adapter surface with six explicit profile bindings.
- Text, image, video, and audio inputs as supported by each variant.
- Text/audio generation and typed d1 decisions as advertised by the exact
  checkpoint/runtime profile.
- Runtime-specific capability, dependency, and compatibility records.
- Fake-backed contract tests and a backend qualification matrix.

### Out of scope

- Changing or bypassing DAR's model material verification, policy, lifecycle,
  or public contracts.
- Adding Liquid AI model names, token formats, processors, codecs, or answer
  variants to DAR's generic core.
- Training, fine-tuning, quantization/conversion, model downloads, hosting
  services, automatic hardware selection, and automatic fallback.
- Streaming generation or persistent model sessions in the first adapter
  slice.
- Claims that one backend, hardware target, or license posture applies to all
  six variants without separate evidence.

## Dependencies and assumptions

- **Dependency:** The DAR contract spec is approved and implemented before
  adapter code begins. This spec does not authorize a temporary adapter-local
  imitation of the pending DAR contract.
- **Assumption:** The six profiles may use more than one backend; the adapter
  API remains stable while each profile declares its own supported runtime.
- **Assumption:** The first implementation is local and host-material-bound.
  A hosted API route would be a separate adapter profile and security review.
- **Assumption:** Official checkpoint cards are the authoritative source for
  modality/task claims; compatibility must be rechecked against pinned
  revisions during planning.

## Open questions for the plan gate

- Which local backend/runtime versions can support at least one configuration
  for each of the six profiles under the current DAR material and execution
  boundaries?
- Do d1's extraction spans, numeric intervals, and spatial coordinates map to
  the proposed generic DAR result types without loss of meaning?
- Which interleaved audio modes can a selected backend support? Interleaved
  output is deferred; final standalone text and/or audio are in scope.
- Which checkpoint and executable processor-code revisions are approved and
  reproducibly lockable?

## Review checklist

- [x] Confirm the six checkpoint IDs and the per-profile capability table.
- [x] Confirm local/material-bound scope and no model-weight redistribution.
- [x] Approve the DAR contract dependency and answer-type mapping before
  implementation planning.
- [x] Keep initial runtime/backend selection in the plan; this spec makes no
  unverified runtime claim.

## Review-to-readiness record — 2026-12-01

- Council used the system-design triad roster (Ada, Feynman, Torvalds). Feynman
  and Torvalds completed independent reviews and challenged each other's
  findings; Ada's worker stalled, so that perspective was completed as a
  sequential fallback. The reviewers found the host runtime
  ownership seam unclear, audio-output scope ambiguous, all-six qualification
  claim insufficiently staged, and evidence contents underspecified. These
  are addressed in FR-007, AC-001, AC-004, and AC-005. Ponytail review agreed
  and also confirmed that the spec must keep the distinction between
  caller-owned client runtimes and DAR's sealed workflow-runner materials.
- Disposition: review findings were addressed before approval. The user
  approved planning on 2026-12-01. Implementation depends on the approved plan,
  approved tasks, and the implemented DAR contract. No code or tests were run
  because this is a specification review.

## Approval record — 2026-12-01

The user approved this specification and authorized coordinated plan creation.
This approval covers planning only; it does not authorize implementation or
runtime qualification.

Plan review adds the ADP-M2 six-profile mapping as evidence for the DAR spec's
clarified AC-008 completion check. This records how the already-approved LFM3
profiles fit the generic contract; it does not change target profiles or
adapter behavior. The user confirmed the clarified AC-008 and approved both
coordinated plans on 2026-12-01.

The coordinated discovery/design task lists passed review-to-readiness on
2026-12-01. Review corrections were limited to independent profile sequencing,
evidence organization, and repository edit ownership; no requirement or
acceptance criterion changed. The user approved both discovery/design task
lists on 2026-12-01; implementation tasks and source changes remain separately
gated.

ADP-M1 documentary evidence is recorded in
[`profile-feasibility.md`](profile-feasibility.md) and its six linked profile
records. All six candidate profiles remain unresolved; this does not change
their approved target modalities or claim runtime availability or qualification.

Post-discovery review on 2026-12-01 keeps those feasibility blockers distinct
from the DAR contract mapping gate. The provisional ADP-M2 mapping may record
unresolved or unavailable profiles, provided it preserves known contract
semantics and does not claim support. A generic contract-semantic or authority
gap still blocks the mapping checkpoint and returns to DAR for reconciliation.
No target profile, modality, requirement, or acceptance criterion changed.

The approved lifecycle boundary assigns DAR enforcement of declared input/output
bounds, cancellation signaling, invocation-media access revocation, suppression
of late results, and invocation-owned cleanup. The host owns runtime memory/time
enforcement and the runtime's cooperative responsiveness. This contract does
not promise forced interruption of trusted in-process inference. Runtime
qualification evidence remains required before any profile is available; the
current documentary evidence qualifies none.
