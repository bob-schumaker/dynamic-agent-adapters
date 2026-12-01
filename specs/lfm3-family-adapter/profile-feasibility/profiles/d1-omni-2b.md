# d1-Omni-2B — ADP-M1 documentary feasibility

- Task: T1.6; inspected 2026-12-01.
- Exact checkpoint: `LiquidAI/d1-Omni-2B`.
- Immutable checkpoint, executable helper/processor code and calibration revision:
  `51918b53052eacfd24062f99f13556c3c56fcf63`. References below all use
  this commit, not `main`.
- Disposition: **unresolved**. A concrete local Transformers decision runtime is
  documented and its source exposes typed results. This is evidence for further
  design, not a selected/available/qualified adapter or a demonstrated runtime.
  Host object association, complete dependency/platform reproducibility, bounded
  execution and lossless DAR evidence mapping remain blockers.
- Method: read official checkpoint card, configuration and executable source;
  read official Transformers packaging/API source. No install, optional-runtime
  import, model/processor execution, weights download, inference, tests or
  qualification occurred. Examples below are structural descriptions only.

## Sources and candidate runtime

| Evidence | Pinned official source |
| --- | --- |
| Card, input/output claims, examples, limitations | [README.md][card] |
| Exact architecture and trained decision settings | [config.json][config] |
| Model facade and lazy engine construction | [modeling_d1.py][facade] |
| Actual caller-loaded runtime and processor selection | [runner.py][runner] |
| Typed answer construction | [api.py][api] |
| Prompt/question validation and rendered state | [prompt.py][prompt] |
| State pointers and JSON source paths | [pointer.py][pointer], [json_spans.py][json] |
| Numeric grid and spatial result definitions | [grid.py][grid], [box.py][box] |
| Calibration algorithm and checkpoint tables | [calibration.py][calibration], [calibration.json][tables] |
| Media admission, ordering and decoding | [media.py][media] |
| Processor association and settings | [native processor registration][native], [processor_config.json][processor-config] |
| Executable image processor | [image_processing_lfm3_vl.py][image] |
| Executable multimodal processor | [processing source][processor] |
| Model and repository code license | [LICENSE][license] |

Candidate: Transformers **5.23.0**, official tag dereferenced to commit
`52b080b6416a7897e2af90febeb4dfad22b84d19`; its [version source][tf-version]
and [AutoModel loader source][tf-auto] establish the candidate version/API.
The card asks for Transformers >=5.19 with torch, torchvision and Pillow;
the checkpoint config records 5.19.0, which is serialization metadata, not a
verified dependency lock. Checkpoint-supplied model/processor files are vendored
from Transformers commit `69da1b47a11e362fbb15bfe5d5c8da0790c688c5`
according to their source headers. Those exact vendored files at the checkpoint
revision, rather than an assumed built-in family implementation, are the code
candidate. No exact torch/torchvision/Pillow/NumPy version tuple was established.
[card][card], [model source][model], [native registration][native]

Public facade signatures at this revision:

```text
SystemOneModel.system_one(state: Any, questions: Mapping[str, Any],
    media: Sequence | None = None, score_readout: str = "median",
    set_size: int | None = None) -> dict
SystemOneModel.system_one_batch(requests: Sequence[tuple],
    score_readout: str = "median", set_size: int | None = None) -> list[dict]
```

The underlying `SystemOne`/`SystemOneApi` also exposes `abstain_below`, which the
model facade does not forward. Do not assume their signatures are identical.
`SystemOne(model=None, tokenizer=None, device=None, calibration=None, lead=None,
state_style="json_only", system=DEFAULT_SYSTEM, option_style="desc", codes=None,
max_pixels=None, attention=None, set_size=None, numbers=None, box_edges=None,
prompt=None, compile=False, token_budget=65536, revision=None)` requires already
loaded model and tokenizer objects; strings and missing objects are rejected.
Its `run(requests, set_size=None)` is synchronous and inference-mode decorated.
Construction also calls model `.to(...)`/`.eval()` and may fuse projections;
the host must prepare and own this engine before adapter invocation, because
constructing it is not an inert wrapper around caller objects.
[facade][facade], [runtime][runner], [API][api]

## Licenses, Python, platform and host association

The card/repository declares LFM Open License v1.0; its text includes a
commercial-use revenue threshold and attribution/redistribution conditions.
Host license acceptance is required; this record makes no legal eligibility
judgment. Vendored Transformers model/processor files carry Apache-2.0 headers;
upstream Transformers is also [Apache-2.0][tf-license]. A distinct permissive
license for the checkpoint's custom d1 helpers was not established beyond the
repository LICENSE. [repository license][license], [processor source][processor]

Transformers 5.23.0 [packaging][tf-setup] declares Python >=3.11 and torch>=2.6.
The adapter repository declares Python >=3.13,<3.14.1 or >3.14.1,<3.15 in
`pyproject.toml`; overlapping version ranges do not prove wheels or the entire
custom-code stack work on 3.13/3.14. The card chooses CUDA, then MPS, then CPU,
using bfloat16 on accelerators and float32 on CPU. Its benchmark devices are
NVIDIA H100 and AMD MI325X; these are measured examples, not minimum hardware
requirements or proof of macOS/CPU fit. Minimum RAM/VRAM, OS/driver bounds,
required accelerator kernels and a fully pinned transitive dependency set are
**unknown**. Python 3.13/3.14 and target-hardware compatibility are unresolved.
[card][card], [custom convolution/vision integration][integration]

Host association is **not supplied or verified** in this discovery. It must bind
this checkpoint commit to the caller's already loaded model, matching tokenizer,
`Lfm3OmniProcessor`, its image processor and `Lfm3OmniFeatureExtractor`,
chat template, config and calibration tables, plus effective overrides (pixel cap,
state style, score readout, set size, number codes, box edge mode and prompt).
The runtime honors `D1_VISION_MAX_PIXELS`, so checkpoint identity alone does not
fix preprocessing. Source objects and normalized source identities must also
be associated by the host; metadata is an assertion, not loaded-weight proof.
[config][config], [runner][runner], [processor settings][processor-config]

The card's `AutoModel.from_pretrained(..., trust_remote_code=True, dtype=...)`
example is acquisition/loading guidance, outside the adapter's authorized
behavior. The model facade lazily loads a tokenizer and calibration via
`engine`; media use lazily calls a processor loader with the recorded revision.
The loaded `SystemOne` accepts model/tokenizer/calibration but initializes
`processor=None`; a processor is an exposed attribute rather than a constructor
parameter. A host-prepared engine with all associated objects already supplied
is a design candidate only; the admitted binding protocol is unresolved.
Wrapping the naive facade would risk runtime-time asset resolution and does
not satisfy the host-loaded boundary by itself. [facade][facade], [runtime][runner]

The checkpoint's `native_lfm3_omni.Lfm3OmniProcessor` explicitly removes
`audio_tokenizer_subfolder` when loading processor metadata. This decision
checkpoint produces no speech, so an output LiquidCodec is not required by that
loader; do not import generation-profile codec requirements into this row.
[native processor registration][native]

## Operation, modality combinations, shapes and limits

Operation is typed decision over a state and named questions, not generation.
State accepts a string, any JSON value, or `None` for media-only state. Output is
`{"answers": {question_name: typed_answer}, "usage": {"input_tokens": n,
"output_tokens": 0}}`; batching returns one such object per request, in order.
Question names associate answers with questions; they are not media part IDs.
The default trained set size is 16; a larger override changes the grouping and
accuracy characteristics. The card advertises 128K context; it is not a bound
on every combination or a measured adapter limit. Default `token_budget=65536`
is a batch packing budget, not a guarantee that longer requests are safe.
[card][card], [API][api], [runtime][runner]

Media are an ordered list heading the text/JSON state. A PIL image, or
`{"type":"image","image": <PIL image>}`, is a decoded image item; the path form
exists upstream but is not permission for adapter file access. Images become
RGB, bicubically capped at 1,638,400 pixels by checkpoint decision config before
processor resizing (unless overridden), then rescaled/normalized with mean/std
0.5, patch size 16, temporal patch 2, merge size 2. Processor outputs packed
`pixel_values` patches and `image_grid_thw` rows `[1, grid_h, grid_w]`, not the
original image tensor/layout. Numeric max image count is undocumented; single
box/multiple-box questions require exactly one image in `media`. The check counts
images rather than guaranteeing no other modality is present. [media][media],
[config][config], [image processor][image], [settings][processor-config],
[runtime constraint][runner]

| Combination | Exact-profile evidence and disposition |
| --- | --- |
| Text/JSON alone; image(s) with or without text/JSON | Explicit card API and examples; source accepts ordered media. Candidate only. |
| Audio with or without text/JSON | Card has audio-only state and text questions; candidate only. |
| Text/JSON + image(s) + audio | Card says clips/spoken questions share the pass with text/pictures; reader joins each modality's tensors in order. Exact simultaneous-count and size limits remain undocumented. |
| Spoken question instructions with text/image/audio state | Card/API allow an audio media dict as instructions. Accuracy is not established for every answer kind/combination. |
| Video, including any video combination | **Unsupported in approved adapter scope**, per T1.6; intentionally excluded upstream capability. The pinned card and processor do expose video and frame/fps input, and settings cap sampled frames at 384. This observation does not broaden adapter scope. |
| Generated text, transcript or speech | Not an output mode of this decision API; output tokens are zero. Extracted text from written state is a typed read, not generated transcript. |

Audio decoded input is `{"type":"audio","audio": waveform,
"sampling_rate": supplied_rate}`; card example uses NumPy float32 `[samples]`
at 16,000 Hz. `media.resampled` converts to float32, averages stereo inputs
`[channels,samples]` or `[samples,channels]`, and resamples to 16 kHz. The
feature extractor takes mono 1-D clips, right-pads to complete frames and emits
`input_features [batch,128,mel_frames]` and `feature_attention_mask
[batch,mel_frames]`; 400-sample FFT/window, 160-sample hop and encoder stride 8
are recorded. Rate is samples/second (Hz); a sample index divided by rate is
seconds, but no audio evidence interval is returned. `read_audio` supports
16-bit PCM WAV and NumPy input, with optional Transformers decoder fallback
for other formats; additional decoder versions and formats are unresolved.
No hard clip-duration/sample-count cap is stated in the inspected decision
card/feature extractor. Long speech has documented accuracy limitations; a
10-second benchmark is not a maximum. No codec/output rate/channels apply to
these typed outputs. [card][card], [media source][media],
[feature extractor][feature], [settings][processor-config]

All combinations involving video remain outside this record's adapter scope.
The approved image/audio/text combinations are not automatically qualified by
the shared media reader. Per-kind empirical coverage, aggregate context/media
limits and malformed/oversize-input behavior remain future work.

## Typed answers and required DAR semantic preservation

Each table entry is source-backed by this checkpoint's own [API][api],
[prompt validation][prompt], [pointer][pointer], [numeric grid][grid] and
[box definitions][box]. No shape below is a proposed replacement public contract.

| Question kind | Answer shape and meaning |
| --- | --- |
| `noul` | `{type:"noul",noul:p}`; p is P(yes), a unitless probability, not a Boolean or confidence in an arbitrary label. |
| `choice` | `{type:"choice",choice:name,confidence:p,probabilities:{name:p,...}}`; pick is greatest option probability; confidence is picked option's probability. Options are named criteria. |
| `choice,multiple:true` | `{type:"choice",choices:[name,...],probabilities:{name:p,...}}`; each p is independent P(yes); names with p>=0.5 are selected. These probabilities need not sum to one. |
| `score` | `{type:"score",score:level,confidence:p,probabilities:{"0":p,...},legend:{"0":label,...}}`; 2–10 ordered criteria, lowest first. Default median level; optional mean is a fractional expected level, argmax is modal level. Confidence is the largest level probability, which can differ from the median answer's probability. Levels have ordinal units, not an external quantity. |
| `text` | `{type:"text",text:string_or_null,span:[start,end]_or_null,found:p,path?:json_pointer}`; found is calibrated presence; absent if <0.5. No generated free text. |
| `number` without range | `{type:"number",number:n_or_null,text:raw_or_null,span,found,unit:string_or_null,path?}`; parse a written state span. Unit may be caller-declared or recognized from text; parsing can fail independently of evidence presence. |
| `date` | `{type:"date",date:ISO_value_or_null,text:raw_or_null,span,found,path?}`; parsing depends on state context. Date is a calendar value, not a media timestamp; do not fabricate timezone/epoch units. |
| `number` with range | `{type:"number",number:median,interval:[p10,p90],unit:unit_or_null}`; increasing caller numeric range, optional positive dividing step; evenly spaced grid of at most 128 values (a finer requested step is coarsened). Inclusive low/high grid; interval endpoints and number have the declared question unit, unknown if omitted. Central 80% quantile interval, not min/max, confidence score or time interval. Explicit rejection of every non-finite input is not established; DAR must validate finite bounds. |
| `box` | `{type:"box",box:{top,bottom,left,right}_or_null,found:p,confidence:p}`; single image only. Found threshold 0.5; missing box has confidence zero. |
| `boxes` | `{type:"boxes",boxes:[{box,found,confidence},...],count:n,at_least:bool,presence:[p,...]}`; ordered left then top; `presence[k-1]` means P(count>=k), monotonically clipped. `at_least` means all requested blocks are present and count can be higher. |

Spatial coordinates are fractions of the single decoded/resized picture,
origin at top-left: top/left=0, bottom/right=1. They are not pixels. Source uses
0..0.999 thousandths when number tokens support that grid, otherwise 128 bins
including 0 and 1. Checkpoint config enables number codes, while exact tokenizer
grid eligibility is checked at runtime. Default edge readout is median (no
`d1_box_edges` override recorded); source repairs crossed edge pairs into a bin
about their middle. Box confidence is the calibrated share of 512 deterministic
Halton edge-distribution draws whose IoU with the returned rectangle is >=0.5;
it is not class probability or presence. Default maximum boxes=16; because
config has no `d1_prompt`, prompt version 1 caps requested `max` at 16 even
though helper code contains a 64-instance constant for prompt version 2.
[box][box], [prompt][prompt], [config][config], [runtime settings][runner]

Read spans index `state_text(state,"json_only")`, not media tokens or an
arbitrary original document. Strings stay text; JSON uses
`json.dumps(...,ensure_ascii=False,indent=2)`. Source slices Python strings with
`[start:end]`: start-inclusive, end-exclusive Python character/code-point
positions, not UTF-8 bytes, UTF-16 code units or model token indices (inference
from executable slicing and tokenizer offset mapping). Whitespace edges are
trimmed; spans in a single JSON string are clipped to that string, return an
RFC6901-escaped `path`, and decode JSON escapes for returned text while retaining
rendered-JSON offsets. Text read length cap is 512 tokens; number/date caps are
32 tokens. Source identity is implicit state plus optional JSON path. There is
**no original DAR source-part ID**, image ID, video frame ID, audio segment ID
or media timestamp in these result objects. [state rendering][prompt],
[pointers][pointer], [JSON paths][json]

For choice/noul/score/estimates, span/coordinate/timestamp source location is
not returned; these semantics are not applicable to their answer shape. For
spatial answers, a unique image association can be carried from the one-image
input, but is not an explicit returned ID. For text reads, non-text media do not
become a searchable transcript or OCR span through this pointer API. No typed
audio interval, temporal segment, video timestamp or polygon answer kind is
exposed by this API. Preserve unsupported/unknown forms explicitly; a string
substitution would lose type and provenance. Mapping JSON serialization offsets
and sole-image identity to DAR source parts is a DAR design-owner decision.
[API][api], [pointer][pointer], [runtime constraints][runner]

Calibration is checkpoint-specific. `prompt` max-pools option-token aliases and
applies temperature-scaled softmax; `calibration.json` supplies global/per-type
temperatures. Typed slot reads use separate monotone held-out calibration tables
for found, multiple choices, boxes/confidence and estimate quantiles. Quantile
levels use the table in reverse. Missing tables behave as identity maps. These
are algorithm meanings, not evidence of calibrated performance on host data;
the card asks callers to calibrate thresholds for their use. Keep table identity,
score readout and threshold semantics; never merge all fields named confidence,
found, probability and score into one unspecified scalar.
[probability source][prompt], [calibration algorithm][calibration],
[checkpoint tables][tables], [card][card]

## Lifecycle, blockers and documentary validation

The synchronous `system_one`/`run` signatures expose no deadline, cancellation
token, stop callback or async abort contract. No bounded cancellation latency or
safe in-flight accelerator preemption was established. A timeout outside the
call is not evidence that computation stopped. Cleanup/close API and guaranteed
exception cleanup of intermediate tensors are undocumented in the inspected
sources. `Reader` retains a capped expansion-text cache; the model engine is a
cached property, and integration source retains grid inputs. These are persistent
runtime details, not invocation cleanup guarantees. Host owns engine lifetime;
DAR must own invocation media cleanup without unloading caller objects.
[API][api], [runtime][runner], [facade][facade], [media][media],
[integration][integration]

Blocking unknowns and owners:

1. Host/runtime owner: exact dependency versions, admitted executable sources,
   loaded tokenizer/processor/calibration association, effective overrides and
   target Python/OS/hardware evidence. No acquisition is authorized in this slice.
2. DAR owner: represent typed result variants, distinct probability meanings,
   null/found behavior, interval units/bounds, serialization-relative half-open
   offsets and source-part/image identity without inventing evidence. Preserve
   date parsing uncertainty and boxes `at_least` semantics.
3. DAR and host/runtime owner: reconcile synchronous runtime with deadlines,
   cancellation, exception cleanup and bounded invocation-owned media lifetime.
4. Adapter maintainer: per-modality/combination limits and malformed-result
   validation remain unresolved until the frozen public DAR design and a later
   separately authorized implementation/qualification slice.

Documentary validation completed: compared card examples with exact-revision
facade/API return construction, read pointer/grid/box/calibration definitions,
inspected exact processor settings and lazy loading, and pinned official runtime
source/version. Every unsupported behavior above is an explicit scope exclusion,
source rejection or unknown; none is an availability or live-conformance claim.

[card]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/README.md
[config]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/config.json
[facade]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/modeling_d1.py
[runner]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/runner.py
[api]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/api.py
[prompt]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/prompt.py
[pointer]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/pointer.py
[json]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/json_spans.py
[grid]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/grid.py
[box]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/box.py
[calibration]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/calibration.py
[tables]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/calibration.json
[media]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/media.py
[native]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/native_lfm3_omni.py
[processor-config]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/processor_config.json
[image]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/image_processing_lfm3_vl.py
[processor]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/processing_lfm3_omni.py
[model]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/modeling_lfm3_omni.py
[license]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/LICENSE
[integration]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/lfm3.py
[feature]: https://huggingface.co/LiquidAI/d1-Omni-2B/blob/51918b53052eacfd24062f99f13556c3c56fcf63/feature_extraction_lfm3_omni.py
[tf-version]: https://github.com/huggingface/transformers/blob/52b080b6416a7897e2af90febeb4dfad22b84d19/src/transformers/__init__.py
[tf-auto]: https://github.com/huggingface/transformers/blob/52b080b6416a7897e2af90febeb4dfad22b84d19/src/transformers/models/auto/auto_factory.py
[tf-setup]: https://github.com/huggingface/transformers/blob/52b080b6416a7897e2af90febeb4dfad22b84d19/setup.py
[tf-license]: https://github.com/huggingface/transformers/blob/52b080b6416a7897e2af90febeb4dfad22b84d19/LICENSE
