# LFM3 Runtime Qualification Record

## Status

- **Owner decision (2026-12-02): approved by owner for inclusion.** Any
  dated statement below that describes a profile as unavailable records the
  then-current assessment and is superseded by this owner decision. All six
  locally exercised profiles are admitted for initial local use despite the
  individual semantic misses recorded below. These are accepted limitations,
  not evidence of complete failure. This decision does not establish
  production resource bounds, arbitrary workload fit, or perfect correctness.
  Hosts should set conservative invocation bounds and review the profile's
  specific observed limitations before use.

- ADP-M4 was approved by the user on 2026-12-01.
- The user confirmed LFM Open License acceptance and explicitly authorized
  downloading the six exact pinned snapshots into the Hugging Face cache.
- M4.0 is complete: all six exact snapshots are in the default cache and
  `hf cache verify` found no missing or extra files.
- M4.1 is complete: all six exact model classes and processors were loaded
  offline from the pinned local snapshots and moved to MPS in BF16; required
  generation codecs were associated and loaded on CPU in BF16. Runtime locks
  and source-manifest digests are recorded below.
- M4.2 evidence collection is complete (2026-12-02): every declared
  modality/output variant was invoked against exact local material, and
  expected/observed results, qualification caps, and representative fit are
  recorded. A non-silent synthetic speech fixture now covers all four Omni
  image/video+audio combinations; spoken `Blue` was recovered despite red
  visual input. Semantic misses and unqualified bounds remain explicit
  accepted limitations. Controlled A/B probes isolated the LFM3-1.7B and VL
  output failures to Transformers `5.26.0.dev0`; both now pass through the
  actual adapter translation on `5.23.0` with MPS/BF16. Both d1 adapters now
  pass real text and JSON `noul`, text/JSON+image choices, d1-2B text/JSON+video,
  d1-Omni text/JSON+audio, and typed text-extraction requests
  through the host-prepared SystemOne runtime, mapping to calibrated DAR
  probabilities/score vectors and source-bound text evidence. d1-2B video
  choice and d1-Omni audio numeric estimation now also pass through the
  adapter. With identical state content and the same audio, d1-Omni counts
  four beeps when the state is a JSON object and three when it is plain text;
  state-representation sensitivity remains open. The d1-2B numeric probe now
  returns the exact synthetic count `42` with an explicit `[0, 100]` task
  bound; the earlier
  `[0, 1000]` estimate used a 128-value grid that could not represent 42.
  Broader ranges remain to be qualified. LFM3-Audio and Omni audio-input
  adapter paths return text and exactly transcribe one local synthetic English
  phrase under an explicit user instruction, while the Audio description of a
  pure tone remains wrong.
  Both adapters also
  normalize and stage final audio through an in-memory publisher. Broader
  semantics and production bounds remain unqualified. The owner approved
  inclusion with these limitations; no claim of complete qualification is made.
- M4.3 is complete within the approved host-owned runtime boundary. Exact local
  cancellation now stops generation for all four LFM3 profiles and
  suppresses late d1 results for both decision profiles.
  Audio and Omni cancellation is observed in text and audio-output modes;
  d1 cancellation and deadline expiry during synchronous SystemOne calls
  suppress late results after return. Twenty fresh-process deadline samples per
  d1 profile are recorded below. Audio and Omni
  text-input generations also complete
  through DAR's receiver-owned audio resolver, which revokes input handles
  after completion. Exact text/VL results also suppress through DAR's
  façade after adapter return; Audio/Omni audio outputs publish through DAR,
  and post-stage cancellation discards them. The final-check/publication race
  boundary is covered by focused runner tests. Cooperative deadline expiry is
  now observed during generation for all four LFM3 generation profiles. Twenty
  fresh-process samples per LFM3 deadline path are recorded below. They are
  observations, not worst-case or tail guarantees. DAR-owned input revocation
  and staged-output rollback are covered; retaining the host-owned model is
  expected. Forced interruption, runtime-memory reclamation, runtime disposal,
  and tail-latency guarantees are outside the approved contract and are not
  M4.3 blockers.
- M4.4 dependency-artifact check (2026-12-02): runner commit
  `dce4129baa7fa61013c4c73776670a829f984932` was pushed as a fast-forward to
  the existing DAR candidate branch. Its `0.1.21` wheel SHA-256 is
  `5f70f5db39544d88b256d8f486276074c38b73f9b0d3b80be929fb547925f608`.
  The candidate full runner suite passed (3,196 passed, 4 skipped, 7
  deselected), Ruff passed, and the adapter's Poetry update/install resolves
  the same exact source revision. Installed `direct_url.json` records matching
  requested and resolved SHA values; the adapter suite passes 331 tests and
  its Ruff check passes. This closes dependency-artifact compatibility.
- M4.4 owner disposition (2026-12-02): all six profiles are **approved by
  owner for inclusion** in the initial local-use release. The owner accepts
  the recorded individual semantic failures and incomplete production-bound
  qualification as limitations. Profiles are enabled for local selection;
  the evidence below remains the boundary of what has actually been tested.
  This is not a claim that every inference is correct or that the profiles
  meet arbitrary production workloads or resource bounds.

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

The original cache preflight only enumerated package metadata, environment
variables, and cache directory names. The later MPS check imported PyTorch but
did not execute checkpoint code. PyTorch's current MPS documentation requires
an MPS-enabled Apple
device and macOS 15 or later; this host meets those platform prerequisites
([MPS backend](https://docs.pytorch.org/docs/stable/notes/mps.html),
[macOS installation](https://docs.pytorch.org/get-started/)).

The isolated Torch check reported `mps_built=True`, `mps_available=False` and
failed to allocate an MPS tensor inside the sandbox. Repeating the same check
outside the sandbox reported `mps_available=True`; a 4×4 MPS matrix
multiplication completed with result sum 64. This confirms host GPU access, not
LFM3 compatibility or model qualification. The isolated smoke environment does
not include NumPy and is not a profile dependency lock.

On 2026-12-01, `hf download --dry-run` resolved the six exact pins and reported
an aggregate payload of approximately 24 GB. The user approved pruning the
eight detached revisions identified by `hf cache prune --dry-run`; pruning
freed 22.7 GB. The six snapshots were then downloaded with `hf download` at
their exact pinned commits. `hf cache verify --revision <commit>
--fail-on-missing-files --fail-on-extra-files` passed for each repository:
LFM3-1.7B (24 files), LFM3-VL-2B (19), LFM3-Audio-2B (30), LFM3-Omni-2B (29),
d1-2B (42), and d1-Omni-2B (47). The cache volume has 24 GiB free after the
downloads. These checks verify snapshot identity and completeness only; no
model was loaded and no repository code was executed.

## Candidate runtime package preflight — 2026-12-01

Using only the isolated `/private/tmp/adp-m4-torch-2.15` environment, the
candidate Transformers distributions `5.20.2`, `5.23.0`, and the exact
`5.26.0.dev0` source revision `b14a23de89c5278fa4ae80bc356e6820de3a11e0`
were installed in turn. Each imported with PyTorch `2.15.0`; `AutoModel` and
`AutoProcessor` imported, and a 4×4 MPS matrix multiplication completed with
result sum 64 outside the sandbox. The development candidate was installed
from its pinned Git commit. No repository dependency files were changed.

Candidate package installation/import and host MPS access are only preflight
evidence. Per-profile processor and model loads below are separate evidence;
loading does not by itself qualify media decoding, inference, model fit,
cancellation, cleanup, or publication behavior.

## Isolated runtime locks and processor probes — 2026-12-01

Three hashed Python 3.13/macOS arm64 dependency locks are checked in under
[`runtime-locks/`](runtime-locks/). Each pins PyTorch `2.15.0`, TorchVision
`0.29.1`, and one Transformers source commit; the `.in` files are the lock
inputs and the `.txt` files are generated hash-checked resolutions. The locks
were synchronized into isolated environments under `/private/tmp/adp-m4-*`;
the repository Poetry environment was not changed. They provide reproducible
candidate setups, not a final runtime selection.

With `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, and a temporary dynamic
module cache, `AutoProcessor.from_pretrained(..., trust_remote_code=True,
local_files_only=True)` was exercised against the six exact local snapshots:

| Profile | Initial Transformers probe | Processor probe |
| --- | --- | --- |
| `lfm3-1.7b` | `5.26.0.dev0` | Loaded `TokenizersBackend`; no codec. |
| `lfm3-vl-2b` | `5.26.0.dev0` | Loaded `Lfm3VlProcessor`; no codec. |
| `lfm3-audio-2b` | `5.20.2` | Loaded `Lfm3AudioProcessor` and bundled `LiquidCodecModel` from the pinned snapshot. Codec parameters are BF16 on CPU. A second load with `fix_mistral_regex=True` emitted no regex warning; tokenization behavior remains to be checked. |
| `lfm3-omni-2b` | `5.20.2` | Loaded `Lfm3OmniProcessor` and bundled `LiquidCodecModel` from the pinned snapshot. Codec parameters are BF16 on CPU. |
| `d1-2b` | `5.23.0` | Loaded `Lfm3VlProcessor` after first loading the snapshot's `AutoConfig` with remote code enabled and local files only. Calling AutoProcessor before AutoConfig fails image subprocessor resolution. |
| `d1-omni-2b` | `5.23.0` | Loaded `Lfm3OmniProcessor` after first loading the snapshot's `AutoConfig` with remote code enabled and local files only. Calling AutoProcessor before AutoConfig returns the wrong `TokenizersBackend`. |

The d1 processor path depends on loading AutoConfig first, which executes its
pinned `native_lfm3_vl` or `native_lfm3_omni` registration module before
AutoProcessor resolves the multimodal components. This order passed for both
d1 profiles. For Audio, loading with `fix_mistral_regex=True` emitted no
incorrect-regex warning; tokenization behavior still requires an inference
case. Dynamic checkpoint processor code executed in these offline probes, all
against exact pinned local snapshots. Subsequent model-load and inference
evidence is recorded below.

## Per-profile qualification status

| Profile | Pinned checkpoint revision | Active runtime candidate | Local material | Qualification |
| --- | --- | --- | --- | --- |
| `lfm3-1.7b` | `1da06bec6a819da10b54c67e5c90972b46d81871` | Transformers `5.23.0` | Present; 24 files verified | Direct-answer A/B: `OK` in 2 tokens on 5.23; arithmetic cases returned 42; factual prompt returned Paris; incoherent 24-token output on 5.26. Representative single-inference MPS fit observed; broader semantic acceptance and sustained/max-bound fit remain |
| `lfm3-vl-2b` | `23387beda43c60310348e83e25f78f33c3140d3a` | Transformers `5.23.0` | Present; 19 files verified | Synthetic red/blue/green image probes returned matching colors, including blue and green through DAR’s resolver; video smoke case also passed. Repeated `Red` for 24 tokens on 5.26. Representative single-inference MPS fit observed; broader image/video acceptance and sustained/max-bound fit remain |
| `lfm3-audio-2b` | `2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1` | Transformers `5.20.2` | Present; 30 files verified | Text-only mode returned `OK`; TTS produced 12 code frames/23,040-sample finite 24 kHz waveform; 16 kHz tone input produced text; model MPS/BF16, codec CPU/BF16 |
| `lfm3-omni-2b` | `c01718a568e53ae936e6b5e1ff5ab2de7d7f388b` | Transformers `5.20.2` | Present; 29 files verified | Text-only mode named Golden Gate Bridge; TTS decoded 14 frames/26,880-sample finite 24 kHz waveform; four synthetic video frames correctly reported red-to-blue change; model MPS/BF16, codec CPU/BF16 |
| `d1-2b` | `a6bce774e6dde338dcc3036ceb5d91f78bf4c19e` | Transformers `5.23.0` | Present; 42 files verified | Text `noul` returned 0.9955; red image `choice` returned `red` with 0.9993 confidence; model MPS/BF16 |
| `d1-omni-2b` | `51918b53052eacfd24062f99f13556c3c56fcf63` | Transformers `5.23.0` | Present; 47 files verified | Synthetic audio decision counted 3 beeps and returned speech probability 0.0661; model MPS/BF16; no codec is declared for this decision checkpoint |

## LFM3-1.7B and VL semantic probes — 2026-12-02

The text-adapter qualification script accepts prompt overrides and selectable
solid red/green/blue synthetic VL images so runtime triage can exercise
independent cases without changing the adapter or profile availability. On the
pinned local snapshots with
Torch `2.15.0`, Transformers `5.23.0`, MPS, and BF16, the exact adapter
returned `19 + 23 = 42` for 1.7B and `Red` for the synthetic red VL image.
Both results match the expected answer. Commands:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --prompt 'What is 19 plus 23? Answer with only the number.'
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --prompt 'Is this image mostly red, blue, or green? Answer with one color.'
```

These checks show that the earlier incoherent/repeated output is specific to
the tested `5.26.0.dev0` runtime candidate, not reproduced on `5.23.0` for
these inputs. They are narrow smoke cases only; broader semantic acceptance,
resource bounds, model fit, and release criteria remain open.

Additional exact-adapter probes used a second arithmetic prompt and a factual
prompt for 1.7B, plus blue and green 64×64 solid-color images for VL. The
arithmetic response contained `17 + 25 = 42` followed by `42`, but violated
the prompt's number-only format request; the factual response was `Paris`. VL
answered `Blue` and `Green` for their matching
synthetic images. The same blue and green cases also passed through
`ModelAdapterExecutionFacade`; each receiver-owned image handle was revoked.
These are small semantic checks, not broad task or robustness qualification.
Exact commands from the adapter repository root:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --prompt 'What is 17 plus 25? Answer with only the number.'
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --prompt 'What is the capital of France? Answer with one word.'
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --image-color blue
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --image-color green
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --image-color blue --dar-facade
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --image-color green --dar-facade
```

Facade image calls used the already documented qualification-only limits and
reported `input_media_revoked: true`. No production descriptor was changed.

A diagnostic replay of the first 1.7B arithmetic case with the checkpoint
card's recommended general sampling settings (`do_sample=True`,
`temperature=0.1`, `top_k=50`, `repetition_penalty=1.1`) returned the same
`19 + 23 = 42\n\n42` output as the adapter's default generation settings.
This rules out those omitted sampling arguments as the cause of the
number-only formatting miss for this prompt. The prompt/result pair remains a
semantic qualification miss; no output rewriting or answer truncation was
added to the adapter. The diagnostic used a temporary copy of the probe script
whose `model.generate` call added exactly those four arguments; the repository
probe and adapter source were not changed. Command from the adapter repository
root:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python /private/tmp/probe_lfm3_text_sampling.py lfm3-1.7b --prompt 'What is 19 plus 23? Answer with only the number.'
```

### LFM3-1.7B arithmetic recheck through published DAR — 2026-12-02

Two fresh MPS/BF16 runs used the exact pinned LFM3-1.7B snapshot, Torch
`2.15.0`, Transformers `5.23.0`, and the published DAR candidate wheel at
`dce4129baa7fa61013c4c73776670a829f984932` through `--dar-facade`. The known
number-only prompt returned `19 + 23 = 42\n\n42`: correct value, but extra
equation and duplicate answer. A clearer instruction to return a single
integer returned `39`, which is incorrect. The adapter preserved both model
continuations; it did not alter or truncate them. Both runs retained the host
model, revoked invocation media, and reported `profile_available: false`.
This confirms prompt-sensitive correctness and format failures on the pinned
runtime and published DAR artifact; it is not a continuation-slicing or stale
runtime defect. LFM3-1.7B remains unavailable pending broader semantic
qualification.

Exact commands from the adapter repository root:

```bash
PYTHONPATH="/private/tmp/dar-m4-candidate-worktree/dist/dynamic_agent_runner-0.1.21-py3-none-any.whl:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --dar-facade --prompt 'Compute 19 plus 23. Return only a single integer, with no equation, explanation, or additional lines.'
PYTHONPATH="/private/tmp/dar-m4-candidate-worktree/dist/dynamic_agent_runner-0.1.21-py3-none-any.whl:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --dar-facade --prompt 'What is 19 plus 23? Answer with only the number.'
```

The same representative inferences recorded process and MPS allocator
observations after synchronization. On the 36 GB M3 Pro host, 1.7B's peak
process RSS was 771,424,256 bytes, MPS current allocation was 3,461,798,400
bytes, and MPS driver allocation was 4,348,215,296 bytes. VL's corresponding
values were 711,311,360, 3,840,561,152, and 4,733,108,224 bytes. PyTorch
reported a 30,150,672,384-byte recommended MPS maximum for both runs. These are
post-inference allocator snapshots plus process high-water RSS; they establish
that each representative inference fit individually, but they are not peak
MPS allocation measurements and do not establish sustained load or fit at
larger invocation bounds.

The same prompts also passed through `ModelAdapterExecutionFacade` with
qualification-only cloned descriptors: 1.7B returned the arithmetic text and
VL returned `Red`; each call completed and the VL input handle was revoked.
The temporary limits were 16,384 input bytes, 4 input parts, 4,096 image
pixels, 24 output tokens, and 16,384 output/result bytes. These caps do not
change the production descriptors. The exact invocations were:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --dar-facade --prompt 'What is 19 plus 23? Answer with only the number.'
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --dar-facade --prompt 'Is this image mostly red, blue, or green? Answer with one color.'
```

### Targeted 1.7B/VL issue recheck — 2026-12-02

Fresh host-MPS reruns on the pinned snapshots and Transformers `5.23.0`
reproduced the 1.7B number-only formatting miss: the exact adapter output was
`19 + 23 = 42\n\n42`. The adapter returns the decoded continuation unchanged;
no prompt-prefix or continuation-slicing defect was found. The checkpoint's
recommended general sampling settings had previously produced the same
output, so this remains a model-semantic qualification miss rather than an
adapter normalization fix. VL returned exactly `Red`, `Blue`, and `Green` for
the corresponding synthetic images, consistent with the earlier finding that
repeated output was specific to the tested Transformers `5.26.0.dev0` runtime.

The same recheck found that the probe's direct-call resolver always returned
image fixture bytes, causing `--video` to fail before model dispatch with
`synthetic video input changed`. The resolver now selects the synthetic video
payload for video references. After the fix, the same command returned the
expected red-scene description on MPS/BF16. This was a qualification-harness
bug; the earlier recorded successful video run remains valid. The focused
adapter normalization/template tests passed (4 passed, 59 deselected), and the
direct video probe passed after the resolver fix. These smoke results do not
close M4.2 or change profile availability.

The video probe used Torch `2.15.0`, Transformers `5.23.0`, and the exact
local VL snapshot:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --video
```

### LFM3 thinking-template flag A/B diagnostic — 2026-12-02

The qualification probe now has an opt-in `--enable-thinking` override and a
temporary `--output-tokens` cap. Neither changes production adapter behavior.
On the exact local checkpoints with Torch `2.15.0`, Transformers `5.23.0`,
MPS/BF16, and the prompt `What is 19 plus 23? Answer with only the number.`,
1.7B with the adapter-default `enable_thinking=False` returned
`19 + 23 = 42\n\n42` in 10 generated tokens even when the cap was raised to 96.
With `enable_thinking=True` and the same 96-token cap, it generated 62 tokens
and ended with the correct final answer `42`, but only after a long
model-generated reasoning preamble and the `</think>` delimiter. With the
existing 24-token cap, the thinking-enabled response stopped before the
answer. Thus enabling thinking is not a direct fix for the required clean
text continuation: it trades the duplicate answer for a longer response that
can be incomplete at the current cap and includes reasoning text in the
returned continuation.

The exact VL red-image prompt with thinking enabled and the existing 24-token
cap produced a 24-token explanatory prefix ending at `...solid block of red`,
without the requested color answer. The default thinking-disabled VL path
returns the expected one-word colors in the recorded synthetic image probes.
This supports retaining the current VL template setting. It does not explain
or restore the old repeated-token failure, which remains isolated to
Transformers `5.26.0.dev0`.

These probes identify a profile-specific prompt/template tradeoff; they do
not establish broad semantic acceptance. The adapter keeps its existing
default and does not filter, rewrite, or extract answer text after a thinking
delimiter. 1.7B remains unavailable because correctness and formatting are
prompt-sensitive; VL remains unavailable pending its broader modality and
bounds evidence.

The checkpoint card's separate Math & STEM sampling preset was also tested on
the same arithmetic prompt. With thinking disabled and a 24-token cap, the
documented `temperature=1.0`, `top_p=0.95`, `top_k=20` values produced the same
10-token duplicate answer as the default generation settings. Combining that
preset with thinking enabled and a 96-token cap produced the correct final
`42` after a 53-token reasoning preamble and `</think>` delimiter. This does
not provide a clean answer within the default 24-token cap, so the documented
math preset does not resolve the profile's output-format/correctness blocker.

Exact commands from the adapter repository root (the 5.23 runtime was
recreated from the checked-in hash lock and exact Transformers source commit):

```bash
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --output-tokens 96 --prompt 'What is 19 plus 23? Answer with only the number.'
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --output-tokens 96 --enable-thinking --prompt 'What is 19 plus 23? Answer with only the number.'
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --enable-thinking --prompt 'Is this image mostly red, blue, or green? Answer with one color.'
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --sampling-preset math-stem --prompt 'What is 19 plus 23? Answer with only the number.'
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --sampling-preset math-stem --enable-thinking --output-tokens 96 --prompt 'What is 19 plus 23? Answer with only the number.'
```

### DAR candidate wheel compatibility rerun — 2026-12-02

To test the package compatibility gap, a local branch was created from the
published DAR candidate at `f4a1836c3665e6bd487c01b29c9e7713d2c4621d` and
cherry-picked the focused host-limit changes. The candidate commit is
`a2ec024c6ecde50e1a52c2f8ae514c6c138f292e`; its built
`dynamic-agent-runner==0.1.21` wheel has SHA-256
`5f70f5db39544d88b256d8f486276074c38b73f9b0d3b80be929fb547925f608`.
The local Git bundle is `/private/tmp/dar-multimodal-host-limits-candidate.bundle`,
SHA-256 `81ca18c64610547bbcec54b226e8fa429e5d58684d01f63bbda07802f4bf1cb3`.
This branch and wheel are local and unpublished. The adapter still pins the
published base revision.

The candidate passed 39 focused runner execution tests from source and again
after the wheel was installed into an isolated target. The complete runner
suite passed from the candidate checkout: 3,196 passed, 4 skipped, and 7
deselected; Ruff passed. The full adapter fake-backed suite passed 331 tests
with the candidate wheel imported from the isolated target.
Canonical MPS/BF16 façade probes using the same installed wheel also passed:
LFM3-1.7B returned its arithmetic continuation (including the known duplicate
answer formatting miss); VL video returned the expected red-scene description
and revoked its input handle; Audio published and read back 184,320 bytes
(46,080 samples, 1,920 ms); Omni text+audio published and read back 99,840
bytes (24,960 samples, 1,040 ms) with the expected transcript. The qualification
caps were 2,000,000 audio bytes, 500,000 samples, and 20,000 ms; profiles
remained unavailable throughout.

Representative exact commands from the adapter repository root (the isolated
wheel site precedes adapter source on `PYTHONPATH`):

```bash
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --dar-facade --prompt 'What is 19 plus 23? Answer with only the number.'
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --video --dar-facade
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --dar-facade
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --output-mode text+audio --dar-facade
```

This demonstrates local wheel compatibility for representative host-limit and
publication paths. It does not make the unpublished revision installable from
the declared GitHub source and does not close M4.4.

The same candidate wheel also passed the d1-Omni text+audio decision probe:
the adapter returned typed numeric estimate `3.0 beeps`, retained the host
model, and kept the profile unavailable. This exercises candidate package
compatibility for one typed decision path; the known text-vs-JSON count
difference remains open. A paired JSON-state probe through the same wheel
returned `4.0` with raw interval `[3.0, 4.0]`; the script failed its expected
count-of-three check and reported the model's raw result. This confirms the
representation-sensitive semantic miss on the candidate package, not an
adapter result-mapping difference.

```bash
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --audio --count-beeps
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --json-state --audio --count-beeps
```

The candidate wheel passed cancellation-after-stage rollback probes for all
four Audio/Omni output variants. Every staged output was discarded, both host
models remained bound, and both profiles stayed unavailable. Single-run
response intervals were 0.997 ms (Audio `audio`), 0.852 ms (Audio
`text+audio`), 1.237 ms (Omni `audio`), and 0.863 ms (Omni `text+audio`).
These are host observations, not timing guarantees. Exact commands:

```bash
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --dar-facade --cancel-after-stage
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --output-mode text+audio --dar-facade --cancel-after-stage
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --output-mode audio --dar-facade --cancel-after-stage
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --output-mode text+audio --dar-facade --cancel-after-stage
```

The local candidate was formed by cherry-picking runner commits `0d76b335`,
`50a1890e`, and `eabc9c30` onto the published candidate. Reproducible package
checks (the first three commands run from the adapter repository root and the
last from the local candidate checkout) were:

```bash
env -u VIRTUAL_ENV PYTHONPATH=/private/tmp/dar-candidate-audit/src poetry run python -m pytest /private/tmp/dar-candidate-audit/tests/test_model_adapter_execution.py -q
env -u VIRTUAL_ENV PYTHONPATH=/private/tmp/dar-candidate-wheel-site poetry run python -m pytest /private/tmp/dar-candidate-audit/tests/test_model_adapter_execution.py -q
env -u VIRTUAL_ENV PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" poetry run python -m pytest -q
env -u VIRTUAL_ENV poetry build --format wheel
```

From the local candidate checkout, the full-source validation was:

```bash
PYTHONPATH=src /Users/roschuma/Personal/dynamic-agents/dynamic-agent-runner/.venv/bin/python -m pytest tests -q
/Users/roschuma/Personal/dynamic-agents/dynamic-agent-runner/.venv/bin/ruff check src tests
```

## Canonical host-limit façade rerun — 2026-12-02

The VL text/image and video façade commands above were rerun after rebuilding
the isolated qualification environment with the current DAR 0.3.0 wheel from
runner revision `50a1890e`. Its previously installed 0.3.0 wheel had the same
package version but predated the host-limit fallback fix: the first rerun
failed before adapter dispatch because the old `_intersect_limits` discarded
host bounds when the profile left them unset. Rebuilding the wheel fixed the
environment; no adapter or runner source change was needed.

With Torch `2.15.0`, Transformers `5.23.0`, MPS/BF16, pinned local snapshots,
canonical profile descriptors, and qualification caps supplied as host
`effective_limits`, the façade calls completed. LFM3-1.7B returned
`19 + 23 = 42\n\n42`; VL returned `OK` for text-only, `Red` for the
synthetic image, and the expected red-scene description for video. All records
reported `profile_available: false`. The VL receiver-owned synthetic image
handle was revoked (`input_media_revoked: true`). This confirms the canonical host-limit
admission and façade path; it does not set production descriptor limits or
change profile availability. The 1.7B answer still violates the prompt's
number-only formatting request, so that semantic case remains open under M4.2.

The synthetic image and video calls revoked their receiver-owned handles. All
four calls used the same qualification-only host caps.

Exact commands from the adapter repository root:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --dar-facade --prompt 'What is 19 plus 23? Answer with only the number.'
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --text-only --dar-facade
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --dar-facade --prompt 'Is this image mostly red, blue, or green? Answer with one color.'
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --video --dar-facade
```

## Audio-input adapter paths — 2026-12-02

The LFM3-Audio and Omni generation adapters were invoked with their exact
pinned snapshots using a generated one-second, mono, 16 kHz 440 Hz sine wave.
The host resolved the synthetic WAV reference and decoded it to the waveform
mapping expected by the pinned processors. Both calls ran offline with Torch
`2.15.0`, Transformers `5.20.2`, MPS, and BF16; each retained the host-owned
model and left profile availability false.

From the adapter repository root, the exact commands were:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b
```

Audio returned `A low, guttural, non-verbal vocalization.` for the pure tone;
Omni returned `A musical instrument with a high, sustained note.` These
observations establish that both real adapter paths accept resolved audio and
produce final text. They do not establish semantic acceptance for the
synthetic tone, full audio bounds, other modality combinations, or lifecycle
behavior, so M4.2 and M4.3 remain open.

The pinned Audio checkpoint's README describes ASR as a distinct audio task
and demonstrates a `Perform ASR in English.` system prompt. The adapter maps
its text input part into the user turn, so this probe uses an explicit user
instruction and does not reproduce the documented system-role structure. To
separate task format from acoustic input quality, a short synthetic spoken phrase was
generated locally with the macOS `Samantha` voice and converted to mono 16 kHz
PCM. Both adapters returned the exact phrase `The red car is parked.` when
the user text asked for English transcription. The Audio call also passed
through DAR's receiver-owned, weights-bound WAV resolver and revoked its input
handle after completion; Omni completed with the same receiver path. Exact
fixture and probe commands:

```bash
say -v Samantha -o /private/tmp/lfm3-audio-asr.aiff 'The red car is parked.'
afconvert -f WAVE -d LEI16@16000 -c 1 /private/tmp/lfm3-audio-asr.aiff /private/tmp/lfm3-audio-asr.wav
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b --audio-wav /private/tmp/lfm3-audio-asr.wav --prompt 'Transcribe the spoken English words exactly.' --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b --audio-wav /private/tmp/lfm3-audio-asr.wav --prompt 'Transcribe the spoken English words exactly.' --dar-facade
```

The recording is 1,440 ms and 50,180 bytes. The façade used temporary
qualification caps of 65,536 input bytes, four input parts, the measured audio
duration, one audio item, 96 output tokens, and 16,384 output/result bytes.
These runs show a successful speech-recognition case for both profiles; they
do not resolve the pure-tone description failure or qualify broader audio
understanding, limits, or lifecycle behavior.

The same exact-phrase calls were rerun with explicit reporting of the audio
input byte count, duration cap, and MPS memory snapshot. Both passed through
the DAR façade at `max_audio_duration_ms=1440`, admitted the 50,180-byte WAV
under the 65,536-byte total input cap, returned `The red car is parked.`,
revoked the receiver handle, retained the host model, and left availability
false:

Both runs emitted Transformers warnings about `temperature` and `top_k`.
Inspection of each pinned checkpoint's `generation_config.json` showed
`do_sample=false` with deterministic text-generation values (`temperature=0`,
`top_k=1`); the adapter itself supplies only the admitted `max_new_tokens`
bound. The warnings therefore come from checkpoint generation settings that
Transformers ignores in non-sampling mode, not from adapter overrides. Both
runs also used the runtime's correct but slower reference PyTorch convolution
path because optional `causal_conv1d` was absent.

| Profile | Process high-water RSS | MPS current | MPS driver | MPS recommended max |
| --- | ---: | ---: | ---: | ---: |
| LFM3-Audio-2B | 818,249,728 | 3,962,497,536 | 4,357,685,248 | 30,150,672,384 |
| LFM3-Omni-2B | 813,645,824 | 4,341,260,288 | 4,365,025,280 | 30,150,672,384 |

Memory values are post-inference allocator snapshots, not peak MPS allocation
or sustained-fit evidence. This qualifies one synthetic speech input at its
temporary duration cap on this host, not general sound understanding or
production limits. Exact rerun commands from the adapter root:

```bash
PYTHONPATH=/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/.venv/lib/python3.13/site-packages:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-runner/src:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/src HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b --audio-wav /private/tmp/lfm3-audio-asr.wav --prompt 'Transcribe the spoken English words exactly.' --dar-facade
PYTHONPATH=/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/.venv/lib/python3.13/site-packages:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-runner/src:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/src HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b --audio-wav /private/tmp/lfm3-audio-asr.wav --prompt 'Transcribe the spoken English words exactly.' --dar-facade
```

Separately, the one-second tone WAV was issued as a receiver-owned audio handle bound to
the exact profile descriptor, pinned weights material, invocation, and input
part. Both profiles completed through `ModelAdapterExecutionFacade`; the
receiver revoked each input handle after the adapter returned. Commands from
the adapter repository root:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b --dar-facade --cancel-after-model-return
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b --dar-facade --cancel-after-model-return
```

Audio again returned `A low, guttural, non-verbal vocalization.`; Omni again
returned `A musical instrument with a high, sustained note.` Both reported
MPS/BF16, retained the host model, and confirmed `input_media_revoked: true`.
The façade probes used temporary qualification-only caps: 65,536 input bytes,
four input parts, 1,000 ms audio duration, one audio item, 96 output tokens,
and 16,384 output/result bytes. These values admit only the synthetic probe;
they are not production bounds or a profile-availability decision. This
closes the DAR receiver-resolution/revocation observation for these two exact
audio-input rows, but does not qualify audio semantics, other modality
combinations, production bounds, deadlines, or broader host cleanup.

With `--cancel-after-model-return`, both façade calls also suppressed the
completed adapter result after the synthetic cancellation signal, revoked the
receiver-owned audio handle, and retained the host model. These one-run checks
verify the cancellation cleanup branch for the tested input row; they do not
measure cancellation responsiveness during synchronous generation.

## Final audio-output adapter paths — 2026-12-02

After adding cooperative stream callbacks, the exact final-audio adapter path
was re-run for Audio and exercised for Omni. Each used the pinned local model,
associated processor codec, the declared 24 kHz mono float32 PCM format, and an
in-memory output publisher. Standalone audio mode returned 46,080 samples
(184,320 bytes; 1,920 ms) for both. Combined text+audio mode preserved the
requested sentence and returned 24,960 samples (99,840 bytes; 1,040 ms) for
both. Exact commands:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --output-mode text+audio
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --output-mode text+audio
```

This confirms final-audio normalization and host-side staging after the
cancellation change. It does not cover cancellation during publisher staging,
rollback, or receiver cleanup.

## Cross-profile cancellation observations — 2026-12-02

For Audio and Omni, the pinned custom `generate()` rejects Transformers'
`stopping_criteria`. The adapter now uses its supported text/audio streamer
callbacks to poll the host context between generated tokens or audio frames.
With the synthetic audio input above and text output, both exact local MPS/BF16
probes cancelled at the first generated token after five context checks. The
adapter returned no result, and the caller-owned model remained bound. The
exact invocations were:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b --cancel-after-checks 5
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b --cancel-after-checks 5
```

Both d1 synchronous host bindings were also cancelled after `system_one`
returned and before adapter mapping. In each case, the adapter suppressed its
typed result while the host model remained bound. This tests the approved
post-return boundary; it does not claim interruption inside the synchronous
model forward pass. Exact invocations:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --cancel-after-model-return
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --cancel-after-model-return
```

Audio-output generation was separately cancelled on its first generated audio
frame, using text-only input and the declared 24 kHz PCM output format. Both
profiles stopped before normalization/publication and retained their models:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b --cancel-after-checks 3 --cancel-audio-output
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b --cancel-after-checks 3 --cancel-audio-output
```

Text-output cancellation with synthetic audio input returned after 0.102 ms
for Audio and 0.106 ms for Omni from the triggering context check. The final
audio output was also cancelled after DAR staged it: Audio `text+audio`
discarded the staged result in 0.962 ms, and Omni `audio` discarded it in
0.735 ms. These are individual host observations, not latency guarantees.
Exact post-stage commands:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --output-mode text+audio --dar-facade --cancel-after-stage
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --output-mode audio --dar-facade --cancel-after-stage
```

Together with the earlier exact LFM3-1.7B/VL one-token cancellation and
post-return suppression probes, this establishes a cancellation boundary for
each profile. Deadline timing, cancellation during final audio publication,
publisher rollback, and broader cleanup evidence remain open; profile
availability stays false.

## Model loading and first inference probes — 2026-12-01

Each profile was loaded in a fresh process with the snapshot directory as the
input, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, and
`local_files_only=True`. `trust_remote_code=True` was required for the pinned
checkpoint implementations. `AutoConfig` was loaded before `AutoProcessor`;
this is required for the d1 checkpoints to register their custom processor
classes. Model classes were loaded through the checkpoint's declared AutoModel
mapping with `dtype=torch.bfloat16`, then moved to `mps`. Every probe reported
BF16 model parameters on `mps:0`. Audio and Omni bundled codec parameters were
BF16 on CPU. No checkpoint loading or adapter code performs network fallback.

| Profile | Loaded model class | Parameters | Snapshot Python-source manifest SHA-256 |
| --- | --- | ---: | --- |
| `lfm3-1.7b` | `Lfm3ForCausalLM` | 1,728,801,536 | `c597c8d23bce583e74a5312a109af6ef5f3a4f1d1a0c7732de934842f17cfb5e` |
| `lfm3-vl-2b` | `Lfm3VlForConditionalGeneration` | 1,918,181,888 | `493eb0d5548749bce7f3121a9559db5daf8ff15daf1203cc673b2983a9d8b48f` |
| `lfm3-audio-2b` | `Lfm3AudioForConditionalGeneration` | 1,977,548,032 | `c719a903cb1be5740ad6eed1dcc2eb053ff0e13629ca4b5b52fe54ffcc864c4b` |
| `lfm3-omni-2b` | `Lfm3OmniForConditionalGeneration` | 2,166,928,384 | `2de28791846feab36ef8441dd9fa0178c01558e3e16c2987d3dd18c475f2988d` |
| `d1-2b` | `D1Model` | 1,918,181,888 | `1022b42fcaa09af539a9b724459c2ad0d977ce3d8a3c28c575d48f3ab4a15818` |
| `d1-omni-2b` | `D1Model` | 2,166,928,384 | `195fd3a762fb23c039c23288a63a84aa6ba29a05bde754416d33f7d45bf60417` |

The source manifest digest is SHA-256 over sorted Python source paths and each
file's SHA-256 digest within the exact checkpoint snapshot. The Transformers
source commit and complete environment are pinned in the matching lock input
and hashed lock file under `runtime-locks/`. During the model load, Transformers
reported deprecation notices for `torch_dtype`/`past_key_values` in the
checkpoint source and, for Audio/Omni, that `temperature` and `top_k` generation
flags may be ignored. These notices need resolution or documented disposition
before release.

The four generation profiles now declare a `weights` material identity used
to bind DAR media handles to the exact cached model bundle. The material digest
is SHA-256 over compact UTF-8 JSON containing sorted `(relative path,
per-file SHA-256)` pairs for all `.safetensors` and `.bin` files in the exact
snapshot; Audio and Omni include their bundled `audio_tokenizer` weights.
Individual file sizes and SHA-256 values, followed by the aggregate profile
material digest, are:

| Profile | Snapshot weight files | Weight material digest |
| --- | --- | --- |
| `lfm3-1.7b` | `model.safetensors` (3,457,635,448 bytes; `135922caef64e81e52af88ede8b7c3ddaa9d6da220a9737fb3065275dbfb4330`) | `afc5313fabef0a3f4be1bd39fe569cb53f491e20df3e92ff3ea11d0c546899a3` |
| `lfm3-vl-2b` | `model.safetensors` (3,836,417,920 bytes; `a9bb8b1c159c9d6c3007bc1c7ad8018b599f759d97da2701714e37426283e131`) | `b803268e6ab5d9d6ddbe01c0836423cb3ed111b9d4c495b401cd079018e60cde` |
| `lfm3-audio-2b` | `audio_tokenizer/model.safetensors` (147,143,540 bytes; `45984a872fdcf0b94cd0ec68822bbf26f0c6fcb580cfaba0f7fa3ee60355137f`); `model.safetensors` (4,004,729,320 bytes; `9abe5e402f163296e0988f94ad67f65dab61c723e260fea9374109b3775e28f7`) | `953d3ab17a5812ade08691f17308c53b24325dd4568d692887da3d5412a61538` |
| `lfm3-omni-2b` | `audio_tokenizer/model.safetensors` (147,143,540 bytes; `45984a872fdcf0b94cd0ec68822bbf26f0c6fcb580cfaba0f7fa3ee60355137f`); `model.safetensors` (4,333,941,640 bytes; `76c0ec2c3e27832fb19f886d5eb0afe37f03c5c32c4a796a7ce08cef119d2763`) | `2f752eb7fce92ebb0ec85a824e49cec756564a42734ac31e59da608cae20a48f` |

Each `weights` material uses the profile's exact checkpoint commit as its
revision. These hashes identify cached weight files; they do not independently
attest arbitrary already-loaded host objects.

The two d1 decision profiles also declare `weights` material identities so
receiver-owned media handles can be bound to the exact model bundle. The
manifest uses the same compact JSON and sorted `(relative path, per-file
SHA-256)` encoding described above; each pinned d1 snapshot contains one model
weight file:

| Profile | Snapshot weight file | Weight material digest |
| --- | --- | --- |
| `d1-2b` | `model.safetensors` (3,836,417,920 bytes; `b5e573687315e82ea80f4f7dd8d76b5cec3b6ee97e3509fd0493cfebb203719f`) | `0c82af4f0534d55a89215321e769c7cfc1155889e8d0a98e5f94decee539fff1` |
| `d1-omni-2b` | `model.safetensors` (4,333,941,640 bytes; `1553fff04c54377ff527d2016fc479425ef60a0b3bc7a2e61d32f80a75c32aaf`) | `c911f2a6cd9ab872682975c2ec4d51e30af7f8465fe000c4140deae6dfe4e653` |

These digests were recomputed from the exact local cached snapshots on
2026-12-02. The d1 qualification probe now has an opt-in `--dar-facade` path
that supplies those material identities to DAR, sends the typed decision
through façade admission, and checks receiver-owned media revocation. A
fake-backed smoke check passed for text, image resolution/revocation, and
pre-dispatch rejection of a 262,145-byte text request against the current
262,144-byte cap; successful calls reached the fake host and the rejected
request did not dispatch. A second boundary check admitted a request whose
input part plus decision metadata totaled exactly 262,144 bytes and rejected
the same request with one additional text byte before host dispatch. The
active sandbox's
isolated Transformers environment reports MPS unavailable, but the authorized
host probe environment has MPS access. Exact checkpoint calls through the DAR
façade passed on MPS/BF16 for d1-2B text, image, and video, and d1-Omni
text+audio. The wrapper verified loaded calibration equality against the exact
local `calibration.json`; media calls used receiver-created handles bound to
the pinned weights digest and reported revocation after completion. The
4-second d1-Omni WAV exceeded the initial 65,536-byte probe cap before dispatch;
increasing the qualification cap to 262,144 bytes admitted the fixture. This
is probe evidence under temporary caps, not production-bound or broad semantic
qualification. Exact commands and outputs:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --image --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --video --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --numeric-text --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --image --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --audio --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --numeric-text --dar-facade
```

The text `noul` probe returned calibrated probability `0.9980965038`; d1-2B
image and video returned red/blue score vectors `0.9996285764/0.0003714236`
and `0.9986585363/0.0013414637`, respectively. d1-Omni image returned
`0.9806571276/0.0193428724`. Both numeric probes returned `42.0 bolts`; the
d1-Omni three-beep audio probe returned numeric estimate `3.0 beeps`. Each reported
`loaded_calibration_verified: true`, retained the host model, and kept profile
availability false. All four media handles were revoked. The calls establish
representative invocation and façade lifecycle only; other declared d1
modality and answer rows, broad semantics, and production bounds remain open.

Two known d1 semantic failures were then reproduced through this same DAR
façade path on the exact pinned MPS/BF16 models. For the shipment text
containing 42 bolts, d1-2B with numeric range `[0, 1000]` and step 10 returned
`100.0` with interval `[0.0, 350.0]`; the probe expected 42 and exited as a
qualification failure. For the identical three-beep waveform and state
meaning, d1-Omni with a JSON-object state returned `4.0` with interval
`[3.0, 4.0]`; the probe expected the exact count 3 and exited as a
qualification failure. The corresponding small-range d1-2B and text-state
d1-Omni calls return 42 and 3, respectively. These are reproducible model
semantic/representation failures, not façade admission or answer-mapping
errors; the adapter preserves the model's typed raw values and interval. Keep
both profiles unavailable pending an approved resolution or explicit
unavailable release decisions. Commands:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --numeric-text --numeric-upper-bound 1000 --numeric-step 10 --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --audio --count-beeps --json-state --dar-facade
```

| Lock | SHA-256 |
| --- | --- |
| `transformers-5.20.2.txt` | `b045b99b0ee12e9f368b9707b64857e07034ec8b20f00f0150de894220c56ae7` |
| `transformers-5.23.0.txt` | `4bd57d606a45aa7d11495a600df5fdb3b078d44270707bf2e682bf2860002e48` |
| `transformers-5.26.0-dev0.txt` | `3b2eca57ee68f63d78a8c7c29b313036343c686bdd0e54d2a3f6eee8b1539926` |

The first synthetic text case for LFM3-1.7B used greedy decoding and returned
five tokens under a five-token cap (`OK? If a chance`). A retry with the
checkpoint card's sampling values (`temperature=0.1`, `top_k=50`,
`repetition_penalty=1.1`) and a 64-token cap returned incoherent text
(`The random###### STSays 18,Question...`). The controlled A/B section below
diagnosed this as a 5.26.0.dev0 compatibility failure; 5.23.0 passes the same
direct-answer probe. The initial synthetic image/text probe used a 64×64
solid-red PIL image with the VL checkpoint and returned five repeated `Red`
tokens under a five-token cap. The controlled A/B section likewise identifies
5.26.0.dev0 as the cause and records the 5.23.0 direct-answer pass. These are
basic probes, not full profile acceptance. Audio text-only mode used the pinned
chat-template assistant prefill `<think></think>` and generated `OK` in three
tokens; an earlier attempt without this prefill emitted a tool-call structure.
That prefill is part of the recorded host recipe. Omni text-only mode returned
`The Golden Gate Bridge is a famous bridge in San Francisco.` Audio TTS used
the documented assistant
`<|audio_start|>` prefill and generated 12 code frames; the bundled codec
decoded them into a finite float32 waveform of 23,040 samples at 24 kHz. A
separate 16 kHz synthetic 440 Hz waveform-understanding case used
`processor_kwargs={"sampling_rate": 16000}`, produced `(1, 128, 99)` input
features, and returned: `A single, sustained musical note is heard.` The
optional `causal_conv1d` optimization was absent, so the reference PyTorch
implementation ran. Omni TTS decoded 14 code frames into a finite float32
waveform of 26,880 samples at 24 kHz. Its video case used four 64×64 frames
with explicit metadata (`fps=2`, four source frames, indices 0–3), producing
`pixel_values_videos` of shape `(32, 1536)` and video grid `[[2, 4, 4]]`; the
decoded completion was `The color changes from red to blue`. The model's
`sequence_lengths` includes prompt length and is not treated as generated-token
count. d1-2B returned 0.9955 for a synthetic refund `noul` and
classified a 64×64 solid-red image as `red` with 0.9993 confidence. d1-Omni's
synthetic 4-second, 16 kHz sample (three 880 Hz beeps in quiet noise, following
the pinned card example) returned a count of 3 and speech probability 0.0661.
These initial probes cover basic execution and typed result shapes; they do not
establish the full profile modality matrix, calibration, bounds, or semantic
acceptance. Broader LFM3-1.7B/VL generation and image/video cases, video cases
for other profiles, additional d1 calibration/answer semantics, cooperative
cancellation, cleanup, and publication checks remain.

## d1 adapter host-runtime path — 2026-12-02

The d1 probe exercises decision adapter translation with the exact local
snapshots for text-only, JSON-state, text+image, text+video or text+audio, and
typed text-extraction requests. The
host loads the model from its pinned directory, forces the checkpoint's lazy
`SystemOne` engine to initialize before adapter invocation, verifies
`engine.model is model`, loads the checkpoint processor before image inference,
hashes the local calibration file against the profile material identity, and
binds the preloaded engine through a host-owned `decide` wrapper. Actual
`noul` responses map to `ModelProbabilityAnswer`; image `choice` responses map
to calibrated `ModelScoreVectorAnswer`; text reads map to
`ModelTextExtractionAnswer` with the exact source-part span. The private
qualification path does not change public profile availability.

Using the isolated `/private/tmp/adp-m4-tf-5.23.0` Python with the same offline
flags and temporary dynamic-module cache, the exact invocations were:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --image
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --image
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --extract-text
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --extract-text
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --json-state
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --json-state
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --json-state --image
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --json-state --video
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --json-state --image
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --json-state --audio
```

Both ran with Torch `2.15.0`, Transformers `5.23.0`, MPS and BF16. The
synthetic refund request yielded calibrated probability `0.9980965038` for
d1-2B and `0.9481011801` for d1-Omni-2B. Synthetic red-image choice requests
yielded red/blue score vectors `0.9996285764/0.0003714236` and
`0.9806571276/0.0193428724`, respectively. Calibration digests matched the
pinned materials (`e5344644…d884d69` and `182270f6…faf1772`); all six probes
reported `profile_available: false` with the host model retained. Both typed
text extractions returned `Ada Lovelace` and mapped the exact half-open span
`[30, 42)` to request part `state`; the codepoint slice equals the returned
value. This proves text Noul, image choice, and text-span host binding and
mapping for both profiles. JSON-state Noul requests returned `0.9952783942`
and `0.9518315188` for d1-2B and d1-Omni-2B, respectively, and each digest
matched the pinned calibration material. JSON+image choice returned red/blue
vectors `0.9995727006/0.0004272994` (d1-2B) and
`0.9815976773/0.0184023227` (d1-Omni); JSON+video choice returned
`0.9984925396/0.0015074604` for d1-2B. JSON+audio speech-presence `noul`
returned `0.0998849670` for d1-Omni, below the synthetic speech threshold.
The numeric-count probe was repeated with the same state content in both
representations: `The user attached an audio recording.` Text+audio returned
`3.0`; the JSON object `{"request":"The user attached an audio recording."}`
plus audio returned `4.0`. The mismatch therefore persists when the natural
language content is held constant; representation sensitivity remains an
unresolved semantic case. Exact paired commands are:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --audio --count-beeps
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --json-state --audio --count-beeps
```

The d1-2B video path
was also exercised with a synthetic one-second red MP4 decoded host-side into two frames. Its calibrated
red/blue score vector was `0.9986585363/0.0013414637`; the host model remained
bound and profile availability stayed false. The command was:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --video
```

This adds one observed d1-2B video choice case. The d1-Omni audio path was
also exercised with the checkpoint card's four-second, 16 kHz quiet-noise
sample containing three 880 Hz beeps. The adapter returned a typed
`numeric_estimate` of `3.0 beeps`; the host verified the local calibration
digest against the pinned profile material. Profile availability remained
false. Exact invocation:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --audio
```

The numeric result type does not carry an inline calibration binding, so the
matching digest is host-side provenance rather than a field on the result.
Spatial evidence, other answer kinds, complete bounds, and cancellation/
cleanup remain open.

The first d1-2B numeric-estimate probes had a fixture bug: the intended
`Shipment 91 / Contains 42 bolts` text was returned from the question builder
instead of the state builder, so the model did not receive that state. Those
outputs are superseded and are not qualification evidence. The fixture now
passes that text as the actual text input and asks `How many bolts are listed?`
With the `[0, 1000]` estimate grid, the exact local checkpoint returned
`346.45669291338584`; the raw host value was
`{"type": "number", "number": 346.45669291338584, "interval":
[212.5984251968504, 472.4409448818898], "unit": null}`. The source limits
estimates to a 128-value grid, so `42` was not representable over that range;
this result was not an adapter translation failure. The same state now returns
`42.0 bolts` with a `[0, 100]` grid, as recorded in the later
[grid-resolution probe](#d1-2b-numeric-estimate-grid-resolution--2026-12-02).
Broad-range estimates and calibration remain unqualified.

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --numeric-text
```

## LFM3 text-generation runtime A/B — 2026-12-01

The incoherent 1.7B output and the VL image output were reproduced with
identical checkpoint snapshots, Python 3.13.18, PyTorch 2.15.0, TorchVision
0.29.1, Apple M3 Pro MPS, BF16 weights, seed 0, prompt, chat-template flags,
and sampling parameters. The only changed variable was the Transformers lock:

| Profile and exact synthetic prompt | Transformers `5.26.0.dev0` | Transformers `5.23.0` |
| --- | --- | --- |
| LFM3-1.7B: `Reply with the single word OK.`; `enable_thinking=False`; 24-token cap | 24 tokens: `OK? If a chance in its only when you##############` | 2 tokens: `OK` |
| LFM3-VL: 64×64 solid-red PIL image; `What color is this image? Answer with one word.`; `enable_thinking=False`; 24-token cap | 24 repeated `Red` tokens | 2 tokens: `Red` |

This isolates the observed issue to a compatibility regression in the
`5.26.0.dev0` runtime candidate for these checkpoint implementations on MPS;
the prompts and processor/image path are not the cause. The two checkpoint
implementations share the LFM3 text decoder, so that path is the likely common
area. Source inspection narrows the likely fault to the generation-cache API
rename: Transformers `5.23.0` passes the cache to the checkpoint as
`past_key_values`, matching both pinned LFM3 forward signatures. In
`5.26.0.dev0`, the base generation path prepares and forwards it as `cache`;
the remote checkpoint forward methods still accept `past_key_values` and
collect unknown keyword arguments in `**kwargs`. Transformers adds backward
compatibility for the old name on returned `ModelOutput` objects, but the
inspected forward path does not translate the new input keyword for this
remote model. Generation can therefore slice to the uncached suffix using the
cache while the checkpoint forward receives no past state, which is
consistent with the incoherent continuation and repeated VL color token.
This is a source-level explanation consistent with the controlled A/B output,
not a dynamic isolation of the cache contents during a failing MPS run; the
current execution environment has no available MPS device for that
instrumentation. The specific regression is therefore narrowed to the
cache-input compatibility boundary, not proven by an instrumented failing
call. `5.23.0` is now the active runtime candidate for both profiles, using the
already-hashed `transformers-5.23.0.txt` lock. Keep the 5.26 lock as recorded
failure evidence; do not use it for these two profiles.

### Adapter-path confirmation — 2026-12-01

The profile runtime identities and focused tests now select `transformers==5.23.0`
for LFM3-1.7B and LFM3-VL-2B. The adapter disables the checkpoint chat-template
thinking mode for these two profiles, matching the successful controlled probe,
and moves processor-produced tensors to the host model's device before dispatch.
The VL probe initially failed because `pixel_values` remained on CPU while the
model was on MPS; the tensor-device correction resolved that error.

An opt-in host script exercises the actual adapter translation with exact local
snapshots, synthetic inputs, offline Transformers loading, and the host MPS
device. It calls the private qualification path so the public profile remains
unavailable; this is diagnostic evidence, not a release admission. The
recorded invocations used the isolated `/private/tmp/adp-m4-tf-5.23.0`
Python, the adapter Poetry environment's site-packages plus this repository's
`src` on `PYTHONPATH`, and a temporary `HF_MODULES_CACHE`; both had
`HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1`. The exact host commands were:

```bash
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --video
```

All three commands completed with Torch `2.15.0`, Transformers `5.23.0`, MPS,
and BF16 parameters. The outputs were respectively `OK`, `Red`, and a
synthetic red-video description. The VL video case used four synthetic frames
and source clock metadata and returned
`The video shows a solid red screen with no visible objects, text, or changes throughout its duration.`
The processor requires sampled frame indices and a positive source fps; the
adapter now forwards those values and confirms their timestamps are within the
DAR-supported 100 ms precision.

### Cooperative cancellation — text and VL profiles — 2026-12-02

Text and VL generation now pass a framework-neutral Transformers stopping
criterion that checks the invocation context between generated tokens. When
the host signals cancellation or the deadline expires, the criterion asks
generation to stop and the adapter re-raises the context error before
normalizing or returning a result. This does not interrupt a model forward pass
already in progress, and the host retains its loaded model.

The opt-in probe supports cancellation after context-check counts appropriate
to the input path. The isolated Python 3.13 environment had local
`dynamic-agent-runner` 0.3.0 from source revision `b71d2347` installed for
host-contract imports; the hash-locked model dependencies were reapplied
afterward. Exact offline host commands on MPS/BF16 were:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --cancel-after-checks 3
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --cancel-after-checks 5
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --cancel-after-model-return
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --cancel-after-model-return
```

Both exact cached checkpoint revisions ran with Torch `2.15.0` and Transformers
`5.23.0`. Token-level cancellation stopped both profiles after one generated
token, before adapter result normalization, and confirmed the host model
remained bound. The VL run used the default synthetic image input. The
post-return probes let the model generate normally, then signaled cancellation
before adapter normalization; each generated two tokens internally, returned
no adapter result, and retained the host model. Normal uncancelled runs were
also repeated after adding the stopping criterion and still returned `OK`,
`Red`, and the expected synthetic red-video description. These checks do not
cover deadline timing, output publication rollback, or lifecycle behavior for
all six profiles at this point in the evidence chronology; later M4.3 coverage
is recorded below.

### DAR façade late-result suppression and media revocation — text and VL — 2026-12-02

The text row for LFM3-1.7B and the image row for LFM3-VL were run through
`ModelAdapterExecutionFacade`. A qualification-only wrapper called the exact
adapter profile method, then signaled cancellation after its normalized result
returned to DAR. Both generated two tokens, had the late result suppressed by
the façade, and retained the host model. The VL image handle was issued by
`ModelInputHandleService` with the profile's pinned `weights` material; the
facade revoked it after cancellation. A cloned descriptor declared temporary
caps of 16,384 input bytes, 4 parts, 4,096 image pixels, 24 output tokens,
and 16,384 output/result bytes. These are qualification caps, not production
profile bounds. Exact offline MPS/BF16 commands were:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --dar-facade --cancel-after-model-return
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --dar-facade --cancel-after-model-return
```

Both outputs reported `adapter_result_suppressed: true`, two generated tokens,
and a retained host model. The VL output also reported `input_media_revoked:
true`. This confirms image-handle material binding for the exact VL profile
under qualification caps; production bounds and profile availability remain
open.

The red-image row was repeated on MPS/BF16 with token reporting. A 64×64
synthetic image exactly met the temporary 4,096-pixel cap. The model returned
`Red` in 2 generated tokens from a 93-token multimodal input, and DAR revoked
the receiver-owned image handle. Process high-water RSS was 713,244,672 bytes;
post-inference MPS current/driver allocation was 3,840,561,152 /
4,733,108,224 bytes, under the 30,150,672,384-byte recommended maximum. This
is a single synthetic image bound point on this host, not a general image,
memory-peak, or production-limit qualification. Exact rerun from the adapter
repository root:

```bash
PYTHONPATH=/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/.venv/lib/python3.13/site-packages:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-runner/src:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/src HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --image-color red --dar-facade
```

The VL video row was also run through DAR's receiver-owned input service. The
receiver issued a weights-bound handle for the exact invocation and input part,
the adapter resolved its synthetic payload and decoded the four source-clocked
frames, and the façade revoked the handle on success. A post-return cancellation
run suppressed the completed adapter result and revoked the video handle; the
host model remained bound. The two results were the expected synthetic
red-scene description and `adapter_result_suppressed: true`, respectively.
These probes use synthetic video bytes and a probe-local frame decoder, so they
verify receiver binding, handoff, and cleanup, not a production video decoder.
They used qualification-only caps of 16,384 input bytes, four parts, four
frames, 1,000 ms video duration, 24 output tokens, and 16,384 output/result
bytes. Exact commands:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --video --dar-facade
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --video --dar-facade --cancel-after-model-return
```

The successful video call was repeated on MPS/BF16 after the probe began
reporting token counts. It used the exact temporary 4-frame/1,000 ms video
caps, generated 21 tokens under the 24-token cap, returned the expected
red-scene description, and revoked the media handle. Input was 41 model tokens.
Process high-water RSS was 714,260,480 bytes; post-inference MPS
current/driver allocation was 3,840,561,152 / 4,733,108,224 bytes, below the
30,150,672,384-byte recommended maximum. The counts and snapshots characterize
this synthetic decoder/runtime path only. Exact rerun from the adapter root:

```bash
PYTHONPATH=/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/.venv/lib/python3.13/site-packages:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-runner/src:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/src HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --video --dar-facade
```

The second probe measured 0.331 ms from synthetic cancellation after adapter
return to façade rejection. This is a one-run cleanup observation, not a
cancellation latency guarantee or an in-generation deadline measurement.

### Text/VL cooperative cancellation timing — 2026-12-02

The initial one-run cooperative stop probes measured from the synthetic
cancellation check to adapter return. LFM3-1.7B stopped after one generated
token in 40.551 ms; VL stopped after one token in 48.837 ms. Separate
DAR-facade probes signaled cancellation after the normalized adapter result
returned; the façade suppressed both two-token late results in 0.264 ms and 0.423 ms,
respectively, and revoked the VL image input handle. Exact commands:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --cancel-after-checks 3
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --cancel-after-checks 5
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --dar-facade --cancel-after-model-return
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --dar-facade --cancel-after-model-return
```

These initial single-run observations are not latency guarantees or
hard-deadline claims. The repeated samples below remain limited to the same
cooperative token-boundary trigger.

### Repeated cooperative token-boundary cancellation — 2026-12-02

Each LFM3 generation profile was rerun five times in separate processes on MPS
with BF16 weights. Each synthetic cancellation was observed after one generated
token/event; the adapter suppressed the result and retained the host model.
The measured interval is from the probe's cancellation check to adapter
rejection, not from an external user signal. Sample values were:

| Profile | Five samples (ms) | Range (ms) | Median (ms) |
| --- | --- | ---: | ---: |
| LFM3-1.7B | 41.099, 41.530, 39.979, 43.354, 42.888 | 39.979–43.354 | 41.530 |
| VL | 49.710, 49.130, 49.304, 49.277, 51.071 | 49.130–51.071 | 49.304 |
| Audio | 0.072, 0.065, 0.062, 0.063, 0.085 | 0.062–0.085 | 0.065 |
| Omni | 0.122, 0.061, 0.065, 0.069, 0.064 | 0.061–0.122 | 0.065 |

Exact offline commands from the adapter repository root were:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --cancel-after-checks 3
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --cancel-after-checks 5
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b --cancel-after-checks 5
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b --cancel-after-checks 5
```

These are small-sample host observations, not cancellation guarantees or tail
characterization. All four profiles remained unavailable. The probes do not
cover cancellation before the first generated event, during
preprocessing/prefill, or inside an in-flight device kernel.

### Cooperative deadline expiry during LFM3 generation — 2026-12-02

The DAR façade assigned a deadline 100 ms after invocation start. For all four
generation profiles, cooperative checks stopped generation after one streamed
event/token, suppressed the incomplete result, retained the host model, and
revoked every receiver-owned input handle. The measured interval from the
deadline instant to façade rejection was 191.135 ms for LFM3-1.7B text,
236.751 ms for VL image, 166.462 ms for VL video, 134.289 ms for Audio input,
and 176.599 ms for Omni input. A 750 ms Audio control completed before expiry,
so it is not deadline evidence. Commands from the adapter repository root:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --dar-facade --deadline-after-ms 100 --prompt 'What is 19 plus 23? Answer with only the number.'
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --dar-facade --deadline-after-ms 100
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --video --dar-facade --deadline-after-ms 100
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b --dar-facade --deadline-after-ms 100
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b --dar-facade --deadline-after-ms 100
```

The 100 ms interval is a synthetic probe deadline, not a product latency target.
The measured overrun includes completion of the current device work and the
next cooperative observation. Each path has since been repeated in five fresh
processes under the same fixture. The observed deadline-to-rejection samples
were:

| Path | Five samples (ms) | Range (ms) | Median (ms) |
| --- | --- | ---: | ---: |
| LFM3-1.7B text | 180.749, 117.596, 113.614, 120.297, 107.459 | 107.459–180.749 | 117.596 |
| VL image | 246.444, 239.987, 233.061, 227.569, 230.738 | 227.569–246.444 | 233.061 |
| VL video | 173.706, 172.865, 160.215, 162.292, 176.170 | 160.215–176.170 | 172.865 |
| Audio input | 236.151, 112.846, 121.400, 118.138, 115.782 | 112.846–236.151 | 118.138 |
| Omni input | 262.619, 133.738, 154.080, 130.562, 130.376 | 130.376–262.619 | 133.738 |

All 25 runs observed deadline expiry after one generated token/event, suppressed
the adapter result, retained the host model, and revoked any receiver-owned
input media handle. The timing samples are host observations, not a product
latency target, worst-case bound, or tail guarantee. The initial five samples
do not characterize the tail. Prefill, preprocessing, and an in-flight device
kernel are not forcibly interrupted. Broader cleanup evidence remains open.

#### Expanded fresh-process replay — 2026-12-02

Fifteen additional fresh processes per path were run with the same local
checkpoints, runtime locks, MPS/BF16 settings, synthetic inputs, host caps, and
100 ms façade deadline. The text/VL probes observed one generated token before
cooperative stop. The Audio/Omni probes verified generation had begun before
stop. All 75 runs expired the deadline, suppressed the incomplete result,
retained the host model, revoked receiver-owned input handles where present,
and kept profile availability false.

Combined observations across the original five and these fifteen additional
runs:

| Path | Samples | Range (ms) | Median (ms) | Maximum (ms) |
| --- | ---: | ---: | ---: | ---: |
| LFM3-1.7B text | 20 | 98.212–180.749 | 113.033 | 180.749 |
| VL image | 20 | 225.629–306.922 | 234.776 | 306.922 |
| VL video | 20 | 158.798–205.971 | 169.005 | 205.971 |
| Audio input | 20 | 112.846–326.102 | 120.039 | 326.102 |
| Omni input | 20 | 130.376–343.763 | 140.120 | 343.763 |

The fifteen additional response intervals for each path, in run order (ms):

```text
LFM3-1.7B text:
  135.185, 114.380, 120.390, 113.664, 112.451,
  110.523, 99.038, 114.997, 108.985, 98.212,
  105.619, 115.057, 111.325, 109.618, 110.893
VL image:
  306.922, 237.665, 233.475, 238.745, 233.509,
  232.001, 247.454, 231.701, 235.217, 234.970,
  225.629, 234.582, 252.146, 231.742, 242.307
VL video:
  168.399, 158.798, 184.154, 205.971, 175.316,
  165.987, 168.100, 180.478, 163.364, 175.249,
  175.309, 166.141, 168.494, 169.516, 163.364
Audio input:
  326.102, 128.108, 117.059, 136.378, 131.488,
  117.980, 119.367, 120.198, 125.730, 115.390,
  113.204, 119.880, 126.423, 120.476, 114.876
Omni input:
  343.763, 155.827, 140.086, 146.338, 140.154,
  135.018, 135.124, 153.317, 132.604, 140.501,
  140.940, 132.302, 139.262, 146.683, 139.515
```

These repeated observations still do not establish a hard deadline, a maximum
response time, or a statistically meaningful tail bound. The longest Audio
and Omni observations were 326.102 ms and 343.763 ms, respectively. The
in-process host model is retained by design; these probes measure DAR-owned
late-result suppression and media revocation, not runtime-memory reclamation.

### Late deadline suppression — d1 profiles — 2026-12-02

The d1 host probe also expires a synthetic deadline after the synchronous
SystemOne model call returns and before adapter mapping. Both exact pinned
checkpoints suppressed the late result while retaining the host model. The
probe does not claim interruption of inference or measure deadline response
time. Exact offline MPS/BF16 commands were:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --expire-deadline-after-model-return
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --expire-deadline-after-model-return
```

Both outputs reported `deadline_expired_after_model_return: true`,
`adapter_result_suppressed: true`, and `host_model_retained: true`. Publication
rollback and broader host cleanup remain open. Suppression from the synthetic
post-return deadline signal to adapter return measured 0.106 ms for d1-2B and
0.125 ms for d1-Omni in these single runs. This is not a measurement of
deadline responsiveness during synchronous inference, which remains
uninterrupted by this adapter contract.

### Deadline expiry during synchronous d1 host calls — 2026-12-02

The timer-driven d1 probe arms immediately around the synchronous `SystemOne`
call, after adapter preprocessing. Twenty fresh-process runs per profile on
host MPS all expired during that call, returned normally without interruption,
suppressed the typed result, retained the host model, and kept the profile
unavailable. Deadline-signal-to-suppression intervals were:

| Profile | Twenty samples (ms, sorted) | Range (ms) | Median (ms) |
| --- | --- | --- | --- |
| d1-2B | 34.014, 35.039, 35.574, 38.356, 38.947, 39.369, 41.163, 41.959, 43.243, 43.691, 46.889, 50.210, 59.062, 60.135, 60.390, 62.159, 85.377, 90.798, 123.820, 179.779 | 34.014–179.779 | 45.290 |
| d1-Omni-2B | 204.205, 213.578, 215.492, 219.567, 227.558, 227.736, 228.721, 236.872, 239.636, 249.018, 250.317, 258.235, 259.261, 262.249, 262.475, 265.628, 280.209, 290.701, 292.672, 422.306 | 204.205–422.306 | 249.668 |

The earlier 66.383 ms and 266.587 ms samples used a timer started at adapter
dispatch and are superseded. Twenty observations per profile do not establish a
worst-case or tail bound, a latency guarantee, or forced interruption; the
in-process inference was not stopped. The candidate DAR wheel was imported
from an isolated target. Exact commands from the group-workspace root:

```bash
for i in {1..20}; do PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/dynamic-agent-adapters/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python dynamic-agent-adapters/scripts/probe_d1_adapter.py d1-2b --deadline-after-ms 100; done
for i in {1..20}; do PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/dynamic-agent-adapters/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python dynamic-agent-adapters/scripts/probe_d1_adapter.py d1-omni-2b --audio --count-beeps --deadline-after-ms 100; done
```

The DAR façade's publication boundary was rechecked with focused fake-backed
tests at runner revision `b71d2347`: staged audio is discarded after
cancellation, expired/cancelled text results are suppressed, and cleanup
failures are redacted. The command and result were:

```bash
PYTHONPATH="$PWD/src" /Users/roschuma/Personal/dynamic-agents/.venv/bin/pytest -q tests/test_model_adapter_execution.py::test_generation_facade_discards_staged_audio_after_cancellation tests/test_model_adapter_execution.py::test_generation_facade_redacts_cleanup_failures tests/test_model_adapter_execution.py::test_generation_facade_suppresses_cancelled_or_expired_results
```

All three tests passed. Follow-up race tests at runner revision `ffa94c08`
signal cancellation immediately before promotion, after the final context
check, and immediately after promotion. Both publication races return the
completed result with a readable committed handle; cancellation detected by
the final context check discards staged output. The exact focused command and
result were:

```bash
PYTHONPATH="$PWD/src" /Users/roschuma/Personal/dynamic-agents/.venv/bin/pytest -q tests/test_model_adapter_execution.py::test_generation_facade_commit_wins_cancellation_after_final_check tests/test_model_adapter_execution.py::test_generation_facade_keeps_atomic_publication_when_cancelled_after_commit tests/test_model_adapter_execution.py::test_generation_facade_discards_staged_audio_after_cancellation
```

All three tests passed. These are synthetic facade tests; they do not establish
atomic publication/rollback for each real LFM3 host path.

Omni declares image+audio and video+audio rows both with and without text. The
adapter previously rejected the media-only rows and passed timestamp/frame
*dictionaries* into Transformers, which expects frame arrays plus
`video_metadata`. Its input mapper now admits only the four declared
combinations and supplies source clock metadata. The decoder must return a
1-D NumPy float32 waveform because the pinned processor rejects Python lists.
The first two invocations below exercise media-only inputs; the latter two
exercise the corresponding text+media rows. All use the exact local checkpoint
and the isolated `/private/tmp/adp-m4-tf-5.20.2` runtime:

```bash
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_omni_media_only.py image-audio
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_omni_media_only.py video-audio
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_omni_media_only.py text-image-audio
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_omni_media_only.py text-video-audio
```

Both new text+media rows completed through the direct adapter path on
MPS/BF16. The image+audio row returned a brief red-image description; the
video+audio row described a solid red scene.
The synthetic audio waveform in these initial combination probes is silent.
The later [combined-media speech probe](#omni-combined-media-speech-probe--2026-12-02)
replaces that limitation with one non-silent semantic case for each declared
combination. Transformers reported that `temperature` and `top_k` generation
flags may be ignored and that `causal_conv1d` fell back to its slower
reference implementation; the inferences still completed. Omni remains
unavailable pending broader semantic and bound qualification.

### Omni combined-media speech probe — 2026-12-02

To check whether the four combined rows actually consume non-silent audio,
the probe now accepts a local mono 16 kHz WAV and an optional text prompt. A
short spoken fixture was synthesized locally with macOS `say` and converted
with `ffmpeg`; it says “The spoken color is blue.” The synthetic image and
video remain solid red. On the pinned Omni snapshot with Torch `2.15.0`,
Transformers `5.20.2`, MPS, and BF16, all four rows returned outputs grounded
in the spoken fixture: `image-audio` returned `The spoken color is **blue**.`;
`video-audio` described the spoken sentence as a voiceover; and both text rows
answered `Blue` when asked what color the audio says despite the red visual.
This replaces the earlier silent-audio-only evidence for these four input
combinations. It is one controlled semantic case, not broad audiovisual
qualification or DAR-facade media-bound evidence.

Fixture creation from the adapter repository root:

```bash
say -v Samantha -r 180 -o /private/tmp/lfm3-omni-spoken-blue.aiff 'The spoken color is blue.'
ffmpeg -hide_banner -loglevel error -y -i /private/tmp/lfm3-omni-spoken-blue.aiff -ar 16000 -ac 1 -c:a pcm_s16le /private/tmp/lfm3-omni-spoken-blue.wav
```

The four offline MPS/BF16 invocations were:

```bash
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_omni_media_only.py image-audio --audio-wav /private/tmp/lfm3-omni-spoken-blue.wav
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_omni_media_only.py video-audio --audio-wav /private/tmp/lfm3-omni-spoken-blue.wav
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_omni_media_only.py text-image-audio --audio-wav /private/tmp/lfm3-omni-spoken-blue.wav --prompt 'The image is red. What color is spoken in the audio? Answer with one color.'
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_omni_media_only.py text-video-audio --audio-wav /private/tmp/lfm3-omni-spoken-blue.wav --prompt 'The video is red. What color is spoken in the audio? Answer with one color.'
```

The LFM3-Audio text-to-audio adapter path also generated finite final PCM:

```bash
PYTHONPATH="$(env -u VIRTUAL_ENV poetry env info --path)/lib/python3.13/site-packages:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py
```

This returned 184,320 staged PCM bytes, 46,080 samples, and 1,920 ms at 24 kHz,
with Torch `2.15.0`, Transformers `5.20.2`, MPS, and BF16. The probe uses a
small in-memory publisher stub; it verifies adapter generation, codec decode,
and normalization, not DAR-owned publication or rollback.

### DAR audio publication and post-stage cancellation — Audio and Omni — 2026-12-02

The exact Audio and Omni adapters were also routed through
`ModelAdapterExecutionFacade` and `ModelOutputHandleService`. A qualification-
only wrapper calls the adapter's exact profile method because its public
`generate()` gate correctly rejects the still-unavailable profile. The probe
uses a cloned descriptor row with explicit temporary caps: 16 KiB input,
4 parts, 24 output tokens, 2,000,000 output/result bytes, 500,000 audio
samples, and 20,000 ms audio. These caps exercise the DAR lifecycle; they are
not production profile bounds or availability evidence.

The Audio audio-only result published and resolved as 184,320 bytes, 46,080
samples, and 1,920 ms. The Omni text+audio result published and resolved as
99,840 bytes, 24,960 samples, and 1,040 ms, preserving the text
`The quick brown fox jumps over the lazy dog.` After staging, cancellation
caused both the Audio text+audio path and Omni audio-only path to fail closed;
their staged handles were unavailable afterward and the host models remained
loaded. Exact offline MPS/BF16 commands were:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --dar-facade --output-mode audio
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --dar-facade --output-mode text+audio --cancel-after-stage
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --dar-facade --output-mode text+audio
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --dar-facade --output-mode audio --cancel-after-stage
```

This verifies receiver-owned publication and rollback after stage for both
audio-capable profiles. It does not prove final publication races after the
atomic commit, broader runtime cleanup, production bounds, or profile
availability.

Both Omni probes ran offline with Torch `2.15.0`, Transformers `5.20.2`, MPS,
and BF16. The image+audio output began `The image is a solid, uniform field of bright red...`;
the video+audio output began `The image is a solid, uniform red color...`. Both
reached the 24-token cap, so these outputs are partial semantic probes. No
text prompt was supplied in either case. The initial video attempt exposed the
frame-clock mismatch; the first audio attempt exposed list-vs-NumPy mismatch.

All host probes above use synthetic input and leave the profile's
release-gated availability flag false. The Audio/Omni output checks exercise
DAR publication under test-only bounds; they do not establish remaining
modality combinations, production resource bounds, full semantic acceptance,
broader lifecycle evidence, or availability.

### d1-2B spatial localization — 2026-12-02

The exact pinned d1-2B adapter received a 64×64 white synthetic image with a
red rectangle at pixel coordinates `(16, 8)` through `(47, 39)`. The adapter
returned one spatial region bound to request part `image`, with normalized box
`(0.236, 0.109, 0.513, 0.518)` against expected `(0.25, 0.125, 0.5, 0.5)`.
Calibrated presence was `1.0` using the pinned calibration material, and
localization confidence was `0.9775689552`. The host model remained bound and
the profile remained unavailable. The offline MPS/BF16 invocation was:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --spatial-image
```

### d1-2B ordinal rating — 2026-12-02

The exact pinned d1-2B adapter received a synthetic state describing a
customer-wide outage that prevents purchases. It returned ordinal value `2.0`
with levels `Low`, `Medium`, `High` and distribution
`0.0125043385`, `0.0224262504`, `0.9650694110`, respectively. The host model
remained bound, and the profile remained unavailable. The offline MPS/BF16
invocation was:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --ordinal-rating
```

### d1-2B independent option selection — 2026-12-02

The exact pinned d1-2B adapter received a synthetic text state listing two
completed actions and two actions explicitly marked incomplete. It selected
exactly `backup` and `encrypt`; the adapter returned typed
`option_selection`, retained the host model, and left the profile unavailable.
The offline MPS/BF16 invocation was:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --select-options
```

### d1-2B typed date extraction — 2026-12-02

The exact pinned d1-2B adapter received the synthetic text state
`Invoice date: 2026-12-02.` and the question `What is the invoice date?`.
It returned typed date `2026-12-02`, raw source text `2026-12-02`, found
probability `0.9795118957`, and one evidence span over `state[14:24]`; that
slice equals the raw date text. The host model remained bound, and the profile
remained unavailable. The offline MPS/BF16 invocation was:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --extract-date
```

### d1 missing-date extraction through DAR — 2026-12-02

Both exact pinned d1 checkpoints received the synthetic state
`Invoice number 31415.\nTotal due: $42.00.` with a question asking for the
invoice date and directing the model to report when none is present. Direct
adapter and DAR decision-façade probes returned `date_extraction` with
`value=null`, `parse_state="missing"`, no evidence spans, and
`found_probability=0.0`. The calibration digest matched the pinned checkpoint
material for each profile. The loaded model remained bound to the exact local
snapshot, DAR's temporary decision limits were applied, and both profiles
remained unavailable. This confirms the missing-date branch for this synthetic
text case; malformed dates, parse failures, and broader date semantics remain
unqualified.

The exact offline MPS/BF16 commands from the adapter repository root were:

```bash
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --missing-date
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --missing-date
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --missing-date --dar-facade
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --missing-date --dar-facade
```

### d1 parse-failed date extraction through DAR — 2026-12-02

Both exact pinned checkpoints received `Invoice date: thirty-second of
Smarch, 2026.` through the DAR decision façade. Each returned
`date_extraction` with `value=null`, `parse_state="parse_failed"`, raw text
`thirty-second of Smarch, 2026`, found probability above `0.98`, and one
evidence span over `state[14:43]` matching that raw text. Loaded calibration
digests matched their pinned checkpoint materials. DAR applied the temporary
decision limits, retained the host model, and left both profiles unavailable.
This qualifies one explicitly invalid date string; other malformed formats,
invalid numeric dates, and broader date-extraction behavior remain open.

Exact offline MPS/BF16 façade commands from the adapter repository root:

```bash
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --malformed-date --dar-facade
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --malformed-date --dar-facade
```

### d1 parsed date extraction through DAR — 2026-12-02

The same façade path was exercised with the valid synthetic state
`Invoice date: 2026-12-02.`. Both checkpoints returned
`date_extraction`, `parse_state="parsed"`, value and raw text
`2026-12-02`, and the exact half-open source span `state[14:24]`. Found
probability was `0.9795118957` for d1-2B and `0.9980543082` for d1-Omni.
The loaded calibration matched the corresponding pinned digest, the host model
remained bound, and each profile stayed unavailable. Together with the
missing-date and invalid-date probes above, this covers one synthetic example
of each runtime parse state through DAR; it does not establish broader date
semantics or malformed-request handling.

Exact offline MPS/BF16 façade commands from the adapter repository root:

```bash
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --extract-date --dar-facade
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --extract-date --dar-facade
```

### d1-2B numeric estimate grid resolution — 2026-12-02

The first synthetic inventory probe declared `[0, 1000]` with `step=1` and
expected the exact count 42. The pinned d1 source caps an estimate grid at 128
values, so that configuration used a spacing of `1000 / 127`; 42 was not a
representable grid point. SystemOne returned `346.45669291338584`, exactly
grid value 44. The probe's known synthetic domain is now `[0, 100]` with unit
steps, which admits 101 grid values. The exact same state and question then
returned `42.0 bolts` through the adapter. This corrects the synthetic probe
bound; it does not qualify broad numeric-estimate ranges or change production
profile limits. The profile remains unavailable.

The qualification script now accepts `--numeric-upper-bound` and
`--numeric-step` so the grid cases can be repeated without editing a temporary
probe copy. A second grid with the same 101 representable values, `[0, 200]`
at step 2, returned `42.0 bolts`. With `[0, 1000]` at step 10 (also 101
values), the exact adapter instead returned `100.0`; the raw SystemOne result
was `100.0` with interval `[0.0, 350.0]`. The adapter preserved that raw
result, so the wider-range mismatch is model behavior rather than result
mapping. The profile remains unavailable and broad-range estimates remain
unqualified.

The confirming offline MPS/BF16 invocation was:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --numeric-text
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --numeric-text --numeric-upper-bound 200 --numeric-step 2
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --numeric-text --numeric-upper-bound 1000 --numeric-step 10
```

### d1-Omni additional typed-answer probes — 2026-12-02

The exact pinned d1-Omni adapter was exercised with the existing synthetic
text fixtures on host MPS/BF16 through the unpublished DAR candidate wheel.
Date extraction returned `2026-12-02`, raw text `2026-12-02`, found
probability `0.9980543082`, and source span `state[14:24]`. Independent
selection returned `backup` and `encrypt`. Ordinal rating returned `2.0`
(`High`) with distribution `0.0208328140`, `0.0806250811`, and
`0.8985421049` for Low/Medium/High. The `[0, 100]` numeric grid returned
`42.0 bolts`. These outputs were mapped by the adapter; the host model remained
bound and profile availability stayed false.

The first spatial probe used the terse instruction “Locate the red rectangle.”
For the 64×64 image with the rectangle at `(16, 8)` through `(47, 39)`,
SystemOne returned `{top: 0.103, bottom: 0.586, left: 0.260, right: 0.483}`;
the mapped width `0.223` fell outside the probe's ±0.2 tolerance around the
expected `0.5`. The raw model box already had the narrow width, so this was a
model localization miss, not adapter coordinate translation. A follow-up with
an explicit full-box and normalized-coordinate instruction returned
`{top: 0.075, bottom: 0.680, left: 0.161, right: 0.490}`, mapping to
`(x=0.161, y=0.075, width=0.329, height=0.605)`. All four dimensions are
within the old component-wise ±0.2 tolerance. That criterion did not check the
derived right and bottom edges and was too permissive: it accepted a box whose
right edge was `0.490` when the expected edge was `0.750`. The stricter
façade-level edge recheck below supersedes that earlier pass. Prompt sensitivity
and broader spatial cases remain unqualified.

Exact offline commands from the group-workspace root:

```bash
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/dynamic-agent-adapters/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python dynamic-agent-adapters/scripts/probe_d1_adapter.py d1-omni-2b --extract-date
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/dynamic-agent-adapters/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python dynamic-agent-adapters/scripts/probe_d1_adapter.py d1-omni-2b --spatial-image
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/dynamic-agent-adapters/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python dynamic-agent-adapters/scripts/probe_d1_adapter.py d1-omni-2b --select-options
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/dynamic-agent-adapters/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python dynamic-agent-adapters/scripts/probe_d1_adapter.py d1-omni-2b --ordinal-rating
PYTHONPATH="/private/tmp/dar-candidate-wheel-site:$PWD/dynamic-agent-adapters/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python dynamic-agent-adapters/scripts/probe_d1_adapter.py d1-omni-2b --numeric-text
```

### d1 spatial edge validation through DAR — 2026-12-02

The spatial acceptance check was tightened from independent `x`, `y`, width,
and height tolerances to compare all four normalized edges with absolute
tolerance `0.1`. For the expected box `(left=0.25, top=0.125, right=0.75,
bottom=0.625)`, d1-2B returned edges `(0.238, 0.128, 0.749, 0.641)` and passed
through the DAR façade. d1-Omni returned `(0.161, 0.075, 0.490, 0.680)` and
failed: its right edge misses by `0.260`. The earlier independent-dimension
check had incorrectly accepted this Omni result because its width error was
within `0.2`; the raw host result confirms the miss occurs in model localization,
not DAR normalization. Both calls loaded the exact local checkpoint and pinned
calibration; DAR revoked the image handle, retained the host model, and kept
profile availability false. The d1-Omni spatial case remains unqualified and
blocks its availability decision.

Exact offline MPS/BF16 façade commands from the adapter repository root:

```bash
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --spatial-image --dar-facade
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --spatial-image --dar-facade
```

### d1-Omni broad numeric-range probes — 2026-12-02

The same synthetic inventory text (`Contains 42 bolts`) returned `42.0` on
`[0, 200]` with step `2`. On `[0, 1000]` with step `10`, SystemOne instead
returned `10.0` with interval `[0.0, 180.0]`. With step `2` on the same broad
range it returned `7.8740157480` with interval
`[0.0, 370.0787401575]`. The probe reported the raw host results; the adapter
preserved them unchanged. The pinned SystemOne `Estimate` caps its grid at 128
values, so step `2` over `[0, 1000]` is read on an effective spacing of about
`7.874`; this grid-resolution rule does not explain the low estimate, which is
still a model semantic miss. Both broad-range probes failed the exact expected
count `42`; the host model remained bound and the profile stayed unavailable.

Exact offline commands from the adapter repository root, using the published
DAR candidate wheel:

```bash
PYTHONPATH="/private/tmp/dar-m4-candidate-worktree/dist/dynamic_agent_runner-0.1.21-py3-none-any.whl:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --numeric-text --numeric-upper-bound 200 --numeric-step 2
PYTHONPATH="/private/tmp/dar-m4-candidate-worktree/dist/dynamic_agent_runner-0.1.21-py3-none-any.whl:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --numeric-text --numeric-upper-bound 1000 --numeric-step 10
PYTHONPATH="/private/tmp/dar-m4-candidate-worktree/dist/dynamic_agent_runner-0.1.21-py3-none-any.whl:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --numeric-text --numeric-upper-bound 1000 --numeric-step 2
```

## Denied capability boundary probe — 2026-12-02

The opt-in probe `scripts/probe_denied_capabilities.py` enumerated the
nonempty input-modality subsets in the adapter's text/JSON/image/video/audio
universe and skipped only exact descriptor variants. Generation profiles
cross text with each media subset and all declared generation output modes;
Omni also includes every media-only subset. Decision profiles cover all
nonempty modality subsets. Results:

| Profile | Undeclared pairs rejected | Declared pairs skipped |
| --- | ---: | ---: |
| LFM3-1.7B | 7 | 1 |
| LFM3-VL-2B | 5 | 3 |
| LFM3-Audio-2B | 20 | 4 |
| LFM3-Omni-2B | 35 | 10 |
| d1-2B | 25 | 6 |
| d1-Omni-2B | 25 | 6 |

For the Audio and Omni profiles, the probe also passed a missing format and
`application/octet-stream` for each declared audio-output mode. All eight
invalid-format cases rejected before context checks or host dispatch.

Every undeclared pair raised its capability error before checking the
execution context or calling the inert host stub (`host_calls=0`). All six
profiles remained unavailable. This verifies descriptor enforcement and
rejection ordering at the adapter boundary. The probe does not load checkpoint
materials or qualify malformed requests, runtime/processor rejection, or model
behavior. Exact command and output:

```bash
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" poetry run python scripts/probe_denied_capabilities.py
```

## Representative MPS memory snapshots — 2026-12-02

The opt-in probes report synchronized MPS snapshots and process high-water RSS
after successful inference/publication. All six exact checkpoints ran on the
36 GB M3 Pro host with Torch `2.15.0`, BF16 model parameters, and MPS. The MPS
current/driver values below are allocator snapshots after each invocation;
RSS is the process high-water mark. The MPS recommended maximum was
`30,150,672,384` bytes for every run.

| Profile | Representative invocation | Peak process RSS (bytes) | MPS current allocated (bytes) | MPS driver allocated (bytes) |
| --- | --- | ---: | ---: | ---: |
| LFM3-1.7B | Text generation | 771,424,256 | 3,461,798,400 | 4,348,215,296 |
| LFM3-VL-2B | Text/image generation | 711,311,360 | 3,840,561,152 | 4,733,108,224 |
| LFM3-Audio-2B | 1-second audio input | 794,640,384 | 3,962,497,536 | 4,356,636,672 |
| LFM3-Audio-2B | Standalone audio publication | 742,342,656 | 3,962,497,536 | 4,356,521,984 |
| LFM3-Omni-2B | 1-second audio input | 806,666,240 | 4,341,260,288 | 4,365,025,280 |
| LFM3-Omni-2B | Text+audio publication | 827,211,776 | 4,341,260,288 | 4,364,910,592 |
| d1-2B | Text `noul` decision | 769,572,864 | 3,842,723,840 | 5,790,973,952 |
| d1-Omni-2B | Text+audio numeric decision | 820,674,560 | 4,344,209,408 | 6,513,557,504 |

These reports are emitted by one shared probe-only snapshot helper after
successful inference. Representative exact commands for all six profiles are:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-1.7b --dar-facade --prompt 'What is 19 plus 23? Answer with only the number.'
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_lfm3_text_adapter.py lfm3-vl-2b --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-audio-2b --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_input.py lfm3-omni-2b --dar-facade
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --dar-facade
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --output-mode text+audio --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-2b --dar-facade
PYTHONPATH="../dynamic-agent-runner/src:$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python scripts/probe_d1_adapter.py d1-omni-2b --audio --dar-facade
```

Successful calls establish that each representative invocation fit
individually on this host. These snapshots are not peak MPS allocations and do
not establish maximum-bound fit, concurrent fit, sustained memory pressure,
or production resource limits. Semantic failures and remaining bounds
evidence still keep all six profiles unavailable.

## Canonical host-effective-limit qualification — 2026-12-02

Runner commit `0d76b335` allows host effective limits to supply fields omitted
by a profile while preserving the minimum where both specify a value. Runner
commit `eabc9c30` extends that intersection to scoped output staging. Before
the latter fix, a façade call could pass admission and model generation but
fail while staging audio because the publisher read only the profile's
unspecified output bounds. A temporary diagnostic exposed the redacted cause
as `ModelOutputHandleError: model output exceeds declared limits`; direct
adapter generation succeeded. The runner now binds the intersected effective
limits to the invocation-scoped publisher.

The isolated Transformers `5.23.0` and `5.20.2` environments used a DAR
0.3.0 wheel rebuilt from `eabc9c30` for text/VL and audio-output probes; the
Audio/Omni input commands import the current runner source directly. Canonical
descriptor façade probes passed on the pinned local checkpoints with Torch
`2.15.0`, all on MPS/BF16. The 1.7B text row, VL text/image/video rows,
Audio/Omni audio-input rows, and Audio/Omni `audio` and `text+audio` output
rows passed under qualification-only host caps. VL image/video and Audio/Omni
input handles were revoked; all profiles remained unavailable. Every audio
output was published and read back with verified byte count:

| Profile | Output mode | Bytes | Samples | Duration | Text |
| --- | --- | ---: | ---: | ---: | --- |
| LFM3-Audio-2B | `audio` | 184,320 | 46,080 | 1,920 ms | — |
| LFM3-Audio-2B | `text+audio` | 99,840 | 24,960 | 1,040 ms | `The quick brown fox jumps over the lazy dog.` |
| LFM3-Omni-2B | `audio` | 184,320 | 46,080 | 1,920 ms | — |
| LFM3-Omni-2B | `text+audio` | 99,840 | 24,960 | 1,040 ms | `The quick brown fox jumps over the lazy dog.` |

The Audio/Omni output caps were 2,000,000 bytes, 500,000 samples, and
20,000 ms. These probes verify canonical host-bound admission, staging,
publication, and readback for these rows. They do not select production
limits, establish maximum-bound or sustained-load fit, or close the broader
M4.2/M4.3 evidence requirements. All six profiles remain unavailable.

The same four canonical audio-output rows were cancelled immediately after
staging. DAR discarded every staged output, retained the host model, and left
the profile unavailable. Single-run cancellation observations were 1.088 ms
(Audio `audio`), 0.709 ms (Audio `text+audio`), 0.935 ms (Omni `audio`), and
0.849 ms (Omni `text+audio`); these are host observations, not latency
guarantees.

### Extended text+audio output-bound exercise

A longer synthetic read-aloud request exercised output bounds near their
temporary host values. With Audio-2B's default 20,000 ms duration cap, the
DAR façade rejected a 384-token request before publication. A direct
qualification invocation of the same request produced 1,935,360 bytes,
483,840 samples, and 20,160 ms, showing that duration alone exceeded the
temporary cap by 160 ms; byte and sample limits were still within bounds. The
façade failure was fail-closed and published no output.

The same Audio-2B request then passed through DAR with the test-only audio
duration cap set to exactly 20,160 ms. DAR published and read back all
1,935,360 bytes; the result was exactly at the duration cap and below the
2,000,000-byte and 500,000-sample caps. The generated read-aloud text repeated
the sentence and ended partway through a repetition. This establishes output
admission, bounded staging, and readback for this observed payload, not
complete or intelligible speech quality, a model maximum, peak memory, or a
production limit. Process high-water RSS was 1,346,764,800 bytes; post-call
MPS current and driver allocations were 3,962,497,536 and 4,362,813,440 bytes;
the reported recommended maximum was 30,150,672,384 bytes. These are host
snapshots, not peak allocation measurements.

Omni-2B received the same prompt, 384-token output ceiling, and 20,160 ms
temporary duration cap through DAR. It published and read back 337,920 bytes,
84,480 samples, and 3,520 ms, with text containing 15 repetitions. The model
stopped substantially earlier than Audio-2B; this does not establish Omni's
maximum output bound. Process high-water RSS was 976,896,000 bytes; post-call
MPS current and driver allocations were 4,341,260,288 and 4,379,590,656 bytes;
the reported recommended maximum was 30,150,672,384 bytes. Both profiles
remain unavailable pending the other M4.2 evidence and M4.4 release decisions.

The probe takes its prompt, token ceiling, and temporary audio-duration cap as
arguments. Exact successful façade commands from the adapter repository root:

```bash
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --output-mode text+audio --dar-facade --output-tokens 384 --audio-duration-cap-ms 20160 --prompt "Read exactly the following sentence aloud twenty times, with a brief pause between each repetition: The red car is parked beside the old blue house near the river."
PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages:$PWD/../dynamic-agent-runner/src:$PWD/src:$PWD/scripts" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --output-mode text+audio --dar-facade --output-tokens 384 --audio-duration-cap-ms 20160 --prompt "Read exactly the following sentence aloud twenty times, with a brief pause between each repetition: The red car is parked beside the old blue house near the river."
```

Exact Audio/Omni output commands from the adapter repository root:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --dar-facade
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --dar-facade
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --output-mode text+audio --dar-facade
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --output-mode text+audio --dar-facade
```

Cancellation-after-stage commands from the adapter repository root:

```bash
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --dar-facade --cancel-after-stage
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-audio-2b --output-mode text+audio --dar-facade --cancel-after-stage
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --dar-facade --cancel-after-stage
PYTHONPATH="$PWD/src" HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.20.2/bin/python scripts/probe_lfm3_audio_output.py lfm3-omni-2b --output-mode text+audio --dar-facade --cancel-after-stage
```

## Entry prerequisites

1. **Complete:** the six exact pinned snapshots are present in the default
   cache and verified. The adapter itself does not download, resolve, or fall
   back to remote materials.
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

The selected-row opt-in host probes are recorded above. Remaining work is
M4.2 semantic, modality, and bound qualification plus M4.4 profile availability
decisions. M4.3 lifecycle evidence is recorded within the approved host-owned
runtime boundary; formal closure follows M4.2 per the task dependency. Never
use a remote-loading path as a fallback.

## DAR generation input-limit boundary — 2026-12-02

A focused fake-adapter runner test admits a generation request whose complete
accounted input is exactly the effective byte limit, then rejects the same
request when the limit is reduced by one byte. The rejected call never reaches
the adapter. This confirms the generic DAR boundary; it is not an LFM3 runtime
measurement, a production profile limit, or evidence of model fit. Run from the
runner repository root:

```bash
PYTHONPATH=src poetry run pytest tests/test_model_adapter_execution.py::test_generation_facade_admits_exact_total_input_limit_and_rejects_one_byte_over -q
```

The same fake-backed check covers text output-byte and serialized result-byte
limits: exact size is admitted, and one additional UTF-8 byte is rejected for
each limit. The adapter call occurs, but the oversized result is not returned.
This exercises result validation at the generic runner boundary; it does not
qualify an LFM3 generation cap. Run the parametrized check from the runner
repository root:

```bash
PYTHONPATH=src poetry run pytest tests/test_model_adapter_execution.py::test_generation_facade_admits_exact_text_output_limit_and_rejects_one_byte_over -q
```

## LFM3-1.7B exact temporary input cap — 2026-12-02

The real pinned 1.7B model completed one offline MPS/BF16 request at the exact
16,384-byte DAR façade input cap. Its 16,378-byte prompt plus the four-byte
`text` output mode and two-byte canonical empty-parameters object account for
all 16,384 bytes. The tokenizer produced 4,106 input tokens; generation
reached the full 24-token cap. The completion interpreted the repeated-`x`
stress prompt as an accidental paste. Process high-water RSS was 774,062,080
bytes; post-inference MPS current/driver allocation was 3,461,798,400 /
4,346,118,144 bytes, below the reported 30,150,672,384-byte recommended
maximum. This qualifies only this synthetic text row at these temporary caps
on this host; it does not qualify semantic correctness, production limits,
concurrent or sustained load, or peak MPS allocation.

Reproduce from the adapter repository root with the isolated Transformers
5.23.0 runtime and MPS-capable host:

```bash
PYTHONPATH=/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/.venv/lib/python3.13/site-packages:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-runner/src:/Users/roschuma/Personal/dynamic-agents/dynamic-agent-adapters/src HF_MODULES_CACHE=/private/tmp/adp-m4-modules HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 /private/tmp/adp-m4-tf-5.23.0/bin/python -c 'import runpy,sys; sys.path.insert(0,"scripts"); sys.argv=["probe_lfm3_text_adapter.py", "lfm3-1.7b", "--prompt", "x"*16378, "--dar-facade"]; runpy.run_path("scripts/probe_lfm3_text_adapter.py",run_name="__main__")'
```
