# LFM3 Family Adapter Implementation Plan

## Status and authority

- Mode: implementation; ADP-M1, ADP-M2, and fake-backed ADP-M3.1–3.7
  implementation/validation complete. AC-009 is closed by owner. Approved
  ADP-M4 evidence collection is complete; the owner approved all six profiles
  for initial local inclusion on 2026-12-02 with recorded limitations.
- Discovery/design tasks: [`tasks.md`](tasks.md); approved and completed.
- Implementation tasks: [`implementation-tasks.md`](implementation-tasks.md);
  approved and fake-backed scope complete.
- The user approved the [adapter specification](spec.md) and the coordinated
  DAR contract specification for planning on 2026-12-01, then approved this
  discovery/design task list for execution. Fake-backed ADP-M3 implementation
  and the separate ADP-M4 host qualification are authorized. ADP-M4 findings
  and the owner inclusion decision for all six profiles is in
  [`qualification.md`](qualification.md); all profiles are enabled for local use
  with the documented limitations.
- Upstream authority:
  [DAR contract spec](../../../dynamic-agent-runner/specs/multimodal-model-adapter-contracts/spec.md)
  and [coordinated DAR plan](../../../dynamic-agent-runner/specs/multimodal-model-adapter-contracts/plan.md).
- Dependency order: provisional DAR-M1 design freeze → reviewed six-profile
  ADP-M2 mapping and DAR-M1 exit → DAR-M2/M3/M4 implemented and
  tested contracts, lifecycle and typed decisions → DAR-M5 consumable pinned
  distribution → ADP-M3 source
  implementation. ADP-M1 evidence gathering can overlap DAR-M1, but its
  relevant source semantics must be available before DAR-M1 exits. ADP-M2
  creates a provisional six-profile mapping before DAR-M2, then rechecks it
  against implemented DAR exports before DAR-M5 exits. Neither permits early
  adapter implementation.
- The user confirmed the clarified DAR AC-008 and approved both plans on
  2026-12-01, then approved both discovery/design task lists. ADP-M1 and
  provisional ADP-M2 are complete; the DAR D1.2 provisional design was mapped
  and reviewed. The implementation task list is approved. Fake-backed ADP-M3
  implementation and ADP-M4 host-runtime qualification are separately
  authorized; profile availability still requires independent passing evidence.

## Objective

Deliver one discoverable LFM3 family surface with exactly six explicit profiles,
using DAR's separate generation and typed-decision contracts. Each available
profile binds one exact checkpoint/material identity to one reproducible local
runtime and processor configuration. Six-profile support is claimed only when
all six profiles pass deterministic conformance and separate local runtime
qualification. AC-009's historical TDD evidence gap is closed by owner and
does not satisfy or replace runtime qualification evidence.

## Current state

- This repository packages adapters on DAR public contracts. Existing examples
  include `qwen3_mlx_tools.py`, which consumes caller-loaded model/tokenizer
  objects, and `decision_adapters/laya_mlx_decision_adapter.py`, which maps
  typed decisions from a host-loaded engine. They demonstrate ownership and
  fake-backed testing patterns, not LFM3 runtime compatibility.
- `pyproject.toml`, `poetry.lock`, and `.github/workflows/ci.yml` pin DAR
  revision `dce4129baa7fa61013c4c73776670a829f984932` (package version
  0.1.21), including effective host-limit admission and output staging. The
  installed distribution provenance and export probe are recorded under
  ADP-M3.1.
- The public package exports live in `src/dynamic_agent_adapters/__init__.py`.
  The `dynamic_agent_adapters.lfm3` namespace now exports the six exact
  profiles, generation adapter, and typed d1 mapper. ADP-M4 evidence is complete;
  all six profiles are enabled for initial local use by owner decision, with
  semantic misses and unqualified bounds documented as limitations.
- Existing tests are pytest fakes; CI validates installed wheels on Python
  3.13 and 3.14. The declared Python range excludes 3.14.1. The existing
  optional `mlx` extra is for the existing MLX integration; its presence proves
  nothing about LFM3 or d1.
- ADP-M1 recorded immutable checkpoint revisions and Transformers candidates;
  ADP-M3 records exact profiles, capability rows, d1 calibration-file
  digests, and fake-backed DAR contract adapters. ADP-M4 admitted all six
  snapshots and confirmed license acceptance. Three hash-checked runtime
  candidates are recorded; offline probes loaded all six model classes and
  processors, moved BF16 model weights to MPS, and loaded both generation
  codecs on CPU. d1 requires AutoConfig-first processor registration. Exact
  adapter probes now cover LFM3-1.7B text, VL text/image/video, Audio and Omni
  audio input and audio output, plus Omni image+audio/video+audio rows with
  and without text. A non-silent synthetic speech fixture now tests one
  audiovisual semantic case across all four Omni combinations. d1-2B
  text/JSON/image/video choices and text
  spans, and d1-Omni text/JSON/image/audio typed answers. Controlled A/B probes isolated
  incoherent LFM3-1.7B text and repeated VL image output to Transformers
  5.26.0.dev0; both direct answers pass under 5.23.0. Audio and Omni also
  stop cooperatively in text and audio-output generation; both d1 adapters
  suppress results when cancellation arrives after the synchronous model call.
  Every declared modality/output variant now has at least one exact adapter
  invocation. A no-weight adapter-boundary probe now enumerates undeclared
  input-modality/output-mode pairs for each profile and rejects each before
  context or host dispatch; it also rejects missing and invalid formats on
  each declared audio-output mode. Malformed inputs, complete answer semantics,
  effective bounds, and sustained/max-bound fit evidence remain open.
  Representative successful single-inference MPS snapshots are now recorded
  for all six profiles; they do not prove maximum-bound, concurrent, or
  sustained-load fit.
  d1-Omni audio count differs between text and JSON representations even when
  their natural language content and the synthetic clip are identical. The
  d1-2B numeric probe returns the exact synthetic count under `[0, 100]` and
  `[0, 200]`, but returns `100` for the same 42-bolt state under `[0, 1000]`/
  step 10. The broad-range failure and d1-Omni's JSON-state interval `[3, 4]`
  for the three-beep input have now both been reproduced through canonical
  DAR façade calls; the adapter preserves the model's raw typed values. d1
  MPS/BF16 façade calls also pass for d1-2B text/image/video/numeric and
  d1-Omni image/audio/numeric, verify loaded calibration against pinned local
  files, and revoke receiver-owned media. Broad numeric semantics, JSON/text
  stability, and other answer semantics remain documented accepted limitations
  under the owner's local-inclusion decision.
  M4.3 now has d1 deadline-expiry suppression evidence for both decision
  profiles: twenty fresh-process timers expired during each synchronous
  SystemOne call, and the adapters suppressed late results after return.
  Median expiry-to-suppression intervals were 45.290 ms (d1-2B) and
  249.668 ms (d1-Omni); the observed ranges were 34.014–179.779 ms and
  204.205–422.306 ms, respectively. These samples do not establish tail or latency
  guarantees. Exact LFM3-1.7B
  text and VL image DAR late-result
  suppression with receiver-owned input-handle revocation, and
  Audio/Omni DAR publication plus post-stage rollback under qualification-only
  caps. Five fresh-process token-boundary cancellation samples and twenty
  deadline samples per LFM3 path are recorded. Post-stage rollback and
  post-return suppression timings remain single-run observations; none is a
  latency guarantee. DAR-owned media revocation and staged-output rollback are
  evidenced across all six profiles. Host-owned model retention is expected;
  forced interruption, runtime-memory reclamation, runtime disposal, and tail
  guarantees are outside the approved boundary. M4.2 and M4.3 evidence is
  complete; recorded semantic and bound failures keep every profile
  unavailable.
  Runner commit `0d76b335` lets host effective limits fill profile fields left
  unset; `eabc9c30` also applies those limits during output staging. Canonical
  descriptor façade probes now pass on MPS for 1.7B text, VL text/image/video,
  Audio/Omni audio input, and Audio/Omni `audio`/`text+audio` output under
  qualification-only caps. These observations do not set production limits or
  close broader semantic or bound gates.
  Extended 384-token Audio/Omni `text+audio` probes then exercised the output
  caps near the temporary host boundary. Audio produced 1,935,360 bytes,
  483,840 samples, and 20,160 ms; the DAR façade rejected this output at the
  default 20,000 ms cap before publication and published/read back the same
  payload when the temporary duration cap was raised to exactly 20,160 ms.
  Omni published/read back 337,920 bytes, 84,480 samples, and 3,520 ms under
  that cap. Audio text ended mid-repetition; Omni stopped much earlier, so
  neither run proves complete speech quality or a model maximum. These
  measurements are host observations and do not set production limits. Exact
  commands and memory snapshots are in `qualification.md`.
  All four generation profiles also stop cooperatively under 100 ms DAR
  deadlines, suppress the late result, retain the host model, and revoke
  receiver media handles. Twenty fresh-process samples for each generation
  path are recorded in the qualification record; measured medians range from
  113.033 ms to 234.776 ms. This is not a deadline or tail latency guarantee.
  Runner revision `ffa94c08` defines the final context check as the last
  cooperative cancellation observation before output promotion; a cancellation
  racing after that check loses to a successful atomic commit. Focused tests
  cover cancellation detected before the check, at promotion entry, and after
  promotion. Lifecycle evidence covers cooperative cancellation, late-result
  suppression, DAR-owned media revocation, and staged-output rollback. Repeated
  timing samples are observations only; tail guarantees, forced interruption,
  runtime disposal, and runtime-memory reclamation are outside the approved
  boundary. M4.2/M4.3 evidence and M4.4 decisions are complete. The initial unavailable
  decisions were superseded by the owner's 2026-12-02 approval for local
  inclusion with the recorded semantic and bounds limitations.

## Scope and ownership

In scope: the six spec profiles, exact identity and capability declarations,
profile-specific preprocessing and normalization, optional backend dependencies,
fake-backed tests, documentation, and a per-profile qualification matrix.

Out of scope: downloads or loading by this adapter, weight redistribution,
training, conversion, quantization, services, automatic hardware selection or
fallback, streaming/interleaved output, persistent sessions, and changes to DAR
policy, material verification, or generic public contracts. Tool calling is not
inferred from family membership or from existing Qwen3 support.

| Owner | Responsibility |
| --- | --- |
| Host | Acquire/admit exact materials and executable code; accept licenses; create and supply the exact already-loaded runtime and associated processor/codec; own their lifetime and enforce runtime memory/time limits while ensuring cooperative responsiveness. |
| DAR | Capability admission and declared input/output bounds; invocation-bound media resolution/publication; cancellation signaling, media-access revocation, late-result suppression, tracing/redaction, normalized result validation, and invocation-owned cleanup. It does not force-stop trusted in-process inference. Its sealed workflow-host binding remains authoritative when used. |
| Adapter | Verify supplied binding metadata against a selected qualified profile; translate admitted DAR inputs through that profile's runtime/processor; cooperate with cancellation and normalize outputs through DAR public types. |

Binding metadata is an explicit host assertion for caller-owned objects, not
cryptographic proof of their loaded weights and not DAR workflow material
verification. A mismatched or unavailable profile fails explicitly before model
execution; no fallback, mutable remote code loading, or asset resolution occurs.
On cancellation, DAR signals the invocation, revokes its media access, suppresses
any late result, and cleans invocation-owned media and intermediate state. The
adapter/runtime must cooperate with the signal; the host owns enforcement of
runtime memory/time limits and responsiveness. Cleanup must not unload
caller-owned engines.

## Architecture and affected surfaces

Use one family namespace under `src/dynamic_agent_adapters/lfm3/` with six
explicit bindings. Its public surface is `LFM3_PROFILES`, `get_lfm3_profile`,
`LFM3GenerationAdapter`, `match_generation_variant`, and `map_d1_answers`.
Keep common identity/capability checks small; split processor-specific code only
where actual runtime differences require it. Do not build a generic backend
registry or family-wide runtime abstraction in advance.

```text
host-selected exact profile + preloaded runtime + associated processor/codec
    → adapter binding checks and declared capability profile
DAR admitted generation request OR admitted typed-decision request
    → invocation-bound DAR media access
    → profile-specific preprocessing → supplied runtime
    → profile-specific normalization → DAR validation/publication
    → final text / receiver-owned audio handle OR typed decision result
```

Generation and decision use distinct DAR operations. Media bytes, provider paths,
raw runtime objects, and opaque vendor payloads never substitute for normalized
workflow results. Audio generation uses DAR's bounded receiver-owned publication
path, including rejection/cleanup of partial or failed output. Validate declared
sample rates, layouts, formats, combinations, and output modes before executing
the model. Do not add a second deadline, approval, or media lifecycle system.

Expected touch points after task approval:

- New family source modules, public exports, and focused tests under `tests/`.
- `pyproject.toml`, `poetry.lock`, and `.github/workflows/ci.yml` for the
  compatible DAR pin and narrowly optional, reproducible runtime requirements.
- `README.md` and `docs/files/index.rst` for binding examples and capability
  limits; generated `docs/source/` follows the repository docs build.
- Feature-local records: [`compatibility-matrix.md`](compatibility-matrix.md)
  and [`qualification.md`](qualification.md). The opt-in command is selected
  only after the admitted local material and host binding are identified.

Reuse current import/distribution tests as patterns. Existing external, native,
Qwen3, and decision adapter behavior remains unchanged. Do not copy their old
DAR types into an adapter-local replacement for the pending contracts.

## Milestones and dependencies

### ADP-M1 — Establish profile/runtime feasibility

Owner: adapter maintainer with host/runtime owner. Dependencies: approved
coordinated plans and approved discovery tasks; no dependency on unfinished DAR
implementation for read-only evidence gathering. ADP-M1's modality and answer
semantic evidence is an input to DAR-M1 and must be available before DAR-M1
exits.

For every row below, inspect the official checkpoint card and executable
processor/runtime documentation at immutable revisions. Record source links,
exact versions and API signatures, model/code licenses, Python/platform support,
local invocation feasibility, input/output shapes, cancellation behavior,
processor/codec associations, limits, and unsupported combinations. Reading a
model card is evidence discovery, not runtime qualification. Do not install,
load, download, or execute model code as part of read-only discovery.

| Exact target profile | Operation and required acceptance coverage | ADP-M1 candidate status |
| --- | --- | --- |
| `LiquidAI/LFM3-1.7B` | Generation: text → text | Initial 5.26.0.dev0 candidate failed controlled generation; 5.23.0 passes the direct-answer probe; recorded correctness/format misses keep it unavailable; see [evidence](profile-feasibility/profiles/lfm3-1.7b.md) |
| `LiquidAI/LFM3-VL-2B` | Generation: text/image/video → text | Initial 5.26.0.dev0 candidate failed controlled generation; 5.23.0 passes text/image/video probes; production decoder and bounds evidence remain unqualified; see [evidence](profile-feasibility/profiles/lfm3-vl-2b.md) |
| `LiquidAI/LFM3-Audio-2B` | Generation: text/audio → final text and/or audio | Transformers 5.20.2 candidate; unresolved; see [evidence](profile-feasibility/profiles/lfm3-audio-2b.md) |
| `LiquidAI/LFM3-Omni-2B` | Generation: text/image/video/audio → final text and/or audio | Transformers 5.20.2 candidate; unresolved; see [evidence](profile-feasibility/profiles/lfm3-omni-2b.md) |
| `LiquidAI/d1-2B` | Decision: text/JSON state, image/video → typed answers | Transformers 5.23.0 candidate; unresolved; see [evidence](profile-feasibility/profiles/d1-2b.md) |
| `LiquidAI/d1-Omni-2B` | Decision: text/JSON state, image/audio → typed answers | Transformers 5.23.0 candidate; unresolved; see [evidence](profile-feasibility/profiles/d1-omni-2b.md) |

Required modalities do not imply that every combination is supported. Discover
and explicitly declare combinations and output modes per runtime. Check d1
answer kinds and units against exact source behavior, including spans,
intervals, spatial coordinates, probabilities, and calibration claims.

Exit/evidence: six-row candidate feasibility record with immutable sources and
an explicit disposition for every unknown, including source-backed modalities,
output forms, d1 answer semantics, and runtime feasibility. An unavailable
runtime or incompatible Python/platform requirement blocks that profile; retain
an explicit unavailable state and escalate any scope or compatibility change.
It does not authorize substitution or a six-profile completion claim. The
read-only evidence work may overlap DAR-M1, but DAR-M1 cannot freeze the generic
contract before the relevant modality and answer-semantic evidence is supplied.

The completed documentary matrix is
[`profile-feasibility.md`](profile-feasibility.md). It records pinned evidence
and candidate Transformers revisions, but selects no shared runtime and marks
all six profiles unresolved. Runtime compatibility, host object identity,
license acceptance, media bounds, and cooperative cancellation/cleanup evidence
remain blockers; no profile availability or qualification is claimed.

The provisional ADP-M2 mapping records profiles as unresolved or
unavailable for these feasibility blockers. They do not by themselves prevent
the design checkpoint if the mapping preserves every known contract semantic
and makes no availability claim. A generic contract, semantic, or authority
gap blocks T2.3 and returns to the DAR owner for reconciliation.

The DAR D1.2 lifecycle choice is settled: DAR bounds invocation inputs/outputs,
signals cancellation, revokes invocation media access, suppresses late results,
and cleans invocation-owned state; the host owns in-process runtime
memory/time enforcement and cooperative responsiveness. ADP-M2 has completed
its provisional mapping against D1.2. Its six rows use those guarantees and do
not imply forced interruption or profile availability.

### ADP-M2 — Map profiles to the provisionally frozen DAR design

Owner: adapter maintainer; DAR maintainer resolves generic contract gaps.
Dependencies: ADP-M1 evidence and the DAR D1.2 provisional design freeze (now
available). This
milestone has two evidence points: a reviewed provisional mapping before
DAR-M1 closes and DAR-M2 source work, with D1.3 accepting the candidate design
or reopening an affected decision; then
a final recheck against the actual exports and contract-test results after
DAR-M2/M3/M4. It is mapping and planning work only, not source implementation.

Map each supported runtime input/output to exact exported type/module names,
capability fields, invocation media access/publication, lifecycle signals, and
error behavior identified by DAR-M1. Identify exact source/test paths and narrow
optional extras. Resolve final namespace and constructors here. Preserve d1
source-part identity, offset units, audio interval units, normalized coordinate
meaning, timestamps, and score semantics without lossy strings or guessed
calibration. Never attach video capability to d1-Omni by analogy.

Provisional exit/evidence before DAR-M2: append a reviewed six-row mapping to
this plan's ADP-M2 record. Each row records the model profile, declared
operation/modalities/output forms, proposed DAR public types, d1 answer/evidence
semantics where applicable, unsupported combinations, and unresolved gaps.
There must be no known semantic or authority gap. If a mapping loses meaning,
return the issue to the DAR contract owner and reconcile specs/plans before
contract implementation.

#### Provisional ADP-M2 six-profile mapping — 2026-12-01

This mapping targets the candidate API in the DAR D1.2 design record. Names
are design targets, not implemented/exported symbols. All six rows are
**unresolved/unavailable pending host/runtime and media qualification**; none
claims support. Capability declarations must use exact
operation × input-combination × output-mode variants, not a Cartesian product.

| Profile | Candidate DAR mapping and preserved meaning | Unsupported combinations and remaining blockers |
| --- | --- | --- |
| `LiquidAI/LFM3-1.7B` | Generation via `ModelGenerationRequest`/`ModelGenerationResult` and `ModelGenerationAdapterProtocol.generate`; one text input part and final text output (`ModelCapabilityVariant`). Map bounded prompt and generated continuation to DAR text fields. Context deadline/cancellation is polled cooperatively between generated tokens; cancellation detected after model return suppresses the adapter result. The text row also suppresses a completed result after adapter return through the DAR façade under qualification-only caps. A representative 42-answer probe recorded MPS allocator memory after inference. | No media or typed-decision output. Transformers 5.26.0.dev0 failed a controlled generation probe; 5.23.0 returns the expected `42` for a simple arithmetic probe. Live exact-checkpoint MPS/BF16 cancellation stops after one token. Broader semantic/resource-bound coverage, production bounds, and peak/sustained memory remain unresolved. |
| `LiquidAI/LFM3-VL-2B` | Generation via the same generation contracts. Candidate variants are text→text, text+image→text, and text+video→text only where source-backed input shape is preserved. Images resolve from invocation-bound `ModelMediaInputReference`; generated final text is validated before return. Context deadline/cancellation is polled cooperatively between generated tokens; cancellation detected after model return suppresses the adapter result. The image row resolves a material-bound DAR input handle and revokes it after cancellation under qualification-only caps. A representative red-image probe recorded MPS allocator memory after inference. | Do not infer image+video or other multi-input combinations. Sampled video timestamps are represented only at source-supported 100 ms precision; DAR's millisecond timestamp field must not imply finer source precision. Transformers 5.26.0.dev0 failed controlled probes; 5.23.0 passes text, image, and video cases. Live image-text cancellation stops after one token. Production video decoding, media bounds, and peak/sustained memory remain unresolved. |
| `LiquidAI/LFM3-Audio-2B` | Generation via `ModelGenerationRequest`/`Result`. Candidate exact variants: text→text, text→audio, text→text+audio, and text+audio→text only where the pinned row supports the respective task. Audio output is staged through `ModelOutputPublisher` as declared mono float PCM at 24 kHz, then returned as `ModelMediaOutputHandle`; final text and audio must come from the same completed invocation. | Do not claim streaming/interleaving. Input/output file, duration, byte/sample bounds and codec/runtime fit remain unknown. Source rejects custom stopping criteria and non-inert `max_time`; host/runtime cooperative cancellation and cleanup evidence is unresolved. |
| `LiquidAI/LFM3-Omni-2B` | Generation contracts with exact `ModelCapabilityVariant` rows for only source-backed combinations; text output and/or final mono float 24 kHz audio use `ModelGenerationResult` plus receiver-published media handles. Timestamped video groups remain bounded input material, not a claim of millisecond-accurate frame provenance. | Do not declare the structural image+video, image+video+audio, or unrestricted four-way combinations without task evidence. No streaming/interleaving claim. Transformers 5.20.2, processor/codec association, media limits, host identity, and cooperative stop/cleanup remain unresolved; source rejects custom stopping criteria and non-inert `max_time`. |
| `LiquidAI/d1-2B` | Decision via `ModelDecisionRequest`/`ModelDecisionResult`, one exact text/JSON-state part plus only declared image/video parts. Map `noul` to `ModelProbabilityAnswer`; exclusive choice to `ModelChoiceAnswer` or normalized `ModelScoreVectorAnswer`; independent multiple choice to `ModelOptionSelectionAnswer`; ordinal score to `ModelOrdinalRatingAnswer`; text/date/number reads to corresponding nullable extraction/estimate answers; boxes to `ModelSpatialAnswer` with presence, localization confidence, count/lower-bound and P(count≥k) retained. JSON evidence offsets are half-open Unicode code-point offsets into the exact rendered JSON part; spatial coordinates are normalized against the sole bound image in canonical orientation. | No media timestamp/evidence is returned by the source; video inputs must not imply `VideoRegionEvidence`. Enforce one unambiguous JSON/text source part and explicit source binding or reject evidence whose part cannot be resolved. Preserve date vs media time, found vs parse failure vs abstention, probability vs confidence vs score, central quantile intervals, and `boxes.at_least`. A synthetic numeric estimate returns `42` on an explicit `[0, 100]` grid; broad-range estimates remain unqualified. Twenty fresh-process 100 ms deadlines expired during the synchronous SystemOne call; late results were suppressed. The median was 45.290 ms (range 34.014–179.779 ms), not a tail or latency guarantee. |
| `LiquidAI/d1-Omni-2B` | Same decision answer union as d1-2B, with text/JSON-state plus declared image and/or audio input variants. Preserve exact answer/question order and same distinctions between probabilities, confidence, found, parse state, ordinal readout, estimate interval and spatial box measures. | Video is explicitly excluded. No audio interval/evidence is exposed; do not manufacture `AudioIntervalEvidence`. Image source association is not explicit in returned answers and is only mappable when request binding makes the single image unambiguous. Twenty fresh-process 100 ms deadlines expired during the synchronous SystemOne call; late results were suppressed. The median was 249.668 ms (range 204.205–422.306 ms), not a tail or latency guarantee. |

Cross-profile design disposition: the candidate public shapes can represent the
source-backed operation/result families without vendor payloads or meaning
collapse, provided adapters reject unsupported variants and DAR validates exact
part identity/order. The pinned sources do not establish full qualified runtime
behavior, declared resource bounds, host association, or lifecycle handling
across all profiles; those remain availability gates. Live cooperative
stopping is now evidenced for LFM3-1.7B and LFM3-VL only. Audio/Omni and d1
evidence does not yet establish the required host behavior.
A profile whose host cannot evidence the approved lifecycle remains unavailable.
No generic contract-semantic gap is identified by this provisional mapping.

#### Final ADP-M2.1 contract witness — 2026-12-01

DAR owner rechecked the six rows against the implemented public exports,
validators, lifecycle façade, and contract tests in the sibling runner
candidate based on upstream `develop` at `8d14fb79`. The API is exported by
the `dynamic_agent_runner` package root and
covered by the public-only interoperability fixture and focused contract and
execution tests: exact `ModelCapabilityVariant` rows;
`ModelGenerationRequest`/`ModelGenerationResult` and
`ModelGenerationAdapterProtocol`; `ModelDecisionRequest`/`ModelDecisionResult`
and `ModelDecisionAdapterProtocol`; `ModelInputPart` and opaque
`ModelMediaInputReference`; `ModelOutputPublisher` and
`ModelMediaOutputHandle`; question answer kinds, options, units, and bounds;
closed typed answers; source-part evidence; material-bound calibration;
`ModelAdapterExecutionContext`; and the generation/decision execution façade.

| Profile group | Implemented DAR mapping witness | Remaining disposition |
| --- | --- | --- |
| LFM3-1.7B | One exact text→text generation variant; arithmetic and factual smoke prompts return expected answers; bounded request parameters and text output; cooperative cancellation and a 100 ms façade deadline stop after one token. Twenty fresh-process deadline samples are recorded (median 113.033 ms). The canonical-descriptor façade path passes with host-supplied qualification caps. | One number-only arithmetic prompt returns a derivation plus duplicate answer under both default generation and the checkpoint card's general sampling settings; a stricter single-integer prompt returns the incorrect value `39` through the published DAR candidate. The documented Math & STEM preset also leaves the duplicate answer when thinking is disabled. A controlled `enable_thinking` A/B finds the correct final `42` only after a reasoning preamble (53–62 tokens); 24 tokens truncates the response. Formatting and correctness remain semantic misses approved by owner as local-use limitations; broad semantic/resource-bound coverage and production bounds remain unqualified. |
| LFM3-VL-2B | Separate text, text+image, and text+video input rows map to text output; synthetic red/blue/green image color and video smoke paths pass. Image/video rows resolve receiver-owned handles through DAR. The canonical-descriptor text/image/video façade rows pass with host-supplied qualification caps. Cancellation and a 100 ms façade deadline stop generation after one token; success, late cancellation, and deadline expiry revoke the media handle. Twenty fresh-process samples are recorded for image (median 234.776 ms) and video (169.005 ms). | Combined image+video is not implied. Preserve source-supported 100 ms video precision. The thinking-enabled image probe returned an incomplete preamble at the 24-token cap; the default template returns the expected color. Production bounds and production decoder qualification remain unqualified and are accepted local-use limitations under the owner decision. |
| LFM3-Audio-2B | Exact generation rows can publish text and/or audio; output format is declared in the exact variant, media handles carry bounded bytes/sample count/duration, and publication is atomic. Canonical-descriptor `audio` and `text+audio` façade rows publish and read back under host-supplied qualification caps. An extended 384-token read-aloud probe published/read back 1,935,360 bytes at exactly 20,160 ms; it failed closed at the 20,000 ms cap before publication. Its text ended mid-repetition. Cancellation after staging discards both output modes; English phrase transcription, receiver-owned input resolution, and cooperative stop on a 100 ms façade deadline are also observed under qualification-only caps. Twenty fresh-process samples are recorded (median 120.039 ms). | No streaming/interleaving. The pure-tone description is inaccurate, and the model README's ASR system-role example is not represented by the current user-text-only request. The stress probe does not prove complete speech quality, a model maximum, production bounds, or complete modality/semantic coverage. |
| LFM3-Omni-2B | Same generation and receiver-media contracts support only individually declared text/image/video/audio combinations and final text/audio outputs. Canonical-descriptor `audio` and `text+audio` façade rows publish and read back under host-supplied qualification caps. An extended 384-token read-aloud probe published/read back 337,920 bytes and 3,520 ms under the 20,160 ms temporary cap; the model stopped far earlier than Audio-2B. Cancellation after staging discards both output modes; English phrase transcription, receiver-owned input resolution, and cooperative stop on a 100 ms façade deadline are also observed under qualification-only caps. Twenty fresh-process samples are recorded (median 140.120 ms). | No inferred Cartesian product or millisecond frame-provenance claim. The stress probe does not prove complete speech quality or a model maximum. Production bounds and broader modality/semantic coverage remain unqualified and are accepted local-use limitations under the owner decision. |
| d1-2B | Answer mappings include choice, score, abstention, text/date extraction, numeric estimate with inclusive or quantile interval, option selection, ordinal rating, probability, and spatial values. Evidence binds to exact request parts; video evidence can be represented but is omitted when the source returns none. Live exact-checkpoint text `noul`, text+image choice/spatial localization, date extraction (including DAR-façade missing output with no value/evidence and zero found probability and one invalid date parsed as `parse_failed` with high found probability and a source-matching span), independent option selection, ordinal rating, and numeric estimate requests map to DAR values and source evidence. MPS/BF16 façade probes pass for text, image, video, and bounded numeric decisions, including loaded calibration verification and media revocation. Numeric `42` passes under `[0, 100]`/step 1 and `[0, 200]`/step 2; the same state returns `100` under `[0, 1000]`/step 10 through the façade. The adapter preserves this raw model value, so broad-range semantics remain unqualified. Late cancellation and synthetic post-return deadline expiry suppress results. | Preserve independent vs normalized probabilities, units, bounds, calibration material, presence/localization confidence, count/lower-bound and P(count≥k). Video and additional answer/evidence semantics remain open. |
| d1-Omni-2B | The same typed decision/evidence contract supports text/JSON, image and audio inputs with exact question/result order and material-bound calibration. Live exact-checkpoint text `noul`, text+image choice, date extraction (including DAR-façade parsed value/span, missing output with no value/evidence and zero found probability, and one invalid date parsed as `parse_failed` with high found probability and a source-matching span), independent option selection, ordinal rating, bounded numeric estimation, and one spatial rectangle probe map to DAR answers; extraction evidence binds to the exact source span when a date exists. MPS/BF16 façade probes pass for image, audio, and bounded numeric decisions, including loaded calibration verification and media revocation. The explicit normalized full-box case returns a box whose right edge is 0.490 (expected 0.750); a terse instruction produced an under-width box as well. The earlier ±0.2 dimension checks admitted a poor box, so Omni spatial localization remains unqualified under the stricter edge check. Numeric `42` passes on `[0, 100]`/step 1 and `[0, 200]`/step 2; it returns `10` on `[0, 1000]`/step 10 and `7.874` on `[0, 1000]`/step 2, with raw host values preserved. Twenty fresh-process in-call deadline samples are recorded. | Video and unsupported audio interval evidence remain excluded. Ambiguous source-part association rejects. The same text content and audio yields a count of 3 in text state and 4 in a JSON object wrapper; the raw JSON-state interval `[3, 4]` has now been reproduced through the current DAR façade. Broader spatial cases, other malformed date forms, representation stability, broad numeric bounds, and other answer/evidence semantics remain open. |

Subsequent MPS/BF16 façade probes for both d1 checkpoints now exercise all
three represented date parse states with pinned calibration verification and
exact value/evidence checks. This is one synthetic input per state and does
not qualify malformed request handling or broader date semantics; commands and
observations are in the [qualification record](qualification.md#d1-parsed-date-extraction-through-dar--2026-12-02).

Contract evidence at recheck: DAR focused suite **369 passed**, full suite
**3196 passed, 1 skipped, 7 deselected**, Ruff and `git diff --check` passed;
docs and wheel build succeeded. The immutable candidate package is
`dynamic-agent-runner` 0.1.21 from source revision
  `abffd295b2842793996bdb84d8271d702dfdd975`, wheel SHA-256
  `04ff72983c0e56b5c6591e5315db0d6e75eecd5cf369da89562e1312a5cd61a6`.
No generic contract-semantic or authority gap remains in the six mappings.
At that provisional design checkpoint, runtime/media/host facts were still
qualification blockers. The later 2026-12-02 owner decision supersedes that
interim unavailable disposition and approves initial local inclusion with the
limitations documented in the qualification record. The candidate commit and package are
published on `dar-multimodal-candidate`; ADP-M3.1 consumes the immutable source
revision below. No tag or release was created.

DAR cancellation follow-up: source revision
`80a66dfd414c25e046a24c49d067d93d37d4a7c1` passed 3195 tests, with 4 skipped
and 7 deselected. Its rebuilt wheel SHA-256 is
`402b2c48571e4725a43af1a4620be14d769d9611543255c956e0b687afcbcebd`. The
published candidate branch head is `f4a1836c3665e6bd487c01b29c9e7713d2c4621d`;
the adapter now pins that head.

#### ADP-M3.1 installed-wheel probe — 2026-12-01

Added `tests/test_dar_public_contract_exports.py` as the package-level public
API guard. It verifies distribution metadata, verifies that the imported module
is owned by the installed distribution, and checks the required public names
through `dynamic_agent_runner.__all__`. The probe failed against the current
adapter pin (`5d262b61d9825965a79c0eaabf0d08cac00b35b4`), missing all eight
multimodal contract exports. It passed in an isolated environment with the
verified candidate wheel installed: version 0.1.21, source revision
`abffd295b2842793996bdb84d8271d702dfdd975`, SHA-256
`04ff72983c0e56b5c6591e5315db0d6e75eecd5cf369da89562e1312a5cd61a6`.
This verifies wheel consumption through package-root imports. The candidate
branch was then published, and `pyproject.toml`, `poetry.lock`, and CI were
updated to the same immutable source revision. Poetry 2.5.2 resolved DAR 0.1.21;
the installed `direct_url.json` reports both requested and resolved revisions
as `abffd295b2842793996bdb84d8271d702dfdd975`. The adapter environment was
installed with dev/docs groups; the public export probe passed (1 test), and
the adapter contract/execution/public-fixture selection passed (77 tests).
ADP-M3.1 is complete. The runner branch head is
`381f513afa02862e22b24020c8cb546d4d158e1e`; it is not a release or tag.

#### DAR-M1 D1.3 mapping review — 2026-12-01

DAR owner review: **provisionally accepted for DAR-M1 design exit**, subject to
DAR D1.4 cross-repository documentary reconciliation. All six rows preserve the
known operation/result semantics at the candidate type level, explicitly
exclude unsupported combinations, and leave runtime/resource/cancellation
unknowns as profile-availability blockers. Two evidence-specific restrictions
are mandatory: d1 text spans are available only when bound to the exact
rendered JSON/text input part; d1/d1-Omni media evidence without source identity
or timestamp is not emitted. d1-Omni video remains excluded. No contract,
semantic, or authority gap requiring reopening D1.2 was found. This review is
not runtime qualification, implemented conformance, or the final AC-008 witness.

Final exit/evidence after DAR-M2/M3/M4: recheck all six rows against actual DAR
exports, invocation lifecycle, typed-answer validators, and contract-test
results. Record the final result in the same ADP-M2 matrix. Design names alone
are insufficient to start adapter implementation; the final matrix is also the
consumer witness for DAR spec AC-008 and is required before DAR-M5 exits. The
public interoperability fixture arrives in DAR-M5 and is consumed later by
ADP-M3; ADP-M2 does not depend on that fixture.

### ADP-M3 — Implement fake-backed family profiles

Owner: adapter maintainer. Dependencies: ADP-M1/ADP-M2 complete, DAR-M1 frozen,
DAR-M2, DAR-M3 and DAR-M4 implemented and tested, DAR-M5 supplying a
consumable immutable DAR package/source revision, and approved adapter
implementation tasks. These are hard entry gates.

First install/build the selected DAR distribution in the adapter environment
and confirm its public exports and contract tests; update the dependency, lock,
and CI checkout together. A sibling source checkout or unexported implementation
is insufficient. Record package identity/version and provenance. Discover the
exact lock-refresh command from the project's Poetry 2.5.2 configuration when
the new revision exists; do not invent its hash or release version now.

Use RED/GREEN/REFACTOR for each profile and acceptance behavior. Implement the
minimum translation over the exact host-supplied runtime/processor pair. Add
family exports, optional dependency boundaries, installed-distribution tests,
and documentation only for demonstrated behavior. Fakes must neither import
optional runtimes nor download weights or call model services.

Exit/evidence: observed expected RED failures followed by GREEN contract and
integration tests for all six profile definitions, explicit admission states,
installed wheel/import checks, existing adapter regression success, and matched
DAR pins. Fake success establishes contract conformance; it does not advertise
any runtime profile as qualified.

### ADP-M4 — Qualify six profiles and gate availability

Owner: adapter maintainer and qualified host/runtime owner. Dependencies:
ADP-M3 fake conformance and all regression gates green; exact admitted model and
processor materials and eligible hardware available; separately initiated local
qualification for each profile. Ordinary pytest/CI must remain fake-only.

The user approved ADP-M4 on 2026-12-01. The six exact snapshots are admitted
and verified; runtime locks and host-loaded model/processor bindings are
recorded. Synthetic raw-runtime probes cover initial cases. Adapter-path probes
now pass basic LFM3-1.7B text, VL image/video, Audio final PCM generation, and
Omni media-only input cases under their selected runtime locks, with broader
qualification tracked in
[`qualification.md`](qualification.md).

For each profile, record checkpoint ID/revision/material digest, processor and
executable-code revisions, runtime version and reproducible dependency lock,
hardware/OS, representative synthetic modality fixtures, expected and observed
normalized output shape, supported/denied combinations, invocation bounds,
cancellation/deadline behavior, cleanup/publication evidence, and attempts and
failures. Audio/omni require real final audio-output evidence where advertised;
text success does not establish audio compatibility. d1 requires typed-result
and score/evidence semantics proof.

Discover and record the exact opt-in command from the selected runtime APIs and
host binding only after ADP-M1/ADP-M2. The existing
`scripts/run_live_model_interface_matrix.py` is a separate opt-in precedent,
not an LFM3 qualification command. On 2026-12-01 the user explicitly
authorized host-side downloads of only the six exact pinned checkpoint
revisions into the Hugging Face cache after confirming license acceptance.
The user approved pruning eight detached revisions to make room; all six exact
pins were downloaded and verified in the cache. This narrow operational
authorization does not grant the adapter responsibility for downloading,
resolving, or remotely loading model materials.

Exit/evidence: per-profile local qualification records, a DAR artifact that
matches the adapter's declared dependency and lock, and an accurate published
compatibility matrix. The owner approved initial local inclusion of all six on
2026-12-02 despite recorded semantic failures and incomplete production-bound
evidence. Those limits remain explicit; this is not a claim of perfect accuracy
or production qualification for arbitrary workloads.

#### DAR package compatibility candidate — 2026-12-02

The verified DAR 0.1.21 artifact at revision
`dce4129baa7fa61013c4c73776670a829f984932` was published as a fast-forward to
`dar-multimodal-candidate`; the current remote branch head matches that SHA.
Its wheel SHA-256 is
`5f70f5db39544d88b256d8f486276074c38b73f9b0d3b80be929fb547925f608`. The
candidate source passed the full runner suite (3,196 passed, 4 skipped,
7 deselected) and Ruff. The adapter `pyproject.toml`, `poetry.lock`, and CI pin
the same revision; Poetry's installed `direct_url.json` records matching
requested and resolved SHAs, and the adapter suite passes 331 tests with Ruff.
Representative MPS/BF16 façade probes now include all six profiles, with
selected receiver-media resolution/revocation and Audio/Omni output rollback;
the exact d1 rows and known semantic failures are recorded in
[`qualification.md`](qualification.md). This closes dependency-artifact
compatibility. M4.2 evidence and the M4.4 owner inclusion decision are recorded: all six
profiles are enabled for initial local use with their known limitations. This
does not establish perfect correctness, arbitrary workload fit, or production
resource-bound qualification.

## TDD and validation strategy

TDD was specified by AC-009. The owner closed AC-009 on 2026-12-01: some
historical RED/GREEN evidence was not captured before implementation and cannot
be recreated truthfully; this evidence gap no longer blocks ADP-M3 exit. The
recorded tests do not claim missing historical evidence. Continue test-first
development for new behavior under repository policy.

| Spec acceptance | Planned deterministic proof / separate gate |
| --- | --- |
| AC-001/002 | Exactly six definitions; exact identity mismatch and unavailable-profile denial; supported translation and unsupported modality/operation/combination rejection before dispatch, with zero-call fake counters. |
| AC-003 | Typed d1 answers survive normalization; malformed, incomplete, non-finite, wrong-kind and wrong-unit/evidence results fail through DAR validation; preserve probability/calibration declarations. |
| AC-004 | Final text/audio modes and exact processor/codec binding; invalid formats, rates and output publication fail and clean up. Separate real audio qualification. |
| AC-005/007 | Immutable profile matrix plus per-profile local runtime qualification records; hardware gates stay outside unit tests. |
| AC-006 | Fake-backed input/output errors, identity/capability denial, cancellation/deadline before/during processing and dispatch, late result discard, redacted failures, cleanup on every terminal path, stale/replayed media denial. |
| AC-008 | Integration through installed DAR public contracts, no private imports or adapter-local contract clones; package import works without optional runtimes. |
| AC-009 | Closed by owner (2026-12-01) for the historical evidence gap; not an ADP-M3 exit blocker and not runtime qualification evidence. |

Integration tests exercise DAR-owned admission, result validation, media
publication and lifecycle around the real adapter translation with fake
runtime/processor boundaries. Do not merely assert mocked DAR calls or reproduce
DAR policy logic in adapter fixtures. Assert host-loaded objects are neither
loaded anew nor unloaded; errors/traces exclude media, paths and vendor payloads.

Known repository commands, run from this repository after implementation and
the dependency gate (not executed for this plan):

```bash
poetry install --with dev --with docs
poetry build
poetry run pytest -q
poetry run ruff check src tests
poetry run python scripts/check_repo_scaffold.py
poetry run make -C docs html
```

For focused tests, select the actual new test files/parameter IDs after task
breakdown and run `poetry run pytest --collect-only -q` to verify collection;
record the resulting exact focused commands before RED. Existing regression
surfaces include `tests/test_package.py`, `tests/test_native_external.py`,
`tests/test_qwen3_mlx_adapter.py`, `tests/test_qwen3_distribution.py`,
`tests/test_decision_adapters.py`, `tests/test_decision_adapter_imports.py`,
`tests/test_decision_adapter_execution.py`, and
`tests/test_openai_compatible_external.py`. Full pytest remains the regression
gate. CI's installed-wheel test path and strict docs checks must also pass:

```bash
python -m pytest -q
ruff check src tests
python scripts/build_docs.py
sphinx-build -W -b html docs/source docs/build/html
```

These CI commands require its prepared wheel environment. Validate distribution
metadata and optional dependency isolation from built wheels, not just the
workspace source. The committed `scripts/probe_lfm3_text_adapter.py`,
`scripts/probe_lfm3_audio_output.py`, and
`scripts/probe_lfm3_omni_media_only.py` are opt-in offline host probes for
LFM3-1.7B text, VL image/video, Audio final PCM, and Omni media-only input rows.
Remaining profile/modality acceptance commands and lifecycle checks are still
owned by ADP-M4.

## Compatibility, rollout, and rollback

This is additive: retain existing exports, constructors, decision choice/score
semantics, and text-only external protocol behavior. Check clean installs against
the new pinned DAR distribution; compatibility with the old pin must not be
claimed if new public contracts are required. Decide the adapter release version
and document the minimum compatible DAR source/version after DAR-M5; no numeric
version is assumed here. Optional runtime Python constraints must fit the
package's supported range or trigger an explicit compatibility decision.

No existing adapter path is removed and no persisted schema migration is
planned. Gate availability on per-profile qualification. Roll back an affected
profile's availability/export claims and its runtime extra as a coherent change;
revert the DAR pin/lock/CI update together only if no released adapter surface
requires it. Restore the previous adapter distribution when reverting an
incompatible released contract dependency. Never silently route to another
checkpoint or backend as rollback.

## Risk register

| Risk and trigger | Impact / owner | Mitigation and stop or rollback |
| --- | --- | --- |
| DAR design or exports drift after mapping | Wrong/lossy translation; DAR and adapter maintainers | Recheck ADP-M2 against DAR-M2 installed exports; stop implementation, reconcile approved artifacts. |
| No reproducible local runtime for a target, or unsupported Python/hardware | Cannot meet all-six acceptance; adapter/host owners | ADP-M1 feasibility before code; keep unavailable, escalate scope; never infer support or substitute a model. |
| d1 span/interval/coordinate or score semantics do not fit | Corrupted typed meaning; DAR/adapter owners | Capture pinned examples and exact units; stop mapping, resolve generic contract upstream. |
| Supplied objects or executable code do not match profile identity | Invalid capability/security assertion; host owner | Require explicit pinned binding metadata and approved code/material provenance; deny mismatch; do not claim to verify opaque loaded objects. |
| Deadline/cancellation cannot stop runtime or release intermediates | Resource leak or late publication; adapter/DAR owners | Qualify runtime behavior, enforce DAR lifecycle/publication gates; leave profile unavailable if required guarantees cannot be met. |
| Audio/codec success inferred from text or model-card claims | False availability claim; adapter owner | Separate real audio and per-modality evidence; withdraw affected availability on failure. |
| Dependency/lock/CI pins diverge or extras import eagerly | Broken clean installs or unrelated profiles; adapter owner | Installed-wheel metadata/import tests, synchronized pins, CI matrix; revert coherent package change. |
| Shared abstraction spreads model-specific policy or scope grows into loading | Ownership violation and drift; adapter owner | Keep six explicit bindings, only proven shared checks; stop and reconcile plan for boundary changes. |

## Approval and completion gates

1. The user confirmed the clarified DAR AC-008 and approved both plans on
   2026-12-01. This permits discovery/design task creation; it does not approve
   implementation.
2. ADP-M1 feasibility and provisional ADP-M2 semantic mapping close their
   material unknowns; unresolved runtime, security, contract or compatibility
   questions return to their owners before the implementation-task gate.
   DAR-M1 cannot freeze with relevant semantic evidence missing, and DAR-M2
   cannot start before the provisional six-row mapping is reviewed.
3. After discovery/design, reconcile evidence-driven spec/plan changes and
   obtain user approval of implementation tasks before source changes.
4. DAR-M1 through DAR-M4 and the DAR-M5 consumable pinned artifact pass before
   adapter source work; approved task lists define exact test-first slices.
5. ADP-M3 fake contracts, integration, package, docs and regression checks pass.
6. ADP-M4 independently qualifies every profile; only then may the feature claim
   six-profile support. Record validation and obtain its guided acceptance gate
   before declaring delivery or authorizing release.

## Discovery/design task-list review — 2026-12-01

Council's system-design triad and Ponytail reviewed both proposed task lists.
The review removed unnecessary dependencies between the six independent
profile-feasibility investigations, gave each profile its own evidence record,
and clarified repository ownership for cross-repo reconciliation. These changes
affect task decomposition and ownership only; the approved requirements and
plan milestones remain unchanged. The user approved both discovery/design task
lists on 2026-12-01. Later implementation tasks and source changes remain gated
on a separate approval.

## Review-to-readiness record — 2026-12-01

- Council used the `system-design` triad (Ada, Feynman, Torvalds) in three
  clean, parallel first passes, followed by a challenge round. The panel found
  the discovery/design versus implementation task gate ambiguous and agreed
  that pinned source semantics must inform DAR's contract freeze. It also
  required provisional six-profile mapping before DAR contract implementation
  and a final mapping recheck before DAR completion. The exact approval stages
  are now stated above. Feynman dissented from Ada and Torvalds on whether
  unresolved runtime feasibility should block initial plan approval; the
  adopted plan permits discovery tasks only and blocks implementation approval
  on feasibility or mapping gaps.
- Ponytail review found the same task-gate and cross-plan sequencing gaps. The
  DAR plan also used “publish” ambiguously; external tag/registry publication
  is now explicitly separate from building and identifying the pinned
  consumable artifact.
- No runtime was installed or invoked, and no code/tests, commits, tag, upload,
  or release actions were performed. The user has since approved the
  discovery/design task lists; implementation remains separately gated.

Plan validation: reviewed against the approved spec, repository metadata, CI,
existing adapter boundaries and coordinated milestone dependencies. Runtime
support, live qualification, test execution and implementation are not claimed
by this planning artifact.

## Approval record — 2026-12-01

The user confirmed the clarified DAR AC-008 and approved this plan together
with the DAR plan. This authorizes discovery/design task creation only; source
implementation and runtime qualification remain gated.
