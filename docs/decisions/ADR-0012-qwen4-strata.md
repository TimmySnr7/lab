# ADR-0012 - Qwen4-35B-A3B extension: Strata Compact build, text layer only

Status: accepted (2026-12-10), first frozen under `exp001-freeze-qwen4-1`; the output format is amended by
[ADR-0013](ADR-0013-strata-json-mode.md) and the reported run is under `exp001-freeze-strata-json-3`

## Context

Qwen4-35B-A3B (Qwen, Apache-2.0) is a mixture-of-experts model larger than the first EXP-001 batch. It cannot
be loaded by llama.cpp here, so there is no llama.cpp counterpart. Strata (MIT, `Niko1221/Strata`) serves it
from its own quantised format: the `Compact` build in the Hugging Face repository
`strata-engine/Qwen4-35B-A3B-Strata` (Apache-2.0), pinned at revision
`be0314cb8e869650794a139c336a62af475ec561`. The engine for this model (component `q4_lite`, version 0.1.77) reads
text only, so it cannot be given page images.

The extension measures the model on the published LabSynth v1 reference split with the EXP-001 prompt, output
contract and scorer, under the same protocol as the Strata side of [ADR-0011](ADR-0011-inkling-runtime-comparison.md).

## Decision

- **One pipeline.** B-textlayer (PDF text layer) only: one configuration in
  `experiments/EXP-001/configs/qwen4/official-plan.json`. Pipeline A is refused by the runner for a model whose
  config declares `"vision": false`. B-OCR is not part of this extension.
- **Model files.** `Qwen4-35B-A3B-Compact.strata` and the PLE n-gram table `Qwen4-35B-A3B-PLE-Q4.gguf` (loaded
  by the engine with `--ple-gguf`) live in Strata's data folder, where `strata launch` downloads them (here fetched from the
  repository revision above and checked against Strata's own pinned sha256), not in the Hugging Face cache. The model config gives their paths relative to the Strata install folder, with sha256 and
  size; the runner checks both before each run and counts both in the disk measurement.
- **Strata runtime.** Strata 0.2.29, terminal build 0.1.77 (the terminal of ADR-0011) with engine component
  `q4_lite` 0.1.77 (CUDA 13), pinned in `runtime-strata-0.2.29-q4lite-0.1.77-win-cuda13.json`. The runner checks
  the terminal version and commit and re-hashes every engine file before each run, starts one launch itself
  (loopback, one slot), and stops it afterwards.
- **Launch.** Strata's own run config for the official build (`--model Compact`) instead of `--model-path`;
  context 16,384, KV cache fp16 (Strata's default is 8-bit), vision off, multi-token prediction off
  (`--mtp off`), drafting off, no tuning, on-disk conversation cache off (`conversation_cache_gb=0`). The
  Inkling-specific settings of ADR-0011 do not apply.
- **Reasoning off.** The request sends `reasoning_effort` none. A probe returned an empty `reasoning_content`
  and zero reasoning tokens; the dev smoke must show the same before the freeze.
- **Output format, decoding, timeout.** As the Strata side of ADR-0011: the schema is delivered in the prompt
  (`schema_in_prompt`; Strata cannot constrain decoding and its structured output would re-serialise the
  answer), greedy decoding, seed 42, 6,144 output tokens, 1,800 s per request. An answer that is not valid JSON
  is a failed job.
- **Freeze.** Configurations, model and runtime configs are committed and tagged `exp001-freeze-qwen4-1` before
  the holdout run. The holdout ground truth was published with the first batch's results: this run is a
  retrospective reference set, not a blind holdout. Nothing is tuned on it.

## Declared limitations

- **The machine is below the stated requirement.** Strata's setup warns that this machine (6 GB VRAM, 16 GB
  RAM) is below what Compact needs (about 24 GB). Results describe this model on this machine; they do not
  describe the model on hardware that meets the requirement.
- **Expert placement depends on free RAM at start.** The engine log of the probe start recorded: "pinning 7508
  MiB of RAM failed for the RAM tier: the RAM tier shrinks to 6256 MiB and the coldest experts stay on the
  drive"; 40.6 % of experts stayed in the model file and were read from disk on that start. Speed therefore
  depends on the free memory at start. The engine log of each run is kept in the run directory and is the
  record. Nothing is tuned to this.
- **Not paired with another runtime.** There is no second runtime for this model, so differences from other
  rows combine model, quantisation and runtime. Rows are compared as a separate cross-freeze comparison, on
  like input profiles (text layer).

## Alternatives

- **llama.cpp.** Not possible: the model is not loadable there.
- **Pipeline A through another reader.** Not possible with this engine, which cannot read images.
- **Reasoning on.** Rejected, as in ADR-0011: the first batch ran with reasoning off and a reasoning study is a
  separate experiment.
- **`--model-path` with the `.strata` file.** Rejected: Strata's own run config for the official build
  (`--model Compact`) carries the settings the build was made for.

## Consequences

- `StrataConfig` gained an optional `model_name` (launch with `--model NAME`) and `extra_launch_args`. A model
  config may give weights a `strata_path` (relative to the Strata install folder), `strata.extra_files`
  (path, sha256, bytes, each checked and counted in the disk measurement), `strata.model_name` and
  `strata.launch_args`, and may declare `"vision": false`. `omai fetch-model` leaves Strata-installed weights
  alone. Existing configurations are unchanged: their launch arguments are byte-identical.
- No new freeze-defining file type: the run config, model config, runtime config, prompt, plan and manifest
  already cover this configuration.

## Amendment (2026-12-10, ADR-0013)

The output-format decision (`schema_in_prompt`) is superseded by [ADR-0013](ADR-0013-strata-json-mode.md). `B-textlayer-qwen4-35b-a3b-compact-strata` now runs with Strata's JSON mode (`structured_output: runtime_json_schema`) under `experiments/EXP-001/configs/official-plan-strata-json-1.json`; the reported run is under `exp001-freeze-strata-json-3` (the attempt under `exp001-freeze-strata-json-2` was interrupted by an operating-system restart and not scored). The prompt-only holdout run under `exp001-freeze-qwen4-1` is not part of the results.
