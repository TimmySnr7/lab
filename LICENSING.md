# Licensing

| Material | License |
|---|---|
| Original source code (`src/`, `tests/`, `experiments/**/*.py`, scripts) | Apache-2.0 (`LICENSE`) |
| Original synthetic datasets, ground truth, annotations (`datasets/`) | CC BY 4.0 (`LICENSES/CC-BY-4.0.txt`) |
| Experiment outputs, scores, reports, figures (`experiments/**/runs`, `experiments/**/reports`) | CC BY 4.0 |
| Documentation (`*.md`, `docs/`) | CC BY 4.0 |
| Third-party models, runtimes, libraries, datasets | their original licenses (below) |

Suggested attribution for CC BY material: "ondevice-med-ai contributors, <title>, <URL>, CC BY 4.0".

## Third-party components (not redistributed in this repository)

| Component | Use | License | Source |
|---|---|---|---|
| Gemma 4 E2B-it (GGUF by Unsloth) | pipeline A/B model | Apache-2.0 | huggingface.co/google/gemma-4-E2B-it, huggingface.co/unsloth/gemma-4-E2B-it-GGUF |
| Qwen3.5-4B (GGUF by Unsloth) | pipeline A/B model | Apache-2.0 | huggingface.co/Qwen/Qwen3.5-4B, huggingface.co/unsloth/Qwen3.5-4B-GGUF |
| llama.cpp | inference runtime | MIT | github.com/ggml-org/llama.cpp |
| MedGemma 2 E4B-it (GGUF by Unsloth) | MedGemma extension model (A, B-textlayer, B-OCR) | Health AI Developer Foundations terms of use (HAI-DEF), not an open-source licence | developers.google.com/health-ai-developer-foundations/terms, huggingface.co/unsloth/medgemma-2-E4B-it-GGUF |
| Inkling 2 Mini (GGUF by Unsloth) | Inkling extension model (A, B-textlayer) | Apache-2.0 | huggingface.co/thinkingmachines/Inkling-2-Mini, huggingface.co/unsloth/Inkling-2-Mini-GGUF |
| llama.cpp prebuild by Unsloth (b13019-mix) | Inkling extension runtime | MIT | github.com/unslothai/llama.cpp |
| Strata | Inkling and Qwen4 extension runtime (installed with its own installer) | MIT | github.com/Niko1221/Strata |
| Qwen4-35B-A3B (Strata Compact build) | Qwen4 extension model (B-textlayer) | Apache-2.0 | huggingface.co/Qwen/Qwen4-35B-A3B, huggingface.co/strata-engine/Qwen4-35B-A3B-Strata |
| reportlab, pypdfium2, Pillow, numpy, jsonschema, psutil, matplotlib | core Python deps | BSD / Apache-2.0 / MIT-CMU / BSD / MIT / BSD / PSF-compatible | PyPI |
| RapidOCR 3.10.0 + bundled OCR models | B-OCR baseline (optional dependency) | Apache-2.0; bundled model licences recorded upstream | github.com/RapidAI/RapidOCR |
| ONNX Runtime 1.32.0 | local CPU OCR runtime (optional dependency) | MIT | github.com/microsoft/onnxruntime |
| Docling (planned) | pipeline B/C | MIT | github.com/docling-project/docling |
| PaddleOCR (planned) | pipeline B/C | Apache-2.0 | github.com/PaddlePaddle/PaddleOCR |
| GritWorks synthetic lab report sample (external smoke test; downloaded by script, not redistributed) | evaluation only | CC BY 4.0, attribution "GritWorks (gritworks.ai)"; logos excluded | huggingface.co/datasets/Gritworks/synthetic-lab-report-ocr-sample |

Model outputs stored under `experiments/**/runs` are generated text; check the model
license terms before reusing them outside this project.

## Sources of facts used by the generator

Reference intervals: HL7 FHIR R4 example resources `diagnosticreport-example-ghp`,
`diagnosticreport-example-lipids`, `diagnosticreport-examples-general` (HL7 FHIR specification,
CC0 1.0; FHIR is a registered trademark of HL7). Decision limits: ADA Standards of Care (HbA1c),
KDIGO CKD guideline (eGFR), cited as facts. Formulas: see `src/omai/synth/formulas.py` (Wintrobe,
Friedewald 1972, Inker 2021, Hoelzel 2004, Nathan 2008).

## Generated documents

The labsynth PDFs use only the 14 standard PDF fonts (no embedded font files). All
names, laboratories, addresses and identifiers are fictional; every page carries a
"SYNTHETIC TEST DOCUMENT - NOT A REAL PATIENT" footer.
