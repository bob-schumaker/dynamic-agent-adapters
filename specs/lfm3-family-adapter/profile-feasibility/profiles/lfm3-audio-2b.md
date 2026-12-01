<!-- rumdl-disable MD075 -->

# LFM3-Audio-2B — ADP-M1 feasibility evidence

Date: 2026-12-01. Task: T1.3. Scope: read-only documentation/source
inspection and this planning record only. **Disposition: unresolved.**

## Immutable evidence register

All checkpoint links below identify `LiquidAI/LFM3-Audio-2B` at full commit
`2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1`; they do not follow `main`.
The revision was resolved from the official Hub model metadata on 2026-12-01.
No model weights or media were downloaded.

- C: [official checkpoint card](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/README.md).
- M: [executable generation implementation](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/modeling_lfm3_audio.py);
  [model configuration](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/config.json).
- P: [executable processor](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/processing_lfm3_audio.py);
  [processor association/configuration](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/processor_config.json).
- F: [executable audio feature extractor](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/feature_extraction_lfm3_audio.py).
- K: [executable bundled LiquidCodec](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/modeling_liquid_codec.py);
  [bundled codec material configuration](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/audio_tokenizer/config.json);
  [codec configuration implementation](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/configuration_liquid_codec.py).
- L: [checkpoint license](https://huggingface.co/LiquidAI/LFM3-Audio-2B/blob/2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1/LICENSE).
- T: candidate Transformers **5.20.2**, tag `v5.20.2`, peeled commit
  `18329f1065382e54db698e242cf98bd3f3e5a766` (tag object
  `4a982f312f351af3037e6914d5cd1dad6bad0e85`), resolved from the official Git
  repository's tag refs. Immutable sources:
  [packaging](https://github.com/huggingface/transformers/blob/18329f1065382e54db698e242cf98bd3f3e5a766/setup.py),
  [multimodal AutoModel](https://github.com/huggingface/transformers/blob/18329f1065382e54db698e242cf98bd3f3e5a766/src/transformers/models/auto/modeling_auto.py),
  [AutoProcessor](https://github.com/huggingface/transformers/blob/18329f1065382e54db698e242cf98bd3f3e5a766/src/transformers/models/auto/processing_auto.py),
  [processor/chat-template API](https://github.com/huggingface/transformers/blob/18329f1065382e54db698e242cf98bd3f3e5a766/src/transformers/processing_utils.py).

Letters in the tables refer to these exact sources. Source inspection establishes
an interface candidate, not successful execution, compatibility, availability,
qualification, or a dependency lock.

## Runtime, licensing, and host association

| Field | Source-backed evidence / explicit limit |
| --- | --- |
| Exact checkpoint | `LiquidAI/LFM3-Audio-2B@2d6c1f99c129b3ef07a8d168bc0ff08e2bdb93f1`. No alternative checkpoint, quantization, preview, service, or family member substitutes for this identity. C/M/P/K. |
| Candidate runtime | Card requires `transformers>=5.20.2`; **5.20.2** is the concrete source-inspected candidate T. Custom checkpoint code is required by the card's `trust_remote_code=True` example. This is a host material-admission concern, not permission for the adapter to load code. C/T. |
| Other dependencies | C lists `torch`, `accelerate`, `librosa`, `soundfile` alongside Transformers. Exact versions/builds and transitive/native codec requirements are unpinned in C and remain **unknown**; this record selects no new dependency or optional extra. |
| Python | Repository manifest requires `>=3.13,<3.14.1 || >3.14.1,<3.15`. T declares Python `>=3.10.0` and classifiers 3.10–3.14. These overlap nominally; transitive/native dependency compatibility on any selected 3.13/3.14 build is **unknown**, with no install/import evidence. |
| Hardware/platform | Card's Transformers example selects CUDA/BF16 when CUDA is detected, otherwise CPU/float32. T has an OS-independent classifier and torch requirement `>=2.6`. Neither establishes full OS/architecture support, minimum RAM/VRAM, performance, MPS support, or a compatible wheel set for this profile. Those are **unknown**. Other deployment formats listed in C are separate material/runtime candidates, not this binding. |
| Model/codec license | C declares `lfm1.0`; L is **LFM Open License v1.0**. Codec material is bundled in this checkpoint under `audio_tokenizer/`; no independent permissive weight license is inferred. Host acceptance and any applicable license review remain **unverified**. |
| Executable code license | Inspected custom model/processor/feature/codec files carry Apache-2.0 headers; T packaging declares Apache 2.0. Record both the file notices and repository weight license; their differing scopes are not a claim of legal clearance. |
| Runtime/processor association | Host must supply the already-loaded `Lfm3AudioForConditionalGeneration`, matching `Lfm3AudioProcessor`, tokenizer/chat template, feature extractor, and that processor's `audio_tokenizer` (`LiquidCodecModel`) from the same admitted checkpoint revision. P's `from_pretrained(..., audio_tokenizer=None, **kwargs)` permits explicit codec injection; therefore class identity alone does not prove material association. |
| Codec binding | P configuration sets `audio_tokenizer_subfolder="audio_tokenizer"`; loader enforces that bundled subfolder and propagates revision/local-material options. K identifies the exact codec architecture/config, 12 codebooks, 24,000 Hz, 1,920 samples/frame. Host must attest the actual supplied codec's material revision/digest and association, not just a matching sample rate. |
| Host evidence still needed | Actual already-loaded objects, full dependency lock (torch, codec/media libraries and native components), OS/architecture/device/dtype, model/processor/codec material digests, admitted executable-code revision, and host lifetime/provenance assertion are **unknown / blocking**. An asserted association is not cryptographic verification of loaded weights. |

## Public API observed in source

The following are documentary signatures and structural calls, **not executed
instructions or proposed adapter exports**. Full signatures/defaults are in M,
P, K, and T; kwargs below deliberately show only relevant supported fields.

- Host construction shown in C: `AutoModelForMultimodalLM.from_pretrained(model_id,
  dtype=..., device_map=..., trust_remote_code=True)` and
  `AutoProcessor.from_pretrained(model_id, trust_remote_code=True)`; the examples
  omit immutable revision arguments. The host must resolve/admit pinned local
  materials before any future binding; the adapter must not copy those loaders.
- P: `Lfm3AudioProcessor.__call__(self, text=None, audio: AudioInput | None = None,
  audio_out: AudioInput | None = None, **kwargs)`.
- T: `apply_chat_template(self, conversation, chat_template=None, tools=None,
  documents=None, add_generation_prompt=False, continue_final_message=False,
  return_assistant_tokens_mask=False, tokenize=False, return_tensors=None,
  return_dict=False, load_audio_from_video=False, processor_kwargs=None, **kwargs)`.
  C uses tokenization with `return_dict=True, return_tensors="pt"`.
- M: `generate(self, input_ids: torch.LongTensor, input_features=None,
  feature_attention_mask=None, audio_out_codes=None, generation_config=None,
  generation_mode=None, audio_temperature=None, audio_top_k=None,
  audio_repetition_penalty=None, audio_repetition_window=None,
  text_repetition_window=None, suppress_mixed=False, suppress_audio_out=False,
  return_audio_eos=False, streamer=None, audio_streamer=None,
  past_key_values=None, **kwargs) -> Lfm3AudioGenerateOutput | torch.LongTensor`.
  Requesting `return_dict_in_generate=True` preserves audio and length fields;
  plain-token return alone is insufficient for standalone audio extraction.
- K: `decode(self, audio_codes: torch.LongTensor,
  streaming_cache: LiquidCodecStreamingCache | None = None, finalize: bool = True,
  *, return_dict: bool | None = None) -> LiquidCodecDecoderOutput`.

<!-- rumdl-disable MD075 -->

## Audio representation and final outputs

| Field / mode | Evidence and bounds |
| --- | --- |
| Audio input | One mono float waveform `(samples,)`, or a list of mono clips; feature extractor requires 16,000 Hz when supplied and rejects a mismatched rate. A 2-D input may mean a batch, so it must not be treated as proof of stereo support. Processor feature extraction is not resampling. F/P. |
| Input tensor shape | `input_ids`: `(batch, sequence_length)`, left-padded prompts for generation; output `sequences` has `(batch, returned_sequence_length)` and per-row `sequence_lengths`/`audio_lengths` have `(batch,)`. Audio features: `(num_clips, 128, num_frames)`; mask `(num_clips, num_frames)`. Clips must match prompt placeholders; empty clip lists and mismatched placeholders are rejected. M/P/F. |
| File formats | Card demonstrates WAV input and WAV publication via external `soundfile`; it does not establish a complete supported container/codec/subtype list, maximum byte size, or precise PCM bit depth. Those remain **unknown**. The DAR publication encoding remains a future design/validation choice, not implicitly WAV or raw codec tokens. C/K. |
| LiquidCodec | Bundled `LiquidCodecModel`; finite-scalar-quantized codes with `n_q=12`, `fsq_levels=[8,7,6,6]`. `audio_codes` shape `(batch,12,frames)`, padded with `-1`; slice each row to `audio_lengths` before decoding. Default `return_audio_eos=False` omits terminating frames; decoder rejects invalid code values. M/K. |
| Decoded standalone audio | `audio_values`: float32 `(batch,samples)` at 24,000 Hz, one mono waveform per row; each generated frame yields 1,920 samples (80 ms; 12.5 frames/s). This tensor has no file/container header. Card passes a selected waveform to `soundfile.write` at 24,000 Hz. K/C. |
| Final text only | Source offers `generation_mode="text"`; C uses `suppress_mixed=True, suppress_audio_out=True` for text-only examples. Decode generated sequence suffix with special tokens skipped; use `sequence_lengths[row]` to omit padded suffix. M/C. |
| Final audio only | Source offers `generation_mode="audio"`; C demonstrates a TTS prompt with assistant `<|audio_start|>` prefill. Decode complete length-trimmed code sequence after `generate` returns. M/C/K. |
| Final text plus audio | Source offers `generation_mode="interleaved"`; internally schedules text/audio blocks. C also demonstrates taking final text and complete `audio_codes`/`audio_lengths` from one completed call, then decoding the complete waveform. Final paired artifacts therefore have a source-backed candidate path without a streaming consumer; preserving interleaving/alignment events is deferred and is not claimed. M/C/K. |
| Per-mode token/duration limits | C advertises 32K total input+output context. M stops at completion tokens or `max_new_tokens` slots, with one speech frame counting as one slot. Text-only, audio-only and combined modes share that slot budget; it is not an independently documented maximum audio duration. Card's 256-token TTS and 1,024-token transcription/chat settings are examples, not universal maxima. Hard per-clip seconds/bytes, waveform amplitude bound, minimum usable duration, output sample cap and safe batch size are **unknown**. Larger config position limits do not override the card's advertised context. |

## Lifecycle, cancellation, and cleanup

M explicitly rejects non-`None` custom `stopping_criteria` and lists `max_time`
as an unsupported generation-configuration field (non-inert values are
rejected). It also rejects `synced_gpus=True`. Thus the usual Transformers
stopping hook or `max_time` must not be assumed usable for DAR deadlines.
`max_new_tokens` bounds generated slots; it is not a wall-clock cancellation
mechanism. Safe in-flight interruption, bounded preprocessing/codec latency,
cooperative cancellation, and guaranteed deadline responsiveness are
**unknown / blocking** for the host/runtime owner and DAR lifecycle owner.

The source `generate` wrapper ends supplied text/audio streamers on success
and attempts to end every streamer after a `BaseException`; that is a source
fact, not proof of model interruption or comprehensive resource cleanup.
No documented per-invocation close/unload, guaranteed cache/GPU-memory erasure,
partial-file rollback, or cleanup latency contract was established. Complete
outputs can use no streamer and no external `past_key_values`; actual retention
and concurrency behavior remain **unknown**. Host owns model/processor/codec
lifetimes. DAR owns invocation media and failed/partial publication cleanup;
this record creates no substitute lifecycle or deadline mechanism.

## Input combinations and operation

This row is **generation**, not a typed-decision or tool-execution binding.

| Combination | Exact-profile evidence / disposition |
| --- | --- |
| Text | C provides TTS from user text and text-driven voice chat; M accepts token prompts. Candidate text/audio output selection described below. |
| Audio | C provides ASR and spoken conversation using audio parts. Chat template still supplies system/role text; feature-only processor calls are not standalone model generation. |
| Text + audio | P accepts text and audio together with matching placeholders and clip counts; C supplies text/system instructions around audio input. Mixed user text/audio ordering is structurally represented by P, but unrestricted multi-clip/conversation sizes are unknown. |
| Image or video, with any other input | No image/video parameters in this processor's public call and no evidence of an image/video encoder in this exact profile. Outside this profile's declared scope; do not borrow VL/Omni capabilities. |

The card's tool-call strings and structured text examples do not establish DAR
typed decisions or authorize executing tools. Unsupported/unverified input
combinations must be rejected by a future declared capability policy; this
record does not assert every output mode works with every prompt combination.

## Feasibility disposition and documentary validation

**Unresolved, with a source-backed local Transformers candidate.** Exact model,
processor and bundled codec identities and final extraction surfaces are
available as pinned source evidence. Standalone final text, audio and paired
text/audio do not appear to require a streaming client. This is not a runtime
availability or qualification claim.

Blocking evidence owners:

- Host/runtime owner: reproducible native dependency lock on admitted Python,
  platform/device, executable-code and codec provenance, concrete memory limits,
  admitted audio formats, and actual preloaded-object association.
- DAR lifecycle owner with host/runtime owner: deadline/cancellation strategy
  compatible with a generator rejecting both `stopping_criteria` and `max_time`,
  and guaranteed invocation/partial-publication cleanup.
- Adapter maintainer after those resolutions: explicit supported combination,
  output mode, size/sample/context limits and final encoding mapping.

Documentary check completed 2026-12-01: compared the exact card, source APIs,
processor/codec configuration and generation return/termination paths;
checked runtime 5.20.2 packaging and public processor surface. No installation,
imports of optional runtimes, model/processor execution, inference, tests,
qualification, code changes, or release/availability claims were performed.
