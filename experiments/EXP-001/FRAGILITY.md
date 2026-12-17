# Compare paired extraction outcomes across two renditions

Use `omai fragility` to compare two renditions of **the same synthetic report**
from one existing development run. No model or OCR is invoked. For example:

```sh
uv sync --frozen
uv run --frozen omai fragility \
  experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6 \
  --dataset datasets/labsynth/v1 --reference png --comparison scan \
  --docs C001-L1 C002-L1 C003-L1 > ../fragility-sample.json
```

The pair key is the benchmark's document ID and stable ground-truth row ID,
never output position. The existing scorer independently aligns each prediction
to ground truth and supplies `record_correct`, match tier and critical flags.
The scorer can use context and relative position as tie-breakers. Repeated
ground-truth analyte names are flagged in the row output; treat those matches
as context-dependent, not independently verified. Duplicate ground-truth row
IDs are rejected, while duplicate or hallucinated predictions are counted on
each side and never assigned a transition. The report does not compare
different document IDs, even if they share the same content.

The denominator for the four transition counts is all ground-truth rows of
documents with both jobs planned in the ledger. Unpaired documents are listed
explicitly and not counted. A missing, failed, malformed or schema-invalid
planned output counts as wrong for every ground-truth row on that side in the
strict view. Review per-side job status and extra prediction counts; transitions
alone do not measure fabrication. Conditional fragility is
correct-to-wrong / all reference-correct rows, or null if none.

In this example, 91 paired rows across three reports yielded 1 correct-to-wrong,
3 wrong-to-correct, 7 stayed wrong, 80 stayed correct, and conditional
fragility of 1/81. This is a small workflow check, not a held-out experiment,
comparison across models, or evidence of clinical reliability.
