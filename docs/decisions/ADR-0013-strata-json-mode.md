# ADR-0013 - Strata JSON mode (`response_format`) instead of prompt-only extraction

Status: accepted (2026-12-10); supersedes the output-format parts of [ADR-0011](ADR-0011-inkling-runtime-comparison.md) and [ADR-0012](ADR-0012-qwen4-strata.md); part of the freezes `exp001-freeze-strata-json-2` (Inkling B-textlayer) and `exp001-freeze-strata-json-3` (Inkling page image, Qwen4)

## Context

Strata 0.2.29 (terminal 0.1.77) offers JSON output through `response_format` (`json_object` / `json_schema`). In Strata's `serve/structured.py`, enabling it adds a schema directive to the system message, generates once with no constrained decoding, takes the first JSON object from the model's text (the inside of a ```` ``` ```` fence if there is one, else from the first `{` to its matching `}`), validates it (full JSON Schema only if the optional `jsonschema` package is installed in Strata's Python, otherwise only one JSON object), and returns it re-serialised. If it cannot read an object, it answers HTTP 502. The model's own text is not returned.

Until now, the Strata configurations in [ADR-0011](ADR-0011-inkling-runtime-comparison.md) and [ADR-0012](ADR-0012-qwen4-strata.md) used `structured_output: schema_in_prompt`: the runner added the same directive (byte-for-byte identical to Strata's) and kept the raw text, so that no output was repaired.

Holdout runs made that way produced the following results:

- **Inkling 2 Mini `UD-IQ1_S` on Strata, B-textlayer, under `exp001-freeze-inkling-1`:** 739/888 ground-truth records correct; 6/32 documents not valid JSON (a complete object followed by an extra `"}`).
- **Qwen4-35B-A3B Compact on Strata, B-textlayer, under `exp001-freeze-qwen4-1`:** 448/888 ground-truth records correct; 16/32 documents wrapped in a ```` ```json ```` fence (valid JSON inside).
- All responses ended normally (`stop`), well below the token limit, with no reasoning tokens. The Strata page-image run under `exp001-freeze-inkling-1` failed at start (0/64, already recorded in [ADR-0011](ADR-0011-inkling-runtime-comparison.md) and [LAB_NOTEBOOK.md](../LAB_NOTEBOOK.md)); its rerun under `exp001-freeze-inkling-2` was never started.

An independent review of the setup found no harness or configuration error: same input text as the other text-layer runs for all 32 documents, same greedy decoding (temperature 0, seed 42, 6,144 tokens), chat templates and reasoning-off mapping correct, directive identical to Strata's. The failures are output-format failures of unconstrained decoding. On llama.cpp the same task is run with constrained decoding (`json_schema` / GBNF), which makes such failures impossible.

## Decision

Every runtime is run with its own documented mechanism for JSON output, so that each model runs in the conditions it was built for:

- **llama.cpp** continues to run with schema-constrained decoding (unchanged).
- **Strata** runs with its JSON mode (`structured_output: runtime_json_schema`): the run config sends `response_format` and the runner adds no directive.

Equalising the conditions by running Strata prompt-only would penalise it for lacking a mechanism it replaces with another one.

This decision supersedes the output-format parts of [ADR-0011](ADR-0011-inkling-runtime-comparison.md) and [ADR-0012](ADR-0012-qwen4-strata.md). The three Strata configurations (`B-textlayer-inkling2-mini-iq1-s-strata`, `A-inkling2-mini-iq1-s-strata`, `B-textlayer-qwen4-35b-a3b-compact-strata`) keep their config ids, set `"structured_output": "runtime_json_schema"`, and run under a new plan, `experiments/EXP-001/configs/official-plan-strata-json-1.json` (batch `strata-json-1`). As run: a first freeze, `exp001-freeze-strata-json-1`, was not used (its first run was stopped before any request); `B-textlayer-inkling2-mini-iq1-s-strata` completed under `exp001-freeze-strata-json-2`, and `A-inkling2-mini-iq1-s-strata` and `B-textlayer-qwen4-35b-a3b-compact-strata` under `exp001-freeze-strata-json-3` (see [LAB_NOTEBOOK.md](../LAB_NOTEBOOK.md)). Each configuration has one included run; attempts under earlier freezes are disclosed, not merged.

Two provenance fixes come with the change: Strata's logs are copied from the point where the run started (the preset logs previously also contained earlier sessions), and the run records the sha256 of every file of the model pack's tokenizer/template directory and Strata's shared settings for the preset, if any.

## Alternatives considered

- **Keep prompt-only (`schema_in_prompt`) as the headline result.** Rejected: it withholds Strata's documented JSON-output feature and penalises Strata for raw-text formatting failures that llama.cpp prevents through constrained decoding.
- **Report a fence-tolerant secondary reading of the prompt-only runs.** Rejected: re-parsing raw outputs in the scorer after seeing the holdout results changes the contract post hoc and still would not match Strata's actual `response_format` extraction and HTTP 502 handling.
- **Run llama.cpp without constraints to equalise both runtimes.** Rejected: it would break comparability with the published llama.cpp rows and run llama.cpp outside the constrained-decoding condition it supports.

## Consequences

- **Protocol timing.** The decision was taken after the prompt-only holdout results were seen. It is a protocol amendment, not a blind choice. The holdout is already a retrospective reference set (it was published with the first batch). No page-image Strata run had produced an extraction when the decision was taken: the only attempt (`exp001-freeze-inkling-1`, run `e4daaf`) started without Strata's picture reader and every request failed with HTTP 400.
- **Delivered output and validation.** With JSON mode the delivered output is Strata's extraction, not the model's text: a fence or trailing text is removed by the runtime. `run.json` records this (`decoding.runtime_output_extraction: true`) and which validator Strata used (`decoding.runtime_json_validator`: `jsonschema` or `object_only`). The scorer still validates the full schema.
- **Comparability.** The runs use the same data, prompt, input text, schema, scorer and decoding parameters as the other runs; the difference is the output mechanism (constrained decoding vs extraction after free generation) and that Strata puts the schema in the prompt, which llama.cpp's constrained runs did not. Tables must show both (`constrained decoding` yes/no, `schema in prompt` yes/no).
- **Prompt-only Strata runs.** The prompt-only Strata runs are not part of the results; this ADR and [LAB_NOTEBOOK.md](../LAB_NOTEBOOK.md) keep the lesson and the two headline numbers above. Their run directories are not published (nor those of the failed page-image attempt and of the two interrupted JSON-mode attempts); their reservations are, and the all-configurations report lists each attempt with its reason. The public evidence for the two prompt-only numbers is this record.
- **Provenance.** Copied Strata logs begin at the current run rather than keeping earlier preset sessions, and the run records the sha256 of every file in the model pack's tokenizer/template directory and Strata's shared preset settings, if any.
