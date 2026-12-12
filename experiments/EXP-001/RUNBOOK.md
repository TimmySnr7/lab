# EXP-001 runbook - run everything locally, step by step

All commands run from the repository root, in PowerShell or bash (`uv` commands are identical).
Nothing here calls a remote inference service. Close other GPU applications before steps 4-7.
Approximate times are for the reference laptop (RTX 4050 6 GB).

## 0. Prerequisites
- NVIDIA driver with CUDA 12.x support (`nvidia-smi` works), ~15 GB free disk.
- [uv](https://docs.astral.sh/uv/) installed. Git.
- The default pinned runtime is the Windows x64 CUDA 12.4 build. On Linux, use the supplied
  Linux CUDA 12.8 config and `--runtime-config` override described below; do not edit frozen configs.

## 1. Environment and self-checks (~3 min)
```
uv sync --frozen --extra ocr
uv run pytest
uv run omai synth-verify --config datasets/labsynth/v1/config.json
uv run omai env
```
Expected: all tests pass; `verify: 0 strict mismatches`.

## 2. Runtime and models (~10-30 min, download ~8.5 GB)
```
uv run omai fetch-runtime
uv run omai fetch-model --config experiments/EXP-001/configs/models/gemma4-e2b-it-ud-q4_k_xl.json
uv run omai fetch-model --config experiments/EXP-001/configs/models/qwen3.5-4b-ud-q4_k_xl.json
uv run omai external-gritworks
```
Every file is checked against the sha256 in its config; a mismatch aborts.

On Linux use `uv run omai fetch-runtime --config experiments/EXP-001/configs/runtime-llamacpp-b12686-linux-cuda-12.8-x64.json`
and add `--runtime-config <that file>` to every `omai run`. The official Linux build needs glibc >= 2.38
(Ubuntu 24.04+); on WSL2 use an Ubuntu 24.04 distribution. Verified on WSL2 Ubuntu 22.04: tests, dataset
rebuild (PDF and ground truth byte-identical to Windows; rasters differ, reported as warnings) and runtime
verification; inference there fails on glibc 2.35.

## 3. Development end-to-end check (~4 min on the reference laptop)
```
uv run python experiments/EXP-001/check_dev.py --out <new-directory-outside-git>
```
This runs two dev documents through A and B-textlayer with Qwen, scores them, verifies provenance and
builds `results.json`, `results.csv`, `report.md`, `report.html` and `figure.png`. It is an integration
check only, not an accuracy result. Add `--include-ocr` (and invoke with `uv run --extra ocr python ...`)
to include B-OCR and C on one shared artefact set; use `--models qwen3.5-4b gemma4-e2b` to check both models.

## 4. Development runs - DEV split only (prompt/rule development is allowed here)
| Run | Command | Jobs | Time |
|---|---|---|---|
| A, Gemma 4 E2B | `uv run omai run --config experiments/EXP-001/configs/runs/A-gemma4-e2b.json --split dev` | 32 docs x (png, scan) | ~40 min |
| A, Qwen3.5-4B | `uv run omai run --config experiments/EXP-001/configs/runs/A-qwen3.5-4b.json --split dev` | 64 | ~60 min |
| B-textlayer, Gemma | `uv run omai run --config experiments/EXP-001/configs/runs/B-textlayer-gemma4-e2b.json --split dev` | 32 (pdf) | ~20 min |
| B-textlayer, Qwen | `uv run omai run --config experiments/EXP-001/configs/runs/B-textlayer-qwen3.5-4b.json --split dev` | 32 | ~30 min |
| B-OCR, Gemma | `uv run --extra ocr omai run --config experiments/EXP-001/configs/runs/B-ocr-gemma4-e2b.json --split dev` | 64 (png, scan) | measure in first dev run |
| B-OCR, Qwen | `uv run --extra ocr omai run --config experiments/EXP-001/configs/runs/B-ocr-qwen3.5-4b.json --split dev --ocr-artifacts <completed-B-OCR-run>` | 64 | reuses exact first-arm artefacts |
| C, deterministic | `uv run --extra ocr omai run --config experiments/EXP-001/configs/runs/C-ocr-rules.json --split dev --ocr-artifacts <completed-B-OCR-run>` | 64 | reuses exact B-OCR artefacts; no LLM |

Each run writes `experiments/EXP-001/runs/dev/<run_id>/` (run.json, jobs.json ledger, predictions, server
log, blank control) and scores itself (`scores/`). Development runs are local working data and are not
committed, except the complete dev runs made under the freeze, which feed the dev appendix of the report. Useful options: `--docs C001-L1,X001-L2`,
`--renditions png`, `--limit N`, `--repeats N` (warm repetitions in the same server session).

Latency study (4 dev documents, 3 warm repeats each):
```
uv run omai run --config experiments/EXP-001/configs/runs/A-gemma4-e2b.json --split dev --docs C003-L1,C004-L3,C006-L2,C001-L4 --renditions png --repeats 3
```

## 5. External smoke (GritWorks, reported separately)
```
uv run omai run --config experiments/EXP-001/configs/runs/A-gemma4-e2b.json --dataset ~/.cache/ondevice-med-ai/external/gritworks/omai --split external --renditions png,lowlight
uv run omai run --config experiments/EXP-001/configs/runs/A-qwen3.5-4b.json --dataset ~/.cache/ondevice-med-ai/external/gritworks/omai --split external --renditions png,lowlight
uv run --extra ocr omai run --config experiments/EXP-001/configs/runs/B-ocr-gemma4-e2b.json --dataset ~/.cache/ondevice-med-ai/external/gritworks/omai --split external --renditions png,lowlight
uv run --extra ocr omai run --config experiments/EXP-001/configs/runs/B-ocr-qwen3.5-4b.json --dataset ~/.cache/ondevice-med-ai/external/gritworks/omai --split external --renditions png,lowlight --ocr-artifacts <gritworks-B-OCR-gemma-run-dir>
uv run --extra ocr omai run --config experiments/EXP-001/configs/runs/C-ocr-rules.json --dataset ~/.cache/ondevice-med-ai/external/gritworks/omai --split external --renditions png,lowlight --ocr-artifacts <gritworks-B-OCR-gemma-run-dir>
```
C's labsynth holdout score is an upper bound for unseen layouts (its rules were developed on the labsynth
templates); its GritWorks result is reported next to it.

## 6. Freeze, then official holdout runs (run each configuration once)
Only after reviewing dev results and committing every change:
```
git status                      # must be clean
git tag -a exp001-freeze-1 -m "EXP-001 frozen configuration"
uv run omai run --config experiments/EXP-001/configs/runs/A-gemma4-e2b.json --split holdout --allow-holdout
uv run omai run --config experiments/EXP-001/configs/runs/A-qwen3.5-4b.json --split holdout --allow-holdout
uv run omai run --config experiments/EXP-001/configs/runs/B-textlayer-gemma4-e2b.json --split holdout --allow-holdout
uv run omai run --config experiments/EXP-001/configs/runs/B-textlayer-qwen3.5-4b.json --split holdout --allow-holdout
uv run --extra ocr omai run --config experiments/EXP-001/configs/runs/B-ocr-gemma4-e2b.json --split holdout --allow-holdout
uv run --extra ocr omai run --config experiments/EXP-001/configs/runs/B-ocr-qwen3.5-4b.json --split holdout --allow-holdout --ocr-artifacts <gemma-B-OCR-run-dir>
uv run --extra ocr omai run --config experiments/EXP-001/configs/runs/C-ocr-rules.json --split holdout --allow-holdout --ocr-artifacts <gemma-B-OCR-run-dir>
```
Replace the placeholder with the completed first B-OCR run directory. Verify that every B/C document and
blank-control digest is identical before reporting results.
The runner refuses the holdout split without `--allow-holdout`, with modified tracked files, without an
annotated `exp001-freeze-*` tag on HEAD (`git tag -a`), or when a config, prompt, model/runtime config or
dataset manifest is outside the repository or not tracked. New run directories (untracked) do not block the
next run, so the commands above run in sequence without committing in between. Each holdout run first
reserves its configuration under the freeze (`runs/official/_reservations/`, exclusive creation): a
configuration that already has an official attempt under the same freeze, finished or aborted, is refused.
Outputs go to `experiments/EXP-001/runs/official/`; commit them, reservations included, after the last run.
`omai report --publication` refuses official runs from different freezes, runs without a completed
reservation, and lists every official attempt under the freeze in the report.

For a publication spanning freezes, pass `--release <release.json>` with `--publication`. The release
ledger declares each freeze and every excluded configuration or attempt; the report validates the plans,
reservations and provenance and discloses the scope and exclusions. Later freezes on the observed holdout
are retrospective, not new blind evaluations.

## 6b. Inkling 2 Mini extension: llama.cpp and Strata ([ADR-0011](../../docs/decisions/ADR-0011-inkling-runtime-comparison.md))
Four configurations in `configs/inkling/` (A and B-textlayer on each runtime), one GGUF file, own official plan
and own freeze tag. Prerequisites: about 9 GB of free RAM while a run is active, the GPU otherwise idle.
```
uv run omai fetch-runtime --config experiments/EXP-001/configs/runtime-llamacpp-unsloth-b13019-mix-d3b4684.json
uv run omai fetch-model --config experiments/EXP-001/configs/models/inkling-2-mini-ud-iq1_s.json
```
Strata is installed with its own Windows installer (`Niko1221/Strata`, release v0.2.29) and must match
`configs/runtime-strata-0.2.29-win-cuda13.json` (terminal build, commit and every engine file are checked before
each run). Its picture reader (`Inkling-2-Mini-Vision-v2.strata`) is installed by Strata with the Inkling 2 Mini
model; the run checks its sha256. The runner starts and stops Strata itself; no other Strata launch may be
running.

Dev smoke (one document, both renditions of A, then B-textlayer), on each runtime:
```
uv run omai run --config experiments/EXP-001/configs/inkling/A-inkling2-mini-iq1-s-llamacpp.json --split dev --docs C001-L1
uv run omai run --config experiments/EXP-001/configs/inkling/B-textlayer-inkling2-mini-iq1-s-llamacpp.json --split dev --docs C001-L1
uv run omai run --config experiments/EXP-001/configs/inkling/A-inkling2-mini-iq1-s-strata.json --split dev --docs C001-L1
uv run omai run --config experiments/EXP-001/configs/inkling/B-textlayer-inkling2-mini-iq1-s-strata.json --split dev --docs C001-L1
```
Check in each `responses/*.json`: `reasoning_content` empty, schema-valid output, and the prompt token count of
the image requests. For the llama.cpp runs, check in `run.json` that `decoding.structured_output` is
`gbnf_constrained` and that `decoding.grammar_file` and `decoding.grammar_sha256` are present. The grammar file
(`configs/inkling/extraction-1-inkling-answer.gbnf`, sent in the `grammar` field instead of `response_format`) is a
freeze-defining file: commit it before the freeze tag. For the Strata runs, check in `run.json` that
`decoding.structured_output` is `runtime_json_schema`, `decoding.runtime_output_extraction` is `true`, and
`decoding.runtime_json_validator` is present.

Then commit, tag and run each llama.cpp configuration once on the holdout:
```
git status                      # must be clean
git tag -a exp001-freeze-inkling-1 -m "EXP-001 Inkling 2 Mini extension (llama.cpp and Strata)"
uv run omai run --config experiments/EXP-001/configs/inkling/B-textlayer-inkling2-mini-iq1-s-llamacpp.json --split holdout --allow-holdout
uv run omai run --config experiments/EXP-001/configs/inkling/A-inkling2-mini-iq1-s-llamacpp.json --split holdout --allow-holdout
```

The earlier Strata holdout runs under `exp001-freeze-inkling-1` and `exp001-freeze-inkling-2` (prompt-only JSON) are
superseded ([ADR-0013](../../docs/decisions/ADR-0013-strata-json-mode.md)); the failed page-image attempt under
`exp001-freeze-inkling-1` is recorded in the notebook. The Strata configurations now run with Strata's JSON mode
under `experiments/EXP-001/configs/official-plan-strata-json-1.json` (batch `strata-json-1`). As run:
`B-textlayer-inkling2-mini-iq1-s-strata` under `exp001-freeze-strata-json-2`, the page-image configuration (and Qwen4,
section 6c) under `exp001-freeze-strata-json-3`; the commands below are those of the `-3` step (under `-2` the
same `omai run` command was used with `configs/inkling/B-textlayer-inkling2-mini-iq1-s-strata.json`). Before the Strata page-image run (`A-inkling2-mini-iq1-s-strata`), close other programs
first so that as much RAM as possible is free, then commit, tag and run:
```
git status                      # must be clean
git tag -a exp001-freeze-strata-json-3 -m "EXP-001 Strata JSON-mode rerun"
uv run omai run --config experiments/EXP-001/configs/inkling/A-inkling2-mini-iq1-s-strata.json --split holdout --allow-holdout
```
The runner checks that Strata reports the picture reader active on page-image runs and otherwise relaunches it (at
most 3 launch attempts, 30 s apart). `run.json` (`runtime_properties.launch_attempts`) records every attempt and
`strata-launch.log` keeps all launch output; if all attempts fail, the run stops before any request.

## 6c. Qwen4-35B-A3B on Strata ([ADR-0012](../../docs/decisions/ADR-0012-qwen4-strata.md))
One configuration in `configs/qwen4/` (B-textlayer only: the engine cannot read images), run under the shared Strata
JSON-mode plan (`experiments/EXP-001/configs/official-plan-strata-json-1.json`) and freeze tag
`exp001-freeze-strata-json-3` (the earlier prompt-only run under `exp001-freeze-qwen4-1` is superseded; see
[ADR-0013](../../docs/decisions/ADR-0013-strata-json-mode.md)). The Strata install must match
`configs/runtime-strata-0.2.29-q4lite-0.1.77-win-cuda13.json` (terminal build, commit and every engine file are checked
before each run). The model files are installed by Strata itself, once, into its data folder
(`Strata-data/models/qwen4-35b-a3b/`); the run checks their sha256:
```
strata launch --family qwen4-35b-a3b --model Compact --context 16384 --kv fp16 --vision off --parallel 1 --mtp off --drafting off --tune skip --access local --port 8080 --no-api-key --save-preset qwen4-install --no-tui --yes
strata launch --stop --preset qwen4-install --no-tui --yes
```
Strata warns that this machine is below what Compact needs (about 24 GB), and expert placement depends on the free
RAM at start; close other programs before a run and keep the engine log of each run (`strata-engine.log` in the run
directory). No other Strata launch may be running during a run.

Dev smoke (one document):
```
uv run omai run --config experiments/EXP-001/configs/qwen4/B-textlayer-qwen4-35b-a3b-compact-strata.json --split dev --docs C001-L1
```
Check in `responses/*.json`: `reasoning_content` empty, schema-valid output, and in `run.json` that
`decoding.structured_output` is `runtime_json_schema`, `decoding.runtime_output_extraction` is `true`, and
`decoding.runtime_json_validator` is present. Then commit, tag if `exp001-freeze-strata-json-3` is not already on
HEAD, and run the configuration once on the holdout:
```
git status                      # must be clean
git tag -a exp001-freeze-strata-json-3 -m "EXP-001 Strata JSON-mode rerun"   # once on HEAD across 6b and 6c
uv run omai run --config experiments/EXP-001/configs/qwen4/B-textlayer-qwen4-35b-a3b-compact-strata.json --split holdout --allow-holdout
```

## 7. Reports (md + png + html + csv + json, one source)
```
uv run omai report experiments/EXP-001/runs/official/<run_a> experiments/EXP-001/runs/official/<run_b> --out experiments/EXP-001/reports/<YYYY-MM-DD>_<name> --title "EXP-001 ..." --caveat "..." --publication --dataset datasets/labsynth/v1
```
`--out` must be a new directory. `--publication` is a machine provenance gate, not permission to publish;
human review is still mandatory. It refuses official results until every configuration of
`experiments/EXP-001/configs/official-plan.json` has a completed or aborted official attempt under the freeze, and
official scores produced by a scorer or schema other than the ones frozen with the run (`run.json` >
`freeze.scoring`). Re-scoring a development run after a scorer change:
`uv run omai score <run_dir> --dataset datasets/labsynth/v1`. Official runs are not re-scored in place: a scorer
change after the holdout run is an amendment, reported separately next to the frozen-scorer results.

## Where to look in a run
- `run.json`: configs (+ sha256), server args, prompt hash, dataset manifest hash, environment, git
  commit, measurements (load time, idle/peak device VRAM, peak server RSS).
- `responses/*.json`: response saved immediately per page/attempt; `predictions/<doc>__<rendition>.json`:
  scored raw output, parsed output, status and timings.
- `scores/aggregate.json` (overall, by rendition / layout / split / content_kind),
  `records.jsonl` (one row per GT row or unmatched prediction), `anomalies.jsonl`
  (fidelity and detection per injected anomaly), `documents.jsonl`.

## Shared OCR order and deferred work
B-OCR and C are runnable with the pinned RapidOCR baseline. Run one B-OCR arm without
`--ocr-artifacts`; pass that completed run to the second B-OCR arm and C with `--ocr-artifacts` so all
three consume identical document and blank-control digests. D (hybrid) remains deferred to batch 2.

Holdout runs are complete runs only: `--docs`, `--limit`, `--renditions` and `--repeats` are refused on
the holdout split.
