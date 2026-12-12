# Lab notebook

Chronological, newest first. Each entry: what was done, what was observed, what changed.

## 2026-12-11 - Extensions completed; one report for all configurations

Done
- Under `exp001-freeze-strata-json-3` (commit `ad9994a`): `B-textlayer-qwen4-35b-a3b-compact-strata` and
  `A-inkling2-mini-iq1-s-strata` completed. Every EXP-001 configuration now has a completed official run.
- `omai report --release <file>`: one publication report across several freezes. The release file
  (`experiments/EXP-001/releases/2026-12-11_exp001-all-configurations.json`) lists the freezes and, one line each,
  every planned configuration or official attempt of those freezes that is not in the report, with the reason. The
  report refuses an undeclared reservation, a planned configuration neither included nor declared, a run from an
  unlisted freeze, or the same configuration twice; it also refuses runs that are not official holdout runs,
  configurations outside a frozen plan, a plan that differs from its version at the freeze commit, and
  reservations under freezes the release does not list (unless the release declares a partial scope). Per-run
  checks (scoring provenance, reservations, shared OCR) are unchanged. Warm latency uses scored documents only.
- Run directories of official attempts that are not part of the results are not published; their reservations
  are, and the report lists each attempt with its reason. The reservations of the two interrupted JSON-mode
  attempts (`118df8`, `33bcd0`) still read `started`, as the runner left them.
- `RESULTS.md`, the root README and the EXP-001 README now present all configurations by input; the MedGemma
  follow-up section of the root README is folded into them.
- In the two MedGemma B-OCR runs (official and dev), `ocr_source.path` named a local home directory; it now reads
  `<repo>\...` like every other run, and both runs were rescored: every score file is byte-identical, only the
  `run.json` digest in the score manifest changed.

Observed
- Qwen4-35B-A3B ran below Strata's stated memory requirement: 35.7% of the experts and the PLE table stayed on the
  SSD (about 1,048 s of total disk wait over the run); its time per report is a property of this laptop.
  Strata placed the experts starting from a usage profile already on the machine (28,801 tokens; the log does not
  record their origin), so another installation may place them differently.
- The MedGemma plan was hashed from a working copy with CRLF line endings (the committed file is LF); the release
  check accepts either and records which one matched.

## 2026-12-10 - Strata runs move to Strata's JSON mode

Done
- Prompt-only (`structured_output: schema_in_prompt`) Strata holdout runs completed on B-textlayer for Inkling 2 Mini
  `UD-IQ1_S` (`exp001-freeze-inkling-1`) and Qwen4-35B-A3B Compact (`exp001-freeze-qwen4-1`). The Strata page-image
  rerun under `exp001-freeze-inkling-2` was never started.
- An independent review of the setup checked the prompt-only Strata runs against the other runs.

Observed
- Inkling 2 Mini `UD-IQ1_S` on Strata (B-textlayer, `exp001-freeze-inkling-1`): 739/888 ground-truth records correct;
  6/32 documents not valid JSON (a complete object followed by an extra `"}`).
- Qwen4-35B-A3B Compact on Strata (B-textlayer, `exp001-freeze-qwen4-1`): 448/888 ground-truth records correct; 16/32
  documents wrapped in a ```` ```json ```` fence (valid JSON inside).
- All responses ended normally (`stop`), well below the token limit, with no reasoning tokens.
- The independent review of the setup found no harness or configuration error: same input text as the other text-layer
  runs for all 32 documents, same greedy decoding (temperature 0, seed 42, 6,144 tokens), chat templates and
  reasoning-off mapping correct, directive identical to Strata's. The failures are output-format failures of
  unconstrained decoding, whereas llama.cpp runs the task with constrained decoding (`json_schema` / GBNF).
- Strata 0.2.29 (terminal 0.1.77, `serve/structured.py`) supports `response_format` (`json_object` / `json_schema`): it
  adds a schema directive to the system message, generates once with no constrained decoding, takes the first JSON
  object from the model's text (the inside of a ```` ``` ```` fence if there is one, else from the first `{` to its
  matching `}`), validates it (full JSON Schema only if the optional `jsonschema` package is installed in Strata's
  Python, otherwise only one JSON object), and returns it re-serialised (or HTTP 502 if no object can be read).

Changed
- Decision ([ADR-0013](decisions/ADR-0013-strata-json-mode.md), protocol amendment taken after seeing the prompt-only
  holdout results; no page-image Strata run had yet produced an extraction, see the entry below): every runtime uses its own documented mechanism
  for JSON output (llama.cpp with constrained decoding unchanged; Strata with its JSON mode). The prompt-only Strata
  runs are not part of the results; their run directories are not published (their reservations are).
- The three Strata configurations (`B-textlayer-inkling2-mini-iq1-s-strata`, `A-inkling2-mini-iq1-s-strata`,
  `B-textlayer-qwen4-35b-a3b-compact-strata`) keep their config ids, set `"structured_output": "runtime_json_schema"`
  (sending `response_format` with no runner-added directive), and move to
  `experiments/EXP-001/configs/official-plan-strata-json-1.json` (batch `strata-json-1`), to be tagged under
  `exp001-freeze-strata-json-2` (superseding the earlier Strata runs under `exp001-freeze-inkling-1/2` and
  `exp001-freeze-qwen4-1`).
- `run.json` records `decoding.runtime_output_extraction: true` and `decoding.runtime_json_validator` (`jsonschema` or
  `object_only`); the scorer still validates the full schema, and tables must show both `constrained decoding` (yes/no)
  and `schema in prompt` (yes/no).
- A first freeze of these changes (`exp001-freeze-strata-json-1`, commit `7ce1a73`) was not used: its first
  holdout run (`B-textlayer-inkling2-mini-iq1-s-strata`) was stopped by hand about one minute after start, while
  the model was still loading and before any request, to restart the machine and run with more free RAM. No
  response was produced.
- Under `exp001-freeze-strata-json-2` (commit `53cd325`), `B-textlayer-inkling2-mini-iq1-s-strata` completed. The
  next run, `B-textlayer-qwen4-35b-a3b-compact-strata`, was interrupted after 31 of 32 documents by an automatic
  operating-system restart for a security update (Windows Update, 2026-12-11 01:29); it was not scored. Nothing
  was changed: the Qwen4 and page-image runs use `exp001-freeze-strata-json-3`.
- Provenance fixes: Strata's logs are copied from the point where the run started (the preset logs previously also
  contained earlier sessions), and the run records the sha256 of every file of the model pack's tokenizer/template
  directory and Strata's shared settings for the preset, if any.

## 2026-12-10 - Inkling extension: holdout runs, Strata page-image run failed at start

Done
- Holdout runs completed under `exp001-freeze-inkling-1` for llama.cpp B-textlayer, llama.cpp A and Strata
  B-textlayer. Results are reported separately.

Observed
- The Strata page-image run (`A-inkling2-mini-iq1-s-strata`) failed: all 64 requests returned HTTP 400
  "this Inkling-2-Mini engine does not read images yet; update Strata or attach the Vision shard".
- Strata's host (`serve/inkling_kind.py`, Strata 0.2.29) probes the engine with
  `strata-inkling.exe --info <model> --vision <shard>` under a 30 s timeout. When the probe returns nothing it
  removes `--vision` from the engine arguments and logs "[strata] Inkling-2-Mini: this engine does not read
  images yet, so it starts without the image reader". At the start of this run 3.6 GB of RAM was free (4.5 GB
  at the dev smoke, where the reader worked). The probe timeout is the likely cause, inferred from Strata's code
  and the free RAM; Strata does not log the probe's result.
- The runner did not notice: `/v1/status` at start reported `"vision": {"enabled": false, "available": false}`
  and the run sent all jobs.

Changed
- The runner now requires `/v1/status` to report the picture reader active after a Strata start that needs
  page images. Otherwise it stops Strata, waits 30 s and launches again, at most 3 launch attempts
  (`launch_attempts` in the Strata config), and raises before any request if the reader is still inactive.
  `run.json` records every attempt (`runtime_properties.launch_attempts`); `strata-launch.log` keeps all of them.
- The start gate also requires `loaded` in `/v1/status`; before a relaunch the runner waits for the previous start
  to be gone (no `/health` answer, host and engine pids gone) and refuses to relaunch otherwise. Failed starts
  are recorded as attempts too, and `strata_time_to_validated_ready_s` (with failed attempts and waits) is
  recorded next to `load_time_s` (accepted attempt only). A pipeline A run whose model config sets Strata vision
  off stops before anything starts.
- Limitation, not changed: the official plan matches configurations by id; the run config path and any
  runtime-config override are recorded in `run.json`.
- Rerun plan `experiments/EXP-001/configs/inkling/official-plan-rerun-1.json` (batch
  `inkling-extension-rerun-1`) for the Strata page-image configuration only; new freeze tag
  `exp001-freeze-inkling-2` for that configuration. The failed run keeps its reservation and is listed in the
  all-configurations report; its run directory is not published.
- Dev smoke of the check (C001-L1, PNG and scan): the first launch again started without the picture reader and
  was stopped; the second launch had it, and both jobs ran (`runs/dev/20261210T121931Z_...`). Strata's start
  without the reader is therefore not rare on this machine.

## 2026-12-10 - Qwen4-35B-A3B extension set up (Strata, text layer), not yet run

Done
- Qwen4-35B-A3B in Strata's own `Compact` build (`strata-engine/Qwen4-35B-A3B-Strata`, revision
  `be0314cb8e869650794a139c336a62af475ec561`): the model file and the PLE table were downloaded at that revision
  into Strata's data folder; their sha256 match the values Strata pins for them. The engine component `q4_lite` 0.1.77 was installed by `strata launch`.
- A probe launch (`--model Compact`, `--mtp off`, drafting off, fp16 KV cache) answered with
  `reasoning_effort` none: `reasoning_content` empty, zero reasoning tokens.
- One configuration, B-textlayer only (this engine cannot read images), in `experiments/EXP-001/configs/qwen4/`,
  with its own official plan; decisions in ADR-0012.
- Runner: `StrataConfig` takes an optional `model_name` and `extra_launch_args`; a model config may give weights a
  `strata_path`, list `strata.extra_files` (sha256 checked, counted in the disk measurement) and declare
  `"vision": false` (pipeline A refused). Existing configurations keep their launch arguments.

Observed
- Strata's setup warns that this machine (6 GB VRAM, 16 GB RAM) is below what Compact needs (about 24 GB).
- Expert placement depends on free RAM at start: "pinning 7508 MiB of RAM failed for the RAM tier: the RAM tier
  shrinks to 6256 MiB and the coldest experts stay on the drive"; on that start 40.6 % of experts stayed in the
  model file and were read from disk. Both are declared limitations; the engine log of each run is the record.

Next
- Dev smoke on C001-L1 with B-textlayer, then commit, tag `exp001-freeze-qwen4-1` and run once on the holdout
  (RUNBOOK section 6c).

## 2026-12-09 - Inkling 2 Mini extension set up (llama.cpp and Strata), not yet run

Done
- Four configurations in `experiments/EXP-001/configs/inkling/` (A and B-textlayer, on llama.cpp and on Strata),
  one GGUF file (`unsloth/Inkling-2-Mini-GGUF`, `UD-IQ1_S`), own official plan; decisions in ADR-0011.
- Runner: Strata runtime (`src/omai/runtime/strata.py`), run-config `official_plan` and `structured_output`,
  model-config `request` (assistant prefill, extra body fields), `gpu_layers: null` to leave placement to
  `--fit`; `fetch-runtime` accepts a per-asset GitHub release URL. Existing configurations keep their server
  arguments and request bodies.

Observed
- No official llama.cpp release loads Inkling 2 Mini GGUF files: b12686 and b13019 stop with
  `check_tensor_dims: tensor 'blk.24.attn_q.weight' not found`. The configuration uses Unsloth's public prebuild
  `b13019-mix-d3b4684` with the official b13019 CUDA 13.5 runtime archive.
- Strata's structured output is prompt rewriting plus server-side validation (`prompt_and_validate`); it returns
  re-serialised JSON. The Strata configurations add the same directive themselves and keep the raw text.
- The model card states that minimum reasoning effort does not fully disable reasoning; both runtimes are set to
  skip the thinking turn, to be checked in the dev smoke (`reasoning_content` empty).
- While loading the model for a first runtime check, the GPU stopped responding (Windows System log: nvlddmkm
  event 153, "GPU is lost"); a reboot is needed before the dev smoke.

Update (same day): the first dev smoke on llama.cpp failed at sampler initialisation ("Unexpected empty grammar
stack after accepting piece")
- With `response_format`, this build makes the server build an Inkling grammar,
  `root ::= (<[200001]> thinking)* <[200001]> <[200004]> response-format <[200010]>`; the assistant prefill that
  turns reasoning off is fed into it and no grammar stack survives. Without the prefill the model still writes a
  thinking turn.
- Fix: new run-config mode `structured_output: gbnf_constrained` with a `grammar` field naming
  `experiments/EXP-001/configs/inkling/extraction-1-inkling-answer.gbnf`. All rules except `root` are the grammar
  llama.cpp generates for the extraction-1 schema (from its server log); `root ::= response-format <[200010]>`.
  The request sends it in the `grammar` field. A probe showed no reasoning, valid JSON, content starting with one
  space. The grammar file is freeze-defining; `run.json` records its path and sha256. Details in ADR-0011.

Next
- Dev smoke on C001-L1 for the four configurations, then commit, tag `exp001-freeze-inkling-1` and run each
  configuration once on the holdout (RUNBOOK section 6b).

## 2026-12-04 - MedGemma 2 E4B extension

The extension registers A (PNG and scan), B-textlayer (PDF), and B-OCR (PNG and scan)
for the pinned Unsloth MedGemma 2 E4B UD-IQ2_M snapshot. The original freeze is the baseline.
The reference LabSynth v1 holdout has already been published. The extension measures this checkpoint
on the same inputs, prompt, and scorer and reports the quantization alongside the original 4-bit models.
Use llama.cpp b12686 with a zero reasoning budget after the dev smoke. The weights and F16 visual
projector are verified by SHA-256. Only A loads the visual projector.
On dev C001-L1, both A renditions returned schema-valid JSON. The blank visual control returned
47 fabricated rows. The PDF text-layer output and both B-OCR renditions were schema-valid.
Record all controls in the report.

B-OCR uses the original Gemma B-OCR source, `20261201T210824Z_B-ocr-gemma4-e2b_holdout_4f651e`.
The frozen run config pins the SHA-256 of its `run.json`, which provides the expected per-job and blank
artifact digests. The runner still checks matching split, job coverage, line grouping, input page hashes,
and artifact digests. Freeze matching remains required for unpinned sources. Produce the MedGemma
publication report under its own freeze, with historical results compared as a separate cross-freeze analysis.

## 2026-12-01 to 2026-12-03 - Freeze, official runs, results

Done
- Tag `exp001-freeze-1` on `bbb4f98` (clean tree). Full dev runs of the seven planned configurations, a latency and
  determinism study (4 dev documents x 3 warm repeats, all six LLM configurations: repeats byte-identical) and the
  GritWorks external check, all under the freeze (2026-12-01, 14:38-20:56 UTC).
- Official holdout runs, one per configuration, 21:08-01:23 UTC: seven reservations `completed`, every run on the
  freeze commit with the planned scorer and schema digests, end-to-end provenance verified, B-OCR Qwen and C read OCR
  artefacts byte-identical to those of B-OCR Gemma. The holdout results were not read during the runs.
- While the holdout ran, the communication plan (figures, identity, video) was designed on dev data only, reviewed
  independently twice and frozen by sha256 on 2026-12-02 13:37 UTC before the first read of the holdout scores
  (`experiments/EXP-001/communication/PLAN_FREEZE.txt`). Light CPU load from that work during the holdout runs is a
  declared latency caveat. Post-freeze changes are listed in `communication/DEVIATIONS.md`.
- Reports: `experiments/EXP-001/reports/2026-12-02_exp001-{holdout,dev-appendix,external-gritworks}/`; summary and
  limitations in `experiments/EXP-001/RESULTS.md`; new workflow schema and social assets in `docs/assets/exp-001/`.

Observed (holdout; details in RESULTS.md)
- OCR + rules ~91% rows correct in ~4 s per report on CPU; LLM pipelines 77-97% in 32-59 s; intervals overlap except
  B-text vs B-OCR with Gemma (native PDF text 96.8% vs OCR 87.3%).
- Gemma: no report below 50% of rows correct; Qwen: 1-4 of 24 per configuration (all values empty on a whole report,
  units appended to values, 3 jobs over the token limit). Gemma invents document fields on a blank page.
- C's errors are almost all OCR unit misreadings, shared by B-OCR: on identical OCR text the LLM added errors.

Limitations recorded (owner, 2026-12-02): the design favoured the rules - known layouts (the holdout varies contents,
not layouts), mild synthetic scans only (rotation up to 1.5 degrees and noise), exact-copy scoring, an extra
inconsistency task for the LLMs, small 4-bit models on one 6 GB GPU, rules refined on dev errors. Next dataset idea
(owner): print the reports, photograph them and add the photos, to reproduce real capture conditions.

Open
- Rendering scripts of the social assets are to be added as a `graphics` module (`RENDERING_ARCHITECTURE.md`);
  the assets were rendered from the committed report and runs.
- Git history: published as it is, so the freeze commit recorded in every official run remains verifiable.
  Published as `github.com/ondevice-med-ai/lab` (organisation `ondevice-med-ai`, which will also host related
  projects); a pre-publication review of the tree and of the whole history found no blocker.


## 2026-12-01 - Final pre-freeze review: Q1 by design, atomic official reservations

A final static review of commit `d92a812` confirmed most earlier fixes and raised seven findings; each was
reproduced on the code before acting.

Owner decisions
- Q1 (origin of errors) is answered by the paired design: B-textlayer vs B-OCR with the same model (cost of
  reading with OCR) and B-OCR vs C on the byte-identical OCR artefact (structuring only). The row-level
  attribution of scorer 0.8 assigns a single cause per row (mixed causes are lost), locates rows by analyte-name
  prefix (`Iron` also matches `Iron Saturation`; a second row with the same name can supply the correct string)
  and counts every invented row as structuring even when the OCR text already contained it. It stays in the
  scores as an exploratory diagnostic and is removed from report outputs; a field-level redesign may follow on dev
  data, labelled post hoc.
- Fixes that only touch verification and reporting of persisted data (binding OCR artefact pages to job inputs
  in the independent verifier; identical OCR label sets and line-grouping version across arms) are done after
  the runs and before publication; raw outputs are never changed.

Changed
- Protocol 0.6 (decisions above; Q1 analysis plan; reservation policy), runbook, ADR-0005 (fuzzy alignment is
  diagnostic only; attribution exploratory), review guide (clinician review invited, not a prerequisite, as in
  the protocol and ADR-0002).
- Official runs: after the pre-checks (inputs, model and runtime hashes) and before any model is loaded, the
  runner reserves (freeze commit, configuration) with exclusive file creation in `runs/official/_reservations/`;
  a failed pre-check reserves nothing. The reservation records the run id, ends `completed` or `aborted` and is
  never deleted. `omai report --publication` requires a completed reservation for every
  official run shown and lists every official attempt under the freeze, including configurations not shown.
- Report: `errors_from_*` columns removed; document full fidelity n/a for C (document fields not attempted);
  note on the one declared cross-rendition comparison (B-textlayer pdf vs B-OCR png).

A second pass of the same review, with a threshold limited to what could change or select the official result
after the holdout is seen, raised two remaining blockers; both were reproduced and fixed:
- The scorer was verified against the code present when scores were (re)computed, not against the code of the
  freeze, and the runbook allowed re-scoring after a scorer change. Official runs now record the scorer and
  output-schema digests of the freeze (`freeze.scoring`); `--publication` refuses official scores produced by any
  other scorer. A later scorer change is an amendment reported next to the frozen-scorer results.
- The seven official configurations were listed only in the runbook, so an arm that was never started was
  invisible to the publication gate. `experiments/EXP-001/configs/official-plan.json` now pre-registers them;
  configurations outside it cannot run on holdout, and no official result is published until each planned
  configuration has a completed or aborted attempt.

Repository tidied for readers (owner decision): only the prompt used by EXP-001 (`extract-v0.3.md`) is kept;
feasibility and pre-freeze development runs, their reports and the historical smoke script are removed from the
tree (earlier entries below cite their former paths; what they showed is recorded here). Two of those run
directories moved to `tests/fixtures/runs/` because the report and provenance tests use them as inputs. The README
shows the EXP-001 workflow illustration.

All versions aligned to the first public release (owner decision). Only version labels changed; contents,
documents and rules did not:

| Component | Public version | Internal pre-release version |
|---|---|---|
| Dataset | labsynth v1 (`datasets/labsynth/v1/`) | labsynth v0.2 (v0.1 was an unpublished pilot) |
| Prompt | `extract-v1.md` | `extract-v0.3.md` |
| Output contract | `extraction-1` | `extraction-0.2` |
| Scorer | 1.0.0 | 0.8.0 |
| Protocol EXP-001 | 1.0 | 0.6 |
| OCR artefact / line grouping / C rules | `ocr-artifact-1` / `ocr-lines-1` / `ocr-rules-1` | 0.1 / 0.2 / 0.3 |
| Package and citation | 1.0.0 | 0.1.0 / 0.2.0 |

Rebuilding the dataset as v1 left all 210 documents, 128 annotations, 16 contents and the QA files
byte-identical; the 64 ground-truth files differ only in `schema_version` and `dataset_version`. The text above
and the entries below use the internal version numbers.

Not changed (declared, after the runs and before any use): field-level redesign of the attribution; equality of
OCR label sets and line-grouping versions in the gate and page-to-artefact binding in the verifier (both already
enforced by the consumer runner); naming of `critical_*` counts (scored jobs only, next to `rows_in_failed_jobs`);
a failure in the short window between reservation and the main error handler leaves the reservation `started`
instead of `aborted` (it still blocks a repeat and is listed).

## 2026-11-30 (late) - Scorer 0.8: OCR vs structuring errors

Owner decisions: an analyte name with a reading error is an error, never a correct row; errors caused by the OCR
are kept separate from errors made by the model or the rules.

Done
- `scoring/attribution.py`: for B-OCR and C, each row error is attributed to `ocr`, `structuring` or
  `unattributed` from the OCR artefact the job read (method in the protocol analysis plan, before the freeze).
  The report adds `errors_from_ocr`, `errors_from_structuring`, `errors_from_unattributed`. The attribution
  never changes a score.
- Checked by hand on the dev integration check (C001-L1, C003-L1): all C001 errors are OCR unit misreads; on
  C003 the OCR read "Blood" as "Bod"/"Blod" (attributed to OCR), while one dropped "Nitrite" row and one panel
  context error of Gemma are structuring. First version matched "Blood" inside the heading "Complete Blood
  Count"; rows are now located by the name at the start of the line.

## 2026-11-30 (evening) - Internal review: scorer 0.7, holdout lock, OCR sharing, costs

Three independent read-only reviews (scorer and provenance; pipelines and measurements; methodology and
coherence) of commit `a55cfcb`. Each finding was checked against the code before acting. None found an
information leak or a repair or retry advantage; inputs, prompt and decoding are equivalent across families.

Changed
- Scorer 0.7: printed rows omitted (`row_omitted`) and invented rows (`row_fabricated`) are critical errors, so
  abstaining is no longer cheaper than emitting an empty field; flag errors reported next to critical ones;
  close but distinct analyte names (another known analyte, different digits) never fuzzy-match; an analyte name
  printed twice needs the panel for row-level flag credit; a string with two dates is ambiguous; range units
  with inner spaces; one split per run; prediction files outside the ledger refused; the published anomaly
  table is strict (failed or schema-invalid jobs earn no credit).
- Provenance: inputs must be exactly the documents of the planned jobs; OCR runs must declare an artefact for
  every job with an output and for the blank control; every report writes a manifest binding `report.py`, the
  score manifests and each output.
- Holdout lock: git runs on the repository that contains the code; annotated freeze tag; configs, prompt and
  dataset manifest must be tracked files of the freeze commit; untracked run outputs no longer block the next
  holdout run; one official run per configuration and freeze, also checked by `report --publication`.
- OCR sharing: line-grouping version checked between source and consumer; a failed source job becomes a failed
  consumer job instead of blocking the run; small out-of-page boxes clamped; skew per page recorded.
- Costs: deployment = models + runtime + OCR models (Python environment reported separately); failed jobs and
  truncated requests shown next to latency medians; atomic writes of run metadata and predictions; OCR stack
  versions, `uv.lock` hash and AC power recorded; hash of the exact text sent to text models.
- C rules 0.3 (L4 decorations, see ADR-0009); columns C does not attempt are shown as n/a.
- B-OCR and C accept any image rendition, so the GritWorks check (png, lowlight) covers them too.
- Documentation: targeted prompting for inconsistency detection disclosed; warm-cache load times, run-order and
  thermal limits, family asymmetries and failure policy stated in the protocol; stale references fixed.

Not changed (declared instead): single global skew per page (labsynth rotates up to 1.5 deg); a composed
per-family RAM figure (generating and reusing runs are labelled instead); GPU clocks and temperature.

## 2026-11-30 (end) - History curated before publication

Process notes that are not part of the method or the results were removed from the whole local history
(no code changes). Commit hashes recorded in `run.json` by development and feasibility runs made before
this date refer to the pre-curation history; official runs will record hashes of the published history.

## 2026-11-30 (later) - Independent re-review: OCR line grouping fixed (ocr-lines-0.2)

Observed
- In the 2026-11-27 dev check, C001-L1 scan scored 12/30 (B-OCR Qwen) and 11/30 (C) while C003-L1 scan
  scored 28/29 for both. Cause: not OCR and not the model, but line grouping. The page is rotated 1.25 deg;
  grouping on unrotated box centres merged adjacent rows ("RBC WBC", "Hemoglobin 21.2 7.92"), so values
  shifted onto the wrong analytes (misattribution, range and unit errors). labsynth scans are rotated by up to
  1.5 deg, so the defect affected most scans and both OCR families.
- The 2026-11-27 comparison also mixed renditions: A and B-textlayer on png/pdf, B-OCR and C on scan only.

Changed
- One shared, skew-corrected line grouping (`ocr.text_lines`, `ocr-lines-0.2`) for B-OCR layout text and C
  (`ocr-rules-0.2`; the run config's `parser_version` must match the code). Regression test with tables rotated
  by -1.5..1.5 deg at a 30 px row pitch.
- Measured on all 64 dev OCR artefacts with C (ADR-0009): scan L1 62.6 -> 92.5 %, L3 80.8 -> 93.0 %,
  L4 92.5 -> 94.9 %, L2 unchanged; png unchanged; rows invented by merged lines 31 -> 1. Dev only.
- `check_dev.py --include-ocr` now runs B-OCR and C on png and scan, so every family has a png row comparable
  with A. The report states that configurations are compared only within one rendition, and shows no
  interval when a cell has fewer than 5 contents (2-document checks previously printed bootstrap intervals).
- Runs reusing OCR artefacts (second B-OCR arm, C) exclude OCR from their own RAM samples; the originating
  run now records the runner-process peak while OCR runs in-process, and consumers carry it, labelled.
- Holdout runs that reuse OCR artefacts require a source run made under the same freeze commit.
- Protocol: the OCR engine was chosen for footprint plus a feasibility check, not a comparative pre-test;
  page traceability exists only for A.

Re-check after the fix (`check_dev.py --include-ocr`, both models, C001-L1 + C003-L1, dev only, 59 GT rows per
cell; integration evidence, not a benchmark): A-Qwen png 59, B-textlayer 58 (both models), A-Gemma png 53;
B-OCR-Qwen png/scan 51/52, B-OCR-Gemma 51/49, C 51/52. C001-L1 scan for B-OCR-Qwen went from 12/30 to 24/30
with zero misattributions. All OCR-based cells share the same 7 `unit_wrong` rows (OCR misreads of `mg/dL` and
`g/dL`), so the OCR engine, not the structuring step, currently bounds B-OCR and C. Gemma's text-only blank
control still invents 5 rows and 3 document fields (B-textlayer and B-OCR). Provenance verified end to end
for all 7 runs; reused OCR arms carry the source run's OCR process peak (0.65 GiB).

## 2026-11-30 - EXP-001 communication asset and model-neutral D direction

Done
- Archived the result-free A/B/C/D workflow diagram under `docs/assets/exp-001/`, separately from
  figures generated by `omai report`; its README records that D was not implemented when the asset
  was added.

Decision direction
- Keep D model-configurable rather than embedding Qwen-specific logic. For a symmetric four-family
  comparison, run A, B and D with both Qwen and Gemma; C remains a single model-free baseline. A
  one-model D is acceptable only as a labelled development proof of concept, not as the final
  architecture comparison. The exact D gate and merge policy still require implementation, DEV-only
  validation, protocol revision and freeze before any holdout run.

## 2026-11-27 - Robustness pass and executable model-to-publication check

Done
- Hardened scorer semantics for printed flags, range units and identity-first alignment; added adversarial
  regressions. Scorer 0.6 now verifies exact inference input files and a portable end-to-end score manifest.
- Runner records exact input hashes, persists every model response before parsing, preserves a complete job
  ledger on load failure or interruption, and measures process-tree RAM plus deployment-size components.
- Added failure-path runtime tests, Windows CI, and a dev-only integration command
  (`experiments/EXP-001/check_dev.py`).
- `uv run --extra ocr pytest`: 184 passed; Ruff: clean; labsynth v0.2: 424 files compared, zero strict mismatches and
  zero raster warnings.

Observed
- Re-scored two real local Qwen runs (dev only) with the current code and generated a report using the
  strict `--publication` provenance gate. Both runs verified end-to-end and produced JSON, CSV, Markdown,
  HTML and a visually inspected PNG. A: 59/59 correct; B-textlayer: 58/59 correct; zero critical errors.
  This is integration evidence on two documents, not an official benchmark or clinical validation.
- RapidOCR 3.10 with ONNX Runtime completed local OCR on two dev scans in 5.04 s and 4.04 s, returning
  153 and 131 text lines. This supports a small shared-OCR baseline for B-OCR and C; it does not yet
  establish extraction accuracy.
- Implemented B-OCR with exact optional dependencies, atomic OCR artefacts, ONNX model hashes and score
  provenance over the intermediate. A real Qwen dev run on `C003-L1` scan completed end to end in 61.2 s
  (6.9 s OCR/preprocessing): 28/29 rows correct, one `unit_wrong` caused by OCR reading printed `g/dL` as
  `7p/6`; the blank control returned zero rows and zero document fields. The generated three-arm report
  passed `--publication` provenance checks. This one-document observation is not a benchmark result.
- A real two-page Qwen B-OCR run on the `C001-L1` dev scan exposed RapidOCR's valid empty-page return
  (`boxes`, `txts` and `scores` all `None`) in the OCR blank control. The adapter initially rejected it;
  a regression now distinguishes this valid zero-token result from partially malformed output. The clean
  rerun finished model -> raw response -> prediction -> score manifest -> publication report: 29 extracted
  rows, 12/30 strict-correct GT rows, blank control 0 OCR tokens/0 fabricated rows, and both document and
  blank OCR artefacts verified. The source had two pages and the recorded 78.4 s end-to-end latency is
  correctly reported as 39.2 s/page. JSON, CSV, Markdown, HTML and the PNG were inspected outside Git.
- Implemented the conservative C-ocr-rules baseline without an LLM, GT access, analyser catalogue or
  clinical correction. The runner now supports explicit `--ocr-artifacts` reuse: source page hashes and
  the canonical artefact digest are verified before use. On the same `C001-L1` scan, originating B-OCR,
  reusing B-OCR and C had identical document and blank-control digests; the repeated B model output and
  both C rule outputs were byte-identical. C extracted 28 rows, scored 11/30 strict-correct and recorded
  about 4.10 s/page including the original OCR cost; B scored 12/30 at about 39.2 s/page. Both arms passed
  the publication provenance gate and produced a visually inspected comparison PNG. One dev document is
  integration evidence only; broader dev error analysis and human review still precede freeze.
- A review of the shared-OCR/C change identified three concrete gaps, all addressed:
  the L3 `Previous` column is now an explicit discarded boundary, multi-line notes cannot become results or
  panel names, and OCR sources are preflighted for split and complete job coverage before a run directory is
  created. Ambiguous combined header boxes cause abstention, multi-token headers use their mean position,
  and prose is not accepted as a result value.

## 2026-11-26 (later) - Second review round; scorer 0.4

Reviewer 1: ready once B-OCR and C exist. Reviewer 2: fourteen findings, all reproduced; mapping in
`docs/review/2026-11-26_response-to-reviews-round-2.md`.

Done: inclusive/exclusive bounds; core vs row exact; two-level, one-to-one anomaly detection; reconciled
strict headline split by (split, rendition); reliability details table; first request vs first document;
process-tree RSS, Python env size, download size, decode tok/s; stale-score refusal; holdout runs complete
only; runtime extra files rejected; pytest temp outside the repo; `uv sync --frozen`; CI workflow;
labsynth v0.1 removed from the main branch (tag `labsynth-v0.1`).

Linux (WSL2 Ubuntu 22.04): tests pass; dataset rebuild byte-identical for PDF/GT, rasters differ (150 warnings);
runtime verification needed symlink support (fixed); official Linux llama.cpp build needs glibc >= 2.38, so
inference did not start on 22.04 (ledger recorded the job as not_run).

Git history rewritten locally: author/committer/tagger e-mail set to the owner's public address.

Observed in a check run: Gemma again invents three document fields on the blank control page; a load
time of 16.9 s when model files were not in the OS cache (vs 6-9 s before) - cold-disk effects are real
and not yet controlled.

## 2026-11-26 - First independent review round; scorer 0.3, runner ledger, prompt v0.3, new report

Two independent reviews (R1: ready after fixes; R2: not ready for official runs). Every finding was
reproduced before acting; mapping of findings to actions: `docs/review/2026-11-26_response-to-reviews.md`.

Done
- Scorer 0.3.0: identity-only alignment; critical taxonomy with missing/fabricated fields and context;
  full-fidelity record and document metrics; unambiguous dates only; ranges with trailing units;
  conservative misattribution; panel-level inconsistency matching; job ledger; cluster bootstrap CI.
- Runner: ledger + terminal record per job; preprocessing/inference/end-to-end timing per document and
  per page; `--repeats` in the same session; blank/empty negative control (rows and document fields);
  source pages of rows (A); runtime manifest re-verified every run; disk and VRAM delta; Linux config.
- Report rewritten (strict headline per rendition with CI, anomaly, layout and cost tables).
- FHIR sources versioned with a test that checks every catalogue interval against them.
- Prompt v0.3 (narrow definition of inconsistencies).

Observed (dev, 6 single-page docs, png, prompt v0.3, `--repeats 2`)
- Qwen3.5-4B: 173/173 rows correct, 0 critical; anomalies 10/10 faithful, 8 flagged; false alarms 25 -> 7
  (13 -> 2 on coherent docs) vs prompt v0.2.
- Gemma 4 E2B: 163/173 correct, 3 critical (urinalysis column shifts: flag "A" in the unit, "/HPF" in the
  range); anomalies 9/10 faithful, 0 flagged, 1 dropped flag (other_error). On the blank page it returns no
  rows but invents a lab name ("Unknown") and dates.
- Repeats produced byte-identical outputs; page traceability 100%.

## 2026-11-25 (evening) - labsynth v0.2, anomaly subset, runner, external smoke adapter

Owner decisions: 80/20, no physiological simulator; cited formulas and open reference intervals;
labelled implausible subset with fidelity and detection scored separately; external datasets
reported separately; owner reviews everything and launches official runs.

Done
- Evaluated Synthea's added value and pre-generated sets (ADR-0002): not adopted for EXP-001.
- Reference intervals from HL7 FHIR R4 CC0 examples (+ ADA/KDIGO decision limits); analytes without
  an open source dropped. Derived analytes computed with cited formulas (`formulas.py`).
- Coherence QA gate; anomaly injection (6 types, no shared rows); contract and prompt v0.2
  (`inconsistencies`); scorer 0.2.0 (prior_correction, anomaly quadrants, false alarms).
- labsynth v0.2 built: 64 docs, 1,744 rows, 80 anomaly instances; 8,146 PDF/GT field checks pass;
  bit-identical rebuild. v0.1 generator preserved at tag `labsynth-v0.1`.
- GritWorks adapter (pinned revision, sha256, not redistributed). Finding: its "clean" PDF has no
  content text layer, so it is exposed only as images; lab name added by the adapter (visually verified).
- `omai run` (A and B-textlayer), `omai fetch-runtime`, `omai fetch-model`, runbook, review guide.

Observed (feasibility, 6 dev docs + blank, v0.2, prompt v0.2)
- Gemma 4 E2B: 165/173 rows correct, 149 exact, 0 critical errors; anomalies 10/10 transcribed
  faithfully, 0 flagged; 0 inconsistency items on coherent docs.
- Qwen3.5-4B: 173/173 correct, 172 exact, 0 critical; anomalies 10/10 faithful, 8 flagged; but 34
  inconsistency items, 25 not matching an anomaly (13 on 4 coherent docs): it lists merely abnormal
  values and sometimes reasons wrongly (calls MCV 76.5 "within 80-98"). Median 61 s/page vs 33 s for Gemma.
  Report: `experiments/EXP-001/reports/2026-11-25_feasibility-smoke-A-v0.2/`.
- Prompt v0.2 does not distinguish "abnormal" from "inconsistent"; refining it is a dev-phase decision
  left to the owner (not changed).

Runner verification (`.tmp`, not committed): A on a 2-page scan merges pages correctly; errors were
reference ranges shifted from the neighbouring row and the page-2 column header extracted as a row.
B-textlayer: plain pdfium text merged empty-flag columns into units (26/56 correct, 30 critical);
column-preserving layout text (now the default, `text_mode` in the run config): 54/56, 0 critical.
GritWorks external (A, Gemma): 48/48 rows exact on clean and low-light images. Holdout guard refuses
runs without `--allow-holdout`.

## 2026-11-25 (later) - Generator choice re-opened; labsynth v0.1 fails clinical coherence

Owner feedback: prefer building the public dataset on existing third-party work; question whether
duplicate blood/urine analyte cases are clinically sensible.

Done
- Installed and ran OpenMed 3.3.0 and Synthea (master 2026-11-20); reviewed MedExtract Lab
  Generator. Evidence and scripts: `docs/evidence/2026-11-25-synthetic-generator-evaluation/`.
- Audited cross-analyte coherence of labsynth v0.1 and of Synthea output with the same checks.

Observed
- The earlier rejection of OpenMed was based on documentation only; the hands-on check confirms
  it has no lab-report generator (its `lab_report` fixture is one hard-coded test), but its lab
  parsers are reusable.
- labsynth v0.1: blood and urine panels co-occur realistically, but values are independent:
  WBC differential sums 66-157%, red-cell indices inconsistent in 6/7 reports, "LDL (calc)" not
  computed, urine dipstick vs microscopy inconsistent in 2/5 checks. Not publishable as realistic.
- Synthea has the same defect class (red-cell indices 71/89, globulin 45/54, constant urinalysis).

Changed
- labsynth v0.1 marked as an internal engineering pilot (README); ADR-0002 status set to
  "under revision". No official EXP-001 run had used it.

## 2026-11-25 - Repository initialised; labsynth v0.1; scorer; pipeline-A feasibility smoke

Done
- Reviewed the brief and external resources: Gemma 4 E2B card + Unsloth GGUF, Qwen3.5-4B GGUF, OpenMed fixtures/renderer,
  GritWorks sample, Docling, PaddleOCR, RapidOCR, llama.cpp releases + multimodal docs,
  ClinOCR-Bench abstract/repo, Soma app site (somalab.app).
- Decisions ADR-0001..0006.
- Built `labsynth v0.1`: 48 documents, 1,064 GT rows, 4 layouts, 3 renditions; QA 5,365 field
  checks, 0 failures; `synth-verify` 327/327 files bit-identical on rebuild.
- Scorer v0.1.0 with injected-error tests (43 tests pass).
- Downloaded llama.cpp b12686 (CUDA 12.4) and Gemma 4 E2B UD-Q4_K_XL + mmproj F16.
- Feasibility smoke, pipeline A, 4 dev pages + blank control, both models
  (`experiments/EXP-001/reports/2026-11-25_feasibility-smoke-A/`).

Observed
- Both models fit in 6 GB (peak device VRAM: Gemma 3,273 MiB; Qwen 4,355 MiB) at ctx 16k with
  image cap 1,120 tokens. Load: 8.6 s / 6.0 s (files likely in OS cache - not a true cold disk load).
- Gemma E2B: 73/76 rows correct, 55/76 exact; errors: missed `LL` and `A` flags, one column
  shift (flag "A" written as reference range), one fabricated `H` flag; transcription
  "normalisations" (`fl` for `fL`, `10^3/uL` for `10*3/uL`, dropped `%` in analyte names).
- Qwen3.5-4B: 76/76 correct, 73/76 exact; ~1.5x slower (decode 45 vs 69 tok/s).
- Both returned zero rows on a blank page.
- Decode of verbose JSON (900-2,100 tokens) is ~70% of wall time; prefill of the image ~1-2 s.

Issues / deviations
- Qwen smoke `idle_vram_mib_before_load` is null: nvidia-smi sampler started too late (fixed in
  the script afterwards; the run was not repeated).
- The QA contact sheet shows thumbnails of all 48 first pages, holdout included; it was viewed
  only to check rendering. No prompt or rule had been developed. Future contact sheets should be
  split by split.
- Load times were measured with model files probably in the OS file cache; true cold-disk load
  needs a reboot or cache flush and is not claimed.
- Absolute paths in the two smoke `run.json` files and server logs were redacted after the run
  (home directory -> `~`, repository root -> `<repo>`); scores and the report were regenerated.
  Predictions were not touched. Redaction is now automatic (`omai.envinfo.redact_home`).
