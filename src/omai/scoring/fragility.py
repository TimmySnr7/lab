"""Pair strict scorer outcomes on the same development report across two renditions."""

import json
from collections import Counter
from pathlib import Path

from . import normalize
from .cli import load_schema, planned_jobs, schema_errors
from .provenance import SCORER_VERSION, DatasetGuard
from .score import score_document

TRANSITIONS = {
    (True, False): "correct_to_wrong",
    (False, True): "wrong_to_correct",
    (False, False): "stayed_wrong",
    (True, True): "stayed_correct",
}


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _score_job(run: Path, gt: dict, rendition: str, schema: dict) -> tuple[dict, list[dict]]:
    job = gt["doc_id"], rendition
    path = run / "predictions" / f"{job[0]}__{job[1]}.json"
    try:
        prediction = _read(path)
    except FileNotFoundError:
        prediction = {"status": "missing"}
    except (UnicodeDecodeError, json.JSONDecodeError):
        prediction = {"status": "invalid_prediction_file"}
    else:
        if not isinstance(prediction, dict) or (prediction.get("doc_id"), prediction.get("rendition")) != job:
            raise ValueError(f"{path.name}: prediction identity does not match planned job")
    status = prediction.get("status", "ok")
    output = prediction.get("output")
    valid = output is not None and not schema_errors(output, schema)
    scored = score_document(gt, output if status == "ok" and valid else None, schema_valid=valid, status=status)
    return scored["summary"], scored["records"]


def _pair(gt: dict, left: list[dict], right: list[dict]) -> list[dict]:
    def indexed(rows: list[dict]) -> dict:
        return {r["row_id"]: r for r in rows if r["row_id"] is not None}

    expected = [r["row_id"] for r in gt["results"]]
    if any(not isinstance(key, str) or not key for key in expected) or len(set(expected)) != len(expected):
        raise ValueError(f"{gt['doc_id']}: missing or duplicate ground-truth row identity")
    a, b = indexed(left), indexed(right)
    for index, records in ((a, left), (b, right)):
        if set(index) != set(expected) or len(index) != sum(r["row_id"] is not None for r in records):
            raise ValueError(f"{gt['doc_id']}: scorer did not emit exactly one outcome per ground-truth row")
    names = {r["row_id"]: normalize.name_key(r["analyte"]) for r in gt["results"]}
    multiplicity = Counter(names.values())
    paired = []
    for key in expected:
        first, second = a[key], b[key]
        paired.append({
            "doc_id": gt["doc_id"], "row_id": key,
            "transition": TRANSITIONS[first["record_correct"], second["record_correct"]],
            "reference_kind": first["kind"], "comparison_kind": second["kind"],
            "reference_critical": first["critical"], "comparison_critical": second["critical"],
            "reference_match_tier": first.get("match_tier"), "comparison_match_tier": second.get("match_tier"),
            "repeated_ground_truth_analyte": multiplicity[names[key]] > 1,
        })
    return paired


def compare(run: Path, dataset: Path, reference: str, comparison: str, docs: list[str] | None = None) -> dict:
    if reference == comparison:
        raise ValueError("choose two distinct renditions")
    meta = _read(run / "run.json")
    if meta.get("split") != "dev" or not (run / "jobs.json").exists():
        raise ValueError("a development run with an explicit jobs ledger is required")
    guard = DatasetGuard(dataset, meta)
    schema = load_schema(meta["output_schema"])
    jobs = set(planned_jobs(run))
    candidates = {doc for doc, rendition in jobs if rendition in {reference, comparison}}
    selected = set(docs) if docs is not None else candidates
    if not selected or (docs is not None and len(selected) != len(docs)):
        raise ValueError("select at least one document, without duplicate document IDs")
    rows, documents, unpaired = [], [], []
    for doc in sorted(selected):
        absent = [r for r in (reference, comparison) if (doc, r) not in jobs]
        if absent:
            unpaired.append({"doc_id": doc, "unplanned_renditions": absent})
            continue
        gt = _read(guard.read(f"gt/{doc}.json"))
        if gt.get("doc_id") != doc or gt.get("split") != "dev":
            raise ValueError(f"{doc}: ground truth does not match development ledger identity")
        a, lhs = _score_job(run, gt, reference, schema)
        b, rhs = _score_job(run, gt, comparison, schema)
        rows.extend(_pair(gt, lhs, rhs))
        keys = ("status", "schema_valid", "n_omitted", "n_hallucinated", "n_duplicate")
        documents.append({"doc_id": doc, "n_ground_truth_rows": len(gt["results"]),
                          "reference": {k: a[k] for k in keys}, "comparison": {k: b[k] for k in keys}})
    if not documents:
        raise ValueError("no selected document has both renditions planned")
    counts = Counter(r["transition"] for r in rows)
    denominator = counts["correct_to_wrong"] + counts["stayed_correct"]
    return {
        "scorer_version": SCORER_VERSION, "run_id": run.name, "split": "dev",
        "reference_rendition": reference, "comparison_rendition": comparison,
        "n_paired_documents": len(documents), "n_paired_ground_truth_rows": len(rows),
        "transitions": {k: counts[k] for k in TRANSITIONS.values()},
        "conditional_fragility": {
            "lost": counts["correct_to_wrong"], "reference_correct": denominator,
            "rate": counts["correct_to_wrong"] / denominator if denominator else None,
        },
        "unpaired_documents": unpaired, "documents": documents, "rows": rows,
    }


def _cmd(args) -> None:
    try:
        result = compare(args.run, args.dataset, args.reference, args.comparison, args.docs)
    except (ValueError, KeyError) as exc:
        raise SystemExit(str(exc)) from exc
    print(json.dumps(result, indent=2))


def register(subparsers) -> None:
    parser = subparsers.add_parser("fragility", help="compare two renditions of a scored synthetic development report")
    parser.add_argument("run", type=Path)
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--reference", required=True)
    parser.add_argument("--comparison", required=True)
    parser.add_argument("--docs", nargs="+", help="optional document IDs")
    parser.set_defaults(func=_cmd)
