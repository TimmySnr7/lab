# Research index

This index is the human- and agent-readable map of the public research lab. The [root README](../README.md) defines the mission; this file points to the underlying evidence instead of duplicating benchmark numbers.

## Mission and research boundaries

Evaluate openly available AI models and local document-processing software for medical information processing on consumer-grade, resource-constrained hardware. Compare local LLMs, VLMs, OCR, specialised readers, deterministic baselines and hybrid methods. Measure fidelity, critical errors, latency, memory and footprint. The present task is laboratory report extraction on synthetic data, not clinical advice, diagnosis or clinical validation. No remote inference is part of the benchmark.

## Research register

| Item | Status | Canonical entry point |
|---|---|---|
| EXP-001 original benchmark | Frozen official batch 1 completed under `exp001-freeze-1` (blind holdout) | [Experiment overview](../experiments/EXP-001/README.md), [results](../experiments/EXP-001/RESULTS.md), [official report](../experiments/EXP-001/reports/2026-12-02_exp001-holdout/report.md) |
| EXP-001, all configurations | One generated report across all freezes, with the official attempts not included | [Report](../experiments/EXP-001/reports/2026-12-11_exp001-all-configurations/report.md), [release file](../experiments/EXP-001/releases/2026-12-11_exp001-all-configurations.json) |
| EXP-001 development checks | Exploratory, not official holdout results | [Dev appendix](../experiments/EXP-001/reports/2026-12-02_exp001-dev-appendix/report.md) |
| External GritWorks check | Limited external smoke check, not a population-wide validation | [External report](../experiments/EXP-001/reports/2026-12-02_exp001-external-gritworks/report.md) |
| MedGemma 2 E4B extension (llama.cpp) | Completed under `exp001-freeze-medgemma-1`; retrospective (run after the holdout answers were published) | [Results](../experiments/EXP-001/RESULTS.md), [report](../experiments/EXP-001/reports/2026-12-11_exp001-all-configurations/report.md) |
| Inkling 2 Mini extension (llama.cpp and Strata) | Completed, retrospective: llama.cpp under `exp001-freeze-inkling-1`; Strata under `exp001-freeze-strata-json-2` (PDF text) and `-3` (page image) | [Results](../experiments/EXP-001/RESULTS.md), [ADR-0011](decisions/ADR-0011-inkling-runtime-comparison.md), [ADR-0013](decisions/ADR-0013-strata-json-mode.md) |
| Qwen4-35B-A3B extension (Strata, text layer) | Completed, retrospective, under `exp001-freeze-strata-json-3` | [Results](../experiments/EXP-001/RESULTS.md), [ADR-0012](decisions/ADR-0012-qwen4-strata.md) |
| Modular candidate selection | Documented next direction, not an implemented adapter API or completed comparison | [Selection programme](../experiments/EXP-001/README.md#modular-selection-programme-direction-agreed-2026-12-05) |
| Hybrid D | Planned modular evaluation; not a result of frozen batch 1 | [Experiment overview](../experiments/EXP-001/README.md) |
| Further research | Indicative and conditional | [Roadmap](ROADMAP.md) |

## Evidence and methods

| Resource | Purpose |
|---|---|
| [Protocol](../experiments/EXP-001/PROTOCOL.md) | Questions, controls, splits, metrics and official-run procedure |
| [Runbook](../experiments/EXP-001/RUNBOOK.md) | Reproduction steps and runtime setup |
| [Review guide](REVIEW_GUIDE.md) | Independent methodological and implementation review |
| [Lab notebook](LAB_NOTEBOOK.md) | Chronological record and exploratory work |
| [Environment](ENVIRONMENT.md) | Hardware and software context |
| [LabSynth versions](../datasets/labsynth/README.md) / [v1](../datasets/labsynth/v1/README.md) / [manifest](../datasets/labsynth/v1/manifest.json) | Dataset, rendering, ground truth, provenance and limitations |
| [Official runs](../experiments/EXP-001/runs/official/) / [dev runs](../experiments/EXP-001/runs/dev/) / [external runs](../experiments/EXP-001/runs/external/) | Distinct raw evidence collections |
| [Reports](../experiments/EXP-001/reports/) | Machine-generated tables, scores and figures |
| [Review history](review/) / [prior evidence](evidence/) | Reviews and earlier technical checks |
| [Licensing](../LICENSING.md) / [citation](../CITATION.cff) | Reuse terms, attribution and citation metadata |

## Technical map

- [Python package](../src/omai/): CLI, runner, rules, OCR, pinned downloads and report generation.
- [Synthetic generator](../src/omai/synth/): ground truth before document rendering.
- [Schema contracts](../src/omai/schemas/) and [scoring](../src/omai/scoring/): validation and independent error classification.
- [Runtime](../src/omai/runtime/): local execution and resource measurements.
- [External adapters](../src/omai/external/): external dataset integration.
- [Experiment configurations](../experiments/EXP-001/configs/) and [prompts](../experiments/EXP-001/prompts/): versioned inputs to evaluation.
- [Tests](../tests/): known-error, generator and runtime regression checks; fixtures are test inputs, not official evidence.

## Decision records

- [ADR-0001: repository architecture](decisions/ADR-0001-repository-architecture.md)
- [ADR-0002: synthetic dataset](decisions/ADR-0002-synthetic-dataset-labsynth.md)
- [ADR-0003: output contract](decisions/ADR-0003-output-contract.md)
- [ADR-0004: runtime and models](decisions/ADR-0004-runtime-and-models.md)
- [ADR-0005: scoring](decisions/ADR-0005-scoring.md)
- [ADR-0006: results and publishing](decisions/ADR-0006-results-data-model-and-publishing.md)
- [ADR-0007: fidelity vs anomaly detection](decisions/ADR-0007-anomaly-subset-fidelity-vs-detection.md)
- [ADR-0008: external datasets](decisions/ADR-0008-external-datasets.md)
- [ADR-0009: shared OCR baseline](decisions/ADR-0009-shared-ocr-baseline.md)
- [ADR-0011: Inkling 2 Mini on llama.cpp and Strata](decisions/ADR-0011-inkling-runtime-comparison.md) (accepted)
- [ADR-0012: Qwen4-35B-A3B on Strata](decisions/ADR-0012-qwen4-strata.md) (accepted)
- [ADR-0013: Strata JSON mode](decisions/ADR-0013-strata-json-mode.md) (accepted)

## Reading and maintenance conventions

Use the protocol and tagged configuration for historical experimental conditions; raw outputs, scorer and generated reports for measured claims; ADRs for decisions; the roadmap and selection programme for plans. When documents disagree, report the discrepancy rather than silently reconciling historical evidence. A reported follow-up is not automatically equivalent to a frozen run. New experiments and documents should be linked from this index, with evidence class, version and status; retain old references and update the status when new evidence is published.

For coding-agent instructions see [AGENTS.md](../AGENTS.md). For compact navigation see [llms.txt](../llms.txt).
