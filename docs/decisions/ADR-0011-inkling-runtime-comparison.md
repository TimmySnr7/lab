# ADR-0011 - Inkling 2 Mini extension: one GGUF file on llama.cpp and on Strata

Status: accepted (2026-12-09), part of the extension freeze `exp001-freeze-inkling-1`; the Strata output format is
amended by [ADR-0013](ADR-0013-strata-json-mode.md)

## Context

Inkling 2 Mini (Thinking Machines, Apache-2.0) is a larger mixture-of-experts vision-language model than the
first EXP-001 batch. The smallest Unsloth quantisation, `UD-IQ1_S`, is a 7.8 GB GGUF file: it does not fit in the
6 GB of the reference laptop's GPU. Two local runtimes can serve it there:

- **llama.cpp.** No official release loads Inkling 2 Mini GGUF files: b12686 (the EXP-001 pin) and b13019 both
  stop with `check_tensor_dims: tensor 'blk.24.attn_q.weight' not found`; upstream support is an open pull
  request. Unsloth publishes prebuilds of upstream releases merged with a listed set of patches, including the
  Inkling 2 architecture and CUDA kernels for mixture-of-experts layers (`unslothai/llama.cpp`, release
  `b13019-mix-d3b4684`).
- **Strata** (MIT, `Niko1221/Strata`), an inference runtime with its own engine for Inkling 2 Mini, which also
  loads the same GGUF file.

The extension measures Inkling 2 Mini on the published LabSynth v1 reference split with the EXP-001 prompt,
output contract and scorer, and asks a second question: with the same file, how much do the runtimes differ?

## Decision

- **One file, two runtimes.** Both runtimes load `Inkling-2-Mini-UD-IQ1_S.gguf` from the pinned Hugging Face
  revision (sha256 verified before each run). The weights file, prompt, schema and scorer are shared; the runtime
  brings its own output control, vision reader, image budget and memory placement (see below), so a difference
  between the paired configurations is a difference between the two set-ups, not of the runtime code alone.
- **Pipelines.** A (PNG and scan) and B-textlayer (PDF), on each runtime: four configurations in
  `experiments/EXP-001/configs/inkling/official-plan.json`. B-OCR is not part of this extension.
- **llama.cpp runtime.** Unsloth prebuild `b13019-mix-d3b4684` (CUDA 13, sm 75-89) with the official b13019
  CUDA 13.5 runtime archive, both pinned by sha256 and verified file by file like the original runtime
  (`runtime-llamacpp-unsloth-b13019-mix-d3b4684.json`). `omai fetch-runtime` accepts an explicit GitHub
  release URL per asset for this case.
- **Strata runtime.** Strata 0.2.29 (terminal build 0.1.77, Inkling engine 0.1.73, CUDA 13), installed with
  its own installer. The runner checks the terminal version and commit and re-hashes every engine file before
  each run, starts one launch itself (loopback, one slot, no drafter, no tuning), and stops it afterwards
  (`runtime-strata-0.2.29-win-cuda13.json`, `src/omai/runtime/strata.py`). Settings: KV cache fp16 (Strata's
  default is 8-bit), the lane of non-resident experts fixed to the CPU (`STRATA_INK_EXACT=0`; otherwise Strata
  picks it at start with a load-dependent probe), on-disk conversation cache off.
- **Memory placement.** Neither runtime holds the model in VRAM. llama.cpp runs with `--fit on` and no `-ngl`,
  so it keeps on the GPU what fits and the rest in system RAM; Strata places experts itself. This deviates
  from ADR-0004 (`--fit off`, all layers on the GPU) on purpose: the cost of running a model larger than the
  GPU is part of the result. The placement each runtime chose is recorded per run.
- **Reasoning off on both**, as for the first batch. The model card states that the minimum reasoning effort
  does not fully disable reasoning, so this is a use outside the documented one. llama.cpp: `--reasoning off`,
  `reasoning_effort` none in the chat template, and an assistant prefill of one space that opens the reply in
  the answer block. Strata: `reasoning_effort` none, Strata's level 0, which skips the thinking turn. Every
  response records `reasoning_content`; the dev smoke must show it empty before the freeze.
- **Output format.** llama.cpp decodes under a grammar constrained to the same JSON schema as every LLM
  configuration of the first batch, so its rows compare with the published table. The first batch delivers the
  schema as `response_format`; that is impossible here. In this build, a request with `response_format` makes the
  server build an Inkling-specific grammar, `root ::= (<[200001]> thinking)* <[200001]> <[200004]> response-format
  <[200010]>` (optional thinking turns, then the answer opener `<|message_model|><|content_text|>`, the JSON and
  `<|end_message|>`). The assistant prefill (one space) that turns reasoning off is fed into that grammar, and the
  sampler fails at initialisation ("Unexpected empty grammar stack after accepting piece"). Without the prefill
  (empty prefill, no prefill, or `enable_thinking` false) the model still writes a thinking turn, so reasoning
  cannot be turned off another way. The llama.cpp configurations therefore use the run-config mode
  `structured_output: gbnf_constrained` and a run-config field `grammar` naming the versioned grammar file
  `experiments/EXP-001/configs/inkling/extraction-1-inkling-answer.gbnf`. Every rule except `root` is the grammar
  llama.cpp itself generates for the extraction-1 schema (copied from its server log); `root` becomes
  `root ::= response-format <[200010]>` and the two thinking rules are dropped. The request sends the grammar in
  the llama.cpp `grammar` field instead of `response_format`. Decoding stays constrained to the same schema; the
  differences from the published constrained rows are the delivery path and the root. A probe showed no
  reasoning, valid JSON, and content that begins with one space (JSON parsers accept it). Strata cannot constrain
  decoding: its structured output adds the schema to the prompt and validates the answer on the server (`prompt_and_validate`), returning
  re-serialised JSON or an error, which would hide the model's raw text. The Strata configurations therefore do
  not send `response_format`; the runner adds the same schema directive Strata would add as a system message
  (`structured_output: schema_in_prompt`) and keeps the raw text. A Strata answer that is not valid JSON counts
  as a failed job, as everywhere in EXP-001.
- **Image tokens.** llama.cpp keeps the first batch's cap of 1,120 image tokens. Strata's picture reader cannot be
  given more than 1,024; the effective number is in each response's prompt token usage.
- **Timeout** 1,800 s per request for all four configurations (900 s in the first batch): the slower runtime
  must not turn long answers into failures.
- **Freeze.** Configurations, the grammar file, model and runtime configs are committed and tagged `exp001-freeze-inkling-1`
  before any holdout run; each configuration runs once on the holdout under that tag. The holdout ground truth
  was published with the first batch's results: these runs are a retrospective reference set, not a blind
  holdout. Nothing in the configurations is tuned on it; the settings above are fixed on the dev split.

## Alternatives

- **Build llama.cpp from the open upstream pull request.** Rejected: an unpublished local build is harder to
  reproduce than a pinned public prebuild, and the prebuild also carries the patches users get in practice.
- **Strata's own quantisation of Inkling 2 Mini.** Rejected for this comparison: a second variable (weights)
  next to the runtime. It can be a later configuration.
- **Reasoning on for every model.** Rejected here: the first batch ran with reasoning off, and reasoning roughly
  triples the generated tokens. A reasoning study across all models is a separate experiment.
- **Strata's structured output as shipped.** Rejected: it returns re-serialised JSON, not the model's raw text,
  which conflicts with the raw-output rule (AGENTS.md hard rules 5 and 6).
- **`response_format` on llama.cpp, as in the first batch.** Rejected: impossible with reasoning off in this
  build (see Output format). Reasoning on would change the comparison with the first batch and with Strata.
- **A prompt-only llama.cpp configuration** (no constrained decoding) to match Strata exactly. Not run in this
  extension: it would no longer compare with the published llama.cpp rows. Constrained versus prompt-only can
  be a separate configuration.

## Consequences

- Results of this extension are reported under their own freeze, with the first batch's rows shown as a
  separate cross-freeze comparison (different runtime build, memory placement and image budget).
- The runtime differences that remain inside the pair are declared, not hidden: schema delivery (constrained
  decoding from a grammar file versus a prompt directive), the vision encoder (F16 projector on the CPU versus Strata's BF16 reader
  on the CPU), the image token budget, and the way reasoning is switched off.
- `omai run` gained: a run-config `official_plan` (an extension batch names its own plan), a runtime `runtime_engine`
  (`llama.cpp` or `strata`), a model-config `request` block (`assistant_prefill`, `extra_body`), and a run-config
  `structured_output` mode (`gbnf_constrained` is new) with a `grammar` field. A config names a grammar file if
  and only if its mode is `gbnf_constrained`; Strata configs reject both constrained modes. The grammar file is
  a freeze-defining file, so the tag must cover it. `run.json` records `decoding.structured_output`,
  `decoding.json_schema_constrained` (true), `decoding.grammar_file` and `decoding.grammar_sha256`. Existing
  configurations are unchanged: their defaults reproduce the earlier behaviour and server arguments.

## Amendment (2026-12-10)

The Strata page-image holdout run under `exp001-freeze-inkling-1` failed at start: all 64 requests returned
HTTP 400 ("this Inkling-2-Mini engine does not read images yet"). Strata 0.2.29 probes the engine with
`strata-inkling.exe --info <model> --vision <shard>` under a 30 s timeout and, when the probe returns nothing,
drops `--vision` silently. Free RAM at that start was 3.6 GB (4.5 GB at the dev smoke). The probe timeout is the
likely cause, inferred from Strata's code and the free RAM; Strata does not log the probe's result. `/v1/status`
reported `"vision": {"enabled": false, "available": false}`, which the runner did not check.

Decisions:
- A Strata start that needs page images must end with `/v1/status` reporting the picture reader active.
  Otherwise the runner stops Strata, waits 30 s and launches again, at most 3 launch attempts, and raises before
  any request if the reader is still inactive. Text pipelines are unchanged. `run.json` records every attempt.
- The Strata page-image configuration is rerun under its own plan
  (`configs/inkling/official-plan-rerun-1.json`, batch `inkling-extension-rerun-1`) and a new freeze tag,
  `exp001-freeze-inkling-2`. The failed first attempt keeps its reservation and is listed in the all-configurations report; its run directory is not published.
- The start gate also requires `loaded` in `/v1/status`. The runner waits for the previous start to be gone
  before relaunching, records failed starts as attempts, and records the time to validated readiness
  (`strata_time_to_validated_ready_s`, including failed attempts and waits) next to the accepted attempt's
  `load_time_s`.
- Limitation, not changed: the official plan matches configurations by id; the run config path and any
  runtime-config override are recorded in `run.json`.

## Amendment (2026-12-10, ADR-0013)

The output-format decision for Strata (`schema_in_prompt`) and the rerun plan under `exp001-freeze-inkling-2` are superseded by [ADR-0013](ADR-0013-strata-json-mode.md). The Strata configurations now run with Strata's JSON mode (`structured_output: runtime_json_schema`) under `experiments/EXP-001/configs/official-plan-strata-json-1.json`; the reported Strata runs are B-textlayer under `exp001-freeze-strata-json-2` and the page-image configuration under `exp001-freeze-strata-json-3`. The prompt-only Strata holdout runs are not part of the results.
