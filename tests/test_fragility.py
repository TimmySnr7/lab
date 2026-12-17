import json
from pathlib import Path

import pytest

from omai.scoring.cli import load_schema
from omai.scoring.fragility import _pair, _score_job, compare

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "datasets/labsynth/v1"
RUN = ROOT / "experiments/EXP-001/runs/dev/20261201T162450Z_C-ocr-rules_dev_66a3c6"


def outcome(key, correct):
    return {"row_id": key, "record_correct": correct, "kind": "matched", "critical": []}


def test_pairs_by_ground_truth_id_not_list_order():
    gt = {"doc_id": "doc", "results": [{"row_id": k, "analyte": "same analyte"} for k in ("a", "b")]}
    duplicate = {"row_id": None, "kind": "duplicate"}
    rows = _pair(gt, [outcome("a", True), outcome("b", False), duplicate],
                 [outcome("b", True), outcome("a", False)])
    assert [(r["row_id"], r["transition"]) for r in rows] == [("a", "correct_to_wrong"), ("b", "wrong_to_correct")]
    assert all(r["repeated_ground_truth_analyte"] for r in rows)


def test_refuses_duplicate_ground_truth_ids():
    gt = {"doc_id": "doc", "results": [{"row_id": "a"}, {"row_id": "a"}]}
    with pytest.raises(ValueError, match="duplicate ground-truth"):
        _pair(gt, [], [])


def test_missing_or_invalid_outputs_count_every_ground_truth_row(tmp_path):
    gt = json.loads((DATASET / "gt/C001-L1.json").read_text())
    folder = tmp_path / "predictions"
    folder.mkdir()
    (folder / "C001-L1__scan.json").write_text(json.dumps({
        "doc_id": "C001-L1", "rendition": "scan", "status": "ok", "output": {},
    }))
    schema = load_schema("extraction-1")
    a, left = _score_job(tmp_path, gt, "png", schema)
    b, right = _score_job(tmp_path, gt, "scan", schema)
    assert a["status"] == "missing"
    assert b["schema_valid"] is False
    rows = _pair(gt, left, right)
    assert len(rows) == len(gt["results"])
    assert all(r["transition"] == "stayed_wrong" and r["comparison_critical"] == ["row_omitted"] for r in rows)


def test_replays_published_dev_artifacts_and_lists_unplanned_docs():
    result = compare(RUN, DATASET, "png", "scan", ["C001-L1", "C002-L1", "C003-L1", "C012-L4"])
    assert result["unpaired_documents"] == [{"doc_id": "C012-L4", "unplanned_renditions": ["png", "scan"]}]
    assert result["n_paired_ground_truth_rows"] == 91
    assert result["transitions"] == {
        "correct_to_wrong": 1, "wrong_to_correct": 3, "stayed_wrong": 7, "stayed_correct": 80,
    }
    assert result["conditional_fragility"]["reference_correct"] == 81
