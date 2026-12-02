# LFM3 Adapter Compatibility Matrix

## Status

This matrix records fake-backed contract support separately from runtime
qualification outcomes. On 2026-12-02, the owner approved all six profiles
for inclusion in an initial local-use release despite the individual semantic
misses recorded below. This admits profile selection; it does not claim
perfect correctness, production-bound qualification, or arbitrary workload
fit. Hosts should apply conservative bounds and review the exact local evidence
in [`qualification.md`](qualification.md).

The adapter package manifest consumes DAR 0.1.21 at immutable source revision
[`dce4129baa7fa61013c4c73776670a829f984932`](https://github.com/bob-schumaker/dynamic-agent-runner/tree/dce4129baa7fa61013c4c73776670a829f984932).
The candidate is published on the DAR multimodal branch; `pyproject.toml`,
`poetry.lock`, and CI pin the same revision. The installed Poetry distribution's
`direct_url.json` records matching requested and resolved commits. Its wheel
passed the full runner suite (3,196 passed, 4 skipped, 7 deselected), Ruff, and
331 adapter tests. Canonical MPS/BF16 façade probes cover LFM3 text, VL video,
Audio audio publication, Omni text+audio publication, and a d1-Omni typed audio
decision; all four Audio/Omni cancellation-after-stage output rollback probes
also passed. The candidate wheel digest is recorded in the
[qualification record](qualification.md). M4.2 evidence, M4.3 lifecycle
evidence, and the M4.4 owner inclusion decision are recorded. Lifecycle
observations remain within the approved host-owned runtime boundary. All six
profiles are enabled for local selection with accepted limitations.
Representative successful one-inference MPS memory snapshots now cover all six
profiles; maximum-bound, concurrent, and sustained-load fit remain unqualified.

Fake-backed lifecycle coverage through DAR's installed public facade now
includes invocation-scoped image resolution/revocation, final audio publication,
cooperative cancellation before publication and after staging, staged-output
rollback, and late text-result suppression. The test-only admission fixture preserves the package's declared profile
admission status. A fresh run against the installed DAR
0.1.21 distribution pinned by `poetry.lock` passed **331 tests**; no LFM3
runtime or weights were loaded. This verifies fake-backed contract compatibility
with the declared dependency, not the DAR 0.3.0 host-limit behavior used by the
canonical runtime probes below.

Separately, the host qualification record includes exact local runtime probes.
Audio and Omni audio-input rows now also pass through DAR's receiver-owned,
weights-bound media resolver, with both handles revoked after completion under
qualification-only caps. These probes do not change the fake-only test suite or
profile availability.

Both d1 profiles now also pass selected canonical-descriptor MPS/BF16 calls
through DAR's decision façade. d1-2B text, image, video, and bounded numeric
decisions return the expected calibrated probability, score-vector, and
numeric-answer shapes. d1-Omni image, audio, and bounded numeric decisions
return the expected red/blue scores, three-beep estimate, and `42 bolts`. The
probes verify the loaded model is bound to the pinned local snapshot, the
loaded calibration equals that snapshot's
`calibration.json`, and the receiver-owned image/video/audio handles are
revoked. They use temporary caps (262,144 input bytes, four parts, 4,096 image
pixels, 4,000 ms audio, 1,000 ms/four video frames, one decision question,
four options, and 16,384 result bytes). These representative rows do not
qualify every declared d1 answer/modality or production bounds. Exact commands
and observed outputs are in the [qualification record](qualification.md).
The d1-2B broad numeric range still returns 100 for a source count of 42, and
d1-Omni returns `[3, 4]` for identical audio under JSON state where text state
returns 3; both failures were reproduced through this same façade path. The
adapter preserves these typed raw results, and both are accepted limitations under the owner-approved local inclusion decision.

Audio and Omni `audio` and `text+audio` outputs also pass through the canonical
DAR façade with host-supplied output bounds; all four rows publish and read back
their bounded payloads, and cancellation after staging discards each output.
This is host qualification evidence, not production-bound approval.

A separate opt-in adapter-boundary probe enumerates every undeclared
input-modality/output-mode pair in the adapter modality universe. The
25 denied decision modality sets per d1 profile and each denied generation
pair reject before cancellation checks or host calls. The eight invalid audio
output-format cases also reject before host dispatch. It uses inert host
objects and does not qualify malformed requests, runtime/processor rejection,
or model behavior; details are in the
[qualification record](qualification.md#denied-capability-boundary-probe--2026-12-02).

Twenty fresh-process 100 ms façade deadline samples per LFM3 generation path
stop cooperatively, suppress the result, retain the host model, and revoke
receiver-owned media handles where present. Observed medians were:
113.033 ms (1.7B text), 234.776 ms (VL image), 169.005 ms (VL video),
120.039 ms (Audio), and
140.120 ms (Omni). The maximum observed Audio and Omni response intervals were
326.102 ms and 343.763 ms. These are host observations, not hard or tail
guarantees or production deadline settings; the owner-approved inclusion does
not establish production deadline settings or tail-latency guarantees.

For d1-2B and d1-Omni, twenty fresh-process probes each expired a synthetic
100 ms deadline during the synchronous SystemOne call. The adapter suppressed
late results; observed medians were 45.290 ms (34.014–179.779 ms) and
249.668 ms (204.205–422.306 ms), respectively. Twenty runs do not establish a
tail or latency guarantee; see
the [qualification record](qualification.md#deadline-expiry-during-synchronous-d1-host-calls--2026-12-02).

## Profiles

| Profile | Checkpoint revision | Candidate runtime | Contract-level inputs and outputs | Current disposition |
| --- | --- | --- | --- | --- |
| `lfm3-1.7b` | `1da06bec6a819da10b54c67e5c90972b46d81871` | Transformers `5.23.0` | Text → final text | Approved by owner for inclusion (2026-12-02), with accepted limitations; arithmetic and factual smoke cases pass, but one number-only prompt includes a derivation and duplicate answer, while a stricter single-integer prompt returns the incorrect value `39` through the published DAR candidate. The documented Math & STEM sampling preset preserves the duplicate when thinking is disabled. Enabling thinking reaches the correct final `42` after 53–62 tokens but returns a long reasoning preamble; at 24 tokens it is incomplete. Broader semantic and bounds qualification remain. `5.26.0.dev0` failed controlled generation probes. |
| `lfm3-vl-2b` | `23387beda43c60310348e83e25f78f33c3140d3a` | Transformers `5.23.0` | Text → text; text+image → text; text+video → text | Approved by owner for inclusion (2026-12-02), with accepted limitations; red/blue/green image probes pass, blue/green through DAR image resolution; the synthetic video row also resolves a DAR receiver handle and revokes it on success/cancellation. Production decoding and media bounds remain. `5.26.0.dev0` failed controlled generation probes. Video timestamps are limited to source-supported 100 ms precision. |
| `lfm3-audio-2b` | `2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1` | Transformers `5.20.2` | Text → text/audio/text+audio; text+audio → text | Approved by owner for inclusion (2026-12-02), with accepted limitations; a 50,180-byte, 1,440 ms local synthetic speech input was transcribed exactly through DAR at the temporary 1,440 ms audio cap, with the weights-bound input handle revoked. A pure-tone description was inaccurate. A 384-token read-aloud probe published/read back 1,935,360 bytes (483,840 samples, 20,160 ms) at an exact test-only duration cap; the same output failed closed at 20,000 ms, before publication. The text ended mid-repetition. This is not a production bound or complete speech-quality result. Peak memory and broader modality/semantic qualification remain. Known media shape: mono float waveform at 16 kHz input and mono float at 24 kHz output. |
| `lfm3-omni-2b` | `c01718a568e53ae936e6b5e1ff5ab2de7d7f388b` | Transformers `5.20.2` | Explicit source-backed input sets: text; text+image; text+video; text+audio; image+audio; video+audio; text+image+audio; text+video+audio. Final text/audio modes only where the profile variant declares them. | Approved by owner for inclusion (2026-12-02), with accepted limitations; the same 50,180-byte, 1,440 ms local synthetic speech input was transcribed exactly through DAR at the temporary 1,440 ms audio cap, with the weights-bound input handle revoked. The same 384-token read-aloud probe published/read back 337,920 bytes (84,480 samples, 3,520 ms) under the 20,160 ms temporary cap; the model stopped far earlier than Audio-2B, so this does not establish a maximum output bound or complete speech quality. Peak memory, production limits, and broader modality/semantic qualification remain. Image+video and combinations with both image and video are not declared. No streaming or interleaved-output support is claimed. |
| `d1-2b` | `a6bce774e6dde338dcc3036ceb5d91f78bf4c19e` | Transformers `5.23.0` | Text/JSON state, optionally image or video → typed answers | Approved by owner for inclusion (2026-12-02), with accepted limitations; text/date extraction with source-span evidence, including the missing-date state through DAR with no value/evidence and zero found probability and one invalid date through DAR as `parse_failed` with high found probability and a matching evidence span; independent option selection, ordinal rating, spatial localization, and image/video choices have live synthetic probes. Numeric `42` passes on `[0, 100]`/step 1 and `[0, 200]`/step 2; `[0, 1000]`/step 10 returns `100` for the same inventory text. Twenty fresh-process 100 ms deadlines expired during the synchronous SystemOne call; the median expiry-to-suppression was 45.290 ms (range 34.014–179.779 ms), not a tail or latency guarantee. The adapter preserves raw model values. Profile descriptor pins [the revision's `calibration.json`](https://huggingface.co/LiquidAI/d1-2B/blob/a6bce774e6dde338dcc3036ceb5d91f78bf4c19e/calibration.json), SHA-256 `e534464458f485d800fe6cc896ac241590bbc8cd54f5af08f7b3064b0d884d69`. Broad numeric semantics, other malformed date forms, other answer kinds, and full bounds remain unresolved. No video evidence is returned unless the source supplies it. |
| `d1-omni-2b` | `51918b53052eacfd24062f99f13556c3c56fcf63` | Transformers `5.23.0` | Text/JSON state, optionally image or audio → typed answers | Approved by owner for inclusion (2026-12-02), with accepted limitations; profile descriptor pins [the revision's `calibration.json`](https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/calibration.json), SHA-256 `182270f679ee9b8ead5d2d3f37ea5f297839126baaced22e4cd57d48cfaf1772`. Live probes cover date extraction including DAR-façade missing-date output with no value/evidence and zero found probability and one invalid date reported as `parse_failed` with high found probability and a source-matching span; independent option selection, ordinal rating, bounded numeric estimation, and one spatial rectangle case with an explicit normalized full-box instruction. The spatial answer showed sensitivity to instruction wording. Numeric `42` passes on `[0, 100]`/step 1 and `[0, 200]`/step 2, but returns `10` on `[0, 1000]`/step 10 and `7.874` on `[0, 1000]`/step 2; the adapter preserves the raw values. Identical state content plus audio yields a count of 3 in text form and 4 in a JSON object wrapper; the raw JSON-state interval is `[3, 4]`. Twenty fresh-process 100 ms deadlines expired during synchronous SystemOne calls; median expiry-to-suppression was 249.668 ms (range 204.205–422.306 ms), not a tail or latency guarantee. Broader spatial cases, other malformed date forms, numeric ranges, state-representation stability, and full bounds remain unresolved. Video input and audio interval evidence are excluded. See [qualification details](qualification.md#d1-omni-additional-typed-answer-probes--2026-12-02). |

All four declared Omni audiovisual input combinations—image+audio and
video+audio, each with and without a text part—now have exact checkpoint
adapter invocations using a local spoken-color fixture. The media-only paths
transcribed the phrase or identified it as voiceover; the text+media paths
returned the spoken color despite red visual input. This is one controlled
semantic case, not broad audiovisual qualification. See the
[qualification details](qualification.md#omni-combined-media-speech-probe--2026-12-02).

Both d1 profiles now have a DAR-façade witness for each date parse state:
`parsed` with an exact normalized value and source span, `missing` with no
value/evidence and zero found probability, and `parse_failed` with the invalid
source text preserved. These are single synthetic cases; broader date
semantics and malformed-request behavior remain unqualified. See the detailed
[qualification record](qualification.md#d1-parsed-date-extraction-through-dar--2026-12-02).

The stricter spatial edge check passes for d1-2B but fails for d1-Omni on the
same synthetic rectangle: Omni's predicted right edge is `0.490` versus
expected `0.750`. Its spatial localization remains unqualified; the former
component-wise tolerance was too permissive.
See the exact [façade evidence](qualification.md#d1-spatial-edge-validation-through-dar--2026-12-02).

Checkpoint and runtime candidate evidence is detailed in
[`profile-feasibility.md`](profile-feasibility.md) and the six linked profile
records in `profile-feasibility/profiles/`. Candidate runtime versions are
documentary findings, not installed optional dependencies or a qualification
claim.

## Normalized result shapes exercised by fake tests

- Generation returns only the generated text continuation after removing the
  prompt token prefix and passes DAR's effective output-token limit as the
  runtime `max_new_tokens` bound. For declared audio modes it stages
  receiver-owned mono float PCM at 24 kHz using media type
  `audio/pcm;rate=24000;channels=1;format=float32le`. Partial output is subject
  to DAR facade validation and rollback.
- Decision results preserve question order and typed answer variants:
  probability, exclusive choice or score vector, independent option selection,
  ordinal rating, text/date/numeric extraction and intervals, spatial regions,
  and abstention. Text spans bind to one unambiguous rendered text/JSON input
  part using half-open Unicode code-point offsets.
- Unknown, unsupported, malformed, ambiguous, out-of-bounds, or profile-mismatched
  requests fail closed. d1-Omni does not accept video. The adapters do not
  invent media evidence absent from model output.

## Host-owned unknowns and accepted qualification limits

The pinned calibration JSON digest in each d1 descriptor is a source identity
declaration, not evidence that a host-loaded runtime actually used that file.
ADP-M4 probes verified association for the recorded canonical calls. This
owner-approved local inclusion does not qualify untested runtime associations
or bounds.

Host-loaded model, processor, decoder, and codec identities remain assertions
until the host supplies evidence. Qualification-only host probes record
cooperative cancellation, late-result suppression, input-media revocation, and
staged-output rollback; they do not select production bounds or qualify all
semantic/modality cases. The host owns the in-process runtime, its disposal,
and time/working-set enforcement. DAR provides cooperative cancellation,
invocation media revocation, late-result suppression, bounded publication,
result validation, and cleanup for DAR-owned invocation state. No forced
interruption or runtime memory reclamation guarantee is made.

The owner approved all six profiles for initial local inclusion on 2026-12-02.
The recorded evidence and accepted limitations define the current scope; they
do not certify every declared modality/answer case or production workload.
