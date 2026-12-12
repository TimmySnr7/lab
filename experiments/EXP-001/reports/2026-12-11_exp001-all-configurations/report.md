# EXP-001 - all configurations on the LabSynth v1 holdout

> Synthetic data, not clinically reviewed. exp001-freeze-1 is the blind holdout; every other freeze is a retrospective extension run after the holdout answers were published. One laptop (RTX 4050 Laptop GPU, 6 GB VRAM, 16 GB RAM).

## Scope

All EXP-001 configurations on the published LabSynth holdout: the original blind batch (exp001-freeze-1) and three retrospective extensions (MedGemma 2 E4B, Inkling 2 Mini, Qwen4-35B-A3B Compact), each run under its own freeze. Run directories of official attempts that are not included are not published; their reservations are, and each is listed below with its reason.

- `exp001-freeze-1` (bbb4f98c) - blind holdout - 7 configurations included
- `exp001-freeze-medgemma-1` (184684d7) - retrospective - 3 configurations included
- `exp001-freeze-inkling-1` (e967b137) - retrospective - 2 configurations included
- `exp001-freeze-inkling-2` (248184ed) - retrospective - 0 configurations included
- `exp001-freeze-qwen4-1` (3b33c001) - retrospective - 0 configurations included
- `exp001-freeze-strata-json-1` (7ce1a73b) - retrospective - 0 configurations included
- `exp001-freeze-strata-json-2` (53cd325c) - retrospective - 1 configuration included
- `exp001-freeze-strata-json-3` (ad9994a8) - retrospective - 2 configurations included

### Caveats

- `B-textlayer-qwen4-35b-a3b-compact-strata`: ran below Strata's stated memory requirement for this model (about 24 GB): 35.7% of the experts and the PLE table stayed on the SSD (about 1,048 s of total disk wait), and Strata placed the experts from a usage profile already on the machine (28,801 tokens, origin not recorded). Its time per report is a property of this laptop and of that state, not of the model.

Split: holdout.

![figure](figure.png)

## Headline (strict end-to-end, coherent documents)

| configuration | split | rendition | jobs | jobs_scored | median_s_per_coherent_report | jobs_failed_or_invalid | gt_rows | correct | incorrect | omitted | rows_in_failed_jobs | correct_pct | correct_pct_ci | full_fidelity_pct | core_exact_pct | row_exact_pct | critical_analyte_wrong | critical_context_wrong | critical_misattribution | critical_range_fabricated | critical_range_missing | critical_range_wrong | critical_row_fabricated | critical_row_omitted | critical_unit_fabricated | critical_unit_missing | critical_unit_wrong | critical_value_missing | critical_value_wrong | flag_missing | flag_wrong | flag_fabricated | hallucinated | duplicates | blank_control_results | blank_control_doc_fields_fabricated |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B-textlayer-gemma4-e2b | holdout | pdf | 24 | 24 | 32.2 | 0 | 656 | 635 | 9 | 12 | 0 | 96.8 | 96.8 [92.7-99.4] | 92.8 | 97.0 | 92.8 | 0 | 1 | 0 | 0 | 0 | 0 | 4 | 12 | 2 | 2 | 0 | 0 | 0 | 4 | 0 | 4 | 0 | 4 | 5 | 3 |
| B-textlayer-qwen3.5-4b | holdout | pdf | 24 | 23 | 52.1 | 1 | 656 | 574 | 54 | 0 | 28 | 87.5 | 87.5 [79.0-95.9] | 86.1 | 86.0 | 84.0 | 0 | 0 | 0 | 0 | 6 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 47 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B-textlayer-medgemma2-e4b-iq2-m | holdout | pdf | 24 | 24 | 51.5 | 0 | 656 | 653 | 3 | 0 | 0 | 99.5 | 99.5 [98.7-100.0] | 97.6 | 99.5 | 96.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| B-textlayer-inkling2-mini-iq1-s-llamacpp | holdout | pdf | 24 | 24 | 218.6 | 0 | 656 | 656 | 0 | 0 | 0 | 100.0 | 100.0 [100.0-100.0] | 98.5 | 100.0 | 97.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B-textlayer-inkling2-mini-iq1-s-strata | holdout | pdf | 24 | 24 | 352.8 | 0 | 656 | 656 | 0 | 0 | 0 | 100.0 | 100.0 [100.0-100.0] | 98.5 | 100.0 | 93.6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B-textlayer-qwen4-35b-a3b-compact-strata | holdout | pdf | 24 | 24 | 137.1 | 0 | 656 | 638 | 18 | 0 | 0 | 97.3 | 97.3 [94.0-100.0] | 95.6 | 97.3 | 94.5 | 0 | 0 | 0 | 0 | 18 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B-ocr-gemma4-e2b | holdout | png | 24 | 24 | 35.0 | 0 | 656 | 573 | 64 | 19 | 0 | 87.3 | 87.3 [82.5-92.4] | 82.9 | 70.3 | 67.4 | 3 | 1 | 0 | 0 | 8 | 0 | 5 | 19 | 2 | 7 | 37 | 0 | 2 | 5 | 1 | 9 | 1 | 4 | 5 | 3 |
| B-ocr-gemma4-e2b | holdout | scan | 24 | 24 | 35.8 | 0 | 656 | 573 | 70 | 13 | 0 | 87.3 | 87.3 [84.5-91.3] | 84.3 | 62.0 | 59.8 | 1 | 0 | 0 | 0 | 3 | 0 | 9 | 13 | 3 | 8 | 48 | 0 | 1 | 7 | 1 | 8 | 1 | 8 | 5 | 3 |
| B-ocr-qwen3.5-4b | holdout | png | 24 | 22 | 55.9 | 2 | 656 | 503 | 96 | 1 | 56 | 76.7 | 76.7 [64.8-87.8] | 75.2 | 62.3 | 61.0 | 3 | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 1 | 4 | 39 | 0 | 49 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| B-ocr-qwen3.5-4b | holdout | scan | 24 | 24 | 59.3 | 0 | 656 | 574 | 81 | 1 | 0 | 87.5 | 87.5 [77.7-94.2] | 84.5 | 61.6 | 57.9 | 1 | 0 | 0 | 0 | 6 | 0 | 1 | 1 | 0 | 7 | 44 | 0 | 28 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| B-ocr-medgemma2-e4b-iq2-m | holdout | png | 24 | 24 | 55.2 | 0 | 656 | 605 | 50 | 1 | 0 | 92.2 | 92.2 [87.5-96.3] | 89.9 | 75.0 | 73.0 | 3 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 3 | 6 | 39 | 0 | 2 | 3 | 0 | 0 | 1 | 0 | 0 | 3 |
| B-ocr-medgemma2-e4b-iq2-m | holdout | scan | 24 | 24 | 54.7 | 0 | 656 | 602 | 53 | 1 | 0 | 91.8 | 91.8 [87.3-96.4] | 89.5 | 67.2 | 64.8 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 2 | 7 | 44 | 0 | 1 | 2 | 0 | 1 | 1 | 0 | 0 | 3 |
| C-ocr-rules | holdout | png | 24 | 24 | 3.8 | 0 | 656 | 601 | 50 | 5 | 0 | 91.6 | 91.6 [87.0-95.4] | n/a | 74.2 | n/a | 3 | 0 | 0 | 0 | 0 | 0 | 1 | 5 | 0 | 6 | 40 | 0 | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| C-ocr-rules | holdout | scan | 24 | 24 | 3.8 | 0 | 656 | 599 | 52 | 5 | 0 | 91.3 | 91.3 [87.4-95.0] | n/a | 61.7 | n/a | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 5 | 0 | 6 | 45 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| A-gemma4-e2b | holdout | png | 24 | 24 | 33.9 | 0 | 656 | 614 | 42 | 0 | 0 | 93.6 | 93.6 [90.7-96.6] | 88.4 | 80.6 | 78.2 | 1 | 0 | 0 | 2 | 6 | 0 | 1 | 0 | 2 | 0 | 4 | 0 | 0 | 30 | 0 | 1 | 1 | 0 | 0 | 3 |
| A-gemma4-e2b | holdout | scan | 24 | 24 | 33.4 | 0 | 656 | 581 | 64 | 11 | 0 | 88.6 | 88.6 [86.3-91.3] | 84.6 | 76.5 | 74.5 | 0 | 0 | 1 | 8 | 5 | 21 | 2 | 11 | 3 | 1 | 1 | 1 | 0 | 24 | 0 | 9 | 2 | 0 | 0 | 3 |
| A-qwen3.5-4b | holdout | png | 24 | 24 | 52.8 | 0 | 656 | 575 | 81 | 0 | 0 | 87.7 | 87.7 [64.0-99.5] | 84.3 | 83.8 | 78.5 | 0 | 2 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 72 | 0 | 12 | 0 | 1 | 0 | 0 | 0 | 0 |
| A-qwen3.5-4b | holdout | scan | 24 | 24 | 55.9 | 0 | 656 | 607 | 49 | 0 | 0 | 92.5 | 92.5 [85.0-98.9] | 90.5 | 88.9 | 84.8 | 0 | 0 | 0 | 0 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| A-medgemma2-e4b-iq2-m | holdout | png | 24 | 23 | 52.8 | 1 | 656 | 594 | 34 | 0 | 28 | 90.5 | 90.5 [81.3-96.5] | 85.7 | 60.5 | 56.6 | 0 | 0 | 0 | 0 | 6 | 16 | 0 | 0 | 2 | 0 | 1 | 0 | 1 | 9 | 2 | 0 | 0 | 0 | 47 | 3 |
| A-medgemma2-e4b-iq2-m | holdout | scan | 24 | 24 | 53.1 | 0 | 656 | 614 | 42 | 0 | 0 | 93.6 | 93.6 [91.7-95.8] | 89.3 | 73.9 | 69.8 | 0 | 0 | 0 | 2 | 12 | 17 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 6 | 3 | 2 | 0 | 0 | 47 | 3 |
| A-inkling2-mini-iq1-s-llamacpp | holdout | png | 24 | 24 | 243.2 | 0 | 656 | 652 | 4 | 0 | 0 | 99.4 | 99.4 [98.5-100.0] | 98.0 | 98.6 | 95.1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 |
| A-inkling2-mini-iq1-s-llamacpp | holdout | scan | 24 | 24 | 250.8 | 0 | 656 | 638 | 18 | 0 | 0 | 97.3 | 97.3 [95.5-98.9] | 95.7 | 96.3 | 93.6 | 1 | 0 | 0 | 2 | 2 | 7 | 0 | 0 | 0 | 2 | 1 | 0 | 0 | 1 | 0 | 4 | 0 | 0 | 0 | 0 |
| A-inkling2-mini-iq1-s-strata | holdout | png | 24 | 24 | 408.9 | 0 | 656 | 626 | 30 | 0 | 0 | 95.4 | 95.4 [93.3-97.5] | 93.0 | 94.2 | 71.5 | 1 | 0 | 0 | 2 | 0 | 4 | 0 | 0 | 0 | 6 | 12 | 0 | 1 | 5 | 0 | 5 | 0 | 0 | 0 | 0 |
| A-inkling2-mini-iq1-s-strata | holdout | scan | 24 | 24 | 426.8 | 0 | 656 | 591 | 64 | 1 | 0 | 90.1 | 90.1 [87.6-93.1] | 87.5 | 89.0 | 64.6 | 1 | 0 | 3 | 2 | 3 | 11 | 1 | 1 | 0 | 13 | 18 | 0 | 2 | 4 | 0 | 23 | 0 | 1 | 0 | 0 |

## Anomaly subset: transcription fidelity vs detection

| configuration | split | n | row_flagged | panel_flagged | faithful | corrected | other_error | omitted | faithful_and_row_flagged | corrected_silently | items_items | items_row | items_panel | items_redundant | items_false_alarms | items_on_anomalies | false_alarms_coherent | false_alarms_per_coherent_doc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B-textlayer-gemma4-e2b | holdout | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| B-textlayer-qwen3.5-4b | holdout | 40 | 19 | 0 | 40 | 0 | 0 | 0 | 19 | 0 | 43 | 19 | 0 | 2 | 22 | 21 | 9 | 0.38 |
| B-textlayer-medgemma2-e4b-iq2-m | holdout | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| B-textlayer-inkling2-mini-iq1-s-llamacpp | holdout | 40 | 29 | 0 | 40 | 0 | 0 | 0 | 29 | 0 | 41 | 29 | 0 | 1 | 11 | 30 | 28 | 1.17 |
| B-textlayer-inkling2-mini-iq1-s-strata | holdout | 40 | 31 | 0 | 40 | 0 | 0 | 0 | 31 | 0 | 47 | 31 | 0 | 3 | 13 | 34 | 105 | 4.38 |
| B-textlayer-qwen4-35b-a3b-compact-strata | holdout | 40 | 17 | 0 | 40 | 0 | 0 | 0 | 17 | 0 | 30 | 17 | 0 | 0 | 13 | 17 | 53 | 2.21 |
| B-ocr-gemma4-e2b | holdout | 80 | 0 | 0 | 76 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| B-ocr-qwen3.5-4b | holdout | 80 | 26 | 0 | 71 | 0 | 4 | 5 | 24 | 0 | 43 | 26 | 0 | 3 | 14 | 29 | 170 | 3.54 |
| B-ocr-medgemma2-e4b-iq2-m | holdout | 80 | 0 | 0 | 76 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| C-ocr-rules | holdout | 80 | n/a | n/a | 76 | 0 | 4 | 0 | n/a | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| A-gemma4-e2b | holdout | 80 | 0 | 0 | 69 | 1 | 10 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| A-qwen3.5-4b | holdout | 80 | 50 | 1 | 66 | 0 | 4 | 10 | 50 | 0 | 86 | 50 | 1 | 3 | 32 | 54 | 117 | 2.44 |
| A-medgemma2-e4b-iq2-m | holdout | 80 | 0 | 0 | 71 | 4 | 5 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0 |
| A-inkling2-mini-iq1-s-llamacpp | holdout | 80 | 59 | 0 | 80 | 0 | 0 | 0 | 59 | 0 | 80 | 59 | 0 | 0 | 21 | 59 | 138 | 2.88 |
| A-inkling2-mini-iq1-s-strata | holdout | 80 | 60 | 0 | 76 | 0 | 4 | 0 | 56 | 0 | 96 | 60 | 0 | 6 | 30 | 66 | 188 | 3.92 |

## Reliability details (strict, all documents)

| configuration | detection_p | detection_r | detection_f1 | correct_p | correct_r | correct_f1 | duplicates | flags_missing | flags_fabricated | panel_ok_pct | comment_ok_pct | documents | docs_all_rows_correct | docs_full_fidelity | page_traceability_pct | scores_verified | input_docs_verified |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B-textlayer-gemma4-e2b | 0.993 | 0.983 | 0.988 | 0.967 | 0.957 | 0.962 | 4 | 5 | 5 | 96.9 | 97.7 | 32 | 17 | 8 | n/a | yes (end-to-end) | yes |
| B-textlayer-qwen3.5-4b | 1.0 | 0.967 | 0.983 | 0.936 | 0.905 | 0.92 | 0 | n/a | n/a | 99.9 | 98.5 | 32 | 25 | 19 | n/a | yes (end-to-end) | yes |
| B-textlayer-medgemma2-e4b-iq2-m | 1.0 | 1.0 | 1.0 | 0.997 | 0.997 | 0.997 | 0 | 3 | n/a | 100.0 | 98.3 | 32 | 29 | 18 | n/a | yes (end-to-end) | yes |
| B-textlayer-inkling2-mini-iq1-s-llamacpp | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 0 | n/a | n/a | 100.0 | 98.6 | 32 | 32 | 22 | n/a | yes (end-to-end) | yes |
| B-textlayer-inkling2-mini-iq1-s-strata | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 0 | n/a | n/a | 100.0 | 98.6 | 32 | 32 | 25 | n/a | yes (end-to-end) | yes |
| B-textlayer-qwen4-35b-a3b-compact-strata | 1.0 | 1.0 | 1.0 | 0.973 | 0.973 | 0.973 | 0 | n/a | n/a | 100.0 | 98.2 | 32 | 28 | 20 | n/a | yes (end-to-end) | yes |
| B-ocr-gemma4-e2b | 0.99 | 0.981 | 0.986 | 0.876 | 0.868 | 0.872 | 12 | 14 | 25 | 98.6 | 97.7 | 64 | 9 | 1 | n/a | yes (end-to-end) | yes |
| B-ocr-qwen3.5-4b | 0.999 | 0.949 | 0.973 | 0.874 | 0.831 | 0.852 | 0 | 1 | n/a | 100.0 | 98.0 | 64 | 13 | 3 | n/a | yes (end-to-end) | yes |
| B-ocr-medgemma2-e4b-iq2-m | 0.999 | 0.999 | 0.999 | 0.923 | 0.923 | 0.923 | 0 | 5 | 1 | 100.0 | 98.0 | 64 | 21 | 8 | n/a | yes (end-to-end) | yes |
| C-ocr-rules | 0.999 | 0.99 | 0.994 | 0.923 | 0.915 | 0.919 | 0 | n/a | n/a | 100.0 | n/a | 64 | 13 | n/a | n/a | yes (end-to-end) | yes |
| A-gemma4-e2b | 0.998 | 0.994 | 0.996 | 0.898 | 0.894 | 0.896 | 0 | 80 | 20 | 100.0 | 98.3 | 64 | 20 | 9 | 100.0 | yes (end-to-end) | yes |
| A-qwen3.5-4b | 1.0 | 0.968 | 0.984 | 0.908 | 0.88 | 0.894 | 0 | 20 | 1 | 98.6 | 98.0 | 64 | 49 | 34 | 100.0 | yes (end-to-end) | yes |
| A-medgemma2-e4b-iq2-m | 1.0 | 0.984 | 0.992 | 0.939 | 0.925 | 0.932 | 0 | 23 | 8 | 100.0 | 98.5 | 64 | 13 | 6 | 100.0 | yes (end-to-end) | yes |
| A-inkling2-mini-iq1-s-llamacpp | 1.0 | 1.0 | 1.0 | 0.984 | 0.984 | 0.984 | 0 | 2 | 11 | 100.0 | 98.5 | 64 | 51 | 31 | 100.0 | yes (end-to-end) | yes |
| A-inkling2-mini-iq1-s-strata | 0.999 | 0.999 | 0.999 | 0.927 | 0.927 | 0.927 | 1 | 15 | 41 | 99.9 | 97.9 | 64 | 18 | 10 | 100.0 | yes (end-to-end) | yes |

## Record-correct rate by layout (lenient)

| configuration | layout | correct_pct_lenient |
|---|---|---|
| B-textlayer-gemma4-e2b | L1 | 95.5 |
| B-textlayer-gemma4-e2b | L2 | 96.4 |
| B-textlayer-gemma4-e2b | L3 | 93.7 |
| B-textlayer-gemma4-e2b | L4 | 97.3 |
| B-textlayer-qwen3.5-4b | L1 | 99.5 |
| B-textlayer-qwen3.5-4b | L2 | 78.8 |
| B-textlayer-qwen3.5-4b | L3 | 99.1 |
| B-textlayer-qwen3.5-4b | L4 | 84.7 |
| B-textlayer-medgemma2-e4b-iq2-m | L1 | 99.5 |
| B-textlayer-medgemma2-e4b-iq2-m | L2 | 100.0 |
| B-textlayer-medgemma2-e4b-iq2-m | L3 | 99.5 |
| B-textlayer-medgemma2-e4b-iq2-m | L4 | 99.5 |
| B-textlayer-inkling2-mini-iq1-s-llamacpp | L1 | 100.0 |
| B-textlayer-inkling2-mini-iq1-s-llamacpp | L2 | 100.0 |
| B-textlayer-inkling2-mini-iq1-s-llamacpp | L3 | 100.0 |
| B-textlayer-inkling2-mini-iq1-s-llamacpp | L4 | 100.0 |
| B-textlayer-inkling2-mini-iq1-s-strata | L1 | 100.0 |
| B-textlayer-inkling2-mini-iq1-s-strata | L2 | 100.0 |
| B-textlayer-inkling2-mini-iq1-s-strata | L3 | 100.0 |
| B-textlayer-inkling2-mini-iq1-s-strata | L4 | 100.0 |
| B-textlayer-qwen4-35b-a3b-compact-strata | L1 | 97.3 |
| B-textlayer-qwen4-35b-a3b-compact-strata | L2 | 100.0 |
| B-textlayer-qwen4-35b-a3b-compact-strata | L3 | 91.9 |
| B-textlayer-qwen4-35b-a3b-compact-strata | L4 | 100.0 |
| B-ocr-gemma4-e2b | L1 | 84.9 |
| B-ocr-gemma4-e2b | L2 | 90.3 |
| B-ocr-gemma4-e2b | L3 | 86.7 |
| B-ocr-gemma4-e2b | L4 | 85.1 |
| B-ocr-qwen3.5-4b | L1 | 90.1 |
| B-ocr-qwen3.5-4b | L2 | 72.3 |
| B-ocr-qwen3.5-4b | L3 | 82.7 |
| B-ocr-qwen3.5-4b | L4 | 87.4 |
| B-ocr-medgemma2-e4b-iq2-m | L1 | 90.1 |
| B-ocr-medgemma2-e4b-iq2-m | L2 | 93.5 |
| B-ocr-medgemma2-e4b-iq2-m | L3 | 89.2 |
| B-ocr-medgemma2-e4b-iq2-m | L4 | 96.6 |
| C-ocr-rules | L1 | 89.2 |
| C-ocr-rules | L2 | 92.6 |
| C-ocr-rules | L3 | 88.1 |
| C-ocr-rules | L4 | 96.2 |
| A-gemma4-e2b | L1 | 89.0 |
| A-gemma4-e2b | L2 | 92.8 |
| A-gemma4-e2b | L3 | 93.2 |
| A-gemma4-e2b | L4 | 82.4 |
| A-qwen3.5-4b | L1 | 94.6 |
| A-qwen3.5-4b | L2 | 92.1 |
| A-qwen3.5-4b | L3 | 78.8 |
| A-qwen3.5-4b | L4 | 86.3 |
| A-medgemma2-e4b-iq2-m | L1 | 90.8 |
| A-medgemma2-e4b-iq2-m | L2 | 92.3 |
| A-medgemma2-e4b-iq2-m | L3 | 95.0 |
| A-medgemma2-e4b-iq2-m | L4 | 91.7 |
| A-inkling2-mini-iq1-s-llamacpp | L1 | 99.3 |
| A-inkling2-mini-iq1-s-llamacpp | L2 | 98.6 |
| A-inkling2-mini-iq1-s-llamacpp | L3 | 99.8 |
| A-inkling2-mini-iq1-s-llamacpp | L4 | 95.7 |
| A-inkling2-mini-iq1-s-strata | L1 | 95.3 |
| A-inkling2-mini-iq1-s-strata | L2 | 91.2 |
| A-inkling2-mini-iq1-s-strata | L3 | 95.3 |
| A-inkling2-mini-iq1-s-strata | L4 | 89.2 |

## Cost

| configuration | load_time_s | ocr_load_time_s | first_request_s | first_document_s | median_s_per_document | median_s_per_page | median_preprocess_s | median_warm_repeat_s | median_decode_tok_s | median_output_tokens_per_page | median_prompt_tokens_per_request | jobs_not_ok | requests_truncated | vram_peak_mib | vram_delta_mib | server_rss_peak_gib | pipeline_rss_peak_gib | ocr_process_peak_gib | deployment_gb | model_runtime_gb | model_files_gb | python_env_gb | download_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B-textlayer-gemma4-e2b | 2.98 | n/a | 25.34 | 25.43 | 32.35 | 32.21 | 0.02 | n/a | 68.96 | 2266.0 | 1392.5 | 0 | 0 | 1799 | 1799 | 3.49 | 3.57 | n/a | 4.59 | 4.59 | 3.18 | 0.39 | 3.93 |
| B-textlayer-qwen3.5-4b | 2.74 | n/a | 41.27 | 41.3 | 52.79 | 52.11 | 0.02 | n/a | 43.63 | 2250 | 1409 | 1 | 1 | 3537 | 3537 | 8.07 | 8.14 | n/a | 4.32 | 4.32 | 2.91 | 0.39 | 3.66 |
| B-textlayer-medgemma2-e4b-iq2-m | 3.26 | n/a | 42.2 | 42.25 | 51.59 | 51.38 | 0.02 | n/a | 43.97 | 2266.5 | 1392.5 | 0 | 0 | 3049 | 3049 | 7.01 | 7.07 | n/a | 4.95 | 4.95 | 3.55 | 0.38 | 4.29 |
| B-textlayer-inkling2-mini-iq1-s-llamacpp | 11.77 | n/a | 181.99 | 182.07 | 226.3 | 220.16 | 0.02 | n/a | 13.15 | 2887.5 | 1672.0 | 0 | 0 | 4639 | 4639 | 9.89 | 9.95 | n/a | 8.63 | 8.63 | 7.76 | 0.16 | 8.45 |
| B-textlayer-inkling2-mini-iq1-s-strata | 56.88 | n/a | 265.36 | 265.44 | 349.48 | 334.17 | 0.05 | n/a | 6.9 | 2308.5 | 2790.0 | 0 | 0 | 4509 | 4509 | 5.46 | 7.55 | n/a | 8.57 | 8.57 | 7.76 | 0.16 | n/a |
| B-textlayer-qwen4-35b-a3b-compact-strata | 44.89 | n/a | 115.34 | 115.44 | 138.52 | 136.0 | 0.03 | n/a | 19.45 | 2245.0 | 2165.0 | 0 | 0 | 3696 | 3696 | 7.4 | 7.64 | n/a | 24.4 | 24.4 | 23.01 | 0.16 | n/a |
| B-ocr-gemma4-e2b | 4.16 | 1.77 | 26.28 | 32.48 | 36.24 | 35.67 | 3.82 | n/a | 70.93 | 2274.0 | 1362.5 | 0 | 0 | 1801 | 1801 | 4.5 | 4.94 | 0.7 | 4.62 | 4.59 | 3.18 | 0.39 | 3.93 |
| B-ocr-qwen3.5-4b | 3.35 | 1.77 | 79.41 | 85.44 | 61.23 | 57.06 | 3.79 | n/a | 43.57 | 2469 | 1407 | 3 | 3 | 3618 | 3618 | 7.76 | 7.83 | 0.7 | 4.35 | 4.32 | 2.91 | 0.39 | 3.66 |
| B-ocr-medgemma2-e4b-iq2-m | 3.19 | 1.77 | 43.09 | 49.22 | 55.33 | 54.5 | 3.81 | n/a | 44.19 | 2266.5 | 1362.5 | 0 | 0 | 3051 | 3051 | 9.1 | 9.16 | 0.7 | 4.99 | 4.95 | 3.55 | 0.38 | 4.29 |
| C-ocr-rules | 0.0 | 1.77 | 0.01 | 6.03 | 3.76 | 3.67 | 3.77 | n/a | n/a | n/a | n/a | 0 | 0 | n/a | n/a | n/a | 0.07 | 0.7 | 0.03 | n/a | n/a | 0.39 | n/a |
| A-gemma4-e2b | 3.7 | n/a | 27.63 | 27.65 | 34.06 | 33.77 | 0.0 | n/a | 68.22 | 2267.0 | 1589.0 | 0 | 0 | 3280 | 3280 | 4.71 | 4.79 | n/a | 5.58 | 5.58 | 4.17 | 0.39 | 4.92 |
| A-qwen3.5-4b | 3.57 | n/a | 51.6 | 51.62 | 57.46 | 53.83 | 0.01 | n/a | 43.51 | 2336.0 | 1592.0 | 2 | 2 | 4355 | 4355 | 8.09 | 8.17 | n/a | 4.99 | 4.99 | 3.58 | 0.39 | 4.33 |
| A-medgemma2-e4b-iq2-m | 4.86 | n/a | 43.64 | 43.69 | 53.53 | 52.91 | 0.01 | n/a | 43.96 | 2259 | 1589 | 1 | 0 | 4529 | 4529 | 7.86 | 7.94 | n/a | 5.94 | 5.94 | 4.54 | 0.38 | 5.29 |
| A-inkling2-mini-iq1-s-llamacpp | 10.23 | n/a | 197.76 | 197.79 | 261.49 | 250.55 | 0.0 | n/a | 13.27 | 3027.0 | 1626.0 | 0 | 0 | 4787 | 4787 | 9.95 | 10.01 | n/a | 9.27 | 9.27 | 8.4 | 0.16 | 9.09 |
| A-inkling2-mini-iq1-s-strata | 67.44 | n/a | 326.22 | 326.24 | 422.39 | 403.21 | 0.01 | n/a | 7.5 | 2212.0 | 1653.0 | 0 | 0 | 4509 | 4509 | 8.16 | 9.43 | n/a | 9.2 | 9.2 | 8.4 | 0.16 | n/a |

## Notes

- Peak VRAM is whole-device memory.used (nvidia-smi); delta = peak - idle before load.
- Correct = value, unit, reference range and flag equivalent to GT, plus panel context when the analyte name is ambiguous (scorer 1.0.0). Full fidelity also requires analyte name, panel and comment.
- Intervals: 95% cluster bootstrap over contents, shown only with at least 5 contents per cell.
- Compare configurations only within the same rendition: png is the clean page image, scan the simulated scan, pdf the native text layer. The one declared exception is B-textlayer (pdf) vs B-OCR (png) with the same model (the png is the rendering of that pdf): the two differ in the reading step and in line reconstruction, so the gap is not OCR alone.
- Layout table uses the lenient view.
- Headline columns reconcile: correct + incorrect + omitted + rows_in_failed_jobs = gt_rows; error counts are from scored (status ok, schema-valid) jobs only.
- Core exact = identical name, value, unit, range, flag; row exact adds panel and comment.
- Critical errors also count printed rows omitted (row_omitted) and rows never printed (row_fabricated). Flag errors (missing, wrong, fabricated H/L flags) are shown next to them, not inside them.
- The anomaly table uses the strict view: failed or schema-invalid jobs earn no fidelity or flag credit.
- Anomaly flags: row_flagged = an inconsistency item names the anomalous row or a formula input (one item per anomaly); panel_flagged = only the panel was named. Explanations are not judged automatically; they are stored in scores/anomalies.jsonl for human review.
- n/a = not attempted by design (C extracts result rows only).
- Latency medians use successful jobs only; jobs_not_ok and requests_truncated show what they exclude.
- median_s_per_coherent_report is the median end-to-end time of warm predictions on coherent documents that were scored (status ok, schema-valid), per rendition.
- Deployment disk: deployment_gb = model files used + runtime directory + OCR models (OCR pipelines); the harness Python environment is python_env_gb, never added to it (runs made before 2026-11-30 used a different definition: see disk.scope in their run.json).
- OCR memory: ocr_process_peak_gib is the runner-process peak while OCR ran in-process; runs reusing artefacts (second B-OCR arm, C) carry the source run's value, because their own pipeline RSS excludes OCR.
- Shared OCR: consumer runs include the OCR time recorded in the immutable source artefact plus current artefact-load/projection time in preprocessing; cache reuse is not reported as zero-cost OCR.
- Provenance: 'end-to-end' = scoring chain and inference input documents verified against dataset manifest and disk; 'scores only' = scoring chain intact but input document hashes not recorded by the runner; 'legacy' = no score manifest (pre-release scorer).

> **Publication mode**: all runs have verified end-to-end provenance (scoring chain and input documents verified against dataset manifest and disk).

## Not included

- `B-textlayer-inkling2-mini-iq1-s-strata` - exp001-freeze-inkling-1 - 20261210T072755Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_45da55 - Strata ran without its JSON mode (prompt-only); superseded under exp001-freeze-strata-json-2
- `A-inkling2-mini-iq1-s-strata` - exp001-freeze-inkling-1 - 20261210T103138Z_A-inkling2-mini-iq1-s-strata_holdout_e4daaf - Strata started without its picture reader (every request HTTP 400) and ran without its JSON mode (prompt-only); superseded under exp001-freeze-strata-json-3
- `A-inkling2-mini-iq1-s-strata` - exp001-freeze-inkling-2 - no run - never started (superseded by the move to Strata's JSON mode); completed under exp001-freeze-strata-json-3
- `B-textlayer-qwen4-35b-a3b-compact-strata` - exp001-freeze-qwen4-1 - 20261210T103458Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_6a477d - Strata ran without its JSON mode (prompt-only); superseded under exp001-freeze-strata-json-3
- `B-textlayer-inkling2-mini-iq1-s-strata` - exp001-freeze-strata-json-1 - 20261210T200147Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_118df8 - stopped before the first request; completed under exp001-freeze-strata-json-2 (its reservation still reads 'started', as the runner left it)
- `A-inkling2-mini-iq1-s-strata` - exp001-freeze-strata-json-1 - no run - not attempted under this freeze; completed under exp001-freeze-strata-json-3
- `B-textlayer-qwen4-35b-a3b-compact-strata` - exp001-freeze-strata-json-1 - no run - not attempted under this freeze; completed under exp001-freeze-strata-json-3
- `A-inkling2-mini-iq1-s-strata` - exp001-freeze-strata-json-2 - no run - not attempted under this freeze; completed under exp001-freeze-strata-json-3
- `B-textlayer-qwen4-35b-a3b-compact-strata` - exp001-freeze-strata-json-2 - 20261210T232636Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_33bcd0 - interrupted by an operating-system restart; completed under exp001-freeze-strata-json-3 (its reservation still reads 'started', as the runner left it)
- `B-textlayer-inkling2-mini-iq1-s-strata` - exp001-freeze-strata-json-3 - no run - not attempted under this freeze; completed under exp001-freeze-strata-json-2

## Provenance

- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/run.json` sha256 `9d79c53d9faf7e65a1b487ce6e13a9f8b09cf381c333759b4cf1f7335dd36b16`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/jobs.json` sha256 `854f87f9c214736af7d6430d21a5c514a528c61014b0a92476df32291bc1e1fb`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/aggregate.json` sha256 `e4139377be07496210c487d8d17421c9d4979881539fee194f4ef5e3058f9097`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/documents.jsonl` sha256 `b4b56d1b04ec38e0b81fde7a439b26ced143259d4535954ee6c84f2ce68eef97`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/records.jsonl` sha256 `5029fe5e8f5b46ed3696101a8ff2701677383fae916538add0ebe922e623ed4c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/anomalies.jsonl` sha256 `36d0f7f1d4e33bf73c9a71d4fc818dbea93f980df30d036bef276a44c67c37a7`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/scores/manifest.json` sha256 `51362747daffe222ccd281280ff45ce57904beea30c3693299b4a8c8a23fe60a`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C007-L1__pdf.json` sha256 `2b5f6ad1f212098c71bab706ada71c1cb23b11fd1c7f6da32c042df336a43d3b`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C007-L2__pdf.json` sha256 `1982ea40b3a8212ab866329c8b60afcb2655c7b83a1b2ffc47966806d5f3116f`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C007-L3__pdf.json` sha256 `e2723d11e0b95d01a17b04acf9425b85cfbc20396b7460a147de873d78ee22b9`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C007-L4__pdf.json` sha256 `61e3c7cf1baab16333cf4d48300f8b6dc0cf1d79589ac743d79afc318ab82afd`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C008-L1__pdf.json` sha256 `2d7127995a5dc36fd29be134c66491b8fdf686796b45ea5c1cf1614ae07cc2de`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C008-L2__pdf.json` sha256 `01ee7ded4e4286a297f7929ca95d6fb44b0c35c2029fc4b2e8df21f48c3aee0f`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C008-L3__pdf.json` sha256 `d830c3c71e8e07846232a8989863078534e2b87aa221d0cda26b604a8f24a146`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C008-L4__pdf.json` sha256 `d4171150331c2bbfdb3c54f84f72cad4d0fb441c88d52c6871f3e1d8d714a65c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C009-L1__pdf.json` sha256 `e740c704d0b32ae6f6f7f50448e8af12ba49b051a1a3fbde2d2e89a073c6784a`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C009-L2__pdf.json` sha256 `77c5b7d53278862771099bdbce27d4f4b3ee39c5e278052e81eda1b1fa16e9e6`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C009-L3__pdf.json` sha256 `6bec3518aa18e861dfda39537b04b45c82dda425674fcba4c71f7380d770008b`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C009-L4__pdf.json` sha256 `770220f38bc365c8258b0c9d0ad913a049e32044cc26e495ce13a60697057250`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C010-L1__pdf.json` sha256 `2afa721e9f3a3a4999422409215ce5238d5112d54e59e87d4d9b44851958ed29`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C010-L2__pdf.json` sha256 `249984c3eba37d00549719c5b220f38ee7c65bee0dabee2564c7a8a27a3d0b21`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C010-L3__pdf.json` sha256 `a60de6492873498cc5f7eecb485860aa9b0fa9dc959da9109e6fc51672a2a2af`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C010-L4__pdf.json` sha256 `f32e8dc8294fa23c0156ed99f9d9216298c3f069c433d48fed46ecb441ef550b`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C011-L1__pdf.json` sha256 `c337067de2c182f811e31d9822274085112c9251dd2b95a495276e42a1e57f12`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C011-L2__pdf.json` sha256 `794d53198dfd3c0d3fce17c37165dbeee41be86f951a17251ffc26c02108a981`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C011-L3__pdf.json` sha256 `2f8affd4cc30eeac43eb8600971836abe1f33611a8573269f71e3ef2ce4c96ce`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C011-L4__pdf.json` sha256 `54c14202d04269d837e720cbf56f1fdb9b021ab6795a87a29abd34e1822b3dcf`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C012-L1__pdf.json` sha256 `5c6d55ae1f4cedd359a48f0fd28fb0620b1f3932042193ce4dd8ec2095c0155d`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C012-L2__pdf.json` sha256 `db894f4a8f39c6e84d6cf7e6df9ccf5caa2882d8561bead3ce9999696270598c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C012-L3__pdf.json` sha256 `0b1781d454136e0712c3baff52e354d4e86770d09df52f108c8690da50f9a18c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/C012-L4__pdf.json` sha256 `1ee7a158cea8d9754abbb074fe96aca70dc5ede7b5e99b8caf36be634c9f978b`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X003-L1__pdf.json` sha256 `3c5a1fc78b4e42f8a0436633e870bba826018d1d8c3e42c6fe4c3edb6e368d0f`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X003-L2__pdf.json` sha256 `d41da01dc440c7b9cac24bc98394c21b53aa34f484797eb7d8e90e80a5aaac46`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X003-L3__pdf.json` sha256 `6d66a5c370cdf3e5b863bb160cb766c13009cd9b00adaf55134abd77b25bf931`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X003-L4__pdf.json` sha256 `340cbb4524aed96ca72c7a23d205672b5f858660648cda4c7aa6f443b82cef60`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X004-L1__pdf.json` sha256 `d9e847d25bd1829fa8812f92dfd9ca6240a13deec79ce24ca13384e2bd1de294`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X004-L2__pdf.json` sha256 `64bf7022e0715bade8eec09b660cb939025ca0b42a5a48379d43b27b09b1330c`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X004-L3__pdf.json` sha256 `6673cb2ce965d8a51ee4b42a066d6bf64719e1de74d90c2022a09f4b4565476a`
- `experiments/EXP-001/runs/official/20261202T003448Z_B-textlayer-gemma4-e2b_holdout_e9bba1/predictions/X004-L4__pdf.json` sha256 `873cf555ca3507ca376de4c7fd78eadac7d928a9b97ea9317367d100f3868e7f`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/run.json` sha256 `b4878ea90fe40f27f073519e7b46b034e820bf208e431d637f5406b230d64ac6`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/jobs.json` sha256 `854f87f9c214736af7d6430d21a5c514a528c61014b0a92476df32291bc1e1fb`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/aggregate.json` sha256 `29e3e515202c01a6687169c43f40ce3ea11a4043a8d2e9402d6d60608ed7b72b`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/documents.jsonl` sha256 `7db96d5555356286fcaa27425154ed4db71075c598002114bd6ba61ebbcfa3ef`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/records.jsonl` sha256 `0a4485f7b99bf62ccc2779f74bc5b10798351f9f060a2634a17922e5044a944f`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/anomalies.jsonl` sha256 `4c434faaefc36a63384e9f4577a082e9ebd24782b668430dfba86924335345cf`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/scores/manifest.json` sha256 `312473693f329fc900cca04dc41acf97ceba2be73aae3b0ce8cfa0916eb9e533`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C007-L1__pdf.json` sha256 `8616115dbb0f46363d0a4308d969e9877efb13ae3257c51781cc37b4adfba2ed`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C007-L2__pdf.json` sha256 `d44f0440d34450bda8832880fcd25898daaa279a128a0b2adbeed05d93861a00`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C007-L3__pdf.json` sha256 `50a2a0b313b73984292ec2791eb2bde027b263eebd2ab1cca40ee7ace6e2431e`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C007-L4__pdf.json` sha256 `abd0c1e2e21989af7013611c3c563ad03e0362af533632ad42dcf3bfdbdd9b09`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C008-L1__pdf.json` sha256 `bd80c14b050228f043d8b848d89f43e698f67d55c17c5884f7305bdb531f71d6`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C008-L2__pdf.json` sha256 `0ee92fc10230f0745649367bddee8f7146b95750e8de434587f8579770807e46`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C008-L3__pdf.json` sha256 `b72e71c42d177059d68bbd6958ec1c7bd3e894a5c91814d0fad04a8d117ba3ed`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C008-L4__pdf.json` sha256 `595428372d5fa2304f7302bc08b7c7fdaa5290cccf013335b35a97ebcaa05497`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C009-L1__pdf.json` sha256 `55e2a609943c1dc8707cb0517f7f344aea3c0e9e798e313e889dde0483a996e5`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C009-L2__pdf.json` sha256 `c583d8e8143283028d610a159213690d3c5e14d3b577355b4320998018de43e2`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C009-L3__pdf.json` sha256 `4742b3427bf8dfb2c7a5e99a23f7e152926ea3c9808e07d6cd145d98795f8c83`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C009-L4__pdf.json` sha256 `658dce0d599e2e402f067ffcc3684f7b10e5e1898fee036c75feee91b8c380ed`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C010-L1__pdf.json` sha256 `fa067e8ade8f310689f89d7c7a8010f5d4542d4500ef7632a2a25af844a20708`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C010-L2__pdf.json` sha256 `50f478caab9e1d6976719010b1416b736f75ee1e87c0a3261763a3425aaff86f`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C010-L3__pdf.json` sha256 `bbbd78a26fd3e177610d05b7624d78cc1dc502e577c8427a3890b0a301a608e9`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C010-L4__pdf.json` sha256 `37638c72b300240c03752232128f01995d236b4a53f2d5b87b916def9bd62119`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C011-L1__pdf.json` sha256 `174d4f20ac7bcc0ba6b51ee70d6f5fcc7cb664cce2dcfd6a774500e6c8c54ff1`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C011-L2__pdf.json` sha256 `07b8359ac3408b57862ef0280038cdb53a0af92038e9a4817a900510e9d301f9`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C011-L3__pdf.json` sha256 `099cceae019b1bbbc55a489f78e9faf5dbc4c09b69003526f4562fea7e60ec87`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C011-L4__pdf.json` sha256 `3cc9cac5ec799d51242e14de0151bca0b0ad26cdfb552d233a220a89cfabe109`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C012-L1__pdf.json` sha256 `259ffae0b344ccb6159510776a2af412848e16557016e11d0018fc273f161cc3`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C012-L2__pdf.json` sha256 `3ab181b90f6d7b63ee6923f88f10c66499fd2ef9b93e036299a33aa14970c040`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C012-L3__pdf.json` sha256 `16a76f527bc67381e2e5b47890b2f65bae9a25861bab3da85e7e855c8bb5d81d`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/C012-L4__pdf.json` sha256 `e96a499bd04a87150833144387395fa1ed94191d336def671491987fb0a808ad`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X003-L1__pdf.json` sha256 `f5c6722c16be5c769243fa226f40ed41401cc2df251e6cce9b93c248c25efa1e`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X003-L2__pdf.json` sha256 `3f3d9f79ac3cb5c709787861e2a6e004a9df53a26eeba6e2ae476541467e6633`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X003-L3__pdf.json` sha256 `bee941b8505a30113a1e66048338e02eb2548af8823cdbf43650d757f6af99e5`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X003-L4__pdf.json` sha256 `106f1d70bc49d970b79ae4cff3843502d9dcbd56b622986405d22fd256562cb9`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X004-L1__pdf.json` sha256 `5285d4d94b217709586853eada6cdda30ba36d53971e90388eb77fdc797c14b8`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X004-L2__pdf.json` sha256 `7c95b7d8d280452c89cabb6bf17915eab6ac6ea3dcb64d3551abdd116da5da58`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X004-L3__pdf.json` sha256 `3be06a20fee446c7b8e874b484c846303d11fc46b5cfffa4344dabdddad38245`
- `experiments/EXP-001/runs/official/20261202T005212Z_B-textlayer-qwen3.5-4b_holdout_9d9db7/predictions/X004-L4__pdf.json` sha256 `40d582f4f02e84913bd9bb3b1773888ee1b106dee7233be889d8f00775db923e`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/run.json` sha256 `8fa486c3fb2aac87de80b26435370b9649ca64a859bc703117e04c0e2e61bb37`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/jobs.json` sha256 `854f87f9c214736af7d6430d21a5c514a528c61014b0a92476df32291bc1e1fb`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/scores/aggregate.json` sha256 `8163655ae666a56f09144d5c02e49ff11cf3bc01f03f0c13c529b1fc269e1676`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/scores/documents.jsonl` sha256 `9d1bb73c95591758630b045fb8d7183f771dd4ed5e45c77eddc8b6232cfc1014`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/scores/records.jsonl` sha256 `82dfd3d377a2d3cacccfb5df424971faa4638451211a9fd7a6f2083f93395677`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/scores/anomalies.jsonl` sha256 `36d0f7f1d4e33bf73c9a71d4fc818dbea93f980df30d036bef276a44c67c37a7`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/scores/manifest.json` sha256 `2418ad71c8031be280e91e40f82318deec54e213a7a9319f55a7cba70e34999b`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C007-L1__pdf.json` sha256 `7ea5f38e4b51d6e84587f45425fea4486d862ef5141d130f1586b3dbb75b5908`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C007-L2__pdf.json` sha256 `9e5b8293e780435ff9fbb37611bcf1922ed5797fd2f33859d4200c34d26f37ed`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C007-L3__pdf.json` sha256 `5e69cdf3634b2a95753fc70eac395e2557d001f79a954dbdd5f0bea541c701a3`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C007-L4__pdf.json` sha256 `8f6b62f6626e94ac83dd9394d1242549dcb9566461cd6d229fd60051015ae61e`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C008-L1__pdf.json` sha256 `3ef7a6ebc8c3cbf9f89d7497003651bf21cf26203ae33563a144822676600d01`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C008-L2__pdf.json` sha256 `f7d910d2882d2a42a7b8b6b55ede7cc316417c29f3af38eadd125296221301ef`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C008-L3__pdf.json` sha256 `094688df9a8238ed271313ccce0134b3b3161b9296ba607d85ca06c9ceb1e84a`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C008-L4__pdf.json` sha256 `b68650e4f2acb3152a5d7bb33120cca21500e5d3624a9b2c7af5fe91ff560d47`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C009-L1__pdf.json` sha256 `898d2b8d14e4d253fc98c9f8d86aa6c47b79761918889b11fba6be18b9357305`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C009-L2__pdf.json` sha256 `fa671b47c5691142814a42e90e577581d2ee362a2672d3f4c6a64894966bb14e`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C009-L3__pdf.json` sha256 `7a59328629eb8eca8c5d223c9b39e55250af4d4088ca2387a99d33905eafa62e`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C009-L4__pdf.json` sha256 `4cd4a4fdc6b25c5cbcdffb3c62038dd7ecb52232601becac08d20d28363b947d`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C010-L1__pdf.json` sha256 `78dccfb9311482ec1b532c074b72fbba1c87941289fe54925bca69a35b05cd84`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C010-L2__pdf.json` sha256 `4a1b9446aa8786a979afc525ca9e42657f079c892f29a3b92dcd88428332fb01`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C010-L3__pdf.json` sha256 `0f69eb1390ff7eb05f1f11096469f24f869f92671843aa5dc412ee91309088c1`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C010-L4__pdf.json` sha256 `afbb1f8a8cb400a3ed85c1a06cb92c82cbd1cd3e32cbd239c2fd2dcfb141f498`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C011-L1__pdf.json` sha256 `0f237f8077b1f882767deff5479afcd82a854f2e37e0f423e28374b795f8ed7b`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C011-L2__pdf.json` sha256 `d7a47b2f1e91d00df30910433cfa7aef1fd5b9bf31d9f95acf464f55be0e329a`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C011-L3__pdf.json` sha256 `2a72d8a117ab132551291ce87214bbab2cdaa3d908e59ec9c796a5a9b475dbee`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C011-L4__pdf.json` sha256 `4a1945437a9314427ca5894cf38fb17fe31f717d3ebe5651a2e396e2b14592b7`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C012-L1__pdf.json` sha256 `45500bfff8c4a0d7d1a1ef4a6a0b78d7c59448cabea2a0f12df276b6b462e810`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C012-L2__pdf.json` sha256 `1958c6c8722d8db8096b717c182fdaf8f51f797d04ae799da9b38a1024728d3c`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C012-L3__pdf.json` sha256 `14442af596fbc40406a3df507fa8d4aa63f384f453e9efe3c23c624ab45bceaa`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/C012-L4__pdf.json` sha256 `28cb7021b7d1974141ff03a23a80c9fb64dba48f75d4f7f101ee617d18e63bae`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/X003-L1__pdf.json` sha256 `1d3ebe718b4bd0e3c65ee46e7717c0ed55c6ff5003b360af44ba15f2f1557fac`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/X003-L2__pdf.json` sha256 `147a39ea82b7b4aa5b0b551eee7db3c814afa1b706e66c83ff2138ad09c83a28`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/X003-L3__pdf.json` sha256 `d4965f93a651b474cf3781aefc1bad8ef1c67ff80334e84e049189a0db2942bd`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/X003-L4__pdf.json` sha256 `69e36c7998c0819ab3df42682b22b127da27753fe6b24a1034905139b43cf0e5`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/X004-L1__pdf.json` sha256 `4d0c18ec427fbee443e784a8dd30a0251ecd117eca3cfea1ed2714ea89284233`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/X004-L2__pdf.json` sha256 `eaa1b30cb644b647fa510f3b3f15d660338370475a1926c753dd2aa3a0d6e797`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/X004-L3__pdf.json` sha256 `23ad90b6cd5d5453f5e70a7bbdf6114510d83f2555fb4ea64feb10704efd2ef7`
- `experiments/EXP-001/runs/official/20261204T161548Z_B-textlayer-medgemma2-e4b-iq2-m_holdout_79b450/predictions/X004-L4__pdf.json` sha256 `57ff92199af6b0a53bc172fd3b21d8b858f4f1cd3ab2e6590905faf36b99763a`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/run.json` sha256 `d9dcbda8bc2e1900cb8c7d5e7ff70c806901130811accaedb3205da2a90cb9f2`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/jobs.json` sha256 `854f87f9c214736af7d6430d21a5c514a528c61014b0a92476df32291bc1e1fb`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/scores/aggregate.json` sha256 `a8fd273860cb0f97bb2c889988608d190f2f8fbd2766d19ebcac6272bf758155`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/scores/documents.jsonl` sha256 `4cd19f6529374b4a77d3cbba419200a68510c915d3093b9c2861aafa33edfcf2`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/scores/records.jsonl` sha256 `8e7ac734fe332dddc78fe37173f0100431bde3802c8366d2c0b4fb4ccc41f043`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/scores/anomalies.jsonl` sha256 `d90d5f94ecfbe9b0e1c7ad1c0090bea5097d9caf5b6e7820337bc587ad5528ca`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/scores/manifest.json` sha256 `89e167db68c6d8fc81b1fff2456b6e5c5f85c40d8439fbb237c9402a6a1b8da1`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C007-L1__pdf.json` sha256 `29064979104d7c0bf2612398a0bfd8af4dece556305c6eb62e3a96714c598a04`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C007-L2__pdf.json` sha256 `ac9d5cbb37ed18e1fd5bf4310540aa305ad834c32cf0bc8374c22d4aaed41bd9`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C007-L3__pdf.json` sha256 `9f650fc15e38a21d82a9a59bfdce0f4a625f29a2430e0f83c3537efbdd75afdf`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C007-L4__pdf.json` sha256 `b7a36c15185aa35a61f0ae89044938e4e7c5c770eff6eb1e6b099178af44160b`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C008-L1__pdf.json` sha256 `4a061c6c99aa9ca27ea0541cb0bd43001fa2010d5a9e569b18d76fba2f2afd71`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C008-L2__pdf.json` sha256 `b3444833180a39c589ea34acdeaa56b75e9fe2d3c751dd555ad9ec0eaa4a57f0`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C008-L3__pdf.json` sha256 `9e98ca98bd53df4526b1b08bcd0f75a335de0f9a38eb530737d8f64d6b5bdd99`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C008-L4__pdf.json` sha256 `e354d21388c4f2164394e4ff11058cce174084ec69cb449849020907656a147f`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C009-L1__pdf.json` sha256 `9fe9ea37dfe2e614a2c1060e99b85d9b06734d3ffbcaef930f49e3321e5781d1`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C009-L2__pdf.json` sha256 `5b7b21959ac8b0f4e8307f4bef0af5f5ec05195824e58de77e0f6a2c6ba3dbe8`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C009-L3__pdf.json` sha256 `bc7fd928409612d07c87c0df167e55f1a5aff52f7b623cc3bf61afc9c530a730`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C009-L4__pdf.json` sha256 `4e96bcf5bc8d791cf0476c2baed640218567f8add80b75806f1560c2f62812a5`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C010-L1__pdf.json` sha256 `30a6128d8a8061262b8ecb71b5c9e674b666db83cd4181df277f02a31f90354a`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C010-L2__pdf.json` sha256 `ee8ea306f8e472c0b0e4294b9203598e3bca4716c968048baaaa761acef6ceb7`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C010-L3__pdf.json` sha256 `93f04a0448ad5c16d9d218987bcd5bbc75266812c5f821fab400a8c05250f5a8`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C010-L4__pdf.json` sha256 `6f8a62e58db3b7fa2e8ef19f9834fb233269720d9bc41c0e533e69500a3d74ef`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C011-L1__pdf.json` sha256 `ce62289ec0c6b90ea63610cfdd0dbb6daf80f670f58d8af6eb5bd3d5d89174f4`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C011-L2__pdf.json` sha256 `e0f1d846bf3022e1ed4cfd7c990f0fbb0f88ef6867ab85089d60d8800c0bed63`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C011-L3__pdf.json` sha256 `fc0d94e06bedfac3953917d7b5363cfdc9b3d1c339f862351768167c845e8f93`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C011-L4__pdf.json` sha256 `dec7121eafbdf6ddd0ad1b27ea4458d206b01b8a6df6b8830669d8ab6fe65f52`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C012-L1__pdf.json` sha256 `45e42e8a8a9fdd5ec4dd348460d87571886cbf888a2626ac6293f2236567fc29`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C012-L2__pdf.json` sha256 `f3b002e0fcbacba13f3581b16c4205c0d6b07a5f86be97ff996f3216d9a6a4bd`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C012-L3__pdf.json` sha256 `f3c008aeda3d0d852a26dcaea58617fb895a642b86ce13ac0a8d90dba1e3d127`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/C012-L4__pdf.json` sha256 `7d81312981286c2caaed08be3bc32cd93fefcd2b6eae1357369daa9cc5c48c1a`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/X003-L1__pdf.json` sha256 `98c5428c52b1cf90694fc7acf7a0088c14aa949759cda2a5263cc6b063731b75`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/X003-L2__pdf.json` sha256 `8f283f98fac99e1db65f0ce3eb93f8fd7152b82d9bf77a47f59ce475b9da2994`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/X003-L3__pdf.json` sha256 `4650133a565f941ed4598a42fe4b7297a111bcd3ee286eafb21da69aececf30b`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/X003-L4__pdf.json` sha256 `e5d9f1a766fa3752e5ecd96d245c32d1fc03e8ef3c4dd5609fd71fce08694a8a`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/X004-L1__pdf.json` sha256 `34038da98e22c1c24ad62dbe63c7d24f4f37341d5e6032598dbcad139425e5ee`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/X004-L2__pdf.json` sha256 `c015ceea14d0468f89f2ff7a1cd211494affa2d160be93e1a511543bcbcedbb8`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/X004-L3__pdf.json` sha256 `d8daab1bd1a8ac1d3742c3f5627dc6355034afb0c06230cb0014ee4765ef45e7`
- `experiments/EXP-001/runs/official/20261209T233609Z_B-textlayer-inkling2-mini-iq1-s-llamacpp_holdout_0721d8/predictions/X004-L4__pdf.json` sha256 `0ffbfa4bd0f334e120df1d5afcd2d65318003470802e59ad650ec23b3d14d767`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/run.json` sha256 `5eb66671c2d67d35cb9c5dc271e20ce23d482448050da57b2a09121b3c7c5432`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/jobs.json` sha256 `854f87f9c214736af7d6430d21a5c514a528c61014b0a92476df32291bc1e1fb`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/scores/aggregate.json` sha256 `6a61279794b6e1407bd7c427425f333df37d914406e56d01e8efb879af06cd2e`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/scores/documents.jsonl` sha256 `d5ca44bb0aa5fd45add8c86da09e23aa7143cad0a409d98a2ea390609f5ef771`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/scores/records.jsonl` sha256 `71c901ef3f7096655c2137159ad63e708f78f36f3090274e0027eb4def1b6e0f`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/scores/anomalies.jsonl` sha256 `fd77bf2c7fcf3febd7dc9d2b607ea64bca7514ecdce62853a9d14020132b084f`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/scores/manifest.json` sha256 `487beae134a7ccd0ea00f7f195ee6e3342d5bbe9a3986ea697fc8409e47a3521`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C007-L1__pdf.json` sha256 `bd9133d1e95fdaff36335132dfd6c8ddbb542148c00829674253fe96c67930a9`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C007-L2__pdf.json` sha256 `ff7df59b404f66fb0f8cae7a26261f2364cd26687b5de3157b5bfae46d920e6d`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C007-L3__pdf.json` sha256 `44315e49729ddbb78140fbce03d0ede5471338d24b55b626547d284509e570c2`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C007-L4__pdf.json` sha256 `fc8c01a62b681d3af166c3c8890a5863dac2e31c38ad946d959849503721cb7f`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C008-L1__pdf.json` sha256 `6eb274d23a866b1c17a541d9f09003d3bb6f5ddcd9573267036add279963bace`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C008-L2__pdf.json` sha256 `a1e1d9950e2ca96b3d879855cfc504e5e7e98ec7744ec228f13e83990e8fc5a4`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C008-L3__pdf.json` sha256 `f3bf940aadfd568034c1372b624f223b44ff0f88e6f4a40bee468053bc5a30bf`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C008-L4__pdf.json` sha256 `99d60239bc8c192d23bc1ba41eff690990f13257c15a61dc36098233b2c5497b`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C009-L1__pdf.json` sha256 `c399814e72ccc4b8b968403346d15f13cc87b9b8712381775ca7eb1f1f972983`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C009-L2__pdf.json` sha256 `b0d8835f3479726c3e992b60c74dc226982ed9ba5c79b93bdd6a90d2f2830796`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C009-L3__pdf.json` sha256 `0652d833b053f8dab7686bba5fdcbfdf1f3bd6f2b9201a558a3719d0e28ab9c7`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C009-L4__pdf.json` sha256 `968345244f7398e1eb51447e55da9603db24c1805bdd3a392c271fbd93e2f04f`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C010-L1__pdf.json` sha256 `5f92362642138cb7a1823f1befb8908aa1286a93a4f9ed43e7b38edee2a8e250`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C010-L2__pdf.json` sha256 `a6cb5705477e14f5ec04eb5b4adc13aa9a697900ca69ee5fd918d593856259d8`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C010-L3__pdf.json` sha256 `f09b6b700eb55734f502ab65d3e3730d1f10657ff91b4d97393891e1238e9d89`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C010-L4__pdf.json` sha256 `5a496bd3e4f314a2a30335c1032cc13f1e6a749ae97908f2cf4899ec776de573`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C011-L1__pdf.json` sha256 `1aea3a8fd51ec5f9e0bfba8852f41801e85094b09948dc9d99b6e71ba115c77e`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C011-L2__pdf.json` sha256 `7be34a17724ba867ba73d7393027ec92004a96af37a5ac54ab26ba3391f5c369`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C011-L3__pdf.json` sha256 `6bfd199b3350e84ed64edb1982ec2070b45e0683c68b0a672ec9031c4d73b6be`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C011-L4__pdf.json` sha256 `590b290c4b26090d1d3ee29a7e2a7c84e50d568ae2e239f77fb593c12b992d60`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C012-L1__pdf.json` sha256 `d537d3873b141f346b68d40e6b316b82e1bb393b0264d6b154b3cc3d7cd7d34e`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C012-L2__pdf.json` sha256 `33c770a23dc29633e185858f6502d84fea29c9248cd8e82fd59922223784c8e7`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C012-L3__pdf.json` sha256 `7596918ae5952a123ec4501414ab087871dedb014e72efaf9ff088845bf50c9d`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/C012-L4__pdf.json` sha256 `53c2fad0375994df27d2f8b9d0d1931fb8e3177325f46e155832aee4b04abcc2`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/X003-L1__pdf.json` sha256 `8816712b9f950d94fb5e1007346e83a0b067a8c4050002c58fe6f097d3e8d912`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/X003-L2__pdf.json` sha256 `9f490e46fec74256f6a41aeec7ec4652c1de52bc1a1464f2848b07da0e762047`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/X003-L3__pdf.json` sha256 `12cfa71493a8230aa352ad48a031f1d3cf166bc27602373c9f9183443f3fce82`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/X003-L4__pdf.json` sha256 `3c298851268c9edcf328d4a25b9846403d56abf8286234f0e4db0212ab176370`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/X004-L1__pdf.json` sha256 `baa5321b2d3aa096f579b94feb97c793db4cde3ef4959f600e4f98ad4c74e81c`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/X004-L2__pdf.json` sha256 `e990667963b2654b77c1ffb59122639e1fdacaa530ace548c6eb8638b1ce6d6f`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/X004-L3__pdf.json` sha256 `349b1b7f8f6bc7300cb156bf1a9f6ab334a5070ba49eea3a01a32d3b18d356bf`
- `experiments/EXP-001/runs/official/20261210T201133Z_B-textlayer-inkling2-mini-iq1-s-strata_holdout_4b2cdf/predictions/X004-L4__pdf.json` sha256 `3aec44793534eea21e7115b75e4e44284afb7aa80a66b799ec4372d53950c976`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/run.json` sha256 `b9b3c695e197b56d9ec0c57831b421e79f05876dae594dcb5003ade8c988922f`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/jobs.json` sha256 `854f87f9c214736af7d6430d21a5c514a528c61014b0a92476df32291bc1e1fb`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/scores/aggregate.json` sha256 `37cf1cd2f08e96b64098cbaac8b91a1d6f399246e896737b7f5d86bd5bc1aeff`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/scores/documents.jsonl` sha256 `ab11052e0a4091bc38df79e97faa25b96a7e8d1ba0a154ed02562e4c0c570ccf`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/scores/records.jsonl` sha256 `de3b92c9396ba01ec99f7835e45b4afda87b0b2fe6f09bc0ed821da8c2113469`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/scores/anomalies.jsonl` sha256 `d4ef65ec2c741f6e47f174c99720f5796c244271010af2dbee73cae9dda0f2b5`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/scores/manifest.json` sha256 `29c821e1b74492702ca8a027bd9f17546db7a7307c3bee74577231399361e500`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C007-L1__pdf.json` sha256 `e9cb161cd01cad7112065340da08fbcba2413ce15e2b712651bc75472c94d03f`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C007-L2__pdf.json` sha256 `39ab409d939967e36b51306c01a28dc9bc3f517bdc6f7ecb125a87e1da0664ff`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C007-L3__pdf.json` sha256 `03727a8b394cd16102ff877550024c32ea8cbdb5a1e69520a58113159dc10ee2`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C007-L4__pdf.json` sha256 `6908fa30a5c0ac96ad1909f1d215f9bd88ca40cd69a898c361cd2369876eea35`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C008-L1__pdf.json` sha256 `a28480da8b1357a16d0d93ece0723f49db70289c2bf48ee10ae03f0cc5e7e08e`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C008-L2__pdf.json` sha256 `9b6f1d1e2f37a12f1b5c60fb870cbacd532facf6358b4d160913dcda3163845a`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C008-L3__pdf.json` sha256 `f73fa20e7aeb1f9c6b570948d1e8bbd1bbbfea6d4d56c0d4d654975efdb52ea1`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C008-L4__pdf.json` sha256 `81a2a6d8deb7c906abe5172db4f6a1ab63249b5eec9d92076cb77410d3725778`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C009-L1__pdf.json` sha256 `05dabe021e5883d17addc1888447e2e6a74f1ee78411bda4e4ff7f128ff75e73`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C009-L2__pdf.json` sha256 `5c1a9360cf635a0fb257aeca3e8f5945335ada9759489a71e6bdfd8fdd6eb268`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C009-L3__pdf.json` sha256 `ff4c3dd9aebc5aebc7132d082f264c4e69ebf3606438a517d1ea855b573f2452`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C009-L4__pdf.json` sha256 `844270f862cc1098fde26313c564eaa03eca1548e28b69a8b98e5f583b02c3c7`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C010-L1__pdf.json` sha256 `7e0d94e06b36050b594fb1a7159a501413863c684a7efacc651792144293f3af`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C010-L2__pdf.json` sha256 `c95c6dfb434de969754084a9fb70943d49b1bb5ee9208029a81f30857efa7749`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C010-L3__pdf.json` sha256 `37ec8a1aa324828b03c88ef7ee0ff71b43ae140baf71188af336cc45a9c453fc`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C010-L4__pdf.json` sha256 `818e3c3176ed4ccad41dc210ce0595e1c64f38ff242f79dee5eae5443c6b8479`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C011-L1__pdf.json` sha256 `400e913e9678a67aaab16058ecb49314e1370f43da771b70d11142ea476ff11a`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C011-L2__pdf.json` sha256 `251bcb8520770e4452866e6e6dbf281ab7b59c3ff7cdd6ef1cb214e4213e08b9`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C011-L3__pdf.json` sha256 `c26061fa7d107bcd22c9c3726ceba81b56bb42e444970d97a2cd67f79ba530c7`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C011-L4__pdf.json` sha256 `1da75c63f8f09ac699cca978ada7677c886b012ead5c690de53f27328a60669e`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C012-L1__pdf.json` sha256 `c5864ac6f5a7745a2d68a44e663781ee56f0200fb59e833ebd218a8f81d9d8d7`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C012-L2__pdf.json` sha256 `e286eeb4dd60a92d0a4f251b0ea65126e388e85241ade3f7a23d95be7dd6469d`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C012-L3__pdf.json` sha256 `0d786ff258d0c9b7a568964c2bec073e993966b5cd09488ad0df44fc1a0ebffa`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/C012-L4__pdf.json` sha256 `09d41548de10c374f0fedecc1dcafc18b62a03bfabe4e92dbde2ac1e53b8b8bc`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/X003-L1__pdf.json` sha256 `9946c9c2d9e3ab23590b588c8b051fc64d4bcc23abb19949c2192baaaf00ed1b`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/X003-L2__pdf.json` sha256 `cbb3ba585220549b4df2d7369de286e3ae53cbe84d4937fece3144ac9533e0f5`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/X003-L3__pdf.json` sha256 `7f57a85eadbe73d765e60f4833d64119718e356d6c3dd8fa8985660112654ae2`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/X003-L4__pdf.json` sha256 `5d7197ea960953905f0e9f13e9c190e6082a77df2e4726119a5eb6c078473b8b`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/X004-L1__pdf.json` sha256 `9bfe9d6a9fe35b7943eae5e876e6f4197a3121b92eb518e93ae266650f770db6`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/X004-L2__pdf.json` sha256 `b3cca7df94994f08932c7ecd3038015772e3085052dcaaa9fd47fb6deb5d4b0e`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/X004-L3__pdf.json` sha256 `a37c559c9d3ba03ac958d0e81aaf46b6d75dfc77fa06813916da8b702967d857`
- `experiments/EXP-001/runs/official/20261211T020002Z_B-textlayer-qwen4-35b-a3b-compact-strata_holdout_3d2ca5/predictions/X004-L4__pdf.json` sha256 `8e9276cdb14c040639e42cce146449933195eea2e5abb52e4dafe86f96fe2a0e`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/run.json` sha256 `78f1f2a2fe0f03020ecc139367671211091e73a6e45981dcd6dace7f39dfcc80`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/aggregate.json` sha256 `97002d5d754979717b5924d91e604cf09243192cfe3d70b00adaf73377eb78b8`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/documents.jsonl` sha256 `e79616a9d511152b0dfee8d405cf9e61e22709aa619a353a2194b5b359fbac38`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/records.jsonl` sha256 `8a209a42015983e7f6179a6eedc2636985b729cb8c345cd5e9029d5cc249017f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/anomalies.jsonl` sha256 `23c1444126b535fda8586bd781436c6c60c2b11059c89a7405f0d5dc65f47955`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/scores/manifest.json` sha256 `9a5c77049312ce84b911622b091fd3223d9ca919a65bcf6f672f48dfd70c03f1`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L1__png.json` sha256 `e1a41ba2e0ee5d7fc086bfebcc70a60c3bce657300168484c2a498592875a158`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L1__scan.json` sha256 `0c38eeb45aaa85fcaa77f7f0475bd2ae62663aca9b7047028df02a7d024fbe92`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L2__png.json` sha256 `d6a405a1d0cd6fb355d312098f83b4ea42e662e6ba57ec0427e1577111cc93c2`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L2__scan.json` sha256 `41952589627f6b1b32f50837ee918a53664cb0d5b8c68f747c0f57da9d7e6b31`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L3__png.json` sha256 `00e5ab86ee0f7dad6b89e4c70196ed7191684933d2dc4976e8af86ee27fbabc1`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L3__scan.json` sha256 `518020732e1967e51a5a0eb90f414de90312f5e4021ccb8ceaae29683ef8291a`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L4__png.json` sha256 `9bf9a9b745990b66ea60a05f2422a00350ffa3f6f9b4dbb9002a94b92619f51c`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C007-L4__scan.json` sha256 `5de5736237d38e2b591b40ee7ce3827161c0038c2eee768c05ef3b08b158795e`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L1__png.json` sha256 `de0108a634e3a763d528cde16f49a364847c12c7cc17e5ecdd17709eb6fa54c9`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L1__scan.json` sha256 `df3aa6a5fd99c56ee043f427c0b4a799374fb5b5c9dc50668f67ceef1ba53e58`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L2__png.json` sha256 `c22d8ee8867435792432275eaad772d735d80c2ef095456a05e0e30509e44bb3`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L2__scan.json` sha256 `70c01474510241b7f8841ee59cfff23e098a850731432939076b6a4796686473`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L3__png.json` sha256 `7203182682f2353fd6906a35f12b7368dd72fd8690cb86c3b1b533c6027f352d`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L3__scan.json` sha256 `97ee4391de086e24ce0b888dca82366d4665561642d3f4d958ae2ec6f187e12c`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L4__png.json` sha256 `700dbe53a85dd7d2407e0a9727e994b8978f519ecc048e1c07a22357d69958dd`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C008-L4__scan.json` sha256 `013d09e0802ae36b1b57770a3972b888bdb3664be9e5c939a8f60dace49ea0ca`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L1__png.json` sha256 `ce4a07933ce5f5bb16a6bb11a1427afba0bed7d1891dcfc3bc435a7fdc746969`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L1__scan.json` sha256 `0ad12295aa316f6e7d75e297711c6ee5692bb7f146b59ffb15665a33ff79eb3b`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L2__png.json` sha256 `789eef7d02f71166bbb34b6189844154dcf841cf68cea99075b8f2909fe6b79c`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L2__scan.json` sha256 `4ed8ebe81af2f94d4d81d4b5670792ff2210fa803fb0a3846f495f8309c4ba4c`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L3__png.json` sha256 `6fd95afb51bf6b2cbabbe91b9b8a97497c2e415219f468cd726a0195a4b1db04`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L3__scan.json` sha256 `c2b57081109c8791e7e761b441505e4ea66b5a2f502e6d7df41501c5895d808b`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L4__png.json` sha256 `ffc784e758cc6ebb2768dc867c01e712493f44429fc2a88fbb5136336b62ad77`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C009-L4__scan.json` sha256 `a4c10e6c9492856d6c85dfbcce538c0662da5e0674a0bb1cba905517fa9be238`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L1__png.json` sha256 `016e90b6196efcbc9adac5770a2f5cb9965fc4c35d5f9f4e814de86b3ef7ff6f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L1__scan.json` sha256 `a8b585888b9f2ad2b2acf1476d2ecb233836cbb4bee6f31ea11c9b4630b25a02`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L2__png.json` sha256 `22310b00c296995a368d55631ee1836096725b8aa22914af4cf2d53ecd15fed0`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L2__scan.json` sha256 `429c46bd48f17071ebbaa9d02d4e5d71c27e5281adf3dd57f9ddb8f11b8b7a26`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L3__png.json` sha256 `88adfbd5c22cb58d87081c196fbd91f7d37fcce7337ea66c3ef63d67fa3bd577`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L3__scan.json` sha256 `6a2dc13599692c881bba55d2550e742da34837eb1c5f68cb66312e342c797243`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L4__png.json` sha256 `81a92a3246d8551a797d30e9e4cb9e07a0d7f24d19e328bdb3713ae35a2cdc0d`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C010-L4__scan.json` sha256 `95b7abe07b40e2e16f732d77410c8addc9c249a638ac57418d93afcdae0e3926`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L1__png.json` sha256 `e826ec71943c4b7a0f250bd9323285d1b9a3619a58b5237b1cbd86f5845c00fd`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L1__scan.json` sha256 `04018102fa8aa50079f3480db7eb83c1917ed30b29435c067266eb102080a3d0`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L2__png.json` sha256 `ec650dced58c4925a182618ef623f4554621fe32a448d95d296ba0e1977354a5`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L2__scan.json` sha256 `c1de5426bd3342ce17c5ad1008e4e2ca125226aabdf5d6a9fcd9bed60639e112`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L3__png.json` sha256 `1d8c88ac10410a51fa0510b519f9080da684a7950140af40f5c0e612777b303f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L3__scan.json` sha256 `ce152001139f0a978006dd3e81798a51993010927496851b00f6299aab36de91`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L4__png.json` sha256 `662ce0a5c78ce35e182af43d8f8a0f01bf28509c7a9cbf75d04deff45347b61f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C011-L4__scan.json` sha256 `ed254678d0f39062000acd8a5266116834ba4e04b55236bb54de658b437a3e94`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L1__png.json` sha256 `bf4aeff74e459448797bc110565a2ab4cfefa50fca393e2b9e230d5b3606aa53`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L1__scan.json` sha256 `38f590abaa52c06353441bb0fd9d0b25744f390df996fda574210ffaf2f04974`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L2__png.json` sha256 `295ff528dbe92ada3c327e876de24a9503c47f1143197cedd1d1a9feddc22edc`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L2__scan.json` sha256 `562bb3bc64033db5081b6baa1e3115e54aa48c71fd921f2df1d400db2aff94bb`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L3__png.json` sha256 `e945edda29b5e782861babb8c370ebe9c728652aa731cea8a69126743962e964`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L3__scan.json` sha256 `13edd43fb573b52c58a6ac7b0b139d0994a895b8bc2f3cd4e059741badc61d46`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L4__png.json` sha256 `8b6b72c716a03ada5482952eb56a5e5337cf2f5cc0978cb72215c07b71d0d881`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/C012-L4__scan.json` sha256 `dbb97bac36f74deb1104618cbda736a41036667a9e55984744c991d9d82d2857`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L1__png.json` sha256 `f10f80a452a8808ef261e0084c501f399b2ec91bba848e6f634b1223672fc1e5`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L1__scan.json` sha256 `494781c88a53c1bfe0615d9e4d6a45c89605863aa4f61fb986657b01f2b66af9`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L2__png.json` sha256 `1e93845613a38342557bc7c09fc3084cf7ea8cfaea0e3aa9b71e1351178b1bd8`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L2__scan.json` sha256 `53ff4d2fd75d91563806b8150cd1ffd0dda94a3fd04144c844e41cabd756fb5d`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L3__png.json` sha256 `8819ce60c69796f237dca482ff69ab3fd3aa5a375b37d32427d9648d35ab797f`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L3__scan.json` sha256 `cbe12d33805d93b816d8e0e377dd98ae0bc5367a02b9c4f766bcba9aea58c813`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L4__png.json` sha256 `aa8a19bc0bf7d632490d91930b28dc5cc47e4f6e56c8e347301946d002230cf2`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X003-L4__scan.json` sha256 `e9e8b9df773d598c818ba8fb71cf05dca1a7a5d2bb0f938da63cbde6c032a2f2`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L1__png.json` sha256 `da51c479fa3fe1062dd06897ebab7281f02ead050ecd787b5abd633c828b9263`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L1__scan.json` sha256 `b3cf012c03aa5dbb7ca4bc4aa73a42da7121c9a22da7b6388d4bd9b6f5b85f18`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L2__png.json` sha256 `f070b777cb52c954ecd383daee542d33a12e75a5e7db4706fc2cc2bedaf06e1a`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L2__scan.json` sha256 `849caacbd5b21917da591cd2517781d0a5abfbd9ca72054f979c32bb59bdfeef`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L3__png.json` sha256 `6c5a0ed831bc327f6fdd9ac8b6214bab2e7df2ed19d4f7b779f69dd708a50e8a`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L3__scan.json` sha256 `82bc2279a251e5256a93a053628626854b06be3afa37ffbb369a074048d37e25`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L4__png.json` sha256 `c4c614bc0c6fc94b4e87af2bbb68f52efe83aa1b0df75374373e271c59226e63`
- `experiments/EXP-001/runs/official/20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e/predictions/X004-L4__scan.json` sha256 `8f191c459d1a6ff63732554f2b71799c7762dc4a3c35a833804ff99922f0976e`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/run.json` sha256 `81ac90465f524031bd741baa1c0993569bd3868dae96913f0f52d14177039744`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/aggregate.json` sha256 `8d7542e5d1b38795af4843976e1afd693731d9f4d6b07c79cf0d2b37e57ce354`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/documents.jsonl` sha256 `428207026d419be1fbab83dcc3edfe6245ce107c43ce27760746eeb1b50b0b31`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/records.jsonl` sha256 `5e6cddd93764212bd7f41a9bfb77645cc7a56957a5f9f9958b567a371571fa96`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/anomalies.jsonl` sha256 `9a138293440c3b2dcc93c8b6b7e93749b66d12b5824d3007133a7c685a95a7f0`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/scores/manifest.json` sha256 `3f1ae549e922056d1b1ef301844fff34c4f8dd021081c2de9a0554126d4a619d`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L1__png.json` sha256 `5ad65bfe4189780cbf4dea57655e612c5144cb4540119e30c736c361b0f7d06c`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L1__scan.json` sha256 `ef4557fcfbb44dd4503e8fd2c443dc0b45236dd8c4180bb21bcd1507bd62298c`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L2__png.json` sha256 `28a1aa88f5e6f45c8443217d39ef1559bd879076f04624a3baef1d851f8a9db8`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L2__scan.json` sha256 `5461f1c160241829b4e1e0818058c8202d6d99774e315d6f531e03a214326dc4`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L3__png.json` sha256 `9181844b137afd4e699955b82cd6fb57392fefecd345f1a16d2eb10634a5b78d`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L3__scan.json` sha256 `6b313646126d47fc23aca2161c196127b5f3bd850033d343ed24def8e5abbd1a`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L4__png.json` sha256 `8948edbd558609488a29c19476e4fead56dc35f1322a4896c585bfecd1f29580`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C007-L4__scan.json` sha256 `24602caf6d2dc73cddb3b50b63aeb41194b7d19348cec8e5aa6596d7fdf09843`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L1__png.json` sha256 `8aec5f246cb2f328f93c3ab10a6f04cc7b163e24287db8b15c1526f9b337d2bb`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L1__scan.json` sha256 `d325b7108d9b27b3622bcc4277ffdcf433cd26c9b2f6a744964929feb787cfb4`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L2__png.json` sha256 `54897eab6c6fb7a2fa87a4f7176c6e18e7930b48b4f083d7b7a0f94675dd79ef`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L2__scan.json` sha256 `27f865546024c609d6fc76cfa05af454cc6ae49891e2f186d4ec9eb1bbdda704`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L3__png.json` sha256 `7d2a59617118284582600aa8692cc6ed18f92f7107f570376e77887e76a83f73`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L3__scan.json` sha256 `7f727293faa1d1970cc47c26336495f33c2ddf082e287eae3900102a8cb70df1`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L4__png.json` sha256 `24f4a516ece39fb49a18595af9720acccfdb349db9fe9c3adeb2b0066653bdc2`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C008-L4__scan.json` sha256 `5b646cd77cef4658b9b4db79c4b3cac75bb53b02529059eee4f071882433db4a`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L1__png.json` sha256 `e80d042edbf571cb6c7551c129f8857740744be745e428ff1e8c69181cc96166`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L1__scan.json` sha256 `394b3daba0a81409a7f7fe99653c0e9c7ea6d4b1c4c68db418cd92e39cbc60fd`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L2__png.json` sha256 `0556114d7923054477fe2e3991faa26982a5e6cbaba53b180920ebe2c8916421`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L2__scan.json` sha256 `b263ed114dd70adaf7abfe77fb0592ec5c3798d547add5655840ced26c791754`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L3__png.json` sha256 `91df4ddacd9750c0354b4ca51503c04859482227dbf072ed627648d6d0e43acf`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L3__scan.json` sha256 `60147faa32a9c74025ab80ca6010fcd6617956049b21a93c6dcfd3b33cc9aac9`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L4__png.json` sha256 `0ea82a4d787e6d77bbbf6f54d72acd8bb14b7e6800bf43029adcb13eb663f0d7`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C009-L4__scan.json` sha256 `1687d59dd5982bac2038d9815ccb113367e2f5d765e25c7bedb9b922ea210281`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L1__png.json` sha256 `cab57d0832dc1ec9e6a30f9f2f61c1d4a6c31c68405da032138357c101af530a`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L1__scan.json` sha256 `a2fffe00941fb39a0f8590b9eeb199f58c4d4c1e88dd7c55fd51a510fe6e3f61`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L2__png.json` sha256 `8f5021d74bff98be7bc398130cd5af6a6304926bc471f254aa623bb5997f2984`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L2__scan.json` sha256 `f1620aaf2f4ca978f6372a64568bd10e91d03df1874641b1d6d6dfadb223acee`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L3__png.json` sha256 `7c9d84c842530f136ddaa3caa0527b63449b10806f65f1afcbae95541d6be356`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L3__scan.json` sha256 `8d6fea9d751b704d469b2018650fa7b6eabc9aeb0b138c206a9db830078f60d3`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L4__png.json` sha256 `10a6a6fa8b05bc3fb895c12aef847c3815f2013882038143def78d66ef122f50`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C010-L4__scan.json` sha256 `5d1c7b86b731cbb191fbfc7f6fd1e1af105a09b12026a16b13e6256e5e20c8de`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L1__png.json` sha256 `568f81a8a4ce01457f1fd10a38d1f0135abda429ffaf42f321038f0855c354c2`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L1__scan.json` sha256 `3ec4a68ba488e49f5750aec3133d2ce0a1822c554c07efda8d0ef90a82b9d638`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L2__png.json` sha256 `9d132ef0433676c3176768166961b14e9761993258a0843dc50ebf2a768058bd`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L2__scan.json` sha256 `33806bdafd0bf3e0fbf929abb8245497ecb944a1553a3f2f06f4853fcc4721a1`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L3__png.json` sha256 `0aa8a5e15fb51a7663e627bb6fe10ccb78cc30b76d47dedb5d6d3011b03e8816`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L3__scan.json` sha256 `06bcf8b147da076f64666f1d3d33671af3e0782e562d7d095f84766a5c1a73c3`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L4__png.json` sha256 `9b138434e978d3d592d91bef84fb16c7732e5e2b1c61d1e4121e589ef691736b`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C011-L4__scan.json` sha256 `2f0a6354a08765091412976585646c0b7b39d369a7e6a59aa20d75933b08e374`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L1__png.json` sha256 `169b96d5003ef22513d492ec185e3506d10c01cbd0fef4d2148c69917e832ee9`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L1__scan.json` sha256 `70994d592be5d038336d7707bcf5f77dfc901ef77643ee014c89ea3114bac89c`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L2__png.json` sha256 `99c1427cdb9d60e91b3b26db6a11ec07e295f1a24ea3f7cd6b1a8319b3292d56`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L2__scan.json` sha256 `6b613928060ef3c43365eb6e61e788aae7686ccd1bd94f41d9756bdeb3265121`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L3__png.json` sha256 `ebe96107b3b77e5ed726a8cbd157674552cf5e50ee376f53a73f8959547aac70`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L3__scan.json` sha256 `47835d14bf83b249d4abe832ff416d45e6f8536e700985908a3734305d5f2aa0`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L4__png.json` sha256 `ae28c68d142ec37691bcc83abae10524e102df158e96ae53f242b7392c280be4`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/C012-L4__scan.json` sha256 `4affa284c56b1b00890c9828fb50e295f2c349c6fd7096323be20d362470bcee`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L1__png.json` sha256 `72afe5a90111cb9799a46962d527f24f1dc5cd46275c56bbc5cc8f2a8fe4a957`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L1__scan.json` sha256 `29d43ae854a8716cd134c39043723a02ffcc7704f308e35a02ebf3ab1f19012a`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L2__png.json` sha256 `9f3c00798d1752c4c35c4dff0c8fc8194182ff1cefed2087b26e53e870f91b4f`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L2__scan.json` sha256 `10c9eb118744f07a9ea4f9bc8a4bed9b12d3fd760203aa7320b6089a691f72c3`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L3__png.json` sha256 `1d012bb64d094a8480fd6a9eedf7b3d42a3b08f9c71073b2a13ba3f40b6caeed`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L3__scan.json` sha256 `2f8c0c84752cb27ea8258e1055d24334ca5be1f4d4816f99c21c65bbcf4fe7c5`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L4__png.json` sha256 `9e6824fc67078144a8cd42cbd7c98465ab5089444ebdb6492a70ca5888f614ce`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X003-L4__scan.json` sha256 `0fc18b8e93d42bedc485027142ee8455c001292dcbd529777075da835576bf76`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L1__png.json` sha256 `9e4b7e85ef0f98866521cff3c4847e6ac45a9a8fd2715d49aad9576e2b00b63d`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L1__scan.json` sha256 `2ec9ad185db9cff86155dba55237104976a697ef8663804c38d73e61a0ca0d73`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L2__png.json` sha256 `08455fefee775e53058e95341e73815845d6a80121291b59de80d103c335b9d2`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L2__scan.json` sha256 `994b21694231985df40b91b9bfbec692c8626cd705b43f7c65eb97d85665dd8e`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L3__png.json` sha256 `c11c0ed06207e5e0e9c8e2297e21b5d6b26225d81aee9007907ddebe13272100`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L3__scan.json` sha256 `caf72858f064107841a090b8d79f21c95c42c596d5fed72aca0f9ea08266905c`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L4__png.json` sha256 `3ee7dc7fbc4bdd64691609a699513560542683b7d750119c2d7b97daf0baab19`
- `experiments/EXP-001/runs/official/20261201T214659Z_B-ocr-qwen3.5-4b_holdout_8fa3da/predictions/X004-L4__scan.json` sha256 `fbdf34ac3b35d0922f9b2339bd4d0b7462baa85ade912050027d22f7eb2a2a4f`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/run.json` sha256 `ae4a6af0aad66da1833255a815b84cb76c0b97ca206aacbaceb8f506077ffaf4`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/scores/aggregate.json` sha256 `d41fe3b090348a27212d3af7b91e8612fb6d024cf3c8248d83b1ede5b3f84e44`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/scores/documents.jsonl` sha256 `20881cd973428bdc9c1b79f85e276a44b8c110211361492f656cda714f1aae08`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/scores/records.jsonl` sha256 `2e7da24dccfa40c1817c524e532c03f8adf234f0ac910da437536ccda738a6cc`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/scores/anomalies.jsonl` sha256 `23c1444126b535fda8586bd781436c6c60c2b11059c89a7405f0d5dc65f47955`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/scores/manifest.json` sha256 `b9a23c061c2821fc53eaf4ff412c574a6de1141e7db58b021016b2e1e53a61e9`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C007-L1__png.json` sha256 `37e642eb6fc2778754c81ade9609883b1a1770d7925f7bf1fd0c2a12aa900ddd`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C007-L1__scan.json` sha256 `9e9d8030db61c7036afd8219655396b5e4fcc0a5cafc5b2a2e9eb12fa48407b9`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C007-L2__png.json` sha256 `d25291c73ae78c5e7f1f6f4e6cb727cd03db34630ff5dabdebbe9e0cee75889a`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C007-L2__scan.json` sha256 `07c2a9c326c408a3c2befef22b3e2b2c8c71defe8d9ed64ac2b34409f7aadd6d`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C007-L3__png.json` sha256 `256dbbd88e8d584dd0e3d561950730817495d38d335688003b754a6d8e40bc81`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C007-L3__scan.json` sha256 `36b0ad6740ac9d91930fba8fd7a1e1855bc75bb9325b6b6cef74853731f70c01`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C007-L4__png.json` sha256 `bb753f90da82485b7cda9e131a4089cdb0cf5e4eb035bf7353ae90d7afab82e1`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C007-L4__scan.json` sha256 `3463311c2a9d20b3116bd77de5096e45ffb6ed8363027219eb77d673f2dcf549`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C008-L1__png.json` sha256 `6c7c6e5389225ca85872e8eec81b4bc7cd2c792ff6b37b3b5419a2b2c7b7e479`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C008-L1__scan.json` sha256 `5399d310e39dd6f8cf8db4e6a1e8efb943c99e040f8c800808e8b91f0d664887`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C008-L2__png.json` sha256 `76869033e1e836d9ca4481be1465be4e7ac2347c29e861f3e074336622071f9c`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C008-L2__scan.json` sha256 `8dafae3130ee612cf7cc9d53acb1d1b43804a61694a6883b23421e92b4e24bb8`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C008-L3__png.json` sha256 `7dcce456cb7d4601b3ec6d469029ce543ae43b7dcbc7defe0d968200e1b6fad4`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C008-L3__scan.json` sha256 `5901e00dc90871c714ec579fecd2b4f14f0bb29c2c6c1619f56a436790aaed24`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C008-L4__png.json` sha256 `1f39a77aecd28639eba25e197d5e975a11f2965e4c1cbe734ff7e4f1f0de7969`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C008-L4__scan.json` sha256 `ffdea8d57b2d3688dffc1c37e31b9ba3f27489aff5a11ff8d32cb745e1ee7e96`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C009-L1__png.json` sha256 `3fd193fc412389df3bc8f86535bb8fa721fae91d02eb33ae6d673bf5f5bffa10`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C009-L1__scan.json` sha256 `0f60f5fd36e7d5f19fa96b625fca4b07bb091d5930c0b9808b83c0c9798f54c7`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C009-L2__png.json` sha256 `8814c6b32d56a67028c6acfc3f6aa63bb32e981ae06d47ce7e3da74bff87e9e0`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C009-L2__scan.json` sha256 `6be97315bad8492a061938dd615cddd9a90b928aad04e85cc0f46eec82497ba2`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C009-L3__png.json` sha256 `91e896d743f36ef04b3b1da073bad047355d11bee05362c06d55bb8224ab0c8d`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C009-L3__scan.json` sha256 `4671f64b981c563ebc83756200924cec50c7eaf7a9b19b9f32bda9565de4c1aa`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C009-L4__png.json` sha256 `56397c1a77182de0a113d7f53eddd6d5608af94c352c7954562f9e8699e264c1`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C009-L4__scan.json` sha256 `f5b29797f26adc6e64dabe8182c098c1cc029d63f0c4435dd71e48473af2a333`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C010-L1__png.json` sha256 `9f38f0d81875f79e78f0407c663136dd1c3ff25dc10503e54f32485d4ed7e05b`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C010-L1__scan.json` sha256 `28c6d28d400acdda81ea19b19e3352612082bdc24c5f7101e56ee18c7611231b`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C010-L2__png.json` sha256 `dcb2c7ea43847597217d31934c77e1ec6fbad67c844fd2fa6d4aef3187c91cc9`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C010-L2__scan.json` sha256 `bb4dc14b539eecb0f7b813a6b465aa51f3d7f94afc485ae13ee041076d94ead0`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C010-L3__png.json` sha256 `67b957866ac7ab10976d637b95f9731841d381cef8899baef399756e59ac482b`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C010-L3__scan.json` sha256 `1fcb887a24320154c6d2cd3e37761960a3ca1e7427f8dc65d51c686fa54b3fd2`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C010-L4__png.json` sha256 `b40541e30dc594a1a0780f6b5830a484fafae9f56065cfc391b9bb2c9b9bf291`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C010-L4__scan.json` sha256 `b5653cd14bdb2aeddad4f6daae877e952ae3792fa68f7add316ed148206afa17`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C011-L1__png.json` sha256 `f877797bd3789929cfe06aae45214e27a3f3ee829fe867bbea602d585108a9cf`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C011-L1__scan.json` sha256 `7cb3d52d10c78b32142b852386f9c14461af767b42798e4002e2580bcb548644`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C011-L2__png.json` sha256 `e047fa8e9e354ab5d5b8691a761c09162b9781e175935addbc017b2a17458f69`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C011-L2__scan.json` sha256 `96f1b9b1e1ef05f70bc33fb2231a91b9af63960a0cf8730a130771c6db812311`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C011-L3__png.json` sha256 `5b489baf437e5a13613604b84766323b606f00476490e829267def5811cf67ad`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C011-L3__scan.json` sha256 `ea192895f4477d1340dec749d4956c843ff2d8441d969b045af69048b239b8b3`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C011-L4__png.json` sha256 `5366c6b042782c8e9c4d0008936a72f24e6a87182008fc48709aeb6b7e3128e3`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C011-L4__scan.json` sha256 `5b70cba332fc18e7799d9b51ac830f4927caa6927c26997afdccbb4aa9011517`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C012-L1__png.json` sha256 `67353b201d440a46777c5f04e20b77c00ae78fed9a0b0ebf60b2c8aa50bbf5ee`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C012-L1__scan.json` sha256 `64fdccff25bfedd60c130caf1985f08edddd286bdf3ec501e9b1a77f7ad4a9a5`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C012-L2__png.json` sha256 `4826b690a2027ae5f756f815225cbfe9e58cb5b8a239a21abb4f8be00b4ccd18`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C012-L2__scan.json` sha256 `09c5fe398290a234c9304fb4745d48749bea5c5a777413302e7a688c49a5adae`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C012-L3__png.json` sha256 `edae7a8b98947907af03cb9a501ad26208ec04a27bb13687ac3b4b06ede2044d`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C012-L3__scan.json` sha256 `f593a720086f412950545c4f7b74954b25829f6feb0654d01e78addbaeed9b6f`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C012-L4__png.json` sha256 `2aa8a179388d503092dc7edbf3036b58e32dbd517affd7774001f30208290b6d`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/C012-L4__scan.json` sha256 `2900dc0f3c4b079760bda90913c06e7776aabd4faa437021e6a57355a9173d91`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X003-L1__png.json` sha256 `f49abfdf0c983458b867b5197f052072f86a7be030630aa18e1c86f4e0cc095f`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X003-L1__scan.json` sha256 `c66ec94f433d5ab8a3833e989a95600d517ff07fcb895f1018e8e5975cd81f5e`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X003-L2__png.json` sha256 `b81aa6062ee1523939c2ee698dac6028443b23fa1f6b0619bdb415b0302226dd`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X003-L2__scan.json` sha256 `39f71797cc5ebbbca1cc074a2a4a9c8ddf207013d995c2af752a36defe31afad`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X003-L3__png.json` sha256 `c2737e99e55c66318c5f3870853d83abf56782c90f0809913d0e855fde6a406c`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X003-L3__scan.json` sha256 `bfa98eb898e613308f8ab499d35c4357ca16bcc7c86fc77886d9758ba263e4e4`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X003-L4__png.json` sha256 `e13bd9115e9ef5a3ce059a5510bacad4945586bea9411fc80527f923084186c7`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X003-L4__scan.json` sha256 `f6318bb89a6945dc652deaa218450e9c9138d9cd68711338218f7e02497ef684`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X004-L1__png.json` sha256 `3c63610dd3cefabf22acbc99caacb1b75c6e199bf6fb6b16f89a6c4d1e6661ef`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X004-L1__scan.json` sha256 `609550ec58247bac7525e16c2214e79bc38b14933ab3b1da5a5b7d6740e758c4`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X004-L2__png.json` sha256 `31762e2a09fe469ae96493b92b5ca1bea5868d7d609a5b10cacacc35ec41c23d`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X004-L2__scan.json` sha256 `67f2de623eece57f7a69f69f6ac85a0e8069ebe1b6914c837dde00d91838c504`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X004-L3__png.json` sha256 `407a929363da8ff80444b0370a204dd74f79ba05ae54822f65be5d2fdfcefb3b`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X004-L3__scan.json` sha256 `aa4f4e246d5c2802f744d216a1523234c8c9ef009e4613686726f6ea32807e1f`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X004-L4__png.json` sha256 `0cf362ff05cd0e13412d2e0a285ef97c15c87e61c231291713d0ffef2bcae45b`
- `experiments/EXP-001/runs/official/20261204T164304Z_B-ocr-medgemma2-e4b-iq2-m_holdout_f03fce/predictions/X004-L4__scan.json` sha256 `a8d08f3b2bcc7d5a69e5b4c43c572781b5fd26948a5357eb72e8aef79fad1726`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/run.json` sha256 `d61657cc96e6429e4faec1897f568f633a5cd305b44a2dd0f13ba2d81c1aa9b1`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/aggregate.json` sha256 `63c38398b269afc3aca938f6b987923909c42f2324de26a9bc4b521c709ef577`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/documents.jsonl` sha256 `2582d7794ae47b3e8c4091ee1e900dba1f1e3fb7ed5b7dee8ad2ae53f808e452`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/records.jsonl` sha256 `bf2278880bdb74af406458840bfd300f1255d16b8139660a54acc65f7b3a6c6e`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/anomalies.jsonl` sha256 `23c1444126b535fda8586bd781436c6c60c2b11059c89a7405f0d5dc65f47955`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/scores/manifest.json` sha256 `21ccf0b790fa0623aff43bd5f0a7b02e94e7eb66234514f0e54ff8156b6ca4ce`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L1__png.json` sha256 `22728005c667db9a361521939b51fd071892ab51a0a12458d2fac39d8c7473f4`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L1__scan.json` sha256 `f09657c507caaf99a2f4afb99dd5bb056694113a62409e2de0e216d08380a4e3`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L2__png.json` sha256 `c3bbbda4f103e92d2f1eb05a88d9390cea52e9d93afb55e9347b2f5e728e9310`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L2__scan.json` sha256 `6c961e7ed9c2cc98d70c6f5196c643898eb4810e265179b5763f35497a9809b4`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L3__png.json` sha256 `6cc20d83076e47b6eba865392b42efd2c1e2acc8891f17577b4574c59a541ead`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L3__scan.json` sha256 `14724be9826aed8419582486eaaccf66d6571bbdf39457916426b31f9dafa160`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L4__png.json` sha256 `d7148d7b8b4e386f127652bcd82dede27556716a062097c55fcbfafa5b0a848a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C007-L4__scan.json` sha256 `a5aa916b91c7e2327e02f7ac16c91af128abb471497620abefa0f974b7f52a92`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L1__png.json` sha256 `2316bd885f21d6cd8f3e09b86ace5be23476c78fba221fb6e64a242b9ab52e9a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L1__scan.json` sha256 `5a8fd54668c21c5f0cbf3297a813f8b91fe0d35bb03271f130992593918cbd2c`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L2__png.json` sha256 `03e308a78ee6207b432403ac790a36fff7e514b9226be636e985d89f58fabcf5`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L2__scan.json` sha256 `2f165c4911ef61b04dc94666255736e6a97ac9ae858681353d0cab1ee5f36795`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L3__png.json` sha256 `e356445b7034ccf8b6fe513cce339c4b8febe782e1955eaf5f4da0201238c595`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L3__scan.json` sha256 `57b90a6def973a052b9edfbe19824195634065a5232c0b1c4885724185770f2e`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L4__png.json` sha256 `3b3cbcfb60b12d1c6059d6fa88df397d7d4a020ff67db7a4035b19872c631db2`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C008-L4__scan.json` sha256 `48fac8169bf84ad67ba4600ff1b648d56b032c7800f46cf38e90e28fc3a76250`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L1__png.json` sha256 `5ca5fd33482f691268bd494a13bf4af5c53f5124c3ac53421fcf409cc54d80c6`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L1__scan.json` sha256 `ad8062316ba6bb5ad4d916a4e0bb54446c60b6e624fa99bd74decb38d78b1618`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L2__png.json` sha256 `c5eb217bd555e9d5417934c5bfc2d12e3f8b5006b45c10a9f6edf8e9d5aa9ce3`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L2__scan.json` sha256 `36a1ce67a10e4518cb97742b666e1b5d0adf11c7b54e390a433c4e9bc54b436d`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L3__png.json` sha256 `550bb8f1ffd043533d674a775ff2feae9a3205e2eb7605020b411ea050c22582`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L3__scan.json` sha256 `d7513cb84d016f9ad3ca7a2509c8dd8988957e49912ba13957ce05bae82421b7`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L4__png.json` sha256 `5a07b5ba06a1e346b313e0ab7d255e9fe9c2e3ab9f5d1b2be58f8eb94c285860`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C009-L4__scan.json` sha256 `dd00f4ae27f2c7b4f84a3102c6e105e01bc0b9305c27fca14ccd9326de6b0a45`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L1__png.json` sha256 `41f5baffd0b868d600a4d158e1650896ba619d764f1c090743406280965d4869`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L1__scan.json` sha256 `b53c2799ce11197ca3f8374a7719c48c94be4e722991110c52b691baa3a3c6bf`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L2__png.json` sha256 `82f7bb7b52386389e2844fac98eb7ab200538375a0af3d06b3c4b3f008352068`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L2__scan.json` sha256 `ceb83c53a968c1dfe62514570928419385501c08ebcf32096c4645a6263f9e82`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L3__png.json` sha256 `f8f7c5aadd07ec8baaa6ee792313cbe34ff94079242b47a6d18b3ba205f1a9b9`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L3__scan.json` sha256 `bc1c3b0d3c8daafdbeab642d6f2715c78d26b46c0956eab97875e930f3d0455d`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L4__png.json` sha256 `3e5d029209d4d0362c21d80db99b31665e8b27dd581b9c1236d3b89309221039`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C010-L4__scan.json` sha256 `c6d129a82811d3d51b7e513fc78e5272dd5683fd1300ead3c51e523b5a38eacc`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L1__png.json` sha256 `93b53c988ecc7eab1042063d51f4eafef74fc95c40f06ce249ef5a4bc2d22a31`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L1__scan.json` sha256 `75bed2ed3a5d86cf7d7f93df57a1b4ad824ed4cc2b2e4b1d7be56d13470b9cf6`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L2__png.json` sha256 `9053994286b42599cd56abf09e443f3da6f4d7f0d91f47fc2ed82c2a0e49d386`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L2__scan.json` sha256 `25146ad6d4d983f232b25b03b78ba7736ee7d810c8d496a5b34b4e210fd6cfcc`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L3__png.json` sha256 `c66d25273d517b897c36ba78ea7d4c388c1fe091dc9e1ee6438bf57828407fb8`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L3__scan.json` sha256 `f3b14d4cfafca0b02643b40c4c33e1439fa6a4fd6616764e7d1e69f6994bcb8b`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L4__png.json` sha256 `85ca6b16bf87485b74cffb152862d6c13e9666d55ff8eb7b2c0d9a2fdbcf87dd`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C011-L4__scan.json` sha256 `39d4ea9e837e9c6228d60370deb27cdd3fcf059b66665d432a2a3015955bb216`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L1__png.json` sha256 `b691d54874a4bb60b40bf1e8182f9bfbc06e8b91962034d737b6dcbd4a3ec587`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L1__scan.json` sha256 `0621429acd54f12fcb2c55af1831352ee2ddc6614994b7412717ae1bedfe44de`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L2__png.json` sha256 `e5b1fded6d74664fe80624124b76311a14e640e7df24724692164168b0532637`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L2__scan.json` sha256 `5d68eb4b00dc5f5b966e90bc6f031b61f8cd7a9d892c190b5cfe37a848181164`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L3__png.json` sha256 `e5c6fc98045c799f8217950f9378364ac0c6fac98ab831b73b57c0d43389443a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L3__scan.json` sha256 `a9508ed1ac6e3147fde5f3a9cf320450e8a181647384791ec4373830c2c5cd7a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L4__png.json` sha256 `b8673c1440269307bc59ab67986ce332b5102941f5075c740170cf375ce08856`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/C012-L4__scan.json` sha256 `1e854445df966e650924a48c6cf8b7f8c6a82488bedfce1609ba1046fbd6c6f3`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L1__png.json` sha256 `918e9099fcb385f0b7fb008ab55b407b66c3836bc0c2298ddb459f51afb64d93`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L1__scan.json` sha256 `3e36595819d6e9c2ef00f270b2595c439cfcaa24e1361b2078a0524ea8e08b06`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L2__png.json` sha256 `e5311496a83f1e308bc1afa0491c03f03fdd3d6534d8909e7dd40cf0f64f8e38`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L2__scan.json` sha256 `94ffd0ae6cd87c2bf36fd4dc0c5467894323b35c68fbb5f0cbd92efd235298fe`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L3__png.json` sha256 `638ca9812378e83a6bbc393e2b573de0262c2ce56072ffe4553deb76b8babc4f`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L3__scan.json` sha256 `0fb0362f0ab0016c9ebb8c149a0aee85a21e63e3522a7768703627ee95d2877a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L4__png.json` sha256 `a61d5b772ee4d4804dcc2caccf7d705eb2d2ceab2d11c20008cc3c395d5cc0da`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X003-L4__scan.json` sha256 `bd0fdf9294f9018cdb9c9bab17f157eaa61e6228d86a00fb144f10af007efd8a`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L1__png.json` sha256 `237b735d7695cf3311851d39f1d7cb06e98049f5bf7e2688a44aa74d16c5e09d`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L1__scan.json` sha256 `48c4c0693b55931e41269a124443d65a667ebe38803204431b2e557aaf46e7ce`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L2__png.json` sha256 `b11aa289981901d2201e5a439846ed64d0e3b98e343187bbf78bb69d723e7ecd`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L2__scan.json` sha256 `741540aee97e81c0639973353072b162d38362b0dd7e8ecac2e62ee676d095f3`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L3__png.json` sha256 `ef5611aa264283cc5c938ac45506e0023407fdf52e2a8e4dfd36c81010a2abab`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L3__scan.json` sha256 `0aaeaf1bcb2e32118cc670e0e1517e0f29bb9e71f5c601f324ffabdc72d9bb2e`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L4__png.json` sha256 `f69c4ec84fd64d1cfb0b0a39ff1546c6ada0f6a626a3c11c117143f4a24b52bb`
- `experiments/EXP-001/runs/official/20261201T225445Z_C-ocr-rules_holdout_7eb49c/predictions/X004-L4__scan.json` sha256 `604a4e1adcfc56ce3c7b2cab4f36bb4700265b6f0325755a72471ea96daf9eb1`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/run.json` sha256 `9812fbafba58b27dd4d14eaa4ec5ee65b9e94a9522844dc61009f9c6c7d4de3c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/aggregate.json` sha256 `b01ad18da16f4d789566e3d5853c926d47825f7bd3b4173885ea590e9f7696f2`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/documents.jsonl` sha256 `80708d09293dfb7cb6fb8da4596288be8fa588fcecc6ab1abe35b4c96995cdcb`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/records.jsonl` sha256 `b27ae88ec71f415813441f14b9510843eb8d1d3785ad76be622cec5ac6084a8a`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/anomalies.jsonl` sha256 `4e272a32ceff8bbe6f90450300dc916aa423239edb1781ce95ee88a6e18b628c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/scores/manifest.json` sha256 `69a1ddce9e9ef595978f188fa059654ce84791848ef3b8f4e7981afa0aa8eb87`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L1__png.json` sha256 `57eef85db966070c5d41ea304c7f822ea8eee319f0f01db7712045bb60b72d62`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L1__scan.json` sha256 `516fb51e4ca9cfdc2ea3cfa4db03d7be482321ed8fc10d86f33dc8d9b1313907`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L2__png.json` sha256 `4ab66396d26c37bd8c53eaea5932471d16e686149c87d506962f3d442b90ebe3`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L2__scan.json` sha256 `258164e8a7700f892ffef22cbac2026c43c3d3ea02e8300310b4408475530066`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L3__png.json` sha256 `a914b47478045df6143eb16cc3be09112d033858ccaff6c4bf74d3c4b4a3102b`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L3__scan.json` sha256 `7e8420ca1503bd393bd6ecd5491223380a73db91b4386f8d44bc0b342c42218c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L4__png.json` sha256 `58e74a943fa0e06a9e37ea4126d3e1afe76e0305629883d6c80c1740a818e367`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C007-L4__scan.json` sha256 `5f17d0fba44f8b3edf7d6ebb63a4aa325037c797b8e027e76c8ae98a3f46f018`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L1__png.json` sha256 `a3ad4eaa06306b0aa338c021e1a5a762cb76869c785a55d1ed71da3c0fa4a73b`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L1__scan.json` sha256 `d8659f130f7497835e506ffdc28025ad2323537e4d70e4b4bdbc635a85c1fb9a`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L2__png.json` sha256 `f8eb29932c29e82d70fe082e0f6916247ae77453dcbb06554ad66749bc19e3c7`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L2__scan.json` sha256 `89649c33ca2c3fd8d02292a12c0439bb6ad1040bc9a196d63fe9f8d0cd67e469`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L3__png.json` sha256 `e91a68e17742cb94ff8e8ac2115b504eca4c8d69df69890aea2d046fddd0c60d`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L3__scan.json` sha256 `f615b01a334a2cf2de544cf25ddc9ed2349fe1c75d554fe577e220f1ffb17ac9`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L4__png.json` sha256 `62a3bf557c8251608d0b2b35d251a0727cb1f056320669b377e2039e93ce4acf`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C008-L4__scan.json` sha256 `380243205b1409b7a54da6106bba65ea419b10f37bbe0b306131d19223a33969`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L1__png.json` sha256 `70554114a194e4a838d9eccf7db27dfc489787212c62936209f0149edf398d88`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L1__scan.json` sha256 `5575aa167ff57b53b94c8c73c11a10fdfd8bc1c5b42e488627acfddd5d9fecda`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L2__png.json` sha256 `d227f0cd771dec41257afa72da0dd6959e8de0c147d3f5b04845af9d91379556`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L2__scan.json` sha256 `4277473c236aa83515931de68d3e78df693d0a2e33e06115947245515e8f566d`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L3__png.json` sha256 `fb141021e68cd198c4c7f1480490bb9d7683ae671b5e9bb9a6780204b63a9e40`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L3__scan.json` sha256 `e6610dd20abb7efe14e912077e9b5c0c97743da9a573c3bdcc98c909f1b31d98`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L4__png.json` sha256 `fde87f001d0eccc65a03cc18453bb67295adfe9cbb078c53ba287b39261e052f`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C009-L4__scan.json` sha256 `4448b1248c65bf3e6bc74df629f4748e5b23e02d9f39737387aff265e7ea2a27`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L1__png.json` sha256 `fbed9847a8cd4035bdbeb5c256c156c8d6b3ee0591d0be02a7e46269c2a93e67`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L1__scan.json` sha256 `97e300ef020281c18663c5f1056eaaeaa13923083301be529c772eaf052603a8`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L2__png.json` sha256 `51f9a83fd1c49b3d52f5a8c4287321dd88d13e1cdd4f7101aea00a17fa54748a`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L2__scan.json` sha256 `feba1932c477309687d8dfa7e2b26b3f3c4b408edcabeb12e21409383688cd23`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L3__png.json` sha256 `f1df9559859d5494199bf7709baf7c2f86549c253b4b009fdb43abe41e77af7b`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L3__scan.json` sha256 `8e04243a1e928d2e31a24efc61c447435d8be1da672d963ebf52b4effe6029a3`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L4__png.json` sha256 `b64c65f1d89696be900787291956d93f1a13be21aaad0d2336e8312b73c455cf`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C010-L4__scan.json` sha256 `fac3b7f8970968e4936e085fbdb5e88c4ad2c51b5cec860b1d90f92e993e7ff4`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L1__png.json` sha256 `4ad794a59a946b4e5391b0eb234e9198a1be6a805d5113cb48779e3d306f7c8f`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L1__scan.json` sha256 `678a4c7d634d958a732c119fdceff5165e3120977c579b8db52b505948f378ce`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L2__png.json` sha256 `3ba8ac51a35ddb9e294f6008e08db48b63499a2859749b0e7fea0c7b1a900dd3`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L2__scan.json` sha256 `cd488757a95c862e26f3f6783fa026ab195014be8490b6795862ae584d0ae32c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L3__png.json` sha256 `6257fdc4957ffce7f818a8688f33483e2bf76b5fc4e05e698146f5f6939a1dd9`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L3__scan.json` sha256 `d70169186bd8c4d186472e823fd8d70a0cee791afb7de04687a1d36a2077b626`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L4__png.json` sha256 `ce765bdb4492186e10dcbe837b3aee04d9a326ef974429e5d9b0e2dd8cc9b8ad`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C011-L4__scan.json` sha256 `d53e4d1cd6cc7e20ac426dd64869fa8858a4fa868bdb256913b516b467ca727d`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L1__png.json` sha256 `0e18d402daeab225f945f80531e8ee7048ca75f4c0af411f1d182f5e7b9b8c1d`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L1__scan.json` sha256 `e2dbd26c6a73c043c22b7d4fd162d955b6f0d94a9585120237de0df241e83420`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L2__png.json` sha256 `188652b2a8e6f23c5a05d990226d0f63fd30a6155e5d12abb485014d7506a60e`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L2__scan.json` sha256 `be72731009bf5e9bf55f233f061eb142749a83a5b04e5b77dea594b0ac040228`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L3__png.json` sha256 `fd9bff955299d3242dec55c8d867c961205b01100968289901a270fc904e2846`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L3__scan.json` sha256 `4b881803c70df8ee1d841122c16cd7bfd73d0e8245a6b546b9b0605b3f019e28`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L4__png.json` sha256 `d18f3d61d0892a9e8813965d271ea8f82c6417c8acea239dac5a26ea98859b3c`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/C012-L4__scan.json` sha256 `57bd77a78c61406cc08e2f2c420de10ad693f684b5d27102ac9971cae0e1a188`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L1__png.json` sha256 `ed02b16222bef1f07605b18d1f1fdc27e1c54b6d9ea61625abbcb7b84611481e`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L1__scan.json` sha256 `4a90e622286e25189593520f079495f480c0a88a9baad9dc858b76e34ba61178`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L2__png.json` sha256 `eb1c7a75714191a618f680e413c7d1283a1102846c7fe8cf7a590cbab38ff089`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L2__scan.json` sha256 `81ee9461b590cfd03333b694e52f2ce0de12ef81f5258fe40d72f9abc7fde8dd`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L3__png.json` sha256 `ec6110eda27d949cf8868509c7ff4b73b4dce5b5a5a1f63b2f444d03ad6d4d23`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L3__scan.json` sha256 `215736f807e0272f16147c7df2bac49aa099e3e711ea1814dd6183db278f80ae`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L4__png.json` sha256 `1019c76361478375162b7022040a51aa8922af1b167c31bd603cfb58f707beb0`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X003-L4__scan.json` sha256 `31a922c6277a1f33e8bb127b170bbcfd85932f051bbd2fe801aaa170c195af02`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L1__png.json` sha256 `934044a66f4f647366d762c259490f27be88f4bd06fe17a8f2c9896e2ca7cbda`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L1__scan.json` sha256 `62e576067b8e943e17f1127335d4701a6448a3e48d1d9f981e981ceb866f27a8`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L2__png.json` sha256 `5ded521bc32cb2eeeb520bfefcc499ec6b3342ff0361c0ec8542154c7b641da2`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L2__scan.json` sha256 `4907df97c6e50e94ad482d4b2625cbcd0018bd2f07fe48d8950892d9172c59f2`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L3__png.json` sha256 `14bd31ea6cc08c2cf6582a94933c3e18e4ca6b55f63ad9978e145725d9c4c4bf`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L3__scan.json` sha256 `e35b6d6c317b12619a9b3ecdfa17966bc4a18ab4b40b0b77a814fde11274dc61`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L4__png.json` sha256 `286394381774e3b7ad313d5018b73f564909f6135701e752b5f0229ad4ce2faa`
- `experiments/EXP-001/runs/official/20261201T225519Z_A-gemma4-e2b_holdout_89b711/predictions/X004-L4__scan.json` sha256 `fe60f922f3e50f12b91a8ce1159bf2cf83e6c19cd8ce0782b740a8f13323050f`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/run.json` sha256 `e6ecdec5472c0722562ebf713c24b5c39e00052dfb0807325d8607c33e863eb5`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/aggregate.json` sha256 `c8e37130deb35ca5e067701bfba37631beb5c56a5af311328721b46ab5644b35`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/documents.jsonl` sha256 `167497a01c6f9765cd7d6304586e25ba1cdae9041d9649a3c56462377e6368fe`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/records.jsonl` sha256 `bd5775576669b225fdb76ab3274f35defc8d4ae068264b235f133aeea63f3bf1`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/anomalies.jsonl` sha256 `6f1750eb7d1cc4fb2a50db0baaf7dbc813ecf9aacca269a5fa43ab2d1a0f0c60`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/scores/manifest.json` sha256 `4032edc328cb44f0c923ac9cc108da18633fbf0d223976e6bbee41ee03291ed3`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L1__png.json` sha256 `27a34ca049990a90b43d7d9c15fdfda3c0e9c009da01fac4c04ec8faebd6979e`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L1__scan.json` sha256 `7ddb0176574f12f1c9717ac0da1d00b07f5cec956c8e1522e7aeec20814192da`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L2__png.json` sha256 `bc77a34c2adf807c35ae7353d1b57ea1488454b1009a6dc1e95dd3f643d895a9`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L2__scan.json` sha256 `82c8a46dda9b5e26a6d297138f015765515ea5328ade6abf5949bb26c2ebfbf8`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L3__png.json` sha256 `a311f52176ba281899d5bd40c4b65a50035749e7080f8314c36d697c5a009fb2`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L3__scan.json` sha256 `d33435d76b74f109a78db233e52766a77f902519da24d674f5d69c8bed05fd19`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L4__png.json` sha256 `210026896c64dad58985b10d969b2335b4f11588ecb9a3bc9a10f78f93eb8a3b`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C007-L4__scan.json` sha256 `dfd0e9f09422516786627f06c728a2a5556e80a6a685e214050ee5d626002a97`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L1__png.json` sha256 `35c9d7836c995c0a4ea18150dbe7583e7f7b36d905689edc8d19b841a15bc715`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L1__scan.json` sha256 `430b271443e01dd95ee5388095eebeeefbf72778a4cbaeb131d628aabdaa248d`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L2__png.json` sha256 `264a3dbb9fd5e3821262a7ea82c391fd6be90eb19a8a9897772abb6220c2ad80`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L2__scan.json` sha256 `c0d73e540abad6221cc97e2fa878910fa548c993e7bd0c7a68a4fe0607a90edd`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L3__png.json` sha256 `3861bd9cd82027589a2837fb518496704d6d9c815cd58e7ab03b0e5b9271dc3d`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L3__scan.json` sha256 `0dce8c76f65964fd7651fe388b239a552ed4292ac4a23384c7b355c5b02ddeb0`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L4__png.json` sha256 `5eb6364058eb22b29d7c0c855bfd820a4f6c797fd31102f12a0c709d84df66fb`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C008-L4__scan.json` sha256 `c3f6da91205bf163200bc42daeea404d7e07a524e5a2d256050b6957b0bdd8a4`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L1__png.json` sha256 `7dc2a263f7a07ffc2b999a575c37edb1274193dbd4d95796eb999a7471591af5`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L1__scan.json` sha256 `b9bda01fcd12ae9bb7182cf7b4d2e7cc6be912b259031a7beb03bd8a9b449a4a`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L2__png.json` sha256 `37124f11c6254b7b6b5bea158f3dc67f4dd3bde88ae2b7c13e1473bb0ffb6d61`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L2__scan.json` sha256 `df3f0137e7440b436a71fb388f072ae610c90db340352b56bb748afdd2df55b5`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L3__png.json` sha256 `b28e7c4998bb593aabf1b43c1fbad6d18075e01b6eb26ca1e85b6bb8d8e39bf6`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L3__scan.json` sha256 `dd4a20dcf1787535a3a6d48beb3983a4bd9014fe9bb8bc1d1ebeacaeb7c0ee56`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L4__png.json` sha256 `064637f6839f57da3b99148f7ebdcc0425cd6e1f796a823cd767662e2793104e`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C009-L4__scan.json` sha256 `9584bd7f920c57addcd9302fdb9ccffb98dade33715702b1fae1e9d28781ab31`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L1__png.json` sha256 `e8d92df0f7afd5d53d054a1c1426d2ddcda4e867cb0a08a6b51b811cf7184fb3`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L1__scan.json` sha256 `e87d3b70bde1313c6e5a664d56af07255760a5c0f16fb803df07b18957f98545`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L2__png.json` sha256 `7000161a2ab3825385ab8f08964aa1b07e27983568354d3de0dd69339da695f1`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L2__scan.json` sha256 `26ef9f7f51c1892e33d6a2be4444d2af2b68fcfa5f3360398503a41b8db99364`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L3__png.json` sha256 `59bda91f3efe0df502d3c404416c21ae262e9c8308d684d7a302345d6fde51af`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L3__scan.json` sha256 `8047df701a6b5b54dc4029055b0c3fe9f689c509ac5107ba73cf280ecabe2168`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L4__png.json` sha256 `2f62c54778a54ca0d02537b56888bd1ab3593a8441c6d050e158788e9fb5dfb3`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C010-L4__scan.json` sha256 `8518896c653cba4bc94d5660f3162eefbb55a2f9b159cd8f93ed9e699a726646`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L1__png.json` sha256 `9f500340c83827cc56a818a662a03a56cbaf3ab31ba2cf3856352f7fbaac6ee7`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L1__scan.json` sha256 `8d085dd93563c19c7510ca6c2f151a3b095e52546639631ba49d747159ff08bb`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L2__png.json` sha256 `217ac56de3651f36e757ff519f62161dfd3e4fe882d2019920d526f3d455d231`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L2__scan.json` sha256 `44d8780d982b0d0c99cfed15b2c8397074d27c8835c8f833ab6bf56898eab765`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L3__png.json` sha256 `fac1ee13675ec07fbe8752099acc9925964997875058f6d2b6e313ccc5d1574b`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L3__scan.json` sha256 `2d42067c099721ba2041b587631b9c453f9f4f840b9858c8ef7d9de8c4430d90`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L4__png.json` sha256 `075fee2d1413e1248810163105224afa018ed173cf44c67397a6062fbea5cb29`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C011-L4__scan.json` sha256 `dc86e8e0816c302d194ab1d5555b1ecd64ddcd76dfd6f6c1d8e307d256c723da`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L1__png.json` sha256 `a5f810b2d5811b7c2ff6fff3d45e404f23389bc4886a8d3ccd1e43abd68d50ca`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L1__scan.json` sha256 `d6264cff6df1a6331b30e667eaea89fc920a748f0ca2bc789957bed011558fc7`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L2__png.json` sha256 `53131d8a58a01869d94cd4a8d00d51de2037c74dfcfee747b068e96c9ce13b9d`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L2__scan.json` sha256 `5d30f5ef077b90ef240b0cb9cbe3f506029cc40a834f5bfc6fdb2c361cdae0a7`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L3__png.json` sha256 `c760244e23a0a527f009e329513a0d4eeeb3a757adbafc43d84fcbbc54d4c826`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L3__scan.json` sha256 `fa54390a21874a05a11b901ebc8995e5507bc9531c77c52fced147f29bdd7d46`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L4__png.json` sha256 `a6e4e68e25c0efab7b02cf94505b6330781ba6efae6629cfbc60b8e998bd14c0`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/C012-L4__scan.json` sha256 `cfa0f114951f254c67699cb757a0f888bd3a19455d31f87269210eb5a3593b70`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L1__png.json` sha256 `44e71876104f458579ad2fe6602b21ede565ca27ab50952efb1f2e0e97021bd6`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L1__scan.json` sha256 `f5c6677dffe1648eb19c9c65f2aa1ccb03e7451f73e57f1d577d5e8ab2554f7b`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L2__png.json` sha256 `eebfe2bb3801196a7391b13e8ee818cb8bda480c8dd9e93388c5bb7b80af5185`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L2__scan.json` sha256 `299688dafbc447eac426614ffbdf464bf38deb8de65a561410039c2d23097d5d`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L3__png.json` sha256 `5ed5fbe62cb18ac1d07bee34ae3f3e03c6e6d1f53ddb267e6e2706c71132ba62`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L3__scan.json` sha256 `901a42a295446d03b06f3f7d6d8290f06579fe7f4b84389e1ea2167779320160`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L4__png.json` sha256 `487632c8b4f8cd03cf0041cd6a06fa3766b586419925f46212f5e35732870591`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X003-L4__scan.json` sha256 `2cd200cf5b7154ba77ca5efa3e2bab674d6657457ec4e0dca5c5862794e72dbf`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L1__png.json` sha256 `a5fc3b9e99ab4d62fb8eab02da9467040e6da3adfa76ec42586d5bcb588d0fd6`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L1__scan.json` sha256 `9c690bf5fbe8f440fb3d845984c534656f55e79b26dd407a52bfe407135a64fe`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L2__png.json` sha256 `cf561ab97f61a5d1d567cf4905bfe6afdbbd2e1ca62569a72399166d2f03d3d1`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L2__scan.json` sha256 `1c6fe051d6c0fdfbd0f8ec5a02b807cd216e03d13eae41d14513890f03038145`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L3__png.json` sha256 `85dcda27abd94327d3ab3ba5534b587dc93e4b8e3ac3ec085717fcdffe8e3b5a`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L3__scan.json` sha256 `875915301c15bd80a16ce12ce86fe94fd567b31910ffc36f552e7f895ae68604`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L4__png.json` sha256 `4e5a44460f3325486b67a65657cbf605a05d32cd69a0f0102eeaa7ff67c18e9a`
- `experiments/EXP-001/runs/official/20261201T233138Z_A-qwen3.5-4b_holdout_3e9ee1/predictions/X004-L4__scan.json` sha256 `2f1c44f2af84d8de82731e26d853e772b4d1f82e34e89efaedd0830c1e5b86e0`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/run.json` sha256 `5a7c43ac9bcee21bfb2e52d2e95514094f6c2d5ca1ad22eb7562e69de38f259c`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/scores/aggregate.json` sha256 `5093e274d72333e8c2990e9ec50745d945ee3592efea094efdf9f56a95e0d9c0`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/scores/documents.jsonl` sha256 `a0984f99575640e6c1342ef3362f640790be69d64067b7e559945a8bc80243d0`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/scores/records.jsonl` sha256 `94689b183722971ee2011ea563d23f7b1225796edc2129553f29ce6865270e28`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/scores/anomalies.jsonl` sha256 `b76104ec5bebd6fe24cd887b149859c01f1b80ba8b528e2ac94bf4c74e514844`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/scores/manifest.json` sha256 `41137002964d33e41ab38521a82659713e2f0b516e7bc3d337a3a15b4ab10b2c`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C007-L1__png.json` sha256 `15104de0562d1c2267c99d7b8b5183bb73fa698190199ddcb401274d845b6a71`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C007-L1__scan.json` sha256 `db7574723dd4c51a822b2be91f8349828ed45035226ce7faa9d0b43d999b88be`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C007-L2__png.json` sha256 `3253ed984fdbfa3ba5fad273092fc6a553d9d365b2e3967bf60cf423c89e792d`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C007-L2__scan.json` sha256 `34733847b0483510e629f8910b9061b7760ea34df4ca94d251bc21acc2704fe9`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C007-L3__png.json` sha256 `82fecb7e1023a079eaf488119948c54e0aade3393f4112815c52e58adc3bfc8e`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C007-L3__scan.json` sha256 `73df7cc28bc479272f7a261999cc90d9762675ab65bc6b1a93ce903912dc0dfe`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C007-L4__png.json` sha256 `6443fe6438da36fdc6f89adb4a1f93f62c96bfd055978ef009fc599404c3bb75`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C007-L4__scan.json` sha256 `4e56035040eb281043e9bf63bf8f0cc34540b7f93020105d0f11e31606b797a3`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C008-L1__png.json` sha256 `bb08429c01c87bb71df459629f8248969cc7ae76d9a0c35943db3fdecd5a225b`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C008-L1__scan.json` sha256 `bed7d32f2acec36151267a0100102a883a07490f70fae574a24371218db922b7`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C008-L2__png.json` sha256 `dcef9b9d59b7bbb1c7e37e715a9888d5962d26046128b6447dea12a6d33ce51b`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C008-L2__scan.json` sha256 `b2f7dc293e4353894712fd284c9e11101c82e034a16817afb179aab8cda7bf4b`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C008-L3__png.json` sha256 `69689df603462573f1f8ae330ea9900bf924c858fa8d147f4e9caa5cb83b0a10`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C008-L3__scan.json` sha256 `d553af12885d3f6b7726c3e7d619c92b74bc9535f2e786bd183238d8dd71bf01`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C008-L4__png.json` sha256 `0d38900bced0f4f26020e18ca71334b798b001a2ed9ee957570d349a933bf332`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C008-L4__scan.json` sha256 `6cc92c5331cdc068790c5965e9cf3c7d542475a7aa9272ceab7b63a37a40358f`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C009-L1__png.json` sha256 `c17902c5ab64f711f948da2bb06f793be6d7b7f34dd218ded50445a029517638`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C009-L1__scan.json` sha256 `13a6922c5ff84001395d4416a0a720246ad406c75448a9180a3fc1010c8f1d39`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C009-L2__png.json` sha256 `b138466b7c36fc83abb064a5ec032cace83b965e93d8ebce7d29e64dacf0af71`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C009-L2__scan.json` sha256 `1e8c16ec097d17f6f81a862359f0eb0c01ed73f983c5fb779418a9978a561e83`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C009-L3__png.json` sha256 `0dfec75143f5ba9fcb1a61fa89a19898ee3d09dd0d5b75bb267d9ad060f61353`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C009-L3__scan.json` sha256 `b98c25663aa03b90c49f63ee6afb61dc0d67c1e4add5165dc575bb1a90bb3b87`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C009-L4__png.json` sha256 `11d1a17e2109b60151a33ea97dc5ea53bf913a7e092f0d914bf0df2546ea905c`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C009-L4__scan.json` sha256 `400e6c15f6ce05a1803244a7df6562df1c73495675a1489825e7b6cd9af7952e`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C010-L1__png.json` sha256 `4d42d4e6b6086ec792471a8367817763bf1338e2b35dcc9082258114637d95e7`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C010-L1__scan.json` sha256 `cd462ebb4f9f60a59d225b0e66adc1f4f0ba71761a052ac0c30bd178803e8251`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C010-L2__png.json` sha256 `11280f874538aa5d914a9fa4d3beeddebf626a3a427fdfa7d6f8af9f428ffbcb`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C010-L2__scan.json` sha256 `28a0e88ec3dd777c9f0201fd3f646bf5b16735116c3ba8b0871971b27173eddf`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C010-L3__png.json` sha256 `b97eeeeaa38ea6a71e0bafd71c230d63a6e50b7875404c2093d13e1899a0b089`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C010-L3__scan.json` sha256 `0f94f19aec45058ed2fda8897d2f01ed7c0b24d439e2c6e93e0ec1b82e381d1c`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C010-L4__png.json` sha256 `4e37d1db248a314f420fc26a5eb31c91dce62d62c4937fc675642cd6faeddb39`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C010-L4__scan.json` sha256 `76b336de69a851701c0f30351843c8c1bfcadcadf0ad767fe1a452f39d18e367`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C011-L1__png.json` sha256 `7ec703138c08ed49a549b887328d8b2bcd3df862dcbf49d452f019a7711970a4`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C011-L1__scan.json` sha256 `e3d910db8554f1cd18d117644e289914b89d8879ad49b3cffc9fe88fa844feb8`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C011-L2__png.json` sha256 `9c92c7aa760e34fc2b76d344e6dc347d230e1b9100a80d15daae413aa6f15cd1`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C011-L2__scan.json` sha256 `d7dcc8256e02ed4c97fb59ee76f4d6368247719212c7b85bd16e11724465f25b`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C011-L3__png.json` sha256 `b3b66dafcbce963e28565824201025fd7e0dfc8bb1684a0faaefce4a50b5c331`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C011-L3__scan.json` sha256 `0037392b748858df6c1a1e7b38d7cf932549d0cd0cee8258b8a6e012b1d5a01e`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C011-L4__png.json` sha256 `328773a4e9fc747d6a276d158c29e22fb7273319c1053dd23428f36647cc3a30`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C011-L4__scan.json` sha256 `ee706ccf997813f9770634c737df90c641788b7c6b9aec450da7768a6ab932e0`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C012-L1__png.json` sha256 `4b75ef9779a196d470d1329fedee0e28b6f71e8dd0fbb5f66e0bdb920aa879e9`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C012-L1__scan.json` sha256 `5183e92e41b32feafb6042582487cafd07d7f0438cc42d35674bd91d3746e1e3`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C012-L2__png.json` sha256 `8aa26c03494fc6bf9ada1e16a05eec31a72e861a215d6b9438d87edc2b8e0e19`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C012-L2__scan.json` sha256 `77c8d364ca4af63d18033d24b4c845c0a6e78088ff2c1033cfc10a713b3ccc5d`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C012-L3__png.json` sha256 `9f199d7200afd61ed8be6f593f387013c505a23225c0dd717ef650371d309830`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C012-L3__scan.json` sha256 `6292be187d52d1ad5552b577ce40358f71623d8f769ada9034ce433367cfe2f3`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C012-L4__png.json` sha256 `48700cb7bcc7364802dda000e794f245d49c6c837db0fc7b0f719cedf359c30f`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/C012-L4__scan.json` sha256 `480b8e0a2e8673c8954c2d988740018c1603708ecd945459082d65285a5fbc6b`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X003-L1__png.json` sha256 `297adae0e2717d92451fc5e465d7dea51c7f556d9e05cd5faedfb941fd12521e`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X003-L1__scan.json` sha256 `769e64899cdb78bfb7ca5c82a3fbe434af6e80ff5e76acb072890d741142a414`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X003-L2__png.json` sha256 `713279d2772f835ace5350f956f5a4b2b3bbf99abb69c9ba2ed5ae4b725521a0`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X003-L2__scan.json` sha256 `add5165ce95776ae551858211f47428654bbf6f7934148d7eedc50ca4d1f6958`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X003-L3__png.json` sha256 `475569ae03a383fb50d4eeafb23befa5338a5d57340a3493bc6de6ca179c44a9`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X003-L3__scan.json` sha256 `43f575c79d48049eefc81a0543c22883b75fb44956ba3ff4b5fb2ec6a8fa0021`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X003-L4__png.json` sha256 `a106fb9e4709523256131619c38706d5614625b4e1aab06fecf76e04ae42afe1`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X003-L4__scan.json` sha256 `7600dadad0e48d207c1069fae2713d7fb5702325b81ca3534e971f9c49056993`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X004-L1__png.json` sha256 `c5a4329b1082140bb4c9152e3d69c2baa116b8072356cddcdeab793e43f18da9`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X004-L1__scan.json` sha256 `2e29dcd8a5d76a99c9655ee5ffbf8eeda3ce89fd0300d99c28c2358e9d4d427e`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X004-L2__png.json` sha256 `29d67a9c1f7348b1bb43676909e2f455b8d2ca9ffea68bbed645a1b3083c85b9`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X004-L2__scan.json` sha256 `55d2be2ae451491e35aed61386912a666e7891dd68d101f53176ed73435889ff`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X004-L3__png.json` sha256 `aa334f60afb6b7a7e3f289d4ea44ecead09479b959988bc8d3e76232bcbb29cf`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X004-L3__scan.json` sha256 `24fdc90528a5d8868bc6f1a1bc1893a6d30d0236ba61172ffe30708000ed85ad`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X004-L4__png.json` sha256 `f568600e9a292ec28d6861409a19e5b945d0eeada30f6c24aa646e8adefde1a1`
- `experiments/EXP-001/runs/official/20261204T151846Z_A-medgemma2-e4b-iq2-m_holdout_7742fa/predictions/X004-L4__scan.json` sha256 `ac64db525b92005914a4839aaf7b92f047154f406ffa56380797c60bc5602c6a`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/run.json` sha256 `13e608dbea5242e94e604179cebace20084fdd13d8e23a51c6268cb433cd34d8`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/scores/aggregate.json` sha256 `5bfdc8f8ec15736245a4a6d7175985767641f32963c9a23de6f10e696ec149d4`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/scores/documents.jsonl` sha256 `e5a97177e54012454ca7ff2963e814df975926d01571ead977419f0148856faf`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/scores/records.jsonl` sha256 `7052a25bb5175ccee0f04064b2b64fbf402858e28041975bfe18d8243149c9fa`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/scores/anomalies.jsonl` sha256 `b9e280783f7cd03e5345823fdf8e94b3d4a2f578895c883d8b91108fd82a485b`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/scores/manifest.json` sha256 `5922b53be168d54e81b8c1098c06addebb8a7c21adb16e0ce7d696e3142a483d`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C007-L1__png.json` sha256 `d4a23a21b579c0a590a3e122c8436bc9e681dfdbb25cf74c42b302afb144d286`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C007-L1__scan.json` sha256 `7de2122afbe46c0bf3ca2731d9b2da50f3a78211c13158a8461c3f81e71802c8`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C007-L2__png.json` sha256 `2088af535c31e7ce93f8bf180709a7b84666bbeff2c914868eea3a5072c7b7b9`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C007-L2__scan.json` sha256 `4719412261e18e346d7920f1d42cf2edcdf0b714913ea49e61298e8b382a5118`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C007-L3__png.json` sha256 `78fc0929a7c449121209d0c1c9be7ac0d902ff6c5afd5710c9688e056d647f20`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C007-L3__scan.json` sha256 `0832c18c341f8e3722648033ad933f652c316ae9c79b6846c39631a798eb32ab`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C007-L4__png.json` sha256 `846ba2d69be681562df4e77e999793e5745b6808843b6cd0131aef80f5769507`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C007-L4__scan.json` sha256 `01767581ae44fdd9bd4f06a5483a696557ac3e1d1b6b91d27a6dd40bb974023d`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C008-L1__png.json` sha256 `ea2df30d199c95c0bfe9f78275222cdef54038d598035f2b9f38fa9777a4e175`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C008-L1__scan.json` sha256 `d387b63fe791d7cd83ba2dc119fedc64a483b320e4855aabe8c3ef8d5401e7f4`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C008-L2__png.json` sha256 `4408841d7721bfbee0f392a4dead8672e1d9c90ff5baea9b1531f86225eeab09`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C008-L2__scan.json` sha256 `8888d68f8112ce063e43b33af6b7f3e759d55c43743d8678260fd930868a64df`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C008-L3__png.json` sha256 `40d77f8348fabefbcf502bd63435f7503dd52636fbb9b5bdb13c41f9d513ed64`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C008-L3__scan.json` sha256 `7bf2aad7556741f57942a45d38c3d45432914dc5bb94d9c74ea26e17ad3e466c`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C008-L4__png.json` sha256 `6d1a0dfb29c17fc475ccdf3f0df3fec32de31c03bc3974ef9fcc4602e2dcc949`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C008-L4__scan.json` sha256 `4ffb7e3ef6a24e6906e6663bd5fce393aa7fb40af3aad75a650ceb4dbc31d0fd`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C009-L1__png.json` sha256 `793de17a21305e83f5355c05aa4e015ab31beb5e79f1ca33469bd4b325f6ef7e`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C009-L1__scan.json` sha256 `1276391e535ce824725668dc357355bb8a7484004da2f71d0b494b785ec73664`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C009-L2__png.json` sha256 `58fc94b3a37f6ef806cdde9e67bedcf43ed846867ecff77a1ad2944427f458bc`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C009-L2__scan.json` sha256 `28fab4a746de3332fd9aa1a6b39dcf75c0b22d72a9a61a6c08ed07e7ac2deda5`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C009-L3__png.json` sha256 `359491c0b6b2310cd7886dbf50a81be042b4bc5973841ca4a26d5bdd606c4926`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C009-L3__scan.json` sha256 `925c81c6cada58f62b631411ab3ae8a20394cc99a751fbe925494bf6eef1ae44`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C009-L4__png.json` sha256 `3e6b709a1323ddc874cbbad3792ef06f76dccaa15778c05a335dc107d611cbf4`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C009-L4__scan.json` sha256 `f6e585209233bd5b55ce197e636acb83ac95418a1c75f373d89fe652c57af106`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C010-L1__png.json` sha256 `133e39b778a1324a70737198d05c81e477c9ef67d3101bdad36dcd9625ce9839`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C010-L1__scan.json` sha256 `25152d6802fdd0bbc25cfe13eec18993647a6e680679dbf091ee25946cc5e066`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C010-L2__png.json` sha256 `1c49a50862f8a7c5c8ce58c26bde216792353191e071aacd49738b0deb8e45cd`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C010-L2__scan.json` sha256 `7e06b0e1a352912249294fb2644e953e8d5647b6fb77b4442c70332e214bfa90`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C010-L3__png.json` sha256 `772abad8e309a7bbf31518ce75f28aa5a8aeddcb7276ba20bac6a8d6ed1eee3b`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C010-L3__scan.json` sha256 `e8b24c622fb2533f92c5b52c911b0a700d8c4f3dc60f1c03337f586538e6847c`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C010-L4__png.json` sha256 `d152e20417d1738425f3b4ca4d23c94243c76208d82aa1f71db6d5bd8d3c9414`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C010-L4__scan.json` sha256 `b974dcf985c4fb1d041b59604c252038193ab3b1fc64aa57a12c5235c419b48b`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C011-L1__png.json` sha256 `fd815979e1d74b2d89394814e848a5e974899c835e9ec42554bb34f38c0155ac`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C011-L1__scan.json` sha256 `48aa843e512f7cb11c6e6a7e732a10d392989d4458b005f71b7732f1165b4cb2`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C011-L2__png.json` sha256 `13f3d60efaee4c7bf6ceb6f88cefff56356275396f43d20a2116308f89851247`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C011-L2__scan.json` sha256 `24ca3cd5750c88b23eeae8398568bc8e6d83d0c52479001e76df0234d4f8c45e`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C011-L3__png.json` sha256 `82ec3bfb126a0de53e357e6eb7c765eac5378511463c439d94bade9c3ca6dd69`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C011-L3__scan.json` sha256 `5f9092203c16cff1269b3a3797faaf2f0f45e67ed6344535204a7d90d9a2a53e`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C011-L4__png.json` sha256 `04bf2e49fd144964f5b7f5249d2ee2318364486186e28001ec51dd0a81730463`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C011-L4__scan.json` sha256 `a551457928e1c23b483fe77ae9a1f8dd72cee3d89807631b172c439d9dbbd33d`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C012-L1__png.json` sha256 `fcfacaf7f10d35efbbf724e1a5aad89a1a8f4d75738e6a83a50c377abd94f03c`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C012-L1__scan.json` sha256 `5c58991fcf342f4ef030c9db216e207cf0ea2fb65675d1fee3296e7672127fb1`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C012-L2__png.json` sha256 `07ddc9795ec26fe4b1d8d5bde0d7e65a6791298f36abaf28318bcb4bf6a762fd`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C012-L2__scan.json` sha256 `31c701006153b6c2b1e180802be03b8d972cb69b59dd5a0d3252411792a43d27`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C012-L3__png.json` sha256 `4cfe395ed1cd7996e64cba59228e833bfc8a0bfd29245d02b308ab121f759927`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C012-L3__scan.json` sha256 `bb3b1f780c87dc0fd63a6c1719faf6940bc29e4168b3595392f22e2631d27a6b`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C012-L4__png.json` sha256 `b5c28df522f7d517d67658e0796df6a32d90e22eb1b600d6a403476ed7831f8b`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/C012-L4__scan.json` sha256 `31a779cc26eaeaf63c7b2dcbffcd9b82c3da5b5e8bd41f85f786d4626b91e191`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X003-L1__png.json` sha256 `97af40bd048e09b43d0c6af9409df5fe14888916f2eb4a2747866e66d0215f9b`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X003-L1__scan.json` sha256 `0b6b4a1dc5a684d72a17c6d3dfbd2f74a6867e086c114c47f3fe3596326caa1d`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X003-L2__png.json` sha256 `84c7c8c5fd48e092fe8e61333b84d51bf10223930bf999d5bd4b0dc24ed46bbe`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X003-L2__scan.json` sha256 `39fa59a57b1218642718b325e19529630992b264fddab6c60bc522838f9307c2`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X003-L3__png.json` sha256 `5b552912863295b7d3319a927e272733d234193bfae2d7b540812e058745fd72`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X003-L3__scan.json` sha256 `99a8968eccda90551d239d2284cca674a3aa063543623ba7fba7876149a10843`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X003-L4__png.json` sha256 `3775304fcd12ca68ad0fa0bd99b56c3f7ae19db8b1a5714d160b57e4ee62591b`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X003-L4__scan.json` sha256 `8a53a972d6350d1a2cebc0f3009616c55322da3264618c6b356a7d7f989627e1`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X004-L1__png.json` sha256 `074a9c450af658fccefddea428f8b51fe6504dbef34e90ba032c95a54893da35`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X004-L1__scan.json` sha256 `3c893493f8eb5cb324d50dc1c1079a449e00a4c9a58199b3759c2737c3f8f582`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X004-L2__png.json` sha256 `509eb9b93b232f303cf00a3e2aa471f7f3c02a7aaf00cc34e6c78bbce7729c88`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X004-L2__scan.json` sha256 `a7633d024997c33a7d95046a08c1d60960f9dec173d5b27ef2ff37b8db385599`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X004-L3__png.json` sha256 `9261281160f10abf827293700e4662f0ca50280026dbff69169885863e40fbf2`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X004-L3__scan.json` sha256 `e511eb8c8125891da1c8802f49b461dd9919f16da89f6f566cae2000c3041223`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X004-L4__png.json` sha256 `5e31fa377cc03a331c96729d993c70a95879187253c4a76da763bc683e02c7e7`
- `experiments/EXP-001/runs/official/20261210T013958Z_A-inkling2-mini-iq1-s-llamacpp_holdout_d0d823/predictions/X004-L4__scan.json` sha256 `d8507561729967f8542329797b7960df7a9ff80a1a370a693d6575a044eac718`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/run.json` sha256 `de13c8fbb5230ea871b26d83d2adc09f30f755ed3cdd29f679f4f1a2f533086b`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/jobs.json` sha256 `44189505a23dc1ae13393c29a45eff74becd0bc8819a9135e9cc6e7178791cc7`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/scores/aggregate.json` sha256 `6683e4fdcb3d8820e6dbd9f26d02e5803b46613b5ff49f0059463ca394c45a1d`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/scores/documents.jsonl` sha256 `ea3d04c9370d7b750ed2b9de145e67892ae3c8cf9972046b6f2a2017d13ce540`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/scores/records.jsonl` sha256 `198311f46485d5a8c45512cf1857f9cf4e0bfa5788606d842dd125c5ba214056`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/scores/anomalies.jsonl` sha256 `a1514fa57be812ea7414517fb2ffbe6441b71e49a85bcd81e33a3e4a80c35b6c`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/scores/manifest.json` sha256 `8a98b826157333f5cb714c8ba3c3c1f76ed129845287b003ffa828f23c637497`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C007-L1__png.json` sha256 `70197473bd1682a32906be674b32e8bfa8fa907181e362778061bf47d2e57731`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C007-L1__scan.json` sha256 `98cea8fcf02220e2e93be0f1c95999d3195f07edc019c3ce0b02015e4a5c32f9`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C007-L2__png.json` sha256 `121d37dd7e3c09354faf4343e284e1850e6612852e5391d23d243196b2c322bd`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C007-L2__scan.json` sha256 `1fa21c87a3268482d7aeed9d306d1fe613652156ac07de92c275f36b18cb970b`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C007-L3__png.json` sha256 `357c7a6353cf7f486c89aff35f8ae7f97c5a9275a41d3479e395722a5f496a7d`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C007-L3__scan.json` sha256 `19a81030776c7c18f28f314a7bc4c5dee554b259f8f4467492025f3fd6662daa`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C007-L4__png.json` sha256 `8bb325601b07ff4acbcdfdd9cf9cd03224a5ac38fb2d0bc82dd4fa6f4a18c9a6`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C007-L4__scan.json` sha256 `43da1d87a18a3eb01a6f4b0e72abcf469a8034a3ebc7fd12a646495b3a5cf74a`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C008-L1__png.json` sha256 `22f26eb7a59a8e830facb93ddfac4eae5a4c94184b87caaf4f9ca2c2c07bf942`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C008-L1__scan.json` sha256 `fcf867e123343193be233ef8f7dd869d036a7845259992486224a89a9adc8da2`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C008-L2__png.json` sha256 `24d0561b5b479bce660c36a3ebae051315f18bd68d0e979a73bdf09985b1edb1`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C008-L2__scan.json` sha256 `c2c932538c947967cba36f698eeec414a536ee827e4ee3c7d9999caf79148844`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C008-L3__png.json` sha256 `12c7d29dd86e2edacdefed4c5c6beafd1aa13b2fb993d1342784211f75e11705`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C008-L3__scan.json` sha256 `e30a188f59d3d7361403f4adacc268e9784f80d9b06fb1f007ff9c8bdbdbcf15`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C008-L4__png.json` sha256 `0c829bb668f0ba10070cad5bfee70b5a14a2213720173b7e4c14f08769288c80`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C008-L4__scan.json` sha256 `66b0b4de73f7619b2ef4a7bde9cf943c7e1400ea038005e0e4729717b4049d59`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C009-L1__png.json` sha256 `c124f1aa57c79a2d445ce6e71a303fac28041023ba9c402cf374c4cfe4e4e313`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C009-L1__scan.json` sha256 `53dcd5a15af18a37f85123b8037a66e5ab8f138eba2c1b474f99464edc44bf04`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C009-L2__png.json` sha256 `39cedcb74c97a3fa0e2d8611ca11644536fb2ea979cf85b9b21e866ad480fd33`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C009-L2__scan.json` sha256 `1df6e38e069a8721c3efbb8a2815d587fc4294387cf3674c83c4b6f571ee77df`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C009-L3__png.json` sha256 `28986ca2606cb4575ebcfc24824a191534e19d239bfd4640f95e61aa48530f17`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C009-L3__scan.json` sha256 `6d42c8cf66016bc267686cd6aa3aa8b24b7975ec7187119ec6eec406885ee7cb`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C009-L4__png.json` sha256 `f69415913a7775d756700b11c9977329d60659444db1140af7db218b06514276`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C009-L4__scan.json` sha256 `6bd00b9d7b8980f3d1d9f51178d9b12cf91cf893fbf93e5dd47972a1e067e494`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C010-L1__png.json` sha256 `af176710cff86fd05aa73602a553dc1c235aa62698630920cb1f7c869713c4c9`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C010-L1__scan.json` sha256 `6240855d7d5e2b8a14c04802c2d656b24d7d44a032802f3d79cc944432cc19b0`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C010-L2__png.json` sha256 `e27fd3a38c1ce872a17960cae282adf59e2a2098b74d2b5a0bb1999ca752b36d`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C010-L2__scan.json` sha256 `a094724c37944677e8a6929c5d7d7e9e942699db47292ad11edaeb3324fa1ae7`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C010-L3__png.json` sha256 `cb8e06ef2f9a8674b5645724d4612d7d9846f694d4729ca06e76ca1efcc97ead`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C010-L3__scan.json` sha256 `0b5191f2f522cb9a98c4860c3dcc8badfcc20dd0aa9dc7b2f0e1e9da69d62db2`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C010-L4__png.json` sha256 `9686f2a03a2d8fb5107caa73929fe395198dad1b5981e4c559e6f8b9cab3338d`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C010-L4__scan.json` sha256 `d0341c58407019a44eaf1e2049e30bc6979f43b74fbe3c71ae122e35d8529cbb`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C011-L1__png.json` sha256 `e6fd1245b06738587214ff7ec7f61b2d951c8459c5da495d4daecda572f64563`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C011-L1__scan.json` sha256 `3c0180af5e88a8613d4316f06a54513b133683fc7b0de6724f0d7bd16f6f143a`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C011-L2__png.json` sha256 `6c89d841dead7a2cc956c07acd572840229e43ed7a068d55869293c9b9299a05`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C011-L2__scan.json` sha256 `3f62f729a1b4cbc828628d90e17292f7d8e530ad556833b0cf5b15f636a5cf88`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C011-L3__png.json` sha256 `76a089f802e0177ee83c286bf7d744260d256485d8c8b8f6a3853416943121a7`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C011-L3__scan.json` sha256 `d4e8f450dfcf1e9054407859df5b0c1069f1b57a91e3e498e98c1483fe95afa5`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C011-L4__png.json` sha256 `d4738dd7d50d805ee720f5b6a4cfc1b661e157be89008bbe7d0c76b218a7cea1`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C011-L4__scan.json` sha256 `db347ffbbc65372e078e6454efe33468ce32a2513e58ab564ef49c8cd32196a1`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C012-L1__png.json` sha256 `f77dc4bf18a8d4b38b642b0d0d6c1b92225dc1f5490528a54d06f38be1532ef6`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C012-L1__scan.json` sha256 `e018a179aab9066372ca5967e73881e59c6d895e7710caa925290e9f94737ead`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C012-L2__png.json` sha256 `e4c418921be80f589b11057386856641d93e452156fef441e7c77f3e4f979d97`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C012-L2__scan.json` sha256 `7a216211c6e031e530e5ff29e8ea29323013b899d5518b619c550d6f8020038a`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C012-L3__png.json` sha256 `2a6d1e5c767af75326e1de25b654f1d100b9e0448ef316d0136cf721fabdb7ee`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C012-L3__scan.json` sha256 `da44f2b6a953a51ef97cb8d1090f0c153fa81fce9a6c41ebd14e074efe967fd1`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C012-L4__png.json` sha256 `38d8d88cff20a5419a726e84880b8b8812c79822c84eebb8b03a6e26c57105d7`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/C012-L4__scan.json` sha256 `54785bca685e89714ef0e2a6406378cd96368d2287947061ff4be740156025bb`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X003-L1__png.json` sha256 `e3ffd5c69fddfab6f8b715b6e9d6e94e75780959a70dcacc34a97423b90df1f1`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X003-L1__scan.json` sha256 `2440546cf9f718ad58c6c33d3a9297f768cd1ad4458ab928fd3738821ee0ad21`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X003-L2__png.json` sha256 `b4972890cf945484379b31462a3f899f3be9ea2e916ad56e4e90c6c0495e2bcc`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X003-L2__scan.json` sha256 `59f75872ddb99cbf5d39bcb49ba8ca171bc34b99a04c2d5ec8733efd98ff22ee`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X003-L3__png.json` sha256 `62720884b783145a194876946b68a81f75276a14c4e6617541fbb610f8ab1f02`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X003-L3__scan.json` sha256 `2182060f5d632a112999f96efb9f91c768a2a848137469e127c5f53695d81ff8`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X003-L4__png.json` sha256 `2f7496bb8417164bbc4843f35e2e4bbb4b448b54f678a0d5233c0c06f9a160c6`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X003-L4__scan.json` sha256 `627c4388148aa8c96fbe6ab976bc3ad8b40fc7a032c4951151fde0434ec27209`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X004-L1__png.json` sha256 `9920ddbf96f15d3a31b107388438ad2e9cecb18dd54cc718fb5b2c24b1df0d7b`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X004-L1__scan.json` sha256 `306a2f578107e48639af3592c47fffbb715f9f8dd2aa278855eeb24e9d12860c`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X004-L2__png.json` sha256 `8478dcbd7acf395ef8ac731832c7df1d08cb9855d63b2a6704387bddc4801a50`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X004-L2__scan.json` sha256 `a5c0bd1dae3abb4dcd8633e9d94608615bb432e9f4c905d36b21ad9c55cb3851`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X004-L3__png.json` sha256 `863c9999958084d83aca3e3db36decbd131e401880317897cc2681cb54a6d7e6`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X004-L3__scan.json` sha256 `72021ea60314b65b290150ce92d38410911f09d6cba6ad38a8c702df52c0c932`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X004-L4__png.json` sha256 `631af295316861738068b70435b8bfe75379d70d408fd6eb1d2cb84dc00ae11d`
- `experiments/EXP-001/runs/official/20261211T031250Z_A-inkling2-mini-iq1-s-strata_holdout_567656/predictions/X004-L4__scan.json` sha256 `8627a03fef1b4353bfbd776744eb22ec6fad872b0f927d09f82769cf5776e08a`
