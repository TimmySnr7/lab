"""Runner helpers and safeguards that do not need a GPU."""

from __future__ import annotations

from pathlib import Path

import pytest

from omai.fetch import sha256
from omai.runner import (
    _blank_inputs,
    _blank_ocr_inputs,
    _build_inputs,
    _load_shared_ocr_artifact,
    _merge,
    _ocr_artifact_filename,
    _pages,
    _parse,
    _pdf_text,
    _per_page_seconds,
    _source_page_count,
    _verify_input_documents,
    _verify_shared_ocr_source,
    run,
)

DATASET = Path("datasets/labsynth/v1")
RUN_CFG = Path("experiments/EXP-001/configs/runs/A-gemma4-e2b.json")
B_OCR_CFG = Path("experiments/EXP-001/configs/runs/B-ocr-qwen3.5-4b.json")


def test_parse_never_repairs():
    assert _parse('{"a": 1}') == ({"a": 1}, None)
    assert _parse('```json\n{"a": 1}\n```') == (None, "invalid_json")
    assert _parse(None) == (None, "no_output")


def test_merge_pages_in_order_and_failure_propagates():
    p1 = {"document": {"lab_name": "X", "collection_date": None}, "results": [{"analyte": "A"}],
          "notes": ["n1"], "inconsistencies": []}
    p2 = {"document": {"lab_name": None, "collection_date": "2026-01-01"}, "results": [{"analyte": "B"}],
          "notes": [], "inconsistencies": [{"analyte": "B", "description": "?"}]}
    m = _merge([p1, p2])
    assert [r["analyte"] for r in m["results"]] == ["A", "B"]
    assert m["document"] == {"lab_name": "X", "collection_date": "2026-01-01"}
    assert len(m["inconsistencies"]) == 1
    assert _merge([p1, None]) is None


def test_pages_sorted_numerically_and_pdf_text_layer():
    two_page = next(d for d in __import__("json").loads((DATASET / "manifest.json").read_text())["documents"]
                    if d["n_pages"] == 2 and d["split"] == "dev")
    pages = _pages(DATASET, two_page["doc_id"], "png")
    assert [p.stem.rsplit("_p", 1)[1] for p in pages] == ["1", "2"]
    text = _pdf_text(DATASET / "docs" / "pdf" / f"{two_page['doc_id']}.pdf")
    assert "--- page 1 ---" in text and "--- page 2 ---" in text


def test_pages_ignore_similarly_prefixed_non_page_files(tmp_path):
    page_dir = tmp_path / "docs" / "png"
    page_dir.mkdir(parents=True)
    (page_dir / "C001-L1_p1.png").write_bytes(b"page")
    (page_dir / "C001-L1_preview.png").write_bytes(b"not a numbered page")
    assert [p.name for p in _pages(tmp_path, "C001-L1", "png")] == ["C001-L1_p1.png"]


def test_holdout_requires_explicit_flag(tmp_path):
    with pytest.raises(SystemExit, match="allow-holdout"):
        run(RUN_CFG, DATASET, "holdout", tmp_path, None, None, allow_holdout=False, limit=None)


def test_holdout_requires_freeze_tag_and_clean_tree(tmp_path, monkeypatch):
    import omai.runner as r
    monkeypatch.setattr(r, "_git", lambda *a: " M file" if a[0] == "status" else "")
    with pytest.raises(SystemExit, match="freeze"):
        run(RUN_CFG, DATASET, "holdout", tmp_path, None, None, allow_holdout=True, limit=None)


def test_layout_text_keeps_columns_and_empty_cells():
    """Flag column empty vs filled must stay distinguishable (plain text merged 'L' into the unit)."""
    text = _pdf_text(DATASET / "docs" / "pdf" / "C004-L1.pdf", "layout")
    lines = {ln.strip().split("  ")[0]: ln for ln in text.splitlines() if "Mean Cell" in ln}
    mcv, mch = lines["Mean Cell Volume"], lines["Mean Cell Haemoglobin"]
    assert "76.5" in mcv and " L " in mcv and "fL" in mcv
    assert mcv.index("fL") == mch.index("pg")          # units aligned in the same column
    assert _pdf_text(DATASET / "docs" / "pdf" / "C004-L1.pdf", "plain") != text


def test_scorer_counts_planned_jobs_without_predictions_as_failures(tmp_path):
    """Ledger: a crash that leaves no prediction file must not shrink the denominator."""
    import json

    from omai.scoring.cli import score_run
    run_dir = tmp_path / "run"
    (run_dir / "predictions").mkdir(parents=True)
    (run_dir / "run.json").write_text(json.dumps({"output_schema": "extraction-1", "split": "dev",
        "dataset_manifest_sha256": sha256(DATASET / "manifest.json")}), encoding="utf-8")
    jobs = [{"doc_id": "C001-L1", "rendition": "png"}, {"doc_id": "C002-L1", "rendition": "png"}]
    (run_dir / "jobs.json").write_text(json.dumps({"jobs": jobs}), encoding="utf-8")
    gt = json.loads((DATASET / "gt" / "C001-L1.json").read_text(encoding="utf-8"))
    out = {"document": {k: gt["document"][k] for k in ("lab_name", "collection_date", "report_date")},
           "results": [{k: r[k] for k in ("panel", "analyte", "value", "unit", "reference_range", "flag", "comment")}
                       for r in gt["results"]], "notes": gt["notes"], "inconsistencies": []}
    (run_dir / "predictions" / "C001-L1__png.json").write_text(
        json.dumps({"doc_id": "C001-L1", "rendition": "png", "status": "ok", "output": out}), encoding="utf-8")
    agg = score_run(run_dir, DATASET)
    o = agg["strict_end_to_end"]["overall"]
    assert agg["n_planned_jobs"] == 2 and o["n_documents"] == 2 and o["n_status_ok"] == 1
    assert o["status_counts"]["missing"] == 1
    n_gt_2 = len(json.loads((DATASET / "gt" / "C002-L1.json").read_text(encoding="utf-8"))["results"])
    assert o["n_record_correct"] == len(gt["results"]) and o["n_omitted"] == n_gt_2


@pytest.mark.parametrize("kwargs", [{"docs": ["C007-L1"]}, {"limit": 1}, {"renditions": ["png"]}, {"repeats": 2}])
def test_holdout_runs_cannot_be_partial(tmp_path, kwargs):
    args = {"docs": None, "renditions": None, "limit": None, "repeats": 1} | kwargs
    with pytest.raises(SystemExit, match="complete runs only"):
        run(RUN_CFG, DATASET, "holdout", tmp_path, args["docs"], args["renditions"], allow_holdout=True,
            limit=args["limit"], repeats=args["repeats"])


def test_runtime_with_unexpected_file_is_rejected(tmp_path):
    import json

    from omai.fetch import RUNTIME_MANIFEST, sha256, verify_runtime
    (tmp_path / "llama-server").write_bytes(b"binary")
    (tmp_path / RUNTIME_MANIFEST).write_text(
        json.dumps({"files": {"llama-server": sha256(tmp_path / "llama-server")}}), encoding="utf-8")
    assert verify_runtime(tmp_path)["n_files_verified"] == 1
    (tmp_path / "injected.dll").write_bytes(b"x")
    with pytest.raises(SystemExit, match="unexpected files"):
        verify_runtime(tmp_path)


def test_input_integrity_checks_selected_docs_only(tmp_path):
    import json
    import shutil

    from omai.runner import _verify_input_documents

    manifest = json.loads((DATASET / "manifest.json").read_text())
    doc_id = next(d["doc_id"] for d in manifest["documents"] if d["split"] == "dev" and d["n_pages"] == 1)
    target = tmp_path / "docs" / "png" / f"{doc_id}_p1.png"
    target.parent.mkdir(parents=True)
    shutil.copyfile(DATASET / "docs" / "png" / target.name, target)
    shutil.copyfile(DATASET / "manifest.json", tmp_path / "manifest.json")
    checked = _verify_input_documents(tmp_path, manifest, "A", [(doc_id, "png")])
    assert list(checked["files"]) == [f"docs/png/{doc_id}_p1.png"]
    # No GT, annotations, content or other documents were needed.
    target.write_bytes(b"modified")
    with pytest.raises(SystemExit, match="modified"):
        _verify_input_documents(tmp_path, manifest, "A", [(doc_id, "png")])


def test_input_integrity_rejects_missing_page(tmp_path):
    import json
    import shutil

    from omai.runner import _verify_input_documents

    manifest = json.loads((DATASET / "manifest.json").read_text())
    doc = next(d for d in manifest["documents"] if d["split"] == "dev" and d["n_pages"] == 2)
    source = _pages(DATASET, doc["doc_id"], "png")[0]
    target = tmp_path / "docs" / "png" / source.name
    target.parent.mkdir(parents=True)
    shutil.copyfile(source, target)
    with pytest.raises(SystemExit, match="missing or unexpected pages"):
        _verify_input_documents(tmp_path, manifest, "A", [(doc["doc_id"], "png")])


def test_b_ocr_accepts_only_verified_image_inputs_and_rejects_pdf(tmp_path):
    import json
    import shutil

    manifest = json.loads((DATASET / "manifest.json").read_text())
    doc_id = next(d["doc_id"] for d in manifest["documents"] if d["split"] == "dev" and d["n_pages"] == 1)
    source = DATASET / "docs" / "png" / f"{doc_id}_p1.png"
    target = tmp_path / "docs" / "png" / source.name
    target.parent.mkdir(parents=True)
    shutil.copyfile(source, target)
    shutil.copyfile(DATASET / "manifest.json", tmp_path / "manifest.json")
    checked = _verify_input_documents(tmp_path, manifest, "B-OCR", [(doc_id, "png")])
    assert checked["files"] == {f"docs/png/{doc_id}_p1.png": sha256(target)}
    with pytest.raises(SystemExit, match="image renditions"):
        _verify_input_documents(tmp_path, manifest, "B-OCR", [(doc_id, "pdf")])


def test_b_textlayer_accepts_verified_native_pdf_input(tmp_path):
    import json
    import shutil

    manifest = json.loads((DATASET / "manifest.json").read_text())
    doc_id = next(d["doc_id"] for d in manifest["documents"] if d["split"] == "dev")
    source = DATASET / "docs" / "pdf" / f"{doc_id}.pdf"
    target = tmp_path / "docs" / "pdf" / source.name
    target.parent.mkdir(parents=True)
    shutil.copyfile(source, target)
    shutil.copyfile(DATASET / "manifest.json", tmp_path / "manifest.json")

    checked = _verify_input_documents(tmp_path, manifest, "B-textlayer", [(doc_id, "pdf")])

    assert checked["files"] == {f"docs/pdf/{doc_id}.pdf": sha256(target)}


def test_b_textlayer_uses_manifest_page_count_despite_one_llm_request():
    manifest = __import__("json").loads((DATASET / "manifest.json").read_text())
    document = next(d for d in manifest["documents"] if d["split"] == "dev" and d["n_pages"] == 2)
    assert _source_page_count(manifest, document["doc_id"]) == 2
    assert _per_page_seconds(12.0, _source_page_count(manifest, document["doc_id"])) == 6.0


def test_b_ocr_saves_artifact_and_sends_text_only_layout(tmp_path, monkeypatch):
    import omai.ocr as ocr

    page = tmp_path / "docs" / "png" / "C001-L1_p1.png"
    page.parent.mkdir(parents=True)
    page.write_bytes(b"synthetic image bytes")
    artifact = {"digest": "artifact-digest", "pages": [{"source_path": "docs/png/C001-L1_p1.png",
                "sha256": "page-hash"}]}
    saved = []
    monkeypatch.setattr(ocr, "build_artifact", lambda doc, rendition, pages, engine_factory=None: artifact)
    monkeypatch.setattr(ocr, "layout_text", lambda value: "--- page 1 ---\nAnalyte     Value")
    monkeypatch.setattr(ocr, "save_artifact", lambda path, value: saved.append((path, value)))
    cfg = {"pipeline": "B-OCR"}
    contents, page_numbers, prep_s, info = _build_inputs(cfg, "PROMPT", tmp_path, "C001-L1", "png", tmp_path / "run")
    assert page_numbers == [None] and prep_s >= 0
    assert contents == [[{"type": "text", "text": "PROMPT\n\nREPORT TEXT:\n--- page 1 ---\nAnalyte     Value"}]]
    assert saved == [(tmp_path / "run" / "ocr" / "C001-L1__png.ocr.json", artifact)]
    assert info == {"path": "ocr/C001-L1__png.ocr.json", "digest": "artifact-digest",
                    "n_pages": 1,
                    "source": "generated",
                    "page_input_hashes": {"docs/png/C001-L1_p1.png": "page-hash"},
                    "page_skew_deg": [None]}


def test_b_ocr_reuses_one_cached_engine_for_multiple_documents(tmp_path, monkeypatch):
    import omai.ocr as ocr

    for doc_id in ("C001-L1", "C002-L1"):
        page = tmp_path / "docs" / "png" / f"{doc_id}_p1.png"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_bytes(b"synthetic image bytes")
    created = []
    cached_engine = object()

    def create_once():
        created.append(cached_engine)
        return cached_engine

    seen_engines = []

    def build(doc_id, _rendition, _pages, engine_factory=None):
        seen_engines.append(engine_factory())
        return {"digest": f"{doc_id}-digest", "pages": [{"source_path": f"docs/png/{doc_id}_p1.png",
                "sha256": f"{doc_id}-hash"}]}

    monkeypatch.setattr(ocr, "build_artifact", build)
    monkeypatch.setattr(ocr, "layout_text", lambda _artifact: "layout")
    monkeypatch.setattr(ocr, "save_artifact", lambda _path, _artifact: None)
    engine = create_once()
    cfg = {"pipeline": "B-OCR"}
    for doc_id in ("C001-L1", "C002-L1"):
        _build_inputs(cfg, "PROMPT", tmp_path, doc_id, "png", tmp_path / "run", engine)
    assert created == [cached_engine]
    assert seen_engines == [cached_engine, cached_engine]


def test_b_ocr_blank_control_uses_cached_ocr_and_persists_artifact(tmp_path, monkeypatch):
    import omai.ocr as ocr

    cached_engine = object()
    artifact = {
        "digest": "blank-digest",
        "pages": [{"source_path": "blank_p1.png", "sha256": "blank-hash", "tokens": []}],
    }
    seen = []
    saved = []

    def build(doc_id, rendition, pages, engine_factory=None):
        seen.append((doc_id, rendition, list(pages), engine_factory()))
        return artifact

    monkeypatch.setattr(ocr, "build_artifact", build)
    monkeypatch.setattr(ocr, "layout_text", lambda value: "--- page 1 ---")
    monkeypatch.setattr(ocr, "save_artifact", lambda path, value: saved.append((path, value)))
    contents, info, token_count = _blank_ocr_inputs("PROMPT", tmp_path, cached_engine)

    assert contents == [[{"type": "text", "text": "PROMPT\n\nREPORT TEXT:\n--- page 1 ---"}]]
    assert seen == [("__blank__", "png", [tmp_path / "controls" / "blank_p1.png"], cached_engine)]
    assert saved == [(tmp_path / "ocr" / "__blank__.ocr.json", artifact)]
    assert info == {"path": "ocr/__blank__.ocr.json", "digest": "blank-digest", "n_pages": 1,
                    "source": "generated",
                    "page_input_hashes": {"blank_p1.png": "blank-hash"}}
    assert token_count == 0


def test_b_ocr_cannot_fall_through_to_empty_text_blank_control(tmp_path):
    with pytest.raises(ValueError, match="requires _blank_ocr_inputs"):
        _blank_inputs({"pipeline": "B-OCR"}, "PROMPT", tmp_path)


def test_b_ocr_multipage_artifact_drives_real_page_count_and_per_page_timing(tmp_path, monkeypatch):
    """One B-OCR request may cover many rendered pages; do not divide by requests."""
    import omai.ocr as ocr

    for page_number in (1, 2):
        page = tmp_path / "docs" / "png" / f"C001-L1_p{page_number}.png"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_bytes(b"synthetic image bytes")
    artifact = {
        "digest": "two-page-digest",
        "pages": [
            {"source_path": "docs/png/C001-L1_p1.png", "sha256": "page-one"},
            {"source_path": "docs/png/C001-L1_p2.png", "sha256": "page-two"},
        ],
    }
    seen_pages = []
    monkeypatch.setattr(ocr, "build_artifact", lambda *args, **kwargs: (seen_pages.extend(args[2]), artifact)[1])
    monkeypatch.setattr(ocr, "layout_text", lambda _artifact: "--- page 1 ---\n--- page 2 ---")
    monkeypatch.setattr(ocr, "save_artifact", lambda _path, _artifact: None)

    _, _, _, info = _build_inputs({"pipeline": "B-OCR"}, "PROMPT", tmp_path, "C001-L1", "png",
                                  tmp_path / "run", object())
    assert seen_pages == [tmp_path / "docs" / "png" / "C001-L1_p1.png",
                          tmp_path / "docs" / "png" / "C001-L1_p2.png"]
    assert info["n_pages"] == 2
    assert _per_page_seconds(12.0, info["n_pages"]) == 6.0
    with pytest.raises(ValueError, match="positive"):
        _per_page_seconds(12.0, 0)


def test_shared_ocr_artifact_is_bound_to_exact_input_bytes(tmp_path, monkeypatch):
    import json

    import omai.ocr as ocr

    page = tmp_path / "docs" / "scan" / "C001-L1_p1.jpg"
    page.parent.mkdir(parents=True)
    page.write_bytes(b"scan bytes")
    artifact = {"doc_id": "C001-L1", "rendition": "scan", "digest": "artifact-digest",
                "pages": [{"source_path": "docs/scan/C001-L1_p1.jpg", "sha256": sha256(page)}]}
    source = tmp_path / "source"
    (source / "ocr").mkdir(parents=True)
    (source / "run.json").write_text(json.dumps({
        "pipeline": "B-OCR", "finished_utc": "2026-01-01T00:00:00+00:00", "measurements": {},
        "ocr_artifacts": {"C001-L1__scan": {"digest": "artifact-digest"}},
    }), encoding="utf-8")
    monkeypatch.setattr(ocr, "load_artifact", lambda _path: artifact)
    assert _load_shared_ocr_artifact(source, "C001-L1", "scan", [page]) is artifact
    artifact["pages"][0]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="do not match"):
        _load_shared_ocr_artifact(source, "C001-L1", "scan", [page])
    artifact["pages"][0]["sha256"] = sha256(page)
    run_meta = json.loads((source / "run.json").read_text())
    run_meta["ocr_artifacts"]["C001-L1__scan"]["digest"] = "different"
    (source / "run.json").write_text(json.dumps(run_meta), encoding="utf-8")
    with pytest.raises(ValueError, match="source run metadata"):
        _load_shared_ocr_artifact(source, "C001-L1", "scan", [page])


def test_shared_blank_uses_the_persisted_special_filename():
    assert _ocr_artifact_filename("__blank__", "png") == "__blank__.ocr.json"
    assert _ocr_artifact_filename("C001-L1", "scan") == "C001-L1__scan.ocr.json"


def test_shared_ocr_source_fails_before_run_on_split_or_coverage_mismatch(tmp_path):
    import json

    source = tmp_path / "source"
    (source / "ocr").mkdir(parents=True)
    meta = {"pipeline": "B-OCR", "split": "dev", "finished_utc": "2026-01-01T00:00:00+00:00",
            "measurements": {}, "ocr_artifacts": {"__blank__": {"digest": "blank"}}}
    (source / "run.json").write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(ValueError, match="does not match"):
        _verify_shared_ocr_source(source, "holdout", [("C001-L1", "scan")])
    with pytest.raises(ValueError, match="incomplete"):
        _verify_shared_ocr_source(source, "dev", [("C001-L1", "scan")])


def test_frozen_consumer_can_reuse_only_the_pinned_cross_freeze_ocr_run(tmp_path):
    import json

    source = tmp_path / "source"
    (source / "ocr").mkdir(parents=True)
    metadata = source / "run.json"
    metadata.write_text(json.dumps({
        "pipeline": "B-OCR", "split": "holdout", "finished_utc": "2026-01-01T00:00:00Z",
        "freeze": {"commit": "baseline"},
        "ocr_artifacts": {"C007-L1__png": {"digest": "row"}, "__blank__": {"digest": "blank"}},
    }), encoding="utf-8")
    freeze, jobs = {"commit": "extension"}, [("C007-L1", "png")]
    pin = sha256(metadata)
    with pytest.raises(ValueError, match="different freeze commit"):
        _verify_shared_ocr_source(source, "holdout", jobs, freeze)
    assert _verify_shared_ocr_source(source, "holdout", jobs, freeze, pin)["_unavailable_artifacts"] == []
    metadata.write_text(metadata.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="does not match the frozen run configuration"):
        _verify_shared_ocr_source(source, "holdout", jobs, freeze, pin)


def test_b_ocr_run_uses_no_mmproj(tmp_path, monkeypatch):
    import json

    import omai.runner as r

    cfg = json.loads(B_OCR_CFG.read_text())
    model_cfg = json.loads(Path(cfg["model_config"]).read_text())
    weights = tmp_path / "weights"
    weights.write_bytes(b"test artifact")
    called = []
    original_sha = r.sha256
    monkeypatch.setattr(r, "model_path", lambda _cfg, key: called.append(key) or weights)
    monkeypatch.setattr(r, "sha256", lambda path: model_cfg["weights"]["sha256"]
                        if path == weights else original_sha(path))
    monkeypatch.setattr(r, "runtime_dir", lambda _cfg: (_ for _ in ()).throw(RuntimeError("stop before server")))
    doc_id = next(d["doc_id"] for d in json.loads((DATASET / "manifest.json").read_text())["documents"]
                  if d["split"] == "dev")
    with pytest.raises(RuntimeError, match="stop before server"):
        run(B_OCR_CFG, DATASET, "dev", tmp_path / "runs", [doc_id], ["png"], False, 1)
    assert called == ["weights"]


@pytest.mark.parametrize("kwargs", [{"repeats": 0}, {"limit": -1}])
def test_invalid_run_counts_rejected(tmp_path, kwargs):
    with pytest.raises(SystemExit, match="positive"):
        run(RUN_CFG, DATASET, "dev", tmp_path, None, None, False,
            kwargs.get("limit"), kwargs.get("repeats", 1))


@pytest.mark.parametrize("failure", [RuntimeError("load failed"), KeyboardInterrupt()])
def test_runner_saves_failure_and_stops_samplers(tmp_path, monkeypatch, failure):
    import json
    from unittest.mock import MagicMock

    import omai.runner as r

    model_cfg = json.loads(Path(json.loads(RUN_CFG.read_text())["model_config"]).read_text())
    for key in ("weights", "mmproj"):
        (tmp_path / key).write_bytes(b"test artifact")
    monkeypatch.setattr(r, "model_path", lambda cfg, key: tmp_path / key)
    original_sha = r.sha256
    digests = {tmp_path / key: model_cfg[key]["sha256"] for key in ("weights", "mmproj")}
    monkeypatch.setattr(r, "sha256", lambda p: digests[p] if p in digests else original_sha(p))
    monkeypatch.setattr(r, "runtime_dir", lambda cfg: tmp_path)
    monkeypatch.setattr(r, "verify_runtime", lambda p: {})
    monkeypatch.setattr(r, "server_executable", lambda p: tmp_path / "server")
    monkeypatch.setattr(r, "snapshot", lambda *a: {})
    monkeypatch.setattr(r, "_dir_bytes", lambda p: 0)
    monkeypatch.setattr(r.subprocess, "run", MagicMock(return_value=MagicMock(stderr="test version")))
    gpu = MagicMock(samples=[(0, 1), (1, 1), (2, 1)], error=None)
    tree = MagicMock(samples=[(0, 1234)])
    monkeypatch.setattr(r, "GpuSampler", lambda: gpu)
    monkeypatch.setattr(r, "TreeRssSampler", lambda pids: tree)
    srv = MagicMock(rss=None)
    def fail_enter():
        tree.start.assert_called_once()  # starts before model loading
        raise failure
    srv.__enter__.side_effect = fail_enter
    monkeypatch.setattr(r, "LlamaServer", lambda *a: srv)
    score = MagicMock()
    monkeypatch.setattr(r, "score_run", score)
    with pytest.raises(type(failure)):
        run(RUN_CFG, DATASET, "dev", tmp_path / "runs", ["C003-L1"], ["png"], False, 1)
    run_dir = next((tmp_path / "runs").iterdir())
    meta = json.loads((run_dir / "run.json").read_text())
    assert "failure" in meta["measurements"]
    assert meta["measurements"]["pipeline_rss_peak_bytes"] == 1234
    assert meta["measurements"]["server_rss_peak_bytes"] is None
    pred = json.loads(next((run_dir / "predictions").glob("*.json")).read_text())
    assert pred["status"] == "not_run"
    gpu.stop.assert_called_once()
    tree.stop.assert_called_once()
    score.assert_called_once()


@pytest.mark.parametrize("stage", ["precheck", "server"])
def test_official_reservation_follows_the_attempt(tmp_path, monkeypatch, stage):
    """A failed pre-check reserves nothing; once outputs can exist, a failure leaves an 'aborted' reservation
    that names the run and blocks a repeat under the same freeze."""
    import json
    from unittest.mock import MagicMock

    import omai.runner as r

    model_cfg = json.loads(Path(json.loads(RUN_CFG.read_text())["model_config"]).read_text())
    for key in ("weights", "mmproj"):
        (tmp_path / key).write_bytes(b"test artifact")
    monkeypatch.setattr(r, "REPO", tmp_path)
    (tmp_path / r.OFFICIAL_PLAN).parent.mkdir(parents=True)
    (tmp_path / r.OFFICIAL_PLAN).write_bytes(Path(r.OFFICIAL_PLAN).read_bytes())
    monkeypatch.setattr(r, "_freeze_check", lambda files: {"commit": "abc123", "tag": "exp001-freeze-1"})
    monkeypatch.setattr(r, "model_path", lambda cfg, key: tmp_path / key)
    original_sha = r.sha256
    digests = {tmp_path / key: model_cfg[key]["sha256"] for key in ("weights", "mmproj")}
    monkeypatch.setattr(r, "sha256", lambda p: digests[p] if p in digests else original_sha(p))
    monkeypatch.setattr(r, "runtime_dir", lambda cfg: tmp_path)
    if stage == "precheck":
        monkeypatch.setattr(r, "verify_runtime", MagicMock(side_effect=SystemExit("runtime file differs")))
    else:
        monkeypatch.setattr(r, "verify_runtime", lambda p: {})
    monkeypatch.setattr(r, "server_executable", lambda p: tmp_path / "server")
    monkeypatch.setattr(r, "snapshot", lambda *a: {})
    monkeypatch.setattr(r, "_dir_bytes", lambda p: 0)
    monkeypatch.setattr(r.subprocess, "run", MagicMock(return_value=MagicMock(stderr="test version")))
    monkeypatch.setattr(r, "GpuSampler", lambda: MagicMock(samples=[(0, 1)], error=None))
    monkeypatch.setattr(r, "TreeRssSampler", lambda pids: MagicMock(samples=[(0, 1)]))
    srv = MagicMock(rss=None)
    srv.__enter__.side_effect = RuntimeError("load failed")
    monkeypatch.setattr(r, "LlamaServer", lambda *a: srv)
    monkeypatch.setattr(r, "score_run", MagicMock())
    official = tmp_path / "experiments" / "EXP-001" / "runs" / "official"
    reservations = official / "_reservations"
    with pytest.raises(SystemExit if stage == "precheck" else RuntimeError):
        run(RUN_CFG, DATASET, "holdout", official, None, None, True, None)
    if stage == "precheck":
        assert not reservations.exists()
        return
    reservation = json.loads(next(reservations.glob("abc123__*.json")).read_text(encoding="utf-8"))
    run_dir = next(p for p in official.iterdir() if p.name != "_reservations")
    assert reservation["status"] == "aborted" and reservation["run_id"] == run_dir.name
    freeze = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))["freeze"]
    assert freeze["official_plan"]["config_ids"][0] == "A-gemma4-e2b" and len(freeze["official_plan"]["sha256"]) == 64
    assert freeze["scoring"]["scorer_code_sha256"] == r.scorer_code_sha256()
    with pytest.raises(SystemExit, match="already has an official run"):
        run(RUN_CFG, DATASET, "holdout", official, None, None, True, None)


def test_official_plan_lists_every_run_config_and_refuses_others(tmp_path):
    import json

    import omai.runner as r
    plan = json.loads(Path(r.OFFICIAL_PLAN).read_text(encoding="utf-8"))
    configs = sorted(Path("experiments/EXP-001/configs/runs").glob("*.json"))
    assert {c["id"] for c in plan["configurations"]} == {json.loads(p.read_text())["id"] for p in configs}
    for c in plan["configurations"]:
        assert json.loads(Path(c["config"]).read_text())["id"] == c["id"]
    assert r._official_plan(Path(r.OFFICIAL_PLAN), "C-ocr-rules")["config_ids"] == [c["id"] for c in
                                                                                      plan["configurations"]]
    with pytest.raises(SystemExit, match="not in the official plan"):
        r._official_plan(Path(r.OFFICIAL_PLAN), "A-unplanned")
    with pytest.raises(SystemExit, match="missing or malformed"):
        r._official_plan(tmp_path / "absent.json", "A-gemma4-e2b")


# --------------------------------------------------------------------------- holdout lock (review 2026-11-30)
def _fake_git(tag_type: str = "tag", tracked: bool = True):
    def git(*a):
        if a[0] == "status":
            return ""
        if a[0] == "tag":
            return "exp001-freeze-1"
        if a[0] == "cat-file":
            return tag_type
        if a[0] == "ls-files":
            return "file" if tracked else None
        return "abc123"
    return git


def test_freeze_check_requires_an_annotated_tag(monkeypatch):
    import omai.runner as r
    monkeypatch.setattr(r, "_git", _fake_git(tag_type="commit"))       # lightweight tag
    with pytest.raises(SystemExit, match="annotated"):
        r._freeze_check([RUN_CFG])


def test_freeze_check_requires_tracked_files_inside_the_repository(monkeypatch, tmp_path):
    import omai.runner as r
    monkeypatch.setattr(r, "_git", _fake_git())
    outside = tmp_path / "edited-prompt.md"
    outside.write_text("x", encoding="utf-8")
    with pytest.raises(SystemExit, match="inside the frozen repository"):
        r._freeze_check([outside])
    monkeypatch.setattr(r, "_git", _fake_git(tracked=False))
    with pytest.raises(SystemExit, match="tracked in the freeze commit"):
        r._freeze_check([RUN_CFG])
    monkeypatch.setattr(r, "_git", _fake_git())
    assert r._freeze_check([RUN_CFG])["commit"] == "abc123"


def test_a_configuration_runs_once_per_freeze(tmp_path):
    import json

    import omai.runner as r
    previous = tmp_path / "20260101T000000Z_A-x_holdout_aaaaaa"
    previous.mkdir()
    (previous / "run.json").write_text(json.dumps({"official": True, "run_config": {"id": "A-x"},
                                                   "freeze": {"commit": "abc123"}}), encoding="utf-8")
    with pytest.raises(SystemExit, match="already has an official run"):
        r._refuse_second_official_run(tmp_path, "A-x", "abc123")
    r._refuse_second_official_run(tmp_path, "A-x", "def456")              # new freeze: allowed
    r._refuse_second_official_run(tmp_path, "B-x", "abc123")              # other configuration: allowed


def test_official_reservation_is_exclusive_per_commit_and_configuration(tmp_path):
    import json

    import omai.runner as r
    path = r._reserve_official_run(tmp_path, "A-x", "abc123")
    assert path == tmp_path / "_reservations" / "abc123__A-x.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["config_id"] == "A-x" and data["freeze_commit"] == "abc123"
    assert data["run_id"] is None and data["status"] == "reserved" and data["reserved_utc"].endswith("+00:00")
    with pytest.raises(SystemExit, match="already has an official run"):
        r._reserve_official_run(tmp_path, "A-x", "abc123")
    r._reserve_official_run(tmp_path, "A-x", "def456")
    r._reserve_official_run(tmp_path, "B-x", "abc123")


def test_official_reservation_is_atomic_across_threads(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    import omai.runner as r

    def attempt(_):
        try:
            r._reserve_official_run(tmp_path, "A-x", "abc123")
            return True
        except SystemExit:
            return False
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(attempt, range(8)))
    assert results.count(True) == 1


def test_reservation_records_run_progress(tmp_path):
    import json

    import omai.runner as r
    path = r._reserve_official_run(tmp_path, "A-x", "abc123")
    r._update_reservation(path, run_id="run-1", status="started")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["run_id"] == "run-1" and data["status"] == "started" and data["config_id"] == "A-x"
    r._update_reservation(None, status="completed")             # development runs have no reservation


@pytest.mark.parametrize("config_id", ["../A-x", "a/b", "a\\b", "..", ""])
def test_reservation_refuses_path_like_configuration_ids(tmp_path, config_id):
    import omai.runner as r
    with pytest.raises(SystemExit, match="invalid configuration id"):
        r._reserve_official_run(tmp_path, config_id, "abc123")
    assert not (tmp_path / "_reservations").exists()


def test_shared_ocr_source_with_a_failed_job_is_usable_and_reports_it(tmp_path):
    import json

    source = tmp_path / "source"
    (source / "ocr").mkdir(parents=True)
    (source / "jobs.json").write_text(json.dumps({"jobs": [{"doc_id": "C001-L1", "rendition": "scan"},
                                                           {"doc_id": "C002-L1", "rendition": "scan"}]}))
    meta = {"pipeline": "B-OCR", "split": "dev", "finished_utc": "2026-01-01T00:00:00+00:00",
            "measurements": {"failure": "RuntimeError('server exited')"},
            "ocr_artifacts": {"C001-L1__scan": {"digest": "d"}, "__blank__": {"digest": "b"}}}
    (source / "run.json").write_text(json.dumps(meta), encoding="utf-8")
    src = _verify_shared_ocr_source(source, "dev", [("C001-L1", "scan"), ("C002-L1", "scan")])
    assert src["_unavailable_artifacts"] == ["C002-L1__scan"]
    meta["ocr_lines_version"] = "ocr-lines-0.1"
    (source / "run.json").write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(ValueError, match="line grouping"):
        _verify_shared_ocr_source(source, "dev", [("C001-L1", "scan")])


def test_holdout_runs_write_only_to_the_official_directory(tmp_path, monkeypatch):
    import omai.runner as r
    monkeypatch.setattr(r, "_git", _fake_git())
    with pytest.raises(SystemExit, match="write only to"):
        run(RUN_CFG, DATASET, "holdout", tmp_path, None, None, allow_holdout=True, limit=None)
