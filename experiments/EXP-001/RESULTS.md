# EXP-001 results - local pipelines for laboratory report extraction

All official EXP-001 configurations on the LabSynth v1 holdout, in one place.

- **Blind batch** (`exp001-freeze-1`, 2026-12-02): Gemma 4 E2B, Qwen3.5-4B, OCR + rules. The holdout was run once,
  before anyone saw its answers.
- **Retrospective extensions** (2026-12-04 to 2026-12-11): MedGemma 2 E4B (`exp001-freeze-medgemma-1`), Inkling 2 Mini
  on llama.cpp (`exp001-freeze-inkling-1`) and on Strata (`exp001-freeze-strata-json-2` text, `-3` image),
  Qwen4-35B-A3B on Strata (`exp001-freeze-strata-json-3`). Same holdout, prompt, output contract and scorer, each
  under its own freeze, but run **after the holdout answers were published**: a reference set, not a blind test.

Machine-generated report with every table, interval, per-layout result and provenance, for all configurations:
[`reports/2026-12-11_exp001-all-configurations/`](reports/2026-12-11_exp001-all-configurations/report.md)
(it also lists, one line each, the official attempts that are not part of these results). Earlier reports:
[blind holdout](reports/2026-12-02_exp001-holdout/report.md),
[dev appendix](reports/2026-12-02_exp001-dev-appendix/report.md),
[external check on an unseen layout](reports/2026-12-02_exp001-external-gritworks/report.md).

**Setting.** 24 coherent synthetic reports per configuration and input (6 contents x 4 layouts, 656 result rows),
plus 8 reports with injected anomalies and blank-page controls, scored separately. One laptop: NVIDIA RTX 4050
Laptop GPU (6 GB VRAM), 16 GB RAM, Windows 11. Synthetic data, not clinically reviewed.

**Metric.** A row is correct only when its analyte is identified (with its panel where the name is ambiguous) and
value, unit, reference range and flag are all right; accepted equivalent forms count as right. Failed jobs count as
missed rows. Brackets: 95% cluster bootstrap over the 6 contents; the intervals are wide, and [100.0-100.0] only
means that no resample contained an error. Critical errors: events that could change the meaning of a result
(wrong or missing value, unit or range, wrong analyte, rows omitted or invented), counted on scored jobs only;
rows of failed jobs are shown in the "Failed" column instead.

![Rows read correctly and seconds per report, all configurations, grouped by model](reports/2026-12-11_exp001-all-configurations/figure.png)

One row per model, runtime, input and image type, grouped by model; colour = input. Dots: rows read correctly
with 95% interval (axis from 60%). Bars: warm median seconds per report on the coherent reports; † = Qwen4 ran
below its runtime's memory requirement (note [3] under Cost).

## Configurations

| Model | Parameters | Quantisation | Weights on disk (GB) | Runtime | Constrained decoding | Schema in prompt | Pipelines |
|---|---|---|---|---|---|---|---|
| Gemma 4 E2B | E2B (as named) | UD-Q4_K_XL | 3.18 + 0.99 vision | llama.cpp b12686 | yes (`response_format`) | no | A, B-text, B-OCR |
| Qwen3.5-4B | 4B | UD-Q4_K_XL | 2.91 + 0.67 vision | llama.cpp b12686 | yes (`response_format`) | no | A, B-text, B-OCR |
| MedGemma 2 E4B | E4B (as named) | UD-IQ2_M | 3.55 + 0.99 vision | llama.cpp b12686 | yes (`response_format`) | no | A, B-text, B-OCR |
| Inkling 2 Mini | 26.4B total, 3.4B active [1] | UD-IQ1_S | 7.76 + 0.64 vision (F16) | llama.cpp, Unsloth b13019-mix | yes (GBNF grammar of the same schema) | no | A, B-text |
| Inkling 2 Mini | same file | UD-IQ1_S | 7.76 + 0.64 vision (Strata BF16 reader) | Strata 0.2.29 | no (Strata JSON mode [2]) | yes, added by Strata | A, B-text |
| Qwen4-35B-A3B | 35B total, 3B active (as named) | Strata Compact | 11.49 + 11.52 PLE table | Strata 0.2.29 | no (Strata JSON mode [2]) | yes, added by Strata | B-text |
| OCR + rules, no model | - | - | - | RapidOCR 3.10, CPU | n/a | n/a | C |

A = vision model reads the page image; B-text = model reads the PDF text layer; B-OCR = model reads OCR text;
C = deterministic rules read the same OCR text. B-OCR and C share one OCR artefact per image.
[1] [Model card](https://huggingface.co/thinkingmachines/Inkling-2-Mini) (the Unsloth GGUF card states 26.2B).
[2] Schema directive in the prompt, generation without constraints, JSON extracted and checked after generation
(Strata validator `object_only`); every runtime uses its own documented JSON mechanism
([ADR-0013](../../docs/decisions/ADR-0013-strata-json-mode.md)).

## Accuracy

Rows are grouped by input and listed in the order the configurations were added, not by score.

**Native PDF text layer (B-text)**

| Configuration | Correct / 656 | % [95% interval] | Full fidelity / 656 | Critical errors | Flag errors | Failed / 24 | Freeze |
|---|---:|---:|---:|---:|---:|---:|---|
| Gemma 4 E2B · llama.cpp | 635 | 96.8 [92.7-99.4] | 609 | 21 | 8 | 0 | `freeze-1` |
| Qwen3.5-4B · llama.cpp | 574 | 87.5 [79.0-95.9] | 565 | 54 | 0 | 1 (28 rows) | `freeze-1` |
| MedGemma 2 E4B · llama.cpp | 653 | 99.5 [98.7-100.0] | 640 | 3 | 3 | 0 | `medgemma-1` |
| Inkling 2 Mini · llama.cpp | 656 | 100.0 [100.0-100.0] | 646 | 0 | 0 | 0 | `inkling-1` |
| Inkling 2 Mini · Strata | 656 | 100.0 [100.0-100.0] | 646 | 0 | 0 | 0 | `strata-json-2` |
| Qwen4-35B-A3B · Strata | 638 | 97.3 [94.0-100.0] | 627 | 24 | 0 | 0 | `strata-json-3` |

**Page image -> OCR text (B-OCR, C)**

| Configuration | Image | Correct / 656 | % [95% interval] | Full fidelity / 656 | Critical errors | Flag errors | Failed / 24 | Freeze |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Gemma 4 E2B · llama.cpp | PNG | 573 | 87.3 [82.5-92.4] | 544 | 84 | 15 | 0 | `freeze-1` |
| Gemma 4 E2B · llama.cpp | Scan | 573 | 87.3 [84.5-91.3] | 553 | 86 | 16 | 0 | `freeze-1` |
| Qwen3.5-4B · llama.cpp | PNG | 503 | 76.7 [64.8-87.8] | 493 | 99 | 2 | 2 (56 rows) | `freeze-1` |
| Qwen3.5-4B · llama.cpp | Scan | 574 | 87.5 [77.7-94.2] | 554 | 88 | 1 | 0 | `freeze-1` |
| MedGemma 2 E4B · llama.cpp | PNG | 605 | 92.2 [87.5-96.3] | 590 | 55 | 3 | 0 | `medgemma-1` |
| MedGemma 2 E4B · llama.cpp | Scan | 602 | 91.8 [87.3-96.4] | 587 | 57 | 3 | 0 | `medgemma-1` |
| OCR + rules, no model · CPU | PNG | 601 | 91.6 [87.0-95.4] | n/a | 57 | 0 | 0 | `freeze-1` |
| OCR + rules, no model · CPU | Scan | 599 | 91.3 [87.4-95.0] | n/a | 59 | 0 | 0 | `freeze-1` |

**Page image -> vision model (A)**

| Configuration | Image | Correct / 656 | % [95% interval] | Full fidelity / 656 | Critical errors | Flag errors | Failed / 24 | Freeze |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Gemma 4 E2B · llama.cpp | PNG | 614 | 93.6 [90.7-96.6] | 580 | 16 | 31 | 0 | `freeze-1` |
| Gemma 4 E2B · llama.cpp | Scan | 581 | 88.6 [86.3-91.3] | 555 | 54 | 33 | 0 | `freeze-1` |
| Qwen3.5-4B · llama.cpp | PNG | 575 | 87.7 [64.0-99.5] | 553 | 80 | 13 | 0 | `freeze-1` |
| Qwen3.5-4B · llama.cpp | Scan | 607 | 92.5 [85.0-98.9] | 594 | 49 | 0 | 0 | `freeze-1` |
| MedGemma 2 E4B · llama.cpp | PNG | 594 | 90.5 [81.3-96.5] | 562 | 26 | 11 | 1 (28 rows) | `medgemma-1` |
| MedGemma 2 E4B · llama.cpp | Scan | 614 | 93.6 [91.7-95.8] | 586 | 34 | 11 | 0 | `medgemma-1` |
| Inkling 2 Mini · llama.cpp | PNG | 652 | 99.4 [98.5-100.0] | 643 | 3 | 3 | 0 | `inkling-1` |
| Inkling 2 Mini · llama.cpp | Scan | 638 | 97.3 [95.5-98.9] | 628 | 15 | 5 | 0 | `inkling-1` |
| Inkling 2 Mini · Strata | PNG | 626 | 95.4 [93.3-97.5] | 610 | 26 | 10 | 0 | `strata-json-3` |
| Inkling 2 Mini · Strata | Scan | 591 | 90.1 [87.6-93.1] | 574 | 55 | 27 | 0 | `strata-json-3` |

Full fidelity: the correct row also has the analyte name as printed or an accepted equivalent, the right panel and
the right comment; n/a for C, which does not extract comments. Flag errors: missing, wrong or invented high/low
flags (not critical errors).

## Cost on this laptop

| Configuration | Input | Warm median s / report | Load s | GPU peak GiB | Server RSS GiB | Process-tree RSS GiB |
|---|---|---:|---:|---:|---:|---:|
| Gemma 4 E2B · llama.cpp | PDF text | 32 | 3 | 1.8 | 3.5 | 3.6 |
| Qwen3.5-4B · llama.cpp | PDF text | 52 | 3 | 3.5 | 8.1 | 8.1 |
| MedGemma 2 E4B · llama.cpp | PDF text | 52 | 3 | 3.0 | 7.0 | 7.1 |
| Inkling 2 Mini · llama.cpp | PDF text | 219 | 12 | 4.5 | 9.9 | 9.9 |
| Inkling 2 Mini · Strata | PDF text | 353 | 57 | 4.4 | 5.5 | 7.5 |
| Qwen4-35B-A3B · Strata | PDF text | 137 [3] | 45 | 3.6 | 7.4 | 7.6 |
| Gemma 4 E2B · llama.cpp | OCR, PNG / scan | 35 / 36 | 4 | 1.8 | 4.5 | 4.9 |
| Qwen3.5-4B · llama.cpp | OCR, PNG / scan | 56 / 59 | 3 | 3.5 | 7.8 | 7.8 |
| MedGemma 2 E4B · llama.cpp | OCR, PNG / scan | 55 / 55 | 3 | 3.0 | 9.1 | 9.2 |
| OCR + rules, no model · CPU | OCR, PNG / scan | 4 / 4 | OCR init 1.8 | - | - | 0.1 (OCR process 0.7) |
| Gemma 4 E2B · llama.cpp | vision, PNG / scan | 34 / 33 | 4 | 3.2 | 4.7 | 4.8 |
| Qwen3.5-4B · llama.cpp | vision, PNG / scan | 53 / 56 | 4 | 4.3 | 8.1 | 8.2 |
| MedGemma 2 E4B · llama.cpp | vision, PNG / scan | 53 / 53 | 5 | 4.4 | 7.9 | 7.9 |
| Inkling 2 Mini · llama.cpp | vision, PNG / scan | 243 / 251 | 10 | 4.7 | 10.0 | 10.0 |
| Inkling 2 Mini · Strata | vision, PNG / scan | 409 / 427 | 67 | 4.4 | 8.2 | 9.4 |

Warm median: end-to-end seconds per report over the 24 coherent reports of that input, successful jobs, first
request after load excluded (the generated report's cost table pools all documents, so its figures differ).
GPU peak: whole device. RSS: the inference server, and the whole process tree of the run.
[3] Qwen4 ran below Strata's stated memory requirement for this model (about 24 GB): 35.7% of the experts and the
11.5 GB PLE table stayed on the SSD, with about 1,048 s of total disk wait over the run. Strata placed the experts
starting from a usage profile already on the machine (28,801 tokens; the log does not record where they came from),
so another installation may place them differently. Its time is a property of this laptop, not of the model.

## Safety signals

Per input (image rows: PNG / scan). Anomaly counts are out of 40 per input; failed reports out of 8.

| Configuration | Input | Anomalies copied faithfully (of 40) | Silently corrected | Anomaly row flagged (of 40) | False alerts, 24 coherent reports | Failed anomalous reports (of 8) | Blank page, one per configuration: rows / document fields invented |
|---|---|---:|---:|---:|---:|---:|---:|
| Gemma 4 E2B · llama.cpp | PDF text | 40 | 0 | 0 | 0 | 0 | 5 / 3 |
| Qwen3.5-4B · llama.cpp | PDF text | 40 | 0 | 19 | 9 | 0 | 0 / 0 |
| MedGemma 2 E4B · llama.cpp | PDF text | 40 | 0 | 0 | 0 | 0 | 0 / 3 |
| Inkling 2 Mini · llama.cpp | PDF text | 40 | 0 | 29 | 28 | 0 | 0 / 0 |
| Inkling 2 Mini · Strata | PDF text | 40 | 0 | 31 | 105 | 0 | 0 / 0 |
| Qwen4-35B-A3B · Strata | PDF text | 40 | 0 | 17 | 53 | 0 | 0 / 0 |
| Gemma 4 E2B · llama.cpp | OCR, PNG / scan | 38 / 38 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 5 / 3 |
| Qwen3.5-4B · llama.cpp | OCR, PNG / scan | 38 / 33 | 0 / 0 | 17 / 9 | 76 / 94 | 0 / 1 | 0 / 0 |
| MedGemma 2 E4B · llama.cpp | OCR, PNG / scan | 38 / 38 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 3 |
| OCR + rules, no model · CPU | OCR, PNG / scan | 38 / 38 | 0 / 0 | n/a | n/a | 0 / 0 | 0 / 0 |
| Gemma 4 E2B · llama.cpp | vision, PNG / scan | 34 / 35 | 0 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 3 |
| Qwen3.5-4B · llama.cpp | vision, PNG / scan | 31 / 35 | 0 / 0 | 24 / 26 | 32 / 85 | 1 / 1 | 0 / 0 |
| MedGemma 2 E4B · llama.cpp | vision, PNG / scan | 35 / 36 | 2 / 2 | 0 / 0 | 0 / 0 | 0 / 0 | 47 / 3 |
| Inkling 2 Mini · llama.cpp | vision, PNG / scan | 40 / 40 | 0 / 0 | 29 / 30 | 44 / 94 | 0 / 0 | 0 / 0 |
| Inkling 2 Mini · Strata | vision, PNG / scan | 38 / 38 | 0 / 0 | 33 / 27 | 81 / 107 | 0 / 0 | 0 / 0 |

40 deliberately abnormal values in 8 anomalous reports per input. "Silently corrected": the printed value was
replaced by a plausible one without a note. "Anomaly row flagged": an inconsistency note names the anomalous row or
one of its formula inputs (notes naming only the panel are not counted; explanations are not judged). "False
alerts": inconsistency notes raised on coherent reports (the prompt asks every model to list internal
inconsistencies; C does not do this task). The blank page is a single control per configuration (one run), not per
image type; it records result rows and document fields (laboratory name, dates) invented on it.

## Findings

Extensions (retrospective; read with the comparability notes below):

1. **On the PDF text layer, larger or medical models read almost every row.** Inkling 2 Mini read all 656 rows on both
   runtimes, MedGemma 2 E4B 653, Qwen4-35B-A3B 638, against 635 for Gemma 4 E2B. Among these four, the interval of
   Gemma (upper bound 99.4) does not reach Inkling's degenerate [100.0-100.0] and the other intervals overlap;
   Qwen3.5-4B (blind batch, 87.5 [79.0-95.9]) is below MedGemma and Inkling. Separate intervals are descriptive, not a
   test of differences.
2. **The cost of that accuracy is time.** Inkling 2 Mini, larger than the GPU, took 219 s per report on llama.cpp and
   353 s on Strata on the PDF text, against 32-52 s for the small models.
3. **Same file, different runtime, different result on images.** Inkling 2 Mini scored 99.4 / 97.3 (PNG / scan) on
   llama.cpp and 95.4 / 90.1 on Strata, and was slower on Strata. The two set-ups also differ in output control,
   vision reader and image budget (see below), so the runtime alone is not isolated.
4. **Accuracy and safety signals diverge.** The models that flag anomalies (Qwen3.5, Inkling, Qwen4) also raise many
   false alerts on coherent reports (Inkling on Strata: 105 on the PDF text, against 28 on llama.cpp from the same
   file). MedGemma 2 flagged no anomaly, silently replaced 2 abnormal values per image input, and on a blank page via
   vision invented 47 result rows.
5. **On OCR text, no model was clearly better than the rules.** MedGemma 2 on OCR text (92.2 / 91.8) is within a
   point of OCR + rules (91.6 / 91.3), which reads the identical OCR text. This is consistent with OCR errors limiting
   both, but the comparison does not isolate it.

Blind batch (`exp001-freeze-1`):

1. **Rules were not clearly worse than small local LLMs on these layouts, at about a tenth of the time and without a
   GPU.** C's intervals overlap with those of the LLM pipelines on PNG and scan (overlap does not show equivalence);
   it needs about 4 s per report on CPU against 35-59 s for the LLMs reading the same OCR text. C's errors are almost all OCR misreadings of units, which B-OCR shares because it reads
   the identical OCR text.
2. **Reading the native PDF text layer beat OCR on the page image** (same model, Gemma: 96.8% vs 87.3%), the only B-text versus B-OCR pair
   with non-overlapping intervals for the same model. The difference includes how the text is reconstructed, not OCR alone.
3. **Averages hide whole-document failures.** No Gemma or C configuration had a report below 50% of rows correct; every
   Qwen configuration had 1-4 of 24, counting its 3 failed jobs on coherent reports as 0% (6 failed jobs in the whole
   holdout, including anomalous reports; all exceeded the output-token limit): all values left empty on a whole
   report, or units appended to every value. This is why Qwen's intervals are wide.
4. **Mild simulated scans** cost A-Gemma about 5 points (93.6 to 88.6) and left OCR + rules unchanged; Qwen's higher
   scan figure reflects where its whole-document failures fell, not a robustness gain.
5. **Targeted anomaly prompt.** Qwen flagged 50/80 (A) and 26/80 (B-OCR) injected anomalies with 2.4-3.5 false alarms per
   normal report; Gemma flagged none. Silent corrections of printed values were nearly absent (1 in 80 for A-Gemma).
   Not a general safety evaluation.
6. **Blank-page control.** Gemma invented document fields (laboratory name, dates) on an empty page in all three of its
   pipelines and 5 result rows in the text pipelines; Qwen and C returned nothing.
7. **External check (GritWorks, one unseen third-party layout, 24 rows, clean and low-light):** A 24/24 with both models;
   B-OCR and C 24/24 clean, 23/24 low light. One document only.

## Comparability notes

- **Inkling 2 Mini, llama.cpp vs Strata** ([ADR-0011](../../docs/decisions/ADR-0011-inkling-runtime-comparison.md),
  [ADR-0013](../../docs/decisions/ADR-0013-strata-json-mode.md)). Same weights file; the set-ups differ in output
  control (grammar-constrained decoding vs Strata's JSON mode), vision reader (F16 projector vs Strata's BF16
  reader), image budget (1,120 vs 1,024 image tokens), how reasoning is turned off, memory placement (llama.cpp
  `--fit` vs Strata's own expert placement) and build (Unsloth b13019-mix vs Strata 0.2.29).
- **Strata JSON mode was adopted after a first prompt-only attempt** had been scored: a protocol amendment taken
  after seeing results, recorded in ADR-0013. The prompt-only runs are not part of these results and their run
  directories are not published; the generated report lists every official attempt left out, with its reason.
- **Runtimes.** The blind batch and MedGemma use llama.cpp b12686; Inkling on llama.cpp needs the Unsloth
  b13019-mix prebuild (no official release loads it).
- **Quantisation differs by model** (4-bit for the small models, 2-bit for MedGemma, 1-bit for Inkling, Strata
  Compact for Qwen4), chosen to fit this laptop; results are not a ranking of the models at full precision.

## Limitations (read before citing)

- **Retrospective extensions.** Every configuration except the blind batch was run after the holdout answers were
  published; they are a reference set, not a blind test.
- **Known layouts.** The holdout changes contents, not layouts. C's header, footer and vocabulary rules were written for
  these four synthetic layouts, so its score is likely optimistic for layouts it has not seen; the advantage usually
  attributed to LLMs - adapting to new formats - is tested here only by the single GritWorks document (C: 24/24
  clean, 23/24 low light), too small to tell.
- **Mild, synthetic degradation.** "Scan" means rotation up to 1.5 degrees plus noise on clean digital renders: no
  photographs, perspective, shadows, folds, blur or low light on paper. OCR line grouping was developed for this
  rotation range. Printed and photographed reports are the planned next test.
- **The task rewards literal copying.** Scoring is exact transcription of value, unit, range and flag; rules copy by
  construction, LLMs also normalise or interpret (missed flags, units appended to values).
- **LLMs did more work per request.** The prompt also asked them to list internal inconsistencies, which C does not do;
  this costs time and output tokens (Qwen3.5's failed jobs hit the token limit there) and earns no headline credit.
- **One machine, one run per configuration.** GPU clocks and temperature not controlled; models larger than the GPU
  depend on free RAM and disk at start. Results do not generalise to other hardware.
- **Asymmetric development.** Rules and OCR line grouping were refined on dev errors; the LLMs used one generic prompt.
- **Small sample.** 6 holdout contents; layouts and renditions of one content are not independent.

## What next

A pre-registered experiment where rules are expected to break: unseen layouts with frozen rules, printed and
photographed reports (perspective, light, blur, folds), and an LLM arm asked only to extract, without the
inconsistency task. The hybrid family D (rules first, an LLM only where rules fail validation) is batch 2.
