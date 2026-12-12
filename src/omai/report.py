"""``omai report``: derive every publication artefact from scored run directories.

Single source of truth: ``run.json`` + ``predictions/*.json`` + ``scores/*`` of each run. From them this
command writes, into a NEW directory: results.json (all tables + provenance), results.csv (headline table),
figure.png, report.md (GitHub) and report.html (self-contained, future lab-notebook site). No number is
typed by hand; a human reviews the output before anything is published.

Tables
* headline: STRICT end-to-end view (failed / missing / schema-invalid jobs count as all rows missed), coherent
  (and external) documents only, one row per (configuration, rendition), 95% cluster-bootstrap interval;
* anomalies: fidelity vs detection on the labelled anomaly subset (reported separately);
* layouts: lenient record-correct rate per layout;
* cost: load, first request, warm medians per document and per page, preprocessing, VRAM peak and delta,
  RSS, deployment disk. Missing measurements are shown as n/a, never estimated.

Scorer >= 0.6 provenance modes:
* default: requires score manifests for all runs (raises without --allow-legacy);
* --allow-legacy: accepts runs without score manifests (scored before provenance manifests);
* --publication: requires verified input document provenance AND score provenance for all runs;
  this is machine verification of the provenance chain, not human publication authorisation.
"""

from __future__ import annotations

import base64
import csv
import hashlib
import html
import json
import statistics
from pathlib import Path

from .envinfo import redact_home
from .scoring.provenance import (
    SCORER_VERSION,
    resolve_dataset_path,
    verify_input_documents,
    verify_scores,
)

# Validated categorical palette (fixed order, never cycled).
SERIES = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
NOTES = (
    "Peak VRAM is whole-device memory.used (nvidia-smi); delta = peak - idle before load.",
    f"Correct = value, unit, reference range and flag equivalent to GT, plus panel context when the analyte "
    f"name is ambiguous (scorer {SCORER_VERSION}). Full fidelity also requires analyte name, panel and comment.",
    "Intervals: 95% cluster bootstrap over contents, shown only with at least 5 contents per cell.",
    "Compare configurations only within the same rendition: png is the clean page image, scan the simulated "
    "scan, pdf the native text layer. The one declared exception is B-textlayer (pdf) vs B-OCR (png) with the "
    "same model (the png is the rendering of that pdf): the two differ in the reading step and in line "
    "reconstruction, so the gap is not OCR alone.",
    "Layout table uses the lenient view.",
    "Headline columns reconcile: correct + incorrect + omitted + rows_in_failed_jobs = gt_rows; error counts are "
    "from scored (status ok, schema-valid) jobs only.",
    "Core exact = identical name, value, unit, range, flag; row exact adds panel and comment.",
    "Critical errors also count printed rows omitted (row_omitted) and rows never printed "
    "(row_fabricated). Flag errors (missing, wrong, fabricated H/L flags) are shown next to them, not inside them.",
    "The anomaly table uses the strict view: failed or schema-invalid jobs earn no fidelity or flag credit.",
    "Anomaly flags: row_flagged = an inconsistency item names the anomalous row or a formula input (one item per "
    "anomaly); panel_flagged = only the panel was named. Explanations are not judged automatically; they are "
    "stored in scores/anomalies.jsonl for human review.",
    "n/a = not attempted by design (C extracts result rows only).",
    "Latency medians use successful jobs only; jobs_not_ok and requests_truncated show what they exclude.",
    "median_s_per_coherent_report is the median end-to-end time of warm predictions on coherent documents "
    "that were scored (status ok, schema-valid), per rendition.",
    "Deployment disk: deployment_gb = model files used + runtime directory + OCR models (OCR pipelines); the "
    "harness Python environment is python_env_gb, never added to it (runs made before 2026-11-30 used a "
    "different definition: see disk.scope in their run.json).",
    "OCR memory: ocr_process_peak_gib is the runner-process peak while OCR ran in-process; runs reusing "
    "artefacts (second B-OCR arm, C) carry the source run's value, because their own pipeline RSS excludes OCR.",
    "Shared OCR: consumer runs include the OCR time recorded in the immutable source artefact plus current "
    "artefact-load/projection time in preprocessing; cache reuse is not reported as zero-cost OCR.",
    "Provenance: 'end-to-end' = scoring chain and inference input documents verified against dataset manifest and "
    "disk; 'scores only' = scoring chain intact but input document hashes not recorded by the runner; "
    "'legacy' = no score manifest (pre-release scorer).",
)
HEADLINE_KINDS = ("coherent", "external")
MIN_CLUSTERS = 5          # intervals are shown only with at least this many contents
REPO_ROOT = Path(__file__).resolve().parents[2]


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _jsonl(p: Path) -> list[dict]:
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _pct(a, b) -> float | None:
    return None if not b else round(100 * a / b, 1)


def _med(xs: list[float]) -> float | None:
    return round(statistics.median(xs), 2) if xs else None


def _fmt(v) -> str:
    return "n/a" if v is None else str(v)


# --------------------------------------------------------------------------- loading
def load_run(run_dir: Path, *, allow_legacy: bool = False, dataset: Path | None = None) -> dict:
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    agg = json.loads((run_dir / "scores" / "aggregate.json").read_text(encoding="utf-8"))
    fresh = verify_scores(run_dir, allow_legacy=allow_legacy, dataset=dataset)   # raises on any break in the chain
    preds = sorted((run_dir / "predictions").glob("*.json"))
    inputs = [run_dir / "run.json", run_dir / "jobs.json", run_dir / "scores" / "aggregate.json",
              run_dir / "scores" / "documents.jsonl", run_dir / "scores" / "records.jsonl",
              run_dir / "scores" / "anomalies.jsonl", run_dir / "scores" / "manifest.json", *preds]
    # Input document provenance (scorer >= 0.6)
    input_doc_result: dict = {"verified": None, "problems": ["not checked"], "n_files": None}
    if fresh:
        ds = resolve_dataset_path(run_dir, explicit=dataset)
        if ds is not None:
            input_doc_result = verify_input_documents(run_dir, ds)
        else:
            input_doc_result = {"verified": None, "problems": ["dataset path could not be resolved"],
                                "n_files": None}
    return {"dir": run_dir, "run": run, "agg": agg, "docs": _jsonl(run_dir / "scores" / "documents.jsonl"),
            "preds": [json.loads(p.read_text(encoding="utf-8")) for p in preds], "scores_verified": fresh,
            "input_doc_result": input_doc_result,
            "inputs": [p for p in inputs if p.exists()]}


def _labels(runs: list[dict]) -> list[str]:
    raw = []
    for r in runs:
        run = r["run"]
        cfg = run.get("run_config") or {}
        raw.append(cfg.get("id") or f"{run.get('pipeline', '?')}-{run.get('model_config', {}).get('id', '?')}")
    return [f"{lab} ({r['run']['run_id'][-6:]})" if raw.count(lab) > 1 else lab
            for lab, r in zip(raw, runs, strict=True)]


# --------------------------------------------------------------------------- tables
def _ok(doc: dict) -> bool:
    return doc["status"] == "ok" and doc["schema_valid"]


def _get(doc: dict, *keys: str) -> int:
    """First present key (scorer 0.4 names first, then legacy names)."""
    return next((doc[k] for k in keys if k in doc), 0)


def _r3(x: float | None) -> float | None:
    return None if x is None else round(x, 3)


def _gib(x: float | None) -> float | None:
    return None if not x else round(x / 2**30, 2)


def _gb(x: float | None) -> float | None:
    return None if not x else round(x / 1e9, 2)


def headline_rows(label: str, r: dict) -> list[dict]:
    """Strict end-to-end accounting per (split, rendition). Columns reconcile with the GT rows:
    correct + incorrect + omitted + rows_in_failed_jobs == gt_rows. Error counts come from scored jobs only."""
    docs = [d for d in r["docs"] if d.get("content_kind", "coherent") in HEADLINE_KINDS]
    unc = (r["agg"].get("uncertainty") or {}).get("by_rendition") or {}
    blank = (r["run"].get("measurements") or {}).get("blank_control") or {}
    crit_keys = sorted({k for d in docs for k in d["critical"]})
    rows = []
    for split, rend in sorted({(d.get("split"), d.get("rendition")) for d in docs}, key=str):
        ds = [d for d in docs if d.get("split") == split and d.get("rendition") == rend]
        ok = [d for d in ds if _ok(d)]
        n_gt = sum(d["n_gt"] for d in ds)
        n_correct = sum(d["n_record_correct"] for d in ok)
        n_omitted = sum(d["n_omitted"] for d in ok)
        failed_rows = sum(d["n_gt"] for d in ds if not _ok(d))
        correct = _pct(n_correct, n_gt)
        u = unc.get(rend) or {}
        # A percentile bootstrap over fewer than MIN_CLUSTERS contents is not a meaningful interval.
        ci = u.get("ci95") if (u.get("n_clusters") or 0) >= MIN_CLUSTERS else None
        coherent = {(d.get("doc_id"), d.get("rendition")) for d in ok
                    if d.get("content_kind", "coherent") == "coherent"}
        times = [p["timing"]["end_to_end_s"] for p in r["preds"]
                 if (p.get("doc_id"), p.get("rendition")) in coherent and p.get("status") == "ok"
                 and p.get("timing") and not p["timing"].get("first_request_after_load")
                 and p["timing"].get("end_to_end_s") is not None]
        rows.append({
            "configuration": label, "split": split, "rendition": rend, "jobs": len(ds), "jobs_scored": len(ok),
            "median_s_per_coherent_report": round(statistics.median(times), 1) if times else None,
            "jobs_failed_or_invalid": len(ds) - len(ok), "gt_rows": n_gt,
            "correct": n_correct, "incorrect": n_gt - n_correct - n_omitted - failed_rows, "omitted": n_omitted,
            "rows_in_failed_jobs": failed_rows, "correct_pct": correct,
            "correct_pct_ci": f"{correct} [{100 * ci[0]:.1f}-{100 * ci[1]:.1f}]" if (ci and correct is not None)
            else _fmt(correct),
            "full_fidelity_pct": _pct(sum(d["n_record_full_fidelity"] for d in ok), n_gt)
            if all("n_record_full_fidelity" in d for d in ds) else None,
            "core_exact_pct": _pct(sum(_get(d, "n_record_core_exact", "n_record_exact") for d in ok), n_gt),
            "row_exact_pct": _pct(sum(d["n_record_row_exact"] for d in ok), n_gt)
            if all("n_record_row_exact" in d for d in ds) else None,
            **{f"critical_{k}": sum(d["critical"].get(k, 0) for d in ok) for k in crit_keys},
            **({f"flag_{e}": sum(d["flag_errors"].get(e, 0) for d in ok) for e in ("missing", "wrong", "fabricated")}
               if all("flag_errors" in d for d in ok) else {}),
            "hallucinated": sum(d.get("n_hallucinated", 0) for d in ok),
            "duplicates": sum(d.get("n_duplicate", 0) for d in ok),
            "blank_control_results": blank.get("n_results"),
            "blank_control_doc_fields_fabricated": blank.get("n_document_fields_fabricated")})
    if r["run"].get("pipeline") == "C-ocr-rules":         # row comments are not attempted by C
        for row in rows:
            row["full_fidelity_pct"] = row["row_exact_pct"] = None
    return rows


def anomaly_row(label: str, r: dict) -> dict | None:
    docs = [d for d in r["docs"] if d.get("content_kind") == "anomalous"]
    coherent = [d for d in r["docs"] if d.get("content_kind", "coherent") == "coherent"]
    if not docs:
        return None
    # Strict view, as in the headline: a failed or schema-invalid job earns no fidelity or flag credit;
    # its anomalies count as omitted and its inconsistency items are not accepted.
    def strict_anom(d: dict) -> dict:
        if _ok(d):
            return d["anomalies"]
        return {k: (d["anomalies"].get("n", 0) if k in ("n", "omitted") else 0) for k in d["anomalies"]}

    def strict_items(d: dict) -> dict:
        return d["inconsistencies"] if _ok(d) else {k: 0 for k in d["inconsistencies"]}

    a = {k: sum(strict_anom(d).get(k, 0) for d in docs) for k in docs[0]["anomalies"]}
    items = {k: sum(strict_items(d).get(k, 0) for d in docs) for k in docs[0]["inconsistencies"]}
    fa = sum(strict_items(d)["n_items"] for d in coherent)
    row = {"configuration": label, "split": docs[0].get("split"), **a,
           **{"items_" + k.removeprefix("n_items_").removeprefix("n_"): v for k, v in items.items()},
           "false_alarms_coherent": fa,
           "false_alarms_per_coherent_doc": round(fa / len(coherent), 2) if coherent else None}
    if r["run"].get("pipeline") == "C-ocr-rules":
        unavailable = {"row_flagged", "panel_flagged", "faithful_and_row_flagged"}
        row.update({key: None for key in row if key in unavailable or key.startswith(("items_", "false_"))})
    return row


def layout_rows(label: str, r: dict) -> list[dict]:
    by = (r["agg"].get("by") or {}).get("layout_id") or {}
    return [{"configuration": label, "layout": k, "correct_pct_lenient": _pct(v["n_record_correct"], v["n_gt_records"])}
            for k, v in sorted(by.items())]


def detail_row(label: str, r: dict) -> dict:
    """Reliability details from the strict overall aggregate (already computed by the scorer)."""
    o = (r["agg"].get("strict_end_to_end") or {}).get("overall") or {}
    fs = o.get("field_status") or {}

    def rate(field: str) -> float | None:
        c = fs.get(field) or {}
        return _pct(sum(v for k, v in c.items() if k in ("exact", "equivalent", "absent_ok")), sum(c.values()))

    det, cor = o.get("detection") or {}, o.get("correct_record") or {}
    pt = o.get("page_traceability") or {}
    flags = fs.get("flag") or {}

    # Provenance labels: separate scoring chain from input document verification
    scores_ok = r["scores_verified"]
    input_r = r.get("input_doc_result") or {}
    input_ok = input_r.get("verified")
    if scores_ok and input_ok:
        prov_label = "yes (end-to-end)"
    elif scores_ok and input_ok is None:
        prov_label = "yes (scores only, input provenance not recorded)"
    elif scores_ok:
        prov_label = "yes (scores only, input verification failed)"
    else:
        prov_label = "legacy (no score manifest)"

    row = {"configuration": label,
            "detection_p": _r3(det.get("precision")), "detection_r": _r3(det.get("recall")),
            "detection_f1": _r3(det.get("f1")), "correct_p": _r3(cor.get("precision")),
            "correct_r": _r3(cor.get("recall")), "correct_f1": _r3(cor.get("f1")),
            "duplicates": o.get("n_duplicate"), "flags_missing": flags.get("missing"),
            "flags_fabricated": flags.get("fabricated"), "panel_ok_pct": rate("panel"),
            "comment_ok_pct": rate("comment"), "documents": o.get("n_documents"),
            "docs_all_rows_correct": o.get("n_documents_all_rows_correct"),
            "docs_full_fidelity": o.get("n_documents_full_fidelity"),
            "page_traceability_pct": None if pt.get("accuracy") is None else round(100 * pt["accuracy"], 1),
            "scores_verified": prov_label,
            "input_docs_verified": {True: "yes", False: "failed", None: "not recorded"}.get(input_ok, "unknown")}
    if r["run"].get("pipeline") == "C-ocr-rules":
        row["comment_ok_pct"] = row["docs_full_fidelity"] = None
    return row


def cost_row(label: str, r: dict) -> dict:
    m = r["run"].get("measurements") or {}
    ok = [p for p in r["preds"] if p.get("status") == "ok"]
    timed = [p for p in ok if "timing" in p]
    first_doc = next((p for p in timed if p["timing"].get("first_request_after_load")), None)
    warm = [p for p in timed if not p["timing"].get("first_request_after_load")]
    if timed:
        per_doc = [p["timing"]["end_to_end_s"] for p in warm]
        per_page = [p["timing"]["end_to_end_s_per_page"] for p in warm]
        prep = [p["timing"]["preprocess_s"] for p in timed]
        reps = [x for p in timed for x in p["timing"].get("warm_repeats_inference_s", [])]
    else:                                              # runs predating the timing block
        per_doc, per_page, prep, reps = [p["wall_s"] for p in ok if "wall_s" in p], [], [], []
    pages = [pg.get("timings") or {} for p in timed for pg in p.get("pages", [])]
    tok_s = [t["predicted_per_second"] for t in pages if t.get("predicted_per_second")]
    out_tok = [t["predicted_n"] for t in pages if t.get("predicted_n")]
    prompt_tok = [t["prompt_n"] for t in pages if t.get("prompt_n")]
    jobs_not_ok = sum(p.get("status") != "ok" for p in r["preds"])
    requests_truncated = sum(
        page.get("finish_reason") == "length" for prediction in r["preds"] for page in prediction.get("pages", [])
    )
    disk = m.get("disk") or {}
    return {"configuration": label,
            "load_time_s": None if m.get("load_time_s") is None else round(m["load_time_s"], 2),
            "ocr_load_time_s": None if m.get("ocr_load_time_s") is None else round(m["ocr_load_time_s"], 2),
            "first_request_s": None if first_doc is None else round(first_doc["pages"][0]["wall_s"], 2),
            "first_document_s": None if first_doc is None else round(first_doc["timing"]["end_to_end_s"], 2),
            "median_s_per_document": _med(per_doc), "median_s_per_page": _med(per_page),
            "median_preprocess_s": _med(prep), "median_warm_repeat_s": _med(reps),
            "median_decode_tok_s": _med(tok_s), "median_output_tokens_per_page": _med(out_tok),
            "median_prompt_tokens_per_request": _med(prompt_tok),
            "jobs_not_ok": jobs_not_ok, "requests_truncated": requests_truncated,
            "vram_peak_mib": m.get("vram_peak_mib_overall"), "vram_delta_mib": m.get("vram_delta_mib_overall"),
            "server_rss_peak_gib": _gib(m.get("server_rss_peak_bytes")),
            "pipeline_rss_peak_gib": _gib(m.get("pipeline_rss_peak_bytes")),
            "ocr_process_peak_gib": _gib(m.get("ocr_process_peak_rss_bytes")),
            "deployment_gb": _gb(disk.get("deployment_bytes")),
            "model_runtime_gb": _gb(disk.get("model_runtime_bytes")),
            "model_files_gb": _gb(disk.get("model_files_bytes")),
            "python_env_gb": _gb(disk.get("python_env_bytes")),
            "download_gb": _gb(m.get("download_bytes"))}


# --------------------------------------------------------------------------- figure
def figure(headline: list[dict], cost: list[dict], colours: dict[str, str], out: Path, title: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = len(headline)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 1.6 + 0.55 * max(n, len(cost))), facecolor=SURFACE,
                                 gridspec_kw={"width_ratios": [3, 2]})
    for ax in (a1, a2):
        ax.set_facecolor(SURFACE)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(colors=INK2, length=0)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
    ys = list(range(n))[::-1]
    for y, row in zip(ys, headline, strict=True):
        c, v = colours[row["configuration"]], row["correct_pct"] or 0
        a1.scatter([v], [y], s=60, color=c, zorder=3)
        a1.annotate(row["correct_pct_ci"], (v, y), xytext=(6, 4), textcoords="offset points", color=INK, fontsize=8)
    a1.set_yticks(ys, [f"{r['configuration']} | {r.get('split')} | {r['rendition']}" for r in headline],
                  color=INK, fontsize=8)
    a1.set_xlim(0, 108)
    a1.set_xlabel("Result rows correct (% of GT rows, strict, coherent docs); 95% CI with >= 5 contents",
                  color=INK2, fontsize=8.5)
    for y, row in zip(ys, headline, strict=True):          # CI bars drawn from the formatted interval
        txt = row["correct_pct_ci"]
        if "[" in txt:
            lo, hi = (float(x) for x in txt.split("[")[1].rstrip("]").split("-"))
            a1.plot([lo, hi], [y, y], color=colours[row["configuration"]], linewidth=2, zorder=2)
    yc = list(range(len(cost)))[::-1]
    for y, row in zip(yc, cost, strict=True):
        v = row["median_s_per_page"] or 0            # never plot a per-document time on a per-page axis
        if v:
            a2.barh(y, v, height=0.5, color=colours[row["configuration"]])
        a2.annotate(_fmt(row["median_s_per_page"]) + " s/page", (v, y), xytext=(4, 0), textcoords="offset points",
                    va="center", color=INK, fontsize=8)
    a2.set_yticks(yc, [r["configuration"] for r in cost], color=INK, fontsize=8)
    a2.set_xlabel("Median end-to-end seconds per page (warm)", color=INK2, fontsize=8.5)
    fig.suptitle(title, x=0.01, ha="left", color=INK, fontsize=11, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    plt.close(fig)


INPUT_MODES = (("B-textlayer", "PDF text â†’ model"), ("B-ocr", "OCR text â†’ model"),
               ("C-", "OCR text â†’ rules"), ("A-", "page image â†’ vision model"))
MODE_COLOURS = {"PDF text â†’ model": SERIES[0], "OCR text â†’ model": SERIES[3],
                "OCR text â†’ rules": SERIES[6], "page image â†’ vision model": SERIES[1]}


def run_meta(r: dict, kinds: dict[str, str] | None = None) -> dict:
    """Display metadata for the grouped figure: model group, runtime, input mode and freeze kind of one run."""
    run = r["run"]
    kind = (kinds or {}).get((run.get("freeze") or {}).get("commit"))
    cid = (run.get("run_config") or {}).get("id") or ""
    mode = next((name for prefix, name in INPUT_MODES if cid.startswith(prefix)), cid)
    mcfg = run.get("model_config") or {}
    if not mcfg:
        return {"model": "OCR + rules, no model", "runtime": "CPU", "mode": mode, "kind": kind}
    model = (mcfg.get("family") or mcfg.get("id") or "?").removesuffix("-it")
    quant = (mcfg.get("quantization") or "").split(" ")[0]
    runtime = (run.get("runtime_engine") or (run.get("runtime_config") or {}).get("runtime_engine")
               or "llama.cpp")
    runtime = {"strata": "Strata"}.get(runtime, runtime)
    return {"model": f"{model} ({quant})" if quant else model, "runtime": runtime, "mode": mode, "kind": kind}


def figure_grouped(headline: list[dict], meta: dict[str, dict], out: Path, title: str,
                   marked: set[str] | None = None, footnote: str | None = None) -> None:
    """One row per configuration and rendition, grouped by model; colour = input mode; seconds on the same row.
    Configurations in `marked` get a dagger on their seconds label, explained by `footnote`."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.transforms import blended_transform_factory

    modes = [name for _, name in INPUT_MODES]
    rend_order = {"pdf": 0, "png": 1, "scan": 2}
    groups: dict[str, list[dict]] = {}
    for row in headline:
        groups.setdefault(meta[row["configuration"]]["model"], []).append(row)
    lines: list[tuple[str, dict | str]] = []
    for model, rows in groups.items():
        runtimes = list(dict.fromkeys(meta[r["configuration"]]["runtime"] for r in rows))
        rows = sorted(rows, key=lambda r: (runtimes.index(meta[r["configuration"]]["runtime"]),
                                           modes.index(meta[r["configuration"]]["mode"])
                                           if meta[r["configuration"]]["mode"] in modes else 9,
                                           rend_order.get(r["rendition"], 9)))
        kinds = sorted({k for r in rows if (k := meta[r["configuration"]].get("kind"))})
        lines.append(("header", f"{model}  Â·  {', '.join(kinds)}" if kinds else model))
        lines += [("row", r) for r in rows]
    n = len(lines)
    fig, (a1, a2) = plt.subplots(1, 2, sharey=True, figsize=(12, 1.9 + 0.3 * n), facecolor=SURFACE,
                                 gridspec_kw={"width_ratios": [3, 2], "wspace": 0.04})
    for ax in (a1, a2):
        ax.set_facecolor(SURFACE)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(colors=INK2, length=0)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
    ticks, labels = [], []
    finite = [r["median_s_per_coherent_report"] for kind, r in lines
              if kind == "row" and r.get("median_s_per_coherent_report")]
    smax = max(finite) if finite else 1
    for i, (kind, item) in enumerate(lines):
        y = n - 1 - i
        ticks.append(y)
        if kind == "header":
            labels.append("")
            a1.text(0.012, y, item, transform=blended_transform_factory(fig.transFigure, a1.transData),
                    ha="left", va="center", color=INK, fontsize=9, fontweight="bold")
            if i:
                for ax in (a1, a2):
                    ax.axhline(y + 0.5, color=GRID, linewidth=0.8)
            continue
        m = meta[item["configuration"]]
        c = MODE_COLOURS.get(m["mode"], INK2)
        labels.append(f"{m['runtime']} Â· {m['mode'].split(' â†’ ')[0]} Â· {item['rendition'].upper()}"
                      if m["mode"] != "PDF text â†’ model" else f"{m['runtime']} Â· PDF text")
        v = item.get("correct_pct")
        txt = item.get("correct_pct_ci") or "n/a"
        if v is not None and "[" in txt:
            lo, hi = (float(x) for x in txt.split("[")[1].rstrip("]").split("-"))
            a1.plot([lo, hi], [y, y], color=c, linewidth=2, zorder=2)
        if v is not None:
            a1.scatter([v], [y], s=42, color=c, zorder=3)
        a1.annotate(txt, (101, y), xytext=(4, 0), textcoords="offset points", va="center", color=INK, fontsize=7.5)
        sec = item.get("median_s_per_coherent_report")
        if sec:
            a2.barh(y, sec, height=0.6, color=c)
        dagger = " â€ " if item["configuration"] in (marked or set()) else ""
        a2.annotate(f"{sec:.0f} s{dagger}" if sec else "n/a", (sec or 0, y), xytext=(4, 0),
                    textcoords="offset points", va="center", color=INK, fontsize=7.5)
    a1.set_yticks(ticks, labels, color=INK2, fontsize=8)
    a1.set_ylim(-0.7, n - 0.3)
    lows = [float(r["correct_pct_ci"].split("[")[1].split("-")[0]) if "[" in (r.get("correct_pct_ci") or "")
            else r["correct_pct"] for k, r in lines if k == "row" and r.get("correct_pct") is not None]
    floor = min(60, 10 * int(min(lows) // 10)) if lows else 60
    a1.set_xlim(floor, 120)
    a1.set_xticks(list(range(floor, 101, 10)))
    a1.set_xlabel("Result rows read correctly, % (strict; failed jobs count as missed); 95% interval; "
                  f"axis from {floor}", color=INK2, fontsize=8.5)
    a2.set_xlim(0, smax * 1.18)
    a2.set_xlabel("Seconds per report (warm median, coherent reports)", color=INK2, fontsize=8.5)
    handles = [Line2D([], [], marker="o", linestyle="", color=MODE_COLOURS[mo], label=mo) for mo in modes
               if any(meta[r["configuration"]]["mode"] == mo for k, r in lines if k == "row")]
    height = 1.9 + 0.3 * n + (0.3 if footnote else 0)
    if footnote:
        fig.set_figheight(height)
        fig.text(0.01, 0.12 / height, f"â€  {footnote}", ha="left", va="bottom", color=INK2, fontsize=8)
    fig.subplots_adjust(left=0.2, right=0.97, bottom=(0.8 + (0.3 if footnote else 0)) / height,
                        top=1 - 1.0 / height)
    if handles:
        fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.01, 1 - 0.45 / height),
                   ncol=len(handles), frameon=False, fontsize=8.5, labelcolor=INK)
    fig.suptitle(title, x=0.01, y=1 - 0.12 / height, ha="left", va="top", color=INK, fontsize=11,
                 fontweight="bold")
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    plt.close(fig)


# --------------------------------------------------------------------------- rendering
def _included(n: int) -> str:
    return f"{n} configuration{'' if n == 1 else 's'} included"


def _md_table(rows: list[dict]) -> list[str]:
    if not rows:
        return ["(none)"]
    cols = list(dict.fromkeys(k for r in rows for k in r))
    return ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|",
            *["| " + " | ".join(_fmt(r.get(c)) for c in cols) + " |" for r in rows]]


def _html_table(rows: list[dict]) -> str:
    if not rows:
        return "<p>(none)</p>"
    cols = list(dict.fromkeys(k for r in rows for k in r))
    head = "".join(f"<th>{html.escape(c)}</th>" for c in cols)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(_fmt(r.get(c)))}</td>" for c in cols) + "</tr>" for r in rows)
    return f"<table><tr>{head}</tr>{body}</table>"


def build_report(run_dirs: list[Path], out: Path, title: str, caveat: str, *,
                 allow_legacy: bool = False, publication: bool = False,
                 dataset: Path | None = None, release: Path | None = None) -> dict:
    if release is not None and not publication:
        raise SystemExit("--release requires --publication")
    if out.exists():
        raise SystemExit(f"{out} exists; reports are never overwritten")
    runs = [load_run(d, allow_legacy=allow_legacy, dataset=dataset) for d in run_dirs]
    labels = _labels(runs)

    # Publication mode: require end-to-end verified provenance for all runs
    if publication:
        for lab, r in zip(labels, runs, strict=True):
            if not r["scores_verified"]:
                raise SystemExit(
                    f"--publication requires verified score provenance for all runs; "
                    f"{lab} has no verified score manifest")
            input_r = r.get("input_doc_result") or {}
            if not input_r.get("verified"):
                problems = "; ".join(input_r.get("problems", ["unknown"])[:3])
                raise SystemExit(
                    f"--publication requires verified input document provenance for all runs; "
                    f"{lab}: {problems}")
        release_info = _check_release(runs, release) if release is not None else None
        attempts = [] if release_info is not None else _check_official_runs(runs)
    else:
        attempts = []
        release_info = None

    colours: dict[str, str] = {}
    if release_info is None:
        if len(labels) > len(SERIES):
            raise ValueError(f"{len(labels)} configurations > {len(SERIES)} palette colours: split the report")
        colours = dict(zip(labels, SERIES, strict=False))
    tables = {"headline": [row for lab, r in zip(labels, runs, strict=True) for row in headline_rows(lab, r)],
              "anomalies": [a for lab, r in zip(labels, runs, strict=True) if (a := anomaly_row(lab, r))],
              "layouts": [row for lab, r in zip(labels, runs, strict=True) for row in layout_rows(lab, r)],
              "details": [detail_row(lab, r) for lab, r in zip(labels, runs, strict=True)],
              "cost": [cost_row(lab, r) for lab, r in zip(labels, runs, strict=True)]}
    splits = sorted({row["split"] for row in tables["headline"] if row.get("split")})
    # Paths are redacted (repository root -> <repo>, home -> ~) so reports never carry personal paths.
    prov = [{"path": redact_home(p.as_posix()), "sha256": _sha(p)} for r in runs for p in r["inputs"]]
    prov_verification = [{"configuration": lab,
                          "scores_verified": bool(r["scores_verified"]),
                          "input_verified": (r.get("input_doc_result") or {}).get("verified"),
                          "publication_eligible": (bool(r["scores_verified"])
                                                   and bool((r.get("input_doc_result") or {}).get("verified")))}
                         for lab, r in zip(labels, runs, strict=True)]
    out.mkdir(parents=True)
    (out / "results.json").write_text(json.dumps({"title": title, "caveat": caveat, "notes": NOTES, "tables": tables,
                                                  "runs": [r["run"]["run_id"] for r in runs],
                                                  "publication_mode": publication,
                                                  "provenance_verification": prov_verification,
                                                  "provenance": prov},
                                                 indent=2) + "\n", encoding="utf-8", newline="\n")
    with (out / "results.csv").open("w", newline="", encoding="utf-8") as fh:
        cols = list(dict.fromkeys(k for r in tables["headline"] for k in r))
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(tables["headline"])
    if release_info is not None:
        kinds = {f["commit"]: f["kind"] for f in release_info["freezes"]}
        cids = {lab: (r["run"].get("run_config") or {}).get("id") for lab, r in zip(labels, runs, strict=True)}
        caveated = {c["config_id"] for c in release_info["caveats"]}
        notes_fig = list(dict.fromkeys(c["figure_note"] for c in release_info["caveats"] if c.get("figure_note")))
        figure_grouped(tables["headline"], {lab: run_meta(r, kinds) for lab, r in zip(labels, runs, strict=True)},
                       out / "figure.png", title, marked={lab for lab, cid in cids.items() if cid in caveated},
                       footnote=" ".join(notes_fig) or None)
    else:
        figure(tables["headline"], tables["cost"], colours, out / "figure.png", title)
    sections = (("Headline (strict end-to-end, coherent documents)", "headline"),
                ("Anomaly subset: transcription fidelity vs detection", "anomalies"),
                ("Reliability details (strict, all documents)", "details"),
                ("Record-correct rate by layout (lenient)", "layouts"), ("Cost", "cost"))
    split_note = (f"**Warning: this report mixes splits {splits}; rows are kept separate by split.**"
                  if len(splits) > 1 else f"Split: {splits[0] if splits else 'n/a'}.")
    md = [f"# {title}", "", f"> {caveat}", "", split_note, "", "![figure](figure.png)", ""]
    scope_lines = []
    excluded_lines = []
    if release_info is not None:
        scope_lines = [f"`{f['tag']}` ({f['commit'][:8]}) - {f['kind']} - {_included(f['included'])}"
                       for f in release_info["freezes"]]
        if release_info["partial_scope"]:
            scope_lines.append("Partial release covering only the listed freezes.")
        if any(f["tag_verified"] is None for f in release_info["freezes"]):
            scope_lines.append("Git unavailable. Freeze tags and plan contents were not verified against Git.")
        excluded_lines = [f"`{e['config_id']}` - {e['freeze']} - {e.get('run_id') or 'no run'} - {e['reason']}"
                          for e in release_info["not_included"]]
        md[4:4] = ["## Scope", "", release_info["scope"], "", *[f"- {line}" for line in scope_lines], "",
                   *(["### Caveats", "", *[f"- `{c['config_id']}`: {c['text']}" for c in release_info["caveats"]],
                      ""] if release_info["caveats"] else [])]
    for heading, key in sections:
        md += [f"## {heading}", "", *_md_table(tables[key]), ""]
    md += ["## Notes", "", *[f"- {n}" for n in NOTES], ""]
    if attempts:
        md += ["## Official attempts under this freeze", "",
               *[f"- {a['config_id']}: {a['status']}, run `{a['run_id']}`, "
                 f"{'included' if a['included_in_report'] else 'not included'} in this report" for a in attempts], ""]
    if publication:
        md.append("> **Publication mode**: all runs have verified end-to-end provenance "
                  "(scoring chain and input documents verified against dataset manifest and disk).\n")
    if release_info is not None:
        md += ["## Not included", "", *[f"- {line}" for line in excluded_lines], ""]
    md += ["## Provenance", "",
           *[f"- `{p['path']}` sha256 `{p['sha256']}`" for p in prov], ""]
    (out / "report.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    img = base64.b64encode((out / "figure.png").read_bytes()).decode()
    body = "".join(f"<h2>{html.escape(h)}</h2>{_html_table(tables[k])}" for h, k in sections)
    notes = "".join(f"<li>{html.escape(n)}</li>" for n in NOTES)
    provs = "".join(f"<li><code>{html.escape(p['path'])}</code> {p['sha256']}</li>" for p in prov)
    attempts_html = ("<h2>Official attempts under this freeze</h2><ul class='c'>" + "".join(
        f"<li>{html.escape(str(a['config_id']))}: {html.escape(str(a['status']))}, run "
        f"<code>{html.escape(str(a['run_id']))}</code>, {'included' if a['included_in_report'] else 'not included'}"
        "</li>" for a in attempts) + "</ul>") if attempts else ""
    scope_html = ("<h2>Scope</h2><p>" + html.escape(release_info["scope"]) + "</p><ul>" + "".join(
        f"<li><code>{html.escape(f['tag'])}</code> ({html.escape(f['commit'][:8])}) - "
        f"{html.escape(f['kind'])} - {_included(f['included'])}</li>"
        for f in release_info["freezes"]) + "</ul>" + ("<h3>Caveats</h3><ul>" + "".join(
            f"<li><code>{html.escape(c['config_id'])}</code>: {html.escape(c['text'])}</li>"
            for c in release_info["caveats"]) + "</ul>" if release_info["caveats"] else "")) if release_info else ""
    excluded_html = ("<h2>Not included</h2><ul>" +
                     "".join(f"<li><code>{html.escape(e['config_id'])}</code> - {html.escape(e['freeze'])} - "
                             f"{html.escape(e.get('run_id') or 'no run')} - {html.escape(e['reason'])}</li>"
                             for e in release_info["not_included"]) + "</ul>") if release_info else ""
    (out / "report.html").write_text(
        f"<!doctype html><html lang='en'><meta charset='utf-8'><title>{html.escape(title)}</title>"
        f"<style>body{{font-family:system-ui,sans-serif;max-width:1200px;margin:2rem auto;color:{INK};"
        f"background:{SURFACE}}}table{{border-collapse:collapse;font-size:.8rem;margin-bottom:1rem}}td,th{{border-bottom:"
        f"1px solid {GRID};padding:.25rem .45rem;text-align:right}}td:first-child,th:first-child{{text-align:left}}"
        f".c{{color:{INK2}}}</style><h1>{html.escape(title)}</h1><p class='c'>{html.escape(caveat)}</p>"
        f"{scope_html}<p>{html.escape(split_note.replace('**', ''))}</p>"
        f"<img alt='Accuracy with confidence intervals and latency per configuration' style='max-width:100%' "
        f"src='data:image/png;base64,{img}'>{body}<h2>Notes</h2><ul class='c'>{notes}</ul>{attempts_html}"
        f"{excluded_html}<h2>Provenance</h2><ul class='c'>{provs}</ul></html>\n", encoding="utf-8", newline="\n")
    _write_report_manifest(out, runs, attempts, release_info)
    return tables


def _check_release(runs: list[dict], release_path: Path) -> dict:
    """Validate the release ledger against plans, runs and all reservations."""
    import shutil

    try:
        path = release_path.resolve()
        relative = path.relative_to(REPO_ROOT.resolve()).as_posix()
        release = json.loads(path.read_text(encoding="utf-8"))
        freezes = release["freezes"]
        exclusions = release["not_included"]
        if not release["id"] or not release["scope"] or not freezes:
            raise ValueError("id, scope and freezes are required")
        partial_scope = release.get("partial_scope", False)
        if not isinstance(partial_scope, bool):
            raise ValueError("partial_scope must be a Boolean")
        by_tag = {f["tag"]: f for f in freezes}
        by_commit = {f["commit"]: f for f in freezes}
        if len(by_tag) != len(freezes) or len(by_commit) != len(freezes):
            raise ValueError("freeze tags and commits must be unique")
        excluded = {}
        for entry in exclusions:
            key = (entry["freeze"], entry["config_id"])
            if key[0] not in by_tag or key in excluded or not entry["reason"] or "run_id" not in entry:
                raise ValueError(f"invalid or duplicate not_included entry: {key}")
            excluded[key] = entry
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"--release: invalid release file: {exc}") from None

    if off_scope := [r["run"].get("run_id") for r in runs
                     if r["run"].get("split") != "holdout" or not r["run"].get("official")]:
        raise SystemExit(f"--release: every run must be an official holdout run: {off_scope}")
    _check_shared_ocr(runs)
    included = {}
    ids = set()
    roots = {r["dir"].parent / "_reservations" for r in runs}
    roots.add(REPO_ROOT / "experiments/EXP-001/runs/official/_reservations")
    for r in runs:
        meta = r["run"]
        frozen = meta.get("freeze") or {}
        freeze = by_commit.get(frozen.get("commit"))
        if freeze is None or freeze["tag"] not in (frozen.get("freeze_tags") or []):
            raise SystemExit(f"--release: run {meta.get('run_id')} has an unlisted freeze or tag")
        cid = (meta.get("run_config") or {}).get("id")
        key = (freeze["tag"], cid)
        if not cid or cid in ids or key in excluded:
            raise SystemExit(f"--release: duplicate or excluded included configuration: {key}")
        ids.add(cid)
        included[key] = r
        _check_frozen_scoring(r)
        reservation = r["dir"].parent / "_reservations" / f"{freeze['commit']}__{cid}.json"
        try:
            res = json.loads(reservation.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise SystemExit(f"--release: missing or unreadable reservation {reservation.name}: {exc}") from None
        if res.get("run_id") != meta.get("run_id") or res.get("status") != "completed":
            raise SystemExit(f"--release: reservation {reservation.name} does not match a completed run")

    manifest_freezes = []
    for freeze in freezes:
        tag, commit = freeze["tag"], freeze["commit"]
        try:
            plan_path = (REPO_ROOT / freeze["plan"]).resolve()
            plan_path.relative_to(REPO_ROOT.resolve())
            raw = plan_path.read_bytes()
            plan = json.loads(raw)
            config_ids = [c["id"] for c in plan["configurations"]]
            if len(set(config_ids)) != len(config_ids):
                raise ValueError("duplicate plan configuration")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise SystemExit(f"--release: invalid plan for {tag}: {exc}") from None
        if outside := sorted({cid for t, cid in [*included, *excluded] if t == tag} - set(config_ids), key=str):
            raise SystemExit(f"--release: configurations outside the frozen plan of {tag}: {outside}")
        plan_at_freeze = None
        if shutil.which("git"):
            frozen_plan = _git_show(commit, freeze["plan"])
            if frozen_plan is None or _lf(frozen_plan) != _lf(raw):
                raise SystemExit(f"--release: plan {freeze['plan']} differs from its version at {tag}")
            plan_at_freeze = True
        under = [r for (t, _), r in included.items() if t == tag]
        match = None
        for r in under:
            recorded = (r["run"]["freeze"].get("official_plan") or {})
            if (recorded.get("path") != freeze["plan"] or
                    sorted(recorded.get("config_ids") or []) != sorted(config_ids)):
                raise SystemExit(f"--release: recorded plan path or configurations differ for {tag}")
            digest = recorded.get("sha256")
            variants = {"exact": raw, "lf": _lf(raw), "crlf": _lf(raw).replace(b"\n", b"\r\n")}
            current = next((name for name, data in variants.items()
                            if hashlib.sha256(data).hexdigest() == digest), None)
            if current is None:
                raise SystemExit(f"--release: plan sha256 differs for {tag}")
            match = current if match in (None, "exact") else match
        covered = {cid for t, cid in included if t == tag} | {cid for t, cid in excluded if t == tag}
        if missing := set(config_ids) - covered:
            raise SystemExit(f"--release: planned configurations not covered for {tag}: {sorted(missing)}")
        found_exclusions = set()
        for root in roots:
            for reservation in root.glob(f"{commit}__*.json"):
                cid = reservation.stem.removeprefix(f"{commit}__")
                try:
                    res = json.loads(reservation.read_text(encoding="utf-8"))
                except (OSError, ValueError) as exc:
                    raise SystemExit(f"--release: unreadable reservation {reservation.name}: {exc}") from None
                if (not isinstance(res, dict) or res.get("config_id") != cid or
                        res.get("freeze_commit") != commit or "run_id" not in res):
                    raise SystemExit(f"--release: mismatched reservation identity in {reservation.name}")
                if (tag, cid) in included:
                    if (res.get("run_id") != included[(tag, cid)]["run"].get("run_id") or
                            res.get("status") != "completed"):
                        raise SystemExit(f"--release: conflicting reservation {reservation.name}")
                    continue
                entry = excluded.get((tag, cid))
                if entry is None or entry.get("run_id") != res.get("run_id"):
                    raise SystemExit(f"--release: undeclared or mismatched reservation {reservation.name}")
                found_exclusions.add((tag, cid))
        for key, entry in excluded.items():
            if key[0] == tag and key not in found_exclusions and entry.get("run_id") is not None:
                raise SystemExit(f"--release: no reservation for excluded run {key}")
        verified = None
        if shutil.which("git"):
            resolved = _git("rev-parse", f"{tag}^{{commit}}")
            if resolved != commit:
                raise SystemExit(f"--release: tag {tag} does not resolve to {commit}")
            verified = True
        manifest_freezes.append({**freeze, "tag_verified": verified, "plan_sha256_match": match,
                                 "plan_matches_freeze_commit": plan_at_freeze, "included": len(under)})
    if not partial_scope:
        # A release that claims every configuration must account for every official reservation.
        for root in roots:
            for reservation in root.glob("*__*.json"):
                if reservation.stem.split("__", 1)[0] not in by_commit:
                    raise SystemExit(f"--release: reservation {reservation.name} belongs to a freeze not listed "
                                     "in the release (set partial_scope to publish a subset)")
    caveats = release.get("caveats", [])
    if not isinstance(caveats, list):
        raise SystemExit("--release: caveats must be a list")
    for c in caveats:
        if (not isinstance(c, dict) or not isinstance(c.get("config_id"), str) or c["config_id"] not in ids
                or not isinstance(c.get("text"), str) or not c["text"].strip()
                or ("figure_note" in c and not (isinstance(c["figure_note"], str) and c["figure_note"].strip()))):
            raise SystemExit("--release: invalid caveats configuration, text or figure note")
    return {"file": relative, "sha256": _sha(path), "id": release["id"], "scope": release["scope"],
            "partial_scope": partial_scope, "freezes": manifest_freezes, "not_included": exclusions, "caveats": caveats}


def _check_shared_ocr(runs: list[dict]) -> None:
    """B-OCR and C runs of one split must have read byte-identical OCR artefacts for every job they share."""
    seen: dict[tuple[str, str], tuple[str, str]] = {}
    for r in runs:
        meta = r["run"]
        if meta.get("pipeline") not in ("B-OCR", "C-ocr-rules"):
            continue
        for label, info in (meta.get("ocr_artifacts") or {}).items():
            key, digest = (meta.get("split"), label), (info or {}).get("digest")
            if key in seen and seen[key][0] != digest:
                raise SystemExit(f"--publication: OCR artefact {label} differs between {seen[key][1]} and "
                                 f"{meta.get('run_id')}: the OCR families did not read the same OCR")
            seen.setdefault(key, (digest, meta.get("run_id")))
        if (meta.get("ocr_lines_version") or None) not in (None, *(
                m["run"].get("ocr_lines_version") for m in runs if m["run"].get("pipeline") == "B-OCR")):
            raise SystemExit(f"--publication: {meta.get('run_id')} used another OCR line grouping")


def _check_official_runs(runs: list[dict]) -> list[dict]:
    """Holdout results in one publication come from one freeze and one run per configuration; a repeated
    official run cannot be silently swapped for the first one. Every official run must match a completed
    reservation; all reservations under the freeze are returned for disclosure."""
    if unofficial := [r["run"].get("run_id") for r in runs
                      if r["run"].get("split") == "holdout" and not r["run"].get("official")]:
        raise SystemExit(f"--publication: holdout runs not marked official: {unofficial}")
    _check_shared_ocr(runs)
    official = [r["run"] for r in runs if r["run"].get("official")]
    commits = {(m.get("freeze") or {}).get("commit") for m in official}
    if len(commits) > 1 or None in commits:
        raise SystemExit(f"--publication: official runs come from different or missing freeze commits: {commits}")
    ids = [(m.get("run_config") or {}).get("id") for m in official]
    if dup := sorted({i for i in ids if ids.count(i) > 1}, key=str):
        raise SystemExit(f"--publication: more than one official run for {dup}")
    for r in runs:
        if r["run"].get("official"):
            _check_frozen_scoring(r)
    attempts = _official_attempts(runs)
    if official:
        _check_plan_attempted(official, attempts)
    return attempts


def _check_frozen_scoring(r: dict) -> None:
    """Official scores must come from the scorer and schema frozen with the run, not from code changed later."""
    frozen = (r["run"].get("freeze") or {}).get("scoring")
    if not frozen:
        raise SystemExit(f"--publication: official run {r['run'].get('run_id')} records no frozen scorer")
    manifest = json.loads((r["dir"] / "scores" / "manifest.json").read_text(encoding="utf-8"))
    for key in ("scorer_code_sha256", "schema_sha256"):
        if manifest.get(key) != frozen.get(key):
            raise SystemExit(f"--publication: official run {r['run'].get('run_id')} was scored with a {key} other "
                             "than the one frozen with it; re-scored results are amendments, reported separately")


def _check_plan_attempted(official: list[dict], attempts: list[dict]) -> None:
    """Every configuration of the pre-registered plan needs a terminal official attempt before publication."""
    plans = {json.dumps((m.get("freeze") or {}).get("official_plan"), sort_keys=True) for m in official}
    plan = (official[0].get("freeze") or {}).get("official_plan")
    if len(plans) != 1 or not plan:
        raise SystemExit("--publication: official runs record a missing or different official plan")
    terminal = {a["config_id"] for a in attempts if a["status"] in ("completed", "aborted")}
    if missing := [c for c in plan["config_ids"] if c not in terminal]:
        raise SystemExit(f"--publication: planned configurations without a completed or aborted official attempt "
                         f"under this freeze: {missing}")


def _official_attempts(runs: list[dict]) -> list[dict]:
    """Validate the reservation of each official run and list every reservation under the freeze."""
    included: set[str] = set()
    roots: list[Path] = []
    commit = None
    for r in runs:
        meta = r["run"]
        if not meta.get("official"):
            continue
        commit, config_id = meta["freeze"]["commit"], meta["run_config"]["id"]
        root = r["dir"].parent / "_reservations"
        path = root / f"{commit}__{config_id}.json"
        if not path.exists():
            raise SystemExit(f"--publication: no reservation for official run {meta['run_id']} ({path.name})")
        try:
            res = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise SystemExit(f"--publication: unreadable reservation {path.name}: {exc!r}") from None
        if res.get("run_id") != meta["run_id"]:
            raise SystemExit(f"--publication: reservation {path.name} belongs to run {res.get('run_id')}, "
                             f"not {meta['run_id']}")
        if res.get("status") != "completed":
            raise SystemExit(f"--publication: reservation {path.name} has status {res.get('status')!r}, "
                             "not 'completed'")
        included.add(config_id)
        if root not in roots:
            roots.append(root)
    attempts = []
    for root in roots:
        for path in sorted(root.glob(f"{commit}__*.json")):       # file name = <freeze commit>__<config id>
            config_id = path.stem.removeprefix(f"{commit}__")
            try:
                res = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                res = {"status": "unreadable"}                      # disclosed, never skipped
            attempts.append({"config_id": config_id, "run_id": res.get("run_id"), "status": res.get("status"),
                             "included_in_report": config_id in included})
    return attempts


def _write_report_manifest(out: Path, runs: list[dict], attempts: list[dict] | None = None,
                           release: dict | None = None) -> None:
    """Bind the published artefacts to the report code and to the verified score manifests they came from."""
    code = Path(__file__).resolve()
    commit = _git("rev-parse", "HEAD")
    dirty = _git("status", "--porcelain", "--untracked-files=no")
    manifest = {
        "report_code": {"file": code.name, "sha256": _sha(code)},
        "scorer_version": SCORER_VERSION,
        "git": {"commit": commit, "dirty": bool(dirty) if dirty is not None else None},
        "score_manifests": {r["run"]["run_id"]: _sha(r["dir"] / "scores" / "manifest.json")
                            for r in runs if (r["dir"] / "scores" / "manifest.json").exists()},
        "official_attempts_under_freeze": attempts or [],
        "outputs": {f.name: _sha(f) for f in sorted(out.iterdir()) if f.is_file() and f.name != "manifest.json"},
    }
    if release is not None:
        release_keys = ("file", "sha256", "id", "partial_scope", "not_included", "caveats")
        manifest["release"] = {key: release[key] for key in release_keys}
        manifest["release"]["freezes"] = [
            {key: f[key] for key in ("tag", "commit", "tag_verified", "plan_sha256_match",
                                     "plan_matches_freeze_commit")}
            for f in release["freezes"]]
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8", newline="\n")


def _git(*args: str) -> str | None:
    import subprocess
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True, timeout=10,
                           cwd=Path(__file__).resolve().parent)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def _git_show(commit: str, path: str) -> bytes | None:
    import subprocess
    try:
        r = subprocess.run(["git", "show", f"{commit}:{path}"], capture_output=True, timeout=10,
                           cwd=Path(__file__).resolve().parent)
        return r.stdout if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def _lf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def _cmd(args) -> int:
    build_report([Path(p) for p in args.run_dirs], Path(args.out), args.title, args.caveat,
                 allow_legacy=args.allow_legacy, publication=args.publication,
                 dataset=Path(args.dataset) if args.dataset else None,
                 release=Path(args.release) if args.release else None)
    print(f"report written to {args.out}")
    return 0


def register(sub) -> None:
    p = sub.add_parser("report", help="build md/png/html/csv/json report from scored runs")
    p.add_argument("run_dirs", nargs="+")
    p.add_argument("--out", required=True, help="new output directory (must not exist)")
    p.add_argument("--title", required=True)
    p.add_argument("--caveat", default="Exploratory pilot on synthetic documents. Not clinical validation.")
    p.add_argument("--allow-legacy", action="store_true",
                   help="accept runs without score manifests (legacy, pre-release scorer)")
    p.add_argument("--publication", action="store_true",
                   help="require verified input and score provenance for all runs")
    p.add_argument("--release", default=None, help="release ledger for a multi-freeze publication report")
    p.add_argument("--dataset", default=None,
                   help="dataset directory override for provenance verification")
    p.set_defaults(func=_cmd)
