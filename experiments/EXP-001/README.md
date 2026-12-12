# EXP-001 - Local AI pipelines for laboratory report extraction

**Question.** On a consumer laptop, how faithfully and at what cost do different local pipelines extract the
results printed on a laboratory report (analyte, value, unit, reference range, flag)?


## Modular selection programme (direction agreed 2026-12-05)

The next stage uses two candidate-selection tracks before evaluating a new hybrid D. This is a documented design, not an implemented plugin API or a completed benchmark. Existing frozen results below remain unchanged.

| Track | Candidates and comparison | Selection output |
|---|---|---|
| LLM extraction | Interchangeable model configurations, separately for native PDF text, OCR text, images/scans, and later image plus preliminary extraction | Preferred configuration per input mode and hardware profile, with field-level errors and trade-offs |
| Document readers/parsers | Existing RapidOCR + rules; planned Granite Docling V2 500M and, subject to feasibility, 2B with a deterministic extraction adapter | Preferred complete reader-to-extraction pipeline, including mapping failures and resource costs |
| Hybrid D | Selected reader + selected LLM + explicit routing and merge policies | Evidence that the combination improves accuracy, coverage or cost over its individual components |

Granite is a specialised generative document reader, not a model-free parser. Its DocLang output needs an adapter to the common extraction contract. No candidate is declared a winner here. A result in one modality does not establish superiority in another; individually strongest components may share errors and fail to form the best hybrid.

### Intended interchangeable contracts

1. **ReaderAdapter:** source → versioned document structure (text, tables, reading order, available page/geometry provenance), immutable raw output, diagnostics and measured costs.
2. **ExtractionAdapter:** document structure → extraction-1 plus ambiguity signals. Deterministic mapping has its own version and never reads ground truth.
3. **LLMAdapter:** source and/or preliminary extraction under an explicit input profile → candidate extraction, raw output and available provenance.
4. **RoutingPolicy:** observable structural signals → fallback decision and reason. Truncation, unparsed rows or ambiguous cell associations are candidates; clinically unusual printed values are not transcription errors.
5. **MergePolicy:** validate and retain, integrate, flag conflict or abstain. Invalid/truncated model output cannot replace the first stage; agreement is not proof; numeric disagreements are not resolved by self-reported confidence. Preserve both readings.
6. **Local orchestrator:** per-document ID/hash and stage ledger, attempts, versions, raw artefacts, routing/merge decisions, failures, cancellation/resume and resource costs. The independent scorer alone reads ground truth.

Pipeline configuration selects versioned reader_id, extraction_adapter_id, llm_id, input_profile, routing_policy_id and merge_policy_id. A registry must declare input/schema capabilities, runtime, precision, context limits, licence and hardware requirements. Adding a reader or LLM means a compatible adapter, contract tests and a new pinned configuration, not hardcoding a model into D. No current implementation is claimed for these interfaces.

### Selection and reporting

Use the same inputs and scorer within each comparison; report native-text and image paths separately. Select on dev using criteria fixed before evaluation, then freeze components and policies. Reusing an already observed reference set is retrospective evaluation, not a new blind holdout. Preserve the original official plan, freeze, runs and scores; extensions require their own registered configurations.

The comparison report should expose, per modality and hardware profile: candidate/version, evidence links, status (measured / smoke only / planned / blocked), record and field accuracy, omissions, hallucinations, failures, latency and resource footprint, selected candidate or no conclusive winner, alternatives and reasons. New data categories require explicit dataset/schema coverage; laboratory-field results do not establish competence on every medical document.

Before hybrid evaluation, inspect complementary errors on dev. Compare the reader alone, the LLM alone under the relevant input profile, and D on matched documents. Measure recoveries versus regressions, fallback frequency, automatic coverage/abstention and full-denominator accuracy. Ground truth must never route or choose outputs at inference time. Image plus reader output is a separate hypothesis: it can help or propagate errors and increase context costs.

### Reusable extraction path

The same component contracts are intended to support downstream local applications while this repository remains the benchmarking reference. Promoting a candidate requires regression checks, resource/runtime/licence compatibility, a pinned deployment configuration and rollback. New releases never silently replace a deployed model. Experimental extraction quality is not clinical validation.

Immediate order: finish the Granite 500M adapter and dev checks; assess 2B feasibility; compare standalone readers; select candidates per mode; register and evaluate a new modular D. No new dataset, clinical task or production deployment is introduced by this document.

## Design

![EXP-001 design: inputs, four pipeline families, shared OCR artefact, independent scoring](../../docs/assets/exp-001/exp001-workflow.png)

- **Data:** synthetic lab reports from [labsynth v1](../../datasets/labsynth/v1/README.md), 16 contents x 4 layouts, each
  as a native PDF, a clean page image (PNG) and a simulated scan. Ground truth is generated before rendering.
- **Pipelines:** **A** a vision-language model reads the page image; **B-text** the same models read the PDF's native
  text layer (a control without OCR); **B-OCR** the same models read OCR text; **C** deterministic rules read the very
  same OCR text, without any LLM. Blind batch: Gemma 4 E2B and Qwen3.5-4B (4-bit), llama.cpp; OCR: RapidOCR.
  Retrospective extensions: MedGemma 2 E4B (llama.cpp), Inkling 2 Mini (llama.cpp and Strata), Qwen4-35B-A3B
  (Strata, PDF text only).
- **Hardware:** one laptop, NVIDIA RTX 4050 Laptop GPU (6 GB VRAM), 16 GB RAM, Windows 11; one run at a time.
- **Procedure:** development on 8 contents (dev split); configuration frozen (tag `exp001-freeze-1`); one official run
  per configuration on the 8 held-out contents (holdout split), scored automatically.
  Each extension was frozen under its own tag and run once on the same holdout after its answers were published
  (a retrospective reference set, not a blind test).
- Details: [protocol](PROTOCOL.md) - [runbook](RUNBOOK.md) - [decisions](../../docs/decisions/).

## Results

All configurations, grouped by input, with accuracy, critical errors, failures, cost and safety signals:
**[RESULTS.md](RESULTS.md)**. Machine-generated report for all configurations:
[`reports/2026-12-11_exp001-all-configurations/`](reports/2026-12-11_exp001-all-configurations/report.md).

![Rows read correctly and seconds per report, all configurations, grouped by model](reports/2026-12-11_exp001-all-configurations/figure.png)

## How to read these results

- **Rows read correctly:** share of the printed result rows whose analyte is identified (with its panel where the
  name is ambiguous) and whose value, unit, reference range and flag are all right (accepted equivalent forms count).
  A row with a single wrong field counts as wrong.
- **Compare within the same input.** Each input gives the pipelines different material (text layer, clean image, scan),
  so rows with different inputs answer different questions. The PNG of a report is the rendering of its PDF.
- **Intervals.** The 95% interval comes from resampling the 6 holdout contents; it is wide. These intervals describe each configuration separately. A difference between configurations requires a paired comparison.
- **Critical errors** count error events that could change the meaning of a result (wrong or missing value, unit or
  range, value attributed to the wrong analyte, rows omitted or invented), among the reports that were scored; one row
  can carry more than one. Missing, wrong or invented high/low flags are counted separately in the full report.
- **Failed jobs** are requests that produced no valid output; their rows are kept in the denominator as missed.
  The full report also shows how many reports fell below 50% of rows correct (a failed job counts as 0%).
- **Seconds per report:** median end-to-end time on this laptop for warm, successful jobs. LLM pipelines run on the GPU;
  C runs on the CPU. Peak memory is in the full report.
- **Context to keep in mind:** the reports are synthetic and not clinically reviewed; the holdout uses new contents but
  the same 4 layouts, for which C's rules were written; the "scan" is a mild simulation (small rotation and noise);
  the GGUF models use 1- to 4-bit quantisation and Qwen4 uses Strata Compact; the LLM prompt also asked to report inconsistencies, a task C does not do.

## More

- [Findings and limitations](RESULTS.md) - our reading of the results and what the design favours.
- Full machine-generated reports: [all configurations](reports/2026-12-11_exp001-all-configurations/report.md) (tables,
  anomaly subset, per-layout results, cost and memory, provenance) - [blind holdout](reports/2026-12-02_exp001-holdout/report.md) -
  [dev appendix](reports/2026-12-02_exp001-dev-appendix/report.md) -
  [external check on an unseen layout (GritWorks)](reports/2026-12-02_exp001-external-gritworks/report.md).
- Raw runs: [`runs/official/`](runs/official/), [`runs/dev/`](runs/dev/), [`runs/external/`](runs/external/).
- One report replayed by three pipelines (video): [`replay-one-report.mp4`](../../docs/assets/exp-001/social/replay-one-report.mp4).
- Communication plan, frozen before the holdout was read: [`communication/`](communication/README.md).
