# OnDevice Med AI — Research Lab

**Open science for local medical-document AI on modest, consumer-grade hardware.**

Our central research question: **How accurately, reliably and efficiently can openly available AI models and local software process medical documents without relying on cloud inference or high-end computing hardware?**

OnDevice Med AI is an independent, incremental, reproducible research initiative. This repository (`ondevice-med-ai/lab`) is its public experimental lab: benchmark protocols, synthetic datasets, local inference pipelines, independent evaluation tools and published results.

## Research objectives

- Evaluate open-source and open-weight language models, vision-language models, OCR engines and document readers under explicit hardware and resource constraints; check each component's actual licence separately.
- Establish which combinations of models, deterministic methods and quantisation provide the best trade-offs between extraction fidelity, critical errors, latency, memory and deployment footprint.
- Make experiments reproducible with versioned datasets, frozen configurations, independent ground truth, raw outputs and scoring code.
- Investigate robustness across document formats, layouts and hardware profiles, including CPU-only and low-memory configurations where feasible.
- Build evidence and reusable components for privacy-preserving, fully local medical information processing. Future research directions are conditional on experimental findings.

The initial task is faithful extraction of laboratory report data. The research is not restricted to a particular model vendor, and a model-free baseline is essential: a larger model is not automatically a better solution.

This is research software, not a health application or a clinically validated medical device. No real patient documents or clinical decision-making are part of the current benchmark. Model and runtime downloads may require connectivity; inference is local.

## Start here

| If you want to understand… | Read |
|---|---|
| Mission, scope and current research status | This README and [research index](docs/INDEX.md) |
| Agent guidance and evidence hierarchy | [AGENTS.md](AGENTS.md) |
| Compact machine-readable navigation | [llms.txt](llms.txt) |
| The current experiment and planned modular selection | [EXP-001 overview](experiments/EXP-001/README.md) |
| Official findings, caveats and measured configurations | [EXP-001 results](experiments/EXP-001/RESULTS.md) and [full report, all configurations](experiments/EXP-001/reports/2026-12-11_exp001-all-configurations/report.md) |
| Dataset and independent ground truth | [LabSynth v1](datasets/labsynth/v1/README.md) |
| Reproduce or critically review the experiment | [Protocol](experiments/EXP-001/PROTOCOL.md), [runbook](experiments/EXP-001/RUNBOOK.md), [review guide](docs/REVIEW_GUIDE.md) |
| Future research directions | [Indicative roadmap](docs/ROADMAP.md) |

## Modular candidate selection

EXP-001 is moving toward two extensible selection tracks: LLMs by input mode and document readers/parsers, followed by a configurable hybrid D. See the [selection programme, component contracts and reporting criteria](experiments/EXP-001/README.md#modular-selection-programme-direction-agreed-2026-12-05). This is the intended next architecture; existing frozen results remain the evidence baseline and the new interfaces are not yet implemented.

## Current focus: EXP-001

**Benchmarking local AI pipelines for clinical laboratory report extraction.**
Four pipeline families read identical synthetic documents and are scored independently against the same
ground truth:

![EXP-001: inputs, four pipeline families, shared OCR artefact and independent scoring](docs/assets/exp-001/exp001-workflow.png)

**Design, results table and how to read them: [`experiments/EXP-001`](experiments/EXP-001/).**

| Family | Path |
|---|---|
| A - Multimodal | page image -> vision-language model -> structured JSON |
| B - OCR + LLM | document -> OCR / layout parser -> text -> language model -> JSON |
| C - Specialised parser | document -> parser / OCR -> deterministic rules -> JSON |
| D - Hybrid | rules first, selective LLM calls only where rules fail validation |

Protocol: [`experiments/EXP-001/PROTOCOL.md`](experiments/EXP-001/PROTOCOL.md) - Runbook: [`experiments/EXP-001/RUNBOOK.md`](experiments/EXP-001/RUNBOOK.md) - Review guide: [`docs/REVIEW_GUIDE.md`](docs/REVIEW_GUIDE.md) -
Status: labsynth v1 built (cited reference intervals, formula-coherent derived analytes,
labelled anomaly subset), scorer 1.0 with injected and adversarial regression tests, runner with job ledger
and atomic reservation of official runs, pipelines A, B-textlayer, B-OCR and conservative C-ocr-rules runnable
(batch 1 = A + B-textlayer + B-OCR + C); protocol 1.0; official runs completed under `exp001-freeze-1` (2026-12-02); retrospective extensions (MedGemma 2 E4B, Inkling 2 Mini
on llama.cpp and Strata, Qwen4-35B-A3B on Strata) completed 2026-12-04 to 2026-12-11.
See [`docs/LAB_NOTEBOOK.md`](docs/LAB_NOTEBOOK.md).

## EXP-001 results at a glance

Every configuration read the same 24 synthetic lab reports (656 result rows) on one laptop (RTX 4050 Laptop GPU,
6 GB VRAM; 16 GB RAM; Windows 11). A row counts as correct only when its analyte is identified (including the panel for ambiguous names) and value, unit,
reference range and flag are all right; failed jobs count as missed rows. Brackets: 95% cluster bootstrap over the 6 report contents; the intervals
are wide and are not a test of differences between rows. Rows are grouped by input and listed in the order the
configurations were added, not by score.

| Input · model · runtime | PDF text | PNG | Scan | s / report |
|---|---|---|---|---|
| **PDF text layer -> model** | | | | |
| Gemma 4 E2B · llama.cpp | 96.8 [92.7-99.4] | | | 32 |
| Qwen3.5-4B · llama.cpp | 87.5 [79.0-95.9]\* | | | 52 |
| MedGemma 2 E4B · llama.cpp † | 99.5 [98.7-100.0] | | | 52 |
| Inkling 2 Mini · llama.cpp † | 100.0 (656/656) | | | 219 |
| Inkling 2 Mini · Strata † | 100.0 (656/656) | | | 353 |
| Qwen4-35B-A3B · Strata † | 97.3 [94.0-100.0] | | | 137 ‡ |
| **Page image -> OCR -> model or rules** | | | | |
| Gemma 4 E2B · llama.cpp | | 87.3 [82.5-92.4] | 87.3 [84.5-91.3] | 35-36 |
| Qwen3.5-4B · llama.cpp | | 76.7 [64.8-87.8]\* | 87.5 [77.7-94.2] | 56-59 |
| MedGemma 2 E4B · llama.cpp † | | 92.2 [87.5-96.3] | 91.8 [87.3-96.4] | 55 |
| OCR + rules, no model · CPU | | 91.6 [87.0-95.4] | 91.3 [87.4-95.0] | 4 |
| **Page image -> vision model** | | | | |
| Gemma 4 E2B · llama.cpp | | 93.6 [90.7-96.6] | 88.6 [86.3-91.3] | 33-34 |
| Qwen3.5-4B · llama.cpp | | 87.7 [64.0-99.5] | 92.5 [85.0-98.9] | 53-56 |
| MedGemma 2 E4B · llama.cpp † | | 90.5 [81.3-96.5]\* | 93.6 [91.7-95.8] | 53 |
| Inkling 2 Mini · llama.cpp † | | 99.4 [98.5-100.0] | 97.3 [95.5-98.9] | 243-251 |
| Inkling 2 Mini · Strata † | | 95.4 [93.3-97.5] | 90.1 [87.6-93.1] | 409-427 |

\* includes failed jobs (counted as missed rows). † run after the holdout answers were published (a retrospective
reference set, not a blind test). ‡ run below Strata's memory requirement for this model: part of the model was read
from disk, so its time is a property of this laptop. Seconds: warm median per report on the coherent reports.
llama.cpp runs use schema-constrained decoding; Strata runs use Strata's JSON mode (schema in the prompt, JSON
extracted after generation), adopted after seeing the results of a first prompt-only attempt
([ADR-0013](docs/decisions/ADR-0013-strata-json-mode.md)). The GGUF models use 1- to 4-bit quantisation. Qwen4 uses Strata Compact.

**What stands out, and what does not follow from it**

- **Larger or medical models read almost every row of the PDF text**, at a cost in time: Inkling 2 Mini read all 656
  rows on both runtimes but took 219-353 s per report; MedGemma 2 E4B read 653 in 52 s.
- **OCR + rules, with no model, reached about 91% in 4 s per report on CPU** - on the four layouts its rules were
  written for. On OCR text, no model did clearly better.
- **Same model, different runtime, different result on images:** Inkling 2 Mini scored 99.4 / 97.3 on llama.cpp and
  95.4 / 90.1 on Strata. The two set-ups also differ in vision reader, image budget and output control, so the
  runtime alone is not isolated.
- **Safety signals differ from accuracy.** On a blank page, MedGemma 2 via image invented 47 result rows; Gemma 4 and
  MedGemma 2 invented document fields (laboratory name, dates) on every blank control; MedGemma 2 via image silently
  replaced 2 of 40 deliberately abnormal values on each image type. The models that flag anomalies also raise many false alerts.

Full tables (critical errors, failures, memory, anomalies, controls), limitations and provenance:
[EXP-001 results](experiments/EXP-001/RESULTS.md).

## Repository map

```
src/omai/              Python package (CLI: `uv run omai ...`)
  synth/               labsynth generator: content (+ formulas, anomalies) -> ground truth -> PDF/PNG/scan -> QA
  scoring/             output contract validation, normalisation, alignment, error taxonomy
  runtime/             llama.cpp server lifecycle + resource sampling
  runner.py, rules.py  `omai run` (A, B-textlayer, B-OCR, C-ocr-rules), deterministic C parser
  fetch.py             pinned model/runtime downloads with sha256
  external/            adapters for external datasets (GritWorks)
  report.py            scores -> results.json/csv, figure.png, report.md, report.html
  schemas/             output contract (JSON Schema) shared by all pipelines
datasets/labsynth/     versioned synthetic datasets (config, GT, documents, manifest, QA)
experiments/EXP-001/   protocol, runbook, configs, prompt, runs (official, dev, external), reports, RESULTS.md
docs/                  decisions (ADRs), roadmap, environment, prior work, lab notebook
tests/                 generator tests + scorer tests with known injected errors (fixtures: test inputs only)
```

## Reproduce

Requirements: Windows/Linux/macOS, [uv](https://docs.astral.sh/uv/), Python 3.12 (uv installs it).
Model runtimes are only needed for inference (see `experiments/EXP-001/configs/`).

```bash
uv sync --frozen                          # core dependencies, exactly as locked
uv run pytest                             # generator + scorer validation
uv run omai synth-verify --config datasets/labsynth/v1/config.json   # dataset rebuilds bit-identically
uv run omai score <run_dir> --dataset datasets/labsynth/v1           # (re)score raw predictions
uv run omai report <run_dir>... --out <new_dir> --title "..." --publication --dataset datasets/labsynth/v1
uv run omai env                           # environment snapshot (stored in every run)
```

For the local model-to-PNG integration check, follow the runbook. B-OCR is an optional stack installed
with `uv sync --frozen --extra ocr`; scoring and reporting do not require it.

## Principles

- Synthetic data only: no real patient documents.
- Local inference only. Downloads of weights/runtimes are allowed; remote inference is not.
- Development uses the dev split only; the holdout is run once, on frozen configurations from a tagged
  commit. Frozen datasets, prompts and configs are versioned, never changed in place.
- Weaknesses of a model or engine are reported, not used to select alternatives on the same data.
- Ground truth is generated *before* rendering and never shown to a system under test.
- Raw outputs are stored unmodified and scored separately; nothing is repaired silently.
- Transcription, normalisation and clinical interpretation are kept distinct.
- Critical errors (wrong value, unit, reference range, analyte attribution) are always
  reported as counts, never hidden inside an aggregate score.
- Negative results are results.
- Every published number, table and figure is generated from versioned data
  (`omai report`); a human reviews before publication.

## Licensing

Code: Apache-2.0 ([LICENSE](LICENSE)). Original datasets, ground truth, reports, figures and
documentation: CC BY 4.0 ([LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)). Third-party
models, code and data keep their own licenses. Details: [LICENSING.md](LICENSING.md).

## Disclaimer

Research software on synthetic data. Not a medical device, not validated for clinical use,
not a source of medical advice. Reference intervals in the synthetic data are illustrative.
