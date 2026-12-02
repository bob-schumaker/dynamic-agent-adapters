# LFM3-VL-2B feasibility evidence — T1.2

Discovery date: 2026-12-01. **Disposition: unresolved**, with a source-backed
local Transformers candidate. This record documents source behavior and
unknowns; it does not declare compatibility, availability or qualification.
No optional runtime installation/import, processor/model execution, weight
download, inference or tests occurred.

## Immutable identity and association

| Field | Evidence |
| --- | --- |
| Checkpoint | `LiquidAI/LFM3-VL-2B` at `23387beda43c60310348e83e25f78f33c3140d3a`; [card][card], [config][config]. This is the BF16 checkpoint, not a quantized/converted sibling. |
| Model executable source | [modeling_lfm3_vl.py][model], [modeling_lfm3.py][text-model], [configuration_lfm3_vl.py][configuration], [configuration_lfm3.py][text-configuration], [lfm3_conv.py][conv], all at the checkpoint revision. Config maps `AutoModelForImageTextToText` to `Lfm3VlForConditionalGeneration` [config]. |
| Exact processor association | [processor_config.json][processor-config] maps `AutoProcessor` to `Lfm3VlProcessor`, with `Lfm3VlImageProcessor` and `Lfm3VlVideoProcessor`; executable [processor][processor], [image][image], [video][video] source; [tokenizer config][tokenizer-config], [tokenizer material][tokenizer], [chat template][template] from the same revision. No audio codec association is declared. |
| Runtime candidate | Official Transformers `b14a23de89c5278fa4ae80bc356e6820de3a11e0`, declaring `5.26.0.dev0` [runtime-version]. Card requests `transformers>=5.21.0`; config serialization records `5.19.0.dev0` [card], [config]. Those statements are not a tested version matrix. The inspected development snapshot is an exact candidate, not a qualified dependency selection. |
| Model/material license | [LFM Open License v1.0][license]; host entitlement and acceptance remain unknown. Its commercial-use threshold requires host/license-owner review. |
| Code licenses | Checkpoint Python files carry Apache-2.0 headers [model], [processor], [image], [video]; runtime [Apache-2.0][runtime-license]. This does not replace checkpoint-material license requirements. |

Host must supply and attest an already-loaded exact model and associated
processor/tokenizer/image/video objects, with checkpoint/code/runtime revisions,
dtype/device and processing configuration. Actual host object identity and
association are **unknown**. The adapter must not perform `from_pretrained`,
`trust_remote_code` loading, URL fetching, downloads, conversion or fallback.
Host owns engine lifetime; DAR owns media resolution/publication and admission
([approved plan](../../plan.md#scope-and-ownership)). The card's URL example
demonstrates runtime convenience, not permission to bypass DAR media admission.

## Public caller-loaded invocation surface

The card's structural route is
`processor.apply_chat_template(messages, add_generation_prompt=True,
tokenize=True, return_dict=True, return_tensors="pt")`, then
`model.generate(**inputs, max_new_tokens=<admitted bound>, ...)`, slice away the
input token prefix and `processor.batch_decode(generated_ids,
skip_special_tokens=True)` [card]. The adapter can only map that route after
host media access and the frozen DAR contract are known; these examples were
not executed.

- `Lfm3VlProcessor.__init__(self, image_processor=None, tokenizer=None,
  video_processor=None, chat_template=None, **kwargs)` [processor].
- Inherited `ProcessorMixin.__call__(self, images=None, text=None, videos=None,
  audio=None, **kwargs)` and
  `apply_chat_template(self, conversation, chat_template=None, tools=None,
  documents=None, add_generation_prompt=False, continue_final_message=False,
  return_assistant_tokens_mask=False, tokenize=False, return_tensors="auto",
  return_dict=False, load_audio_from_video=False, processor_kwargs=None,
  sanitize_control_tokens=False, **kwargs)` [runtime-processing]. The generic
  `audio` parameter does not establish VL audio capability.
- `GenerationMixin.generate(self, inputs=None, generation_config=None,
  logits_processor=None, stopping_criteria=None, prefix_allowed_tokens_fn=None,
  synced_gpus=None, assistant_model=None, streamer=None,
  negative_prompt_ids=None, negative_prompt_attention_mask=None,
  custom_generate=None, **kwargs) -> GenerateOutput | torch.LongTensor`
  [generation].
- `Lfm3VlForConditionalGeneration.forward(self, input_ids=None,
  attention_mask=None, position_ids=None, past_key_values=None,
  inputs_embeds=None, pixel_values=None, image_grid_thw=None,
  pixel_values_videos=None, video_grid_thw=None, labels=None, use_cache=None,
  logits_to_keep=0, mm_encoder_outputs=None, **kwargs)` [model].
- `post_process_image_text_to_text(self, generated_outputs,
  skip_special_tokens=True, clean_up_tokenization_spaces=False, **kwargs)`
  decodes `(batch_size, sequence_length)` or one-dimensional token arrays to
  `list[str]` [processor].

## Combination evidence and text result

| Combination | Evidence/disposition |
| --- | --- |
| Text only → text | Optional vision arguments in model and processor provide a source-level route; exact checkpoint text-only quality/acceptance remains unqualified [model], [processor]. |
| Text + image(s) → text | Explicit image/text message example [card]. Multiple-image placeholder counts and per-prompt association are validated in source [processor]. No qualified image-count/batch ceiling found. |
| Text + video(s) → text | Declared by card; video processor and model have distinct video patch/grid inputs [card], [model], [video]. Multiple clips have metadata-count validation [video]. Qualified clip-count ceiling unknown. |
| Text + image(s) + video(s) → text | Processor validates both placeholder streams and model accepts both pixel/grid pairs; no source exclusion found [processor], [model]. This is static candidate evidence, not independent runtime qualification of mixing them. |
| Image only, video only, image + video without caller text | Lower-level optional text/vision arguments exist, but exact chat-template/empty-text semantics and supported prompt form are unknown. No claim of documented rejection or qualified support. |
| Any audio input / audio output | Outside this VL profile's declared text/image/video → text scope [card], [config]. No audio processor/codec is associated. Generic inherited audio parameters do not prove rejection or support; no audio runtime behavior is established. |

Output is final generated text after prompt-prefix removal; thinking markup may
be present. No typed decisions, structured spatial evidence, image/video output
or tool execution is established by this generation profile [card]. Card says
128K total context; exact text config `max_position_embeddings=128000` and
vocabulary `128000` [config]. Use the exact config rather than interpreting K
as 1024. Card's `max_new_tokens=16384` is an example, not a hard output ceiling.
Qualified length, concurrency, memory, elapsed-time and empty-input bounds are
unknown.

## Image layouts and bounds

Image types are PIL images, NumPy arrays or Torch tensors at the runtime API;
exact accepted channel-layout handling is delegated to the pinned runtime
backend, not demonstrated by the card [image-utils], [image]. The checkpoint
processor converts to RGB, rescales by `1/255`, normalizes with mean/std
`[0.5,0.5,0.5]`, and resizes with bicubic interpolation. Its area bounds are
65536 to 16777216 pixels (the `shortest_edge`/`longest_edge` keys are used as
area budgets, not one-dimensional edge ceilings). Dimensions are adjusted to
`patch_size * merge_size = 32`; aspect ratio greater than 200 raises
`ValueError` [image], [processor-config].

Internal images are `(batch, channel, height, width)`. Patchification repeats
the image across temporal size 2 and returns flattened patches of shape
`(total_patches, 3*2*16*16)` = `(total_patches,1536)` plus
`image_grid_thw` of shape `(num_images,3)` with each image grid `[1,H/16,W/16]`.
Each 2×2 spatial patch group becomes one language token [image], [model],
[processor]. Raw byte/codec/EXIF handling, color-space equivalence, admitted
host object form and qualified maximum decoded dimensions are unknown.

## Video layouts, sampling and temporal identity

- Source accepts video inputs through the runtime's `VideoInput` surface;
  decoded internal layout is `(batch, frames, channel, height, width)`
  [video-utils], [video]. Container/codec decoder package versions and
  compressed-format matrix are **unknown** for this candidate. The card's
  ffmpeg requirement is specifically for its llama.cpp route and must not be
  transferred to this Transformers candidate [card].
- Default sampling is 2 FPS with configured minimum 4 / maximum 768 frames.
  Source computes `int(total_frames / source_fps * requested_fps)`, clips to
  the configured range and available frames, then uses rounded evenly spaced
  indices over the full clip. Thus the minimum is not a guarantee of four
  unique frames for shorter inputs. Explicit `num_frames` and `fps` together
  raise `ValueError`; nonpositive/nonfinite FPS is rejected [video].
- Supply one `video_metadata` entry per video with sampled frame indices and
  true source FPS. Missing frame indices raise `ValueError` during placeholder
  expansion. Missing FPS falls back to 24 with a warning; this is **not**
  accurate timing evidence. Source rounds FPS to six decimals, computes
  `index/source_fps` seconds, duplicates a final index for incomplete temporal
  groups, averages first/last timestamps within each pair, and renders
  `<{time:.1f} seconds>` before each temporal patch's vision tokens
  [processor], [video]. Arbitrary caller timestamps and variable-frame-rate
  PTS are not shown as preserved by that computation; lossless DAR timestamp
  mapping remains a blocker for DAR/adapter owners.
- Temporal patch size is 2; an odd final frame is duplicated. Flattened video
  patches have width 1536, `video_grid_thw=(num_videos,3)` records
  `[padded_frames/2,H/16,W/16]`, and spatial groups merge 2×2
  [video], [model], [processor-config].
- Configured video pixel budget is 25165824 with lower budget 4096;
  `smart_resize` bounds temporal-volume rather than simply per-frame area,
  adjusts dimensions to multiples of 32 and rejects aspect ratio >200.
  `max_video_tokens=768` must **not** be described as a total output/input
  token ceiling: config explicitly sets `cap_pixels_per_frame=false`, so
  the optional per-frame cap path is disabled [video], [processor-config].
  The custom source warns of an upstream behavior change for the cap; this
  makes pinning custom code and processing options material to identity.
- Source rejects mismatched image/video placeholder counts, per-prompt media
  misassociation, empty media lists and video-metadata count mismatch
  [processor], [video]. Those are documented source checks, not executed
  rejection results. Maximum duration, variable-FPS accuracy, timestamp offset
  origin beyond frame zero and qualified media-count ceilings remain unknown.

## Environment, lifecycle and blocking disposition

Runtime packaging declares Python >=3.11.0, with classifiers through 3.14;
dependency declarations include Torch >=2.6, tokenizers >=0.23.1,<0.24.0,
Pillow >=10.0.1,<=15.0, torchvision (no version bound), and Accelerate >=1.1.0
[runtime-setup]. The repository requires Python 3.13/3.14 excluding 3.14.1
([manifest](../../../../pyproject.toml)). Exact dependency pins, decoder stack,
wheels, OS/architecture, GPU/BF16 requirements, CPU/MPS behavior, RAM/VRAM and
compatibility of this custom code with the selected runtime are **unknown**.
The BF16 GPU quick start and quantized sibling benchmarks do not establish
hardware limits or availability of this exact candidate [card].

Generation supports cooperative `stopping_criteria` and `max_time`; the latter
checks wall-clock elapsed time when called [generation], [stopping]. It does
not establish hard deadline enforcement, interruption of preprocessing/decoding
or a running GPU kernel, or native DAR cancellation. Custom processors expose
no deadline/cancellation argument in their declared signatures [processor],
[image], [video]. Cleanup on exceptions, decoder handle closure, allocator
retention, cache reuse, concurrency and secure erasure are unknown. Host-owned
model/processor must remain loaded; invocation media/intermediates and
publication cleanup remain DAR responsibilities under the
[approved plan](../../plan.md#scope-and-ownership).

**Disposition remains unresolved.** Adapter/runtime maintainer owns exact
runtime/dependency selection, per-combination feasibility and processing
configuration reconciliation; host owns loaded-object/decoder provenance,
hardware and license entitlement; DAR/adapter owners must preserve source-part
association and explicitly resolve lossy video timing, media bounds and
cooperative lifecycle limits before design freeze/implementation gates.
Unsupported combinations must be rejected by the eventual contract rather than
silently dropped by generic processor parameters. Carry these blockers into
T1.7; no runtime qualification is implied.

## ADP-M4 runtime diagnostic addendum — 2026-12-01

The initial Transformers `5.26.0.dev0` candidate loaded the pinned VL model and
processor but produced repeated `Red` tokens for a synthetic red image. Under
the same prompt, image, chat-template flags, seed, BF16 weights, sampling
parameters, PyTorch 2.15.0 and MPS device, Transformers `5.23.0` returned the
direct answer `Red`. `5.23.0` is now the active runtime candidate; controlled
A/B outputs are in the [qualification record](../../qualification.md).
Source comparison narrows the likely regression to Transformers 5.26's
generation-cache input rename: the helper passes `cache`, while the shared
checkpoint decoder still consumes `past_key_values`. The qualification record
explains why this diagnosis is not dynamically instrumented on the failing
MPS path. Broader image, video, bounds, and lifecycle cases remain unqualified.

## Sources and documentary validation

All checkpoint links pin `23387beda43c60310348e83e25f78f33c3140d3a`;
all runtime links pin `b14a23de89c5278fa4ae80bc356e6820de3a11e0`.
Checked the card against exact config and processor/model source, including
sampling, shapes, timestamp formatting and rejection branches. Remaining
behavior is explicitly unknown; no execution or tests were performed.

[card]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/README.md
[config]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/config.json
[model]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/modeling_lfm3_vl.py
[text-model]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/modeling_lfm3.py
[configuration]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/configuration_lfm3_vl.py
[text-configuration]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/configuration_lfm3.py
[conv]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/lfm3_conv.py
[processor-config]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/processor_config.json
[processor]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/processing_lfm3_vl.py
[image]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/image_processing_lfm3_vl.py
[video]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/video_processing_lfm3_vl.py
[tokenizer-config]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/tokenizer_config.json
[tokenizer]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/tokenizer.json
[template]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/chat_template.jinja
[license]: https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/23387beda43c60310348e83e25f78f33c3140d3a/LICENSE
[runtime-version]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/__init__.py
[runtime-setup]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/setup.py
[runtime-license]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/LICENSE
[runtime-processing]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/processing_utils.py
[generation]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/generation/utils.py
[stopping]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/generation/stopping_criteria.py
[image-utils]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/image_utils.py
[video-utils]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/video_utils.py
