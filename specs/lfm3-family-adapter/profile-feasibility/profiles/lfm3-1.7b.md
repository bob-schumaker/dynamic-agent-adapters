# LFM3-1.7B feasibility evidence — T1.1

Discovery date: 2026-12-01. Documentary inspection only. **Disposition:
unresolved**, with a source-backed local Transformers candidate. This is neither
an availability declaration nor runtime qualification. No optional runtime was
installed/imported, no processor/model code was executed, and no weights were
downloaded or inference/tests run.

## Immutable materials and runtime candidate

| Field | Evidence |
| --- | --- |
| Exact checkpoint | `LiquidAI/LFM3-1.7B` at `1da06bec6a819da10b54c67e5c90972b46d81871`; [card][card], [config][config]. This is the BF16 checkpoint, not a GGUF, MLX, FP8 or NVFP4 derivative. |
| Executable checkpoint source | [modeling_lfm3.py][model], [configuration_lfm3.py][configuration], [lfm3_conv.py][conv], all at that checkpoint revision. `auto_map` associates `AutoModelForCausalLM` with `modeling_lfm3.Lfm3ForCausalLM` [config]. |
| Tokenizer / processor | [tokenizer_config.json][tokenizer-config] identifies `TokenizersBackend`; [tokenizer.json][tokenizer] and [chat_template.jinja][template] belong to the same checkpoint revision. No image processor or audio codec is required by this text candidate [config], [model]. |
| Candidate runtime | Official Hugging Face Transformers source at `b14a23de89c5278fa4ae80bc356e6820de3a11e0`, declaring `5.26.0.dev0` in [package source][runtime-version]. This exact development snapshot is a candidate for inspection, not a selected/qualified dependency. The checkpoint config records `transformers_version=5.12.1`, which is serialization metadata rather than a proved minimum or compatibility guarantee [config]. |
| Model / material license | [LFM Open License v1.0][license]. Section 5 restricts commercial use above its revenue threshold; host license acceptance/entitlement is unknown and must be resolved by the host/license owner. |
| Executable code license | Checkpoint Python model/config/kernel files carry Apache-2.0 headers [model], [configuration], [conv]. Transformers is [Apache-2.0][runtime-license]. Tokenizer/material use remains subject to applicable checkpoint terms; this record does not replace license review. |

## Caller-loaded API and association

The card demonstrates a text-generation pipeline with `trust_remote_code=True`.
The proposed caller-loaded route uses the already-created `Lfm3ForCausalLM`
and associated tokenizer directly: format with
`tokenizer.apply_chat_template(conversation, add_generation_prompt=True,
tokenize=True, return_dict=True, return_tensors="pt")`, call
`model.generate(**inputs, max_new_tokens=<admitted bound>, ...)`, then decode
only generated token IDs with `tokenizer.batch_decode(...,
skip_special_tokens=True)`. These are structural API examples, not executed
commands or an instruction to load materials [card, model, tokenization,
generation].

Relevant public signatures in the pinned sources are:

- `PreTrainedTokenizerBase.apply_chat_template(self, conversation, tools=None,
  documents=None, chat_template=None, add_generation_prompt=False,
  continue_final_message=False, tokenize=True, sanitize_control_tokens=False,
  padding=False, truncation=False, max_length=None, return_tensors=None,
  return_dict=True, return_assistant_tokens_mask=False, tokenizer_kwargs=None,
  **kwargs)` [tokenization].
- `GenerationMixin.generate(self, inputs=None, generation_config=None,
  logits_processor=None, stopping_criteria=None, prefix_allowed_tokens_fn=None,
  synced_gpus=None, assistant_model=None, streamer=None,
  negative_prompt_ids=None, negative_prompt_attention_mask=None,
  custom_generate=None, **kwargs) -> GenerateOutput | torch.LongTensor`
  [generation].
- Checkpoint `Lfm3ForCausalLM.forward(self, input_ids=None,
  attention_mask=None, position_ids=None, past_key_values=None,
  inputs_embeds=None, labels=None, use_cache=None, logits_to_keep=0,
  **kwargs) -> CausalLMOutputWithPast` [model].

The host must supply the exact model/tokenizer pair, checkpoint and executable
code revisions, runtime revision/version, dtype/device configuration and
admission assertion. Those assertions and actual loaded-object association are
**unknown**; a config or object class name cannot prove loaded weight identity.
The adapter must not perform the card's remote-code loading, download, or model
creation. Host owns object lifetime; DAR retains material admission and limits.
This ownership rule comes from the [approved plan](../../plan.md#scope-and-ownership),
not a runtime guarantee.

## Operations, shapes and limits

| Item | Source-backed fact or explicit unknown |
| --- | --- |
| Operation / combination | Text → final text. Chat input is a list of role/content mappings; the card demonstrates string content [card], [template]. Images, video and audio are outside this exact text checkpoint's declared modalities; runtime rejection behavior for such values is not established [card], [config]. Tool-call text in a template does not authorize adapter tool execution. |
| Input tensors | Token IDs and attention mask are batch/sequence tensors; checkpoint forward exposes `input_ids`, `attention_mask`, optional positions, cache or embeddings [model]. Exact tokenization and special-token placement are controlled by the pinned tokenizer/template, not a family-wide assumption [template], [tokenizer-config]. |
| Output | Default `generate` returns token IDs; optional generation settings can return structured generation objects [generation]. Decode a continuation into text. No typed decision, media output or tool-execution result is established. Reasoning markup can appear in generated text; the card says disabling thinking is inconsistent [card]. |
| Context | Card: 256K total input+output tokens; exact `max_position_embeddings=262144`, vocabulary 128000 [card], [config]. This is model metadata, not evidence that every hardware/runtime configuration accepts that length. The tokenizer's huge `model_max_length` sentinel is not a usable admission limit [tokenizer-config]. |
| Bounds unknown | Qualified input length, output budget, batch/concurrency limits, empty-input behavior, memory at full context and latency are unknown. `max_new_tokens=2048` in the card is an example, not a checkpoint hard ceiling [card]. |

## Environment, lifecycle and blockers

- Runtime packaging declares Python `>=3.11.0` and classifiers through 3.14;
  inspected dependency bounds include PyTorch `>=2.6`, tokenizers
  `>=0.23.1,<0.24.0`, and Accelerate `>=1.1.0` [runtime-setup]. The repository
  requires Python 3.13/3.14 except 3.14.1
  ([manifest](../../../../pyproject.toml)). Exact compatible dependency pins,
  wheels, OS/architecture and Python 3.13/3.14 behavior are **unknown**.
- The card associates BF16 with GPU inference. Its approximately 1 GB claim is
  for 4-bit precision and cannot establish memory needs of this BF16 artifact
  [card]. CPU/MPS/CUDA correctness, minimum RAM/VRAM and GPU architecture are
  unqualified. The optional convolution fast path requires CUDA, matching
  float16/bfloat16/float32 dtypes, disabled gradients and usable Triton gather;
  source comments identify Triton >=3.3 for that kernel [conv]. This does not
  prove an installed kernel or fallback works on the host.
- `generate` accepts `stopping_criteria`; `max_time` constructs
  `MaxTimeCriteria`, whose callback compares wall-clock elapsed time
  [generation], [stopping]. This is cooperative generation-loop observation,
  not a hard deadline or cancellation of an in-flight forward/kernel. A DAR
  cancellation token is not a public argument here. Preprocessing, prefill,
  GPU synchronization, exceptions and worst-case cancellation latency remain
  **unknown** and require DAR/host lifecycle design.
- Source exposes cache state and can mutate supplied cache [model]. Cleanup,
  failure-atomicity, allocator retention, secure erasure, concurrent object use
  and prompt isolation are not promised by these sources. Per-call references
  and intermediate media/state must be cleaned through DAR; caller-owned
  model/tokenizer must remain loaded under host ownership [approved
  plan](../../plan.md#scope-and-ownership).

**Blocking disposition:** adapter/runtime maintainer must select and reconcile
an immutable runtime plus full dependency/platform configuration with this
checkpoint's custom code. Host must attest model/tokenizer identity and license
entitlement. DAR/host owners must resolve cooperative stop, cache isolation and
cleanup boundaries. Static evidence supports a candidate invocation route;
none of these unresolved items is a qualification result. T1.7 should carry
this row forward as unresolved; later runtime work needs separate approval.

## ADP-M4 runtime diagnostic addendum — 2026-12-01

The initial Transformers `5.26.0.dev0` candidate loaded the exact model but
failed an MPS text-generation probe. With identical prompt, chat-template
flags, seed, BF16 weights, sampling parameters, PyTorch 2.15.0 and MPS device,
`5.26.0.dev0` generated incoherent text while Transformers `5.23.0` returned
`OK` for the direct-answer prompt. `5.23.0` is the active runtime candidate;
the reproducible A/B output is in the [qualification record](../../qualification.md).
Source comparison narrows the likely regression to Transformers 5.26's
generation-cache input rename: its generation helper passes `cache`, while
this checkpoint's forward signature still consumes `past_key_values`. The
qualification record explains the evidence and why this remains a source-level
diagnosis rather than a dynamically instrumented failing MPS call. This smoke
case does not qualify the complete semantic, limits, or lifecycle requirements.

## ADP-M4 template-flag diagnostic — 2026-12-02

The exact local 1.7B checkpoint was rechecked on Torch `2.15.0`, Transformers
`5.23.0`, MPS/BF16. With the adapter-default `enable_thinking=False`, the
number-only `19 + 23` prompt returns `19 + 23 = 42`, a blank line, and a second
`42` in 10 tokens. Enabling thinking with the same prompt and a temporary
96-token cap returns a reasoning preamble followed by `</think>42` in 62
tokens; the same mode is incomplete at the default 24-token cap. This confirms
that the checkpoint card's warning about disabling thinking has behavioral
consequence, but changing the flag alone does not preserve the requested
plain-text answer or current bounds. The adapter therefore keeps its
existing mapping pending an explicit output policy and broader semantic
qualification. Exact commands and the matching VL flag probe are recorded in
the [qualification record](../../qualification.md#lfm3-thinking-template-flag-a-b-diagnostic--2026-12-02).
The checkpoint's Math & STEM sampling preset (`temperature=1.0`,
`top_p=0.95`, `top_k=20`) returned the same duplicate answer with thinking
disabled. With thinking enabled, it reached the correct final answer after 53
tokens, again following a reasoning preamble and `</think>` delimiter; the
default 24-token cap is insufficient. This diagnostic does not qualify model
accuracy or justify special answer extraction in the adapter.

## Sources

All checkpoint links below pin `1da06bec6a819da10b54c67e5c90972b46d81871`;
all Transformers links pin `b14a23de89c5278fa4ae80bc356e6820de3a11e0`.
The initial feasibility review checked the card, configs, template, executable
source, and runtime signatures against these links; runtime qualification was
deferred to ADP-M4 and is recorded in the later diagnostic addenda and
`qualification.md`.

[card]: https://huggingface.co/LiquidAI/LFM3-1.7B/blob/1da06bec6a819da10b54c67e5c90972b46d81871/README.md
[config]: https://huggingface.co/LiquidAI/LFM3-1.7B/blob/1da06bec6a819da10b54c67e5c90972b46d81871/config.json
[configuration]: https://huggingface.co/LiquidAI/LFM3-1.7B/blob/1da06bec6a819da10b54c67e5c90972b46d81871/configuration_lfm3.py
[model]: https://huggingface.co/LiquidAI/LFM3-1.7B/blob/1da06bec6a819da10b54c67e5c90972b46d81871/modeling_lfm3.py
[conv]: https://huggingface.co/LiquidAI/LFM3-1.7B/blob/1da06bec6a819da10b54c67e5c90972b46d81871/lfm3_conv.py
[tokenizer-config]: https://huggingface.co/LiquidAI/LFM3-1.7B/blob/1da06bec6a819da10b54c67e5c90972b46d81871/tokenizer_config.json
[tokenizer]: https://huggingface.co/LiquidAI/LFM3-1.7B/blob/1da06bec6a819da10b54c67e5c90972b46d81871/tokenizer.json
[template]: https://huggingface.co/LiquidAI/LFM3-1.7B/blob/1da06bec6a819da10b54c67e5c90972b46d81871/chat_template.jinja
[license]: https://huggingface.co/LiquidAI/LFM3-1.7B/blob/1da06bec6a819da10b54c67e5c90972b46d81871/LICENSE
[runtime-version]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/__init__.py
[runtime-setup]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/setup.py
[runtime-license]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/LICENSE
[generation]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/generation/utils.py
[stopping]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/generation/stopping_criteria.py
[tokenization]: https://github.com/huggingface/transformers/blob/b14a23de89c5278fa4ae80bc356e6820de3a11e0/src/transformers/tokenization_utils_base.py
