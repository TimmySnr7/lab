"""``omai run``: execute one pipeline configuration on a dataset split, then score it.

Implemented pipelines (local runtimes: llama.cpp, or Strata where a run config names it):
* ``A``           page image(s) -> VLM -> JSON. Multi-page documents: one request per page; results,
                  notes and inconsistencies are concatenated in page order; document fields take the
                  first non-null value. Each page's raw output is stored.
* ``B-textlayer`` native-PDF text layer (pypdfium2) -> LLM (no vision projector) -> JSON. ``text_mode``
                  "layout" (default) keeps columns aligned with spaces; "plain" is pdfium's reading order.
                  Only applicable to the ``pdf`` rendition (digital-born documents).
* ``B-OCR``       PNG/scan page images -> OCR artifact -> coordinate-preserving text -> LLM (no vision projector)
                  -> JSON. OCR artifacts are immutable raw evidence stored before the LLM request.
* ``C-ocr-rules`` persisted shared OCR artifact -> conservative geometric table rules -> JSON; no model.
Family D is not implemented yet (see experiments/EXP-001/PROTOCOL.md).

Validity safeguards enforced here:
* systems only receive files from ``<dataset>/docs``; ground truth is read by the scorer afterwards;
* raw outputs are stored before parsing; parsing is ``json.loads`` only - no repair;
* the holdout split requires ``--allow-holdout``, a clean git tree and a ``exp001-freeze-*`` tag on HEAD;
* one request at a time, one server slot, declared flags; failures are recorded, never dropped.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

import pypdfium2 as pdfium

from .envinfo import redact_home, snapshot
from .fetch import model_path, runtime_dir, server_executable, sha256, verify_runtime
from .runtime.llamacpp import GpuSampler, LlamaServer, ServerConfig, TreeRssSampler, image_part
from .runtime.strata import StrataConfig, StrataServer, pack_digest, strata_root, verify_strata_runtime
from .scoring.cli import load_schema, score_run
from .scoring.provenance import SCORER_VERSION, schema_sha256, scorer_code_sha256

OUT_BY_SPLIT = {"dev": "dev", "holdout": "official", "external": "external"}
TEXT_PROMPT_SWAP = ("Extract the test results printed on the attached laboratory report.",
                    "Extract the test results printed on the laboratory report whose text is given below.")


STRUCTURED_OUTPUT_MODES = {"json_schema_constrained", "gbnf_constrained", "schema_in_prompt", "runtime_json_schema"}
# "gbnf_constrained": decoding is constrained by a versioned GBNF grammar file (run config "grammar") instead of
# response_format. Used when the runtime's own response_format grammar cannot be combined with the request (Inkling
# 2 Mini on llama.cpp: its chat grammar expects the thinking turn that the assistant prefill skips).
CONSTRAINED_MODES = {"json_schema_constrained", "gbnf_constrained"}
# "schema_in_prompt": the output schema travels in a system message instead of constraining decoding. The wording
# is the one Strata 0.2.29 uses for its own json_schema mode (serve/structured.py), so a Strata run sees the request
# Strata would build, while the raw model text is kept (Strata itself would return re-serialised JSON).
# "runtime_json_schema": Strata's own JSON mode (response_format json_schema). Strata adds the directive itself,
# generates without constrained decoding, extracts and validates the JSON and returns it re-serialised; the runner
# adds no directive. Strata only (it is not constrained decoding, so it is not in CONSTRAINED_MODES).
SCHEMA_DIRECTIVE = ("OUTPUT FORMAT REQUIREMENT: Return exactly one JSON object matching the JSON Schema below. "
                    "No Markdown, headings, code fences, commentary, or text outside the JSON. "
                    "Use every required field, correct types, and only allowed fields. "
                    "Put all requested writing inside the appropriate JSON string fields.\nJSON Schema:\n")


def build_messages(content: list, directive: str | None, prefill: str | None) -> list[dict]:
    """The chat messages of one request: optional schema directive, the user turn, optional assistant prefill.
    A prefill opens the model's reply (used to start Inkling 2 Mini's answer without its thinking turn)."""
    messages = [{"role": "system", "content": directive}] if directive else []
    messages.append({"role": "user", "content": content})
    if prefill is not None:
        messages.append({"role": "assistant", "content": prefill})
    return messages


REPO = Path(__file__).resolve().parents[2]        # repository that contains this code (not the cwd)
OFFICIAL_PLAN = "experiments/EXP-001/configs/official-plan.json"   # pre-registered official configurations


def _git(*args: str) -> str | None:
    try:
        return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _freeze_check(defining_files: list[Path]) -> dict:
    """Holdout lock: tracked files unchanged, an annotated ``exp001-freeze-*`` tag on HEAD, and every file that
    defines the run (configs, prompt, dataset manifest) tracked in that commit. Untracked files are allowed:
    run outputs written by earlier holdout runs are results, not configuration."""
    dirty = _git("status", "--porcelain", "--untracked-files=no")
    tags = [t for t in (_git("tag", "--points-at", "HEAD") or "").split() if t.startswith("exp001-freeze-")]
    annotated = [t for t in tags if _git("cat-file", "-t", t) == "tag"]
    if dirty or not annotated:
        raise SystemExit("holdout runs require unchanged tracked files and an annotated 'exp001-freeze-*' tag on "
                         f"HEAD (dirty={bool(dirty)}, freeze tags={tags}, annotated={annotated})")
    for f in defining_files:
        try:
            rel = f.resolve().relative_to(REPO).as_posix()
        except ValueError:
            raise SystemExit(f"holdout runs only use files inside the frozen repository: {f}") from None
        if _git("ls-files", "--error-unmatch", rel) is None:
            raise SystemExit(f"holdout runs only use files tracked in the freeze commit: {rel}")
    return {"freeze_tags": annotated, "commit": _git("rev-parse", "HEAD"),
            "tag_objects": {t: _git("rev-parse", t) for t in annotated}}


def _official_plan(plan_path: Path, config_id: str) -> dict:
    """The pre-registered set of official configurations; a configuration outside it cannot run on holdout."""
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        ids = [c["id"] for c in plan["configurations"]]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"official plan {plan_path.name} is missing or malformed: {exc!r}") from None
    if config_id not in ids:
        raise SystemExit(f"{config_id} is not in the official plan {plan_path.name}: {ids}")
    relative_path = plan_path.resolve().relative_to(REPO.resolve()).as_posix()
    return {"path": relative_path, "sha256": sha256(plan_path), "config_ids": ids}


def _frozen_scoring(output_schema: str) -> dict:
    """Digests of the scorer and output schema at the freeze; publication requires official scores to match."""
    return {"scorer_version": SCORER_VERSION, "scorer_code_sha256": scorer_code_sha256(),
            "output_schema": output_schema, "schema_sha256": schema_sha256(output_schema)}


class _BlankUnavailable(Exception):
    """The OCR source run has no blank-page artefact (recorded as a failed control, not a failed run)."""


def _refuse_second_official_run(out_root: Path, config_id: str, commit: str | None) -> None:
    """One pass per configuration and freeze: any earlier official run (finished or not) blocks a repeat."""
    for meta_file in sorted(out_root.glob("*/run.json")) if out_root.exists() else []:
        try:
            meta = json.loads(meta_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            meta = {}
        same_config = (meta.get("run_config") or {}).get("id") == config_id
        if meta.get("official") and same_config and (meta.get("freeze") or {}).get("commit") == commit:
            raise SystemExit(f"{config_id} already has an official run under this freeze ({meta_file.parent.name}); "
                             "a repeat requires a new freeze tag and must be reported")


def _reserve_official_run(out_root: Path, config_id: str, commit: str) -> Path:
    """Atomically claim the single official run of a configuration under a freeze (exclusive file creation)."""
    if not config_id or "/" in config_id or "\\" in config_id or ".." in config_id or Path(config_id).name != config_id:
        raise SystemExit(f"invalid configuration id for an official run: {config_id!r}")
    path = out_root / "_reservations" / f"{commit}__{config_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(path, "x", encoding="utf-8", newline="\n") as fh:
            json.dump({"config_id": config_id, "freeze_commit": commit,
                       "reserved_utc": datetime.now(UTC).isoformat(timespec="seconds"),
                       "run_id": None, "status": "reserved"}, fh, indent=2)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
    except FileExistsError:
        raise SystemExit(f"{config_id} already has an official run under this freeze ({path.name}); "
                         "a repeat requires a new freeze tag and must be reported") from None
    return path


def _update_reservation(path: Path | None, **fields) -> None:
    """Record run progress in the reservation file (no-op for development runs)."""
    if path is None:
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    data.update(fields)
    _write(path, data)


def _abort_reservation(path: Path | None) -> None:
    try:
        _update_reservation(path, status="aborted")
    except (OSError, ValueError):
        pass


def _write(path: Path, obj: dict) -> None:
    """Atomic write (temp file + fsync + replace): a crash never leaves a truncated run.json or prediction."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(redact_home(json.dumps(obj, indent=2, ensure_ascii=False)) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _pages(dataset: Path, doc_id: str, rendition: str) -> list[Path]:
    candidates = (dataset / "docs" / rendition).glob(f"{doc_id}_p*.*")
    numbered = []
    for path in candidates:
        suffix = path.stem.removeprefix(f"{doc_id}_p")
        if suffix.isdecimal():
            numbered.append((int(suffix), path))
    pages = [path for _, path in sorted(numbered)]
    if not pages:
        raise FileNotFoundError(f"no pages for {doc_id} in {rendition}")
    return pages


def _layout_text(textpage, char_width_pt: float = 4.0) -> str:
    """Column-preserving text (like ``pdftotext -layout``): characters are grouped into lines by
    baseline and placed at a column proportional to their x position, so table columns stay aligned
    and empty cells remain visible as gaps. Deterministic; no OCR, no model."""
    segs = []
    for i in range(textpage.count_rects()):
        left, bottom, right, top = textpage.get_rect(i)
        text = " ".join(textpage.get_text_bounded(left, bottom, right, top).split())
        if text:
            segs.append(((bottom + top) / 2, left, text))
    lines: list[list[tuple[float, float, str]]] = []
    for y, x, text in sorted(segs, key=lambda c: (-c[0], c[1])):
        if lines and abs(lines[-1][0][0] - y) <= 3:
            lines[-1].append((y, x, text))
        else:
            lines.append([(y, x, text)])
    out = []
    for line in lines:
        buf = ""
        for _, x, ch in sorted(line, key=lambda c: c[1]):
            col = int(x / char_width_pt)
            if len(buf) < col:
                buf += " " * (col - len(buf))
            buf += ch
        out.append(buf.rstrip())
    return "\n".join(out)


def _pdf_text(pdf: Path, mode: str = "layout") -> str:
    doc = pdfium.PdfDocument(str(pdf))
    try:
        parts = []
        for i in range(len(doc)):
            tp = doc[i].get_textpage()
            body = _layout_text(tp) if mode == "layout" else tp.get_text_range()
            parts.append(f"--- page {i + 1} ---\n" + body)
    finally:
        doc.close()
    return "\n".join(parts)


def _parse(raw: str | None) -> tuple[object | None, str | None]:
    if raw is None:
        return None, "no_output"
    try:
        return json.loads(raw), None
    except json.JSONDecodeError:
        return None, "invalid_json"


def _merge(parts: list[object | None]) -> object | None:
    """Concatenate per-page outputs. Returns None if any page failed to parse (counted as failure)."""
    if any(not isinstance(p, dict) for p in parts):
        return None
    if len(parts) == 1:
        return parts[0]
    out = {"document": {}, "results": [], "notes": [], "inconsistencies": []}
    for p in parts:
        for k, v in (p.get("document") or {}).items():
            if out["document"].get(k) is None:
                out["document"][k] = v
        for key in ("results", "notes", "inconsistencies"):
            if isinstance(p.get(key), list):
                out[key].extend(p[key])
    return out


def _dir_bytes(path: Path) -> int:
    # Count regular file bytes once; shared-library symlinks are not additional payloads.
    return sum(f.stat().st_size for f in path.rglob("*") if not f.is_symlink() and f.is_file())


def _page_skews(artifact: dict) -> list[float | None]:
    """Estimated skew per page (degrees), recorded so that line grouping can be audited afterwards."""
    from . import ocr
    return [round(ocr.page_skew_deg(p), 3) if "tokens" in p else None for p in artifact["pages"]]


def _ocr_model_bytes() -> int | None:
    """Bytes of the ONNX models bundled with the installed OCR engine (None if it is not installed)."""
    import importlib.util
    spec = importlib.util.find_spec("rapidocr")
    if spec is None or not spec.submodule_search_locations:
        return None
    return sum(f.stat().st_size for loc in spec.submodule_search_locations for f in Path(loc).rglob("*.onnx")
               if f.is_file() and not f.is_symlink())


def _process_peak_rss_bytes() -> int | None:
    """Lifetime peak resident memory of THIS process (the runner, where in-process OCR executes)."""
    try:
        import psutil
        info = psutil.Process().memory_info()
        if getattr(info, "peak_wset", None):                      # Windows: peak working set
            return int(info.peak_wset)
        import resource  # POSIX: ru_maxrss (KiB on Linux)
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024
    except Exception:
        return None


def _per_page_seconds(total_seconds: float, n_pages: int) -> float:
    """Return a document timing normalised by real input pages, never LLM requests.

    B-OCR emits one text request for a whole OCR artefact, which may contain more
    than one source page.  Its per-page denominator is therefore the artefact's
    page count rather than the number of llama.cpp requests.
    """
    if isinstance(n_pages, bool) or not isinstance(n_pages, int) or n_pages < 1:
        raise ValueError("n_pages must be a positive integer")
    return total_seconds / n_pages


def _source_page_count(manifest: dict, doc_id: str, artifact_info: dict | None = None) -> int:
    matches = [d for d in manifest["documents"] if d["doc_id"] == doc_id]
    if len(matches) != 1 or not isinstance(matches[0].get("n_pages"), int) or matches[0]["n_pages"] < 1:
        raise ValueError(f"invalid manifest page count for {doc_id}")
    n_pages = matches[0]["n_pages"]
    if artifact_info is not None and artifact_info["n_pages"] != n_pages:
        raise ValueError("OCR artifact page count differs from the dataset manifest")
    return n_pages


def _verify_input_documents(dataset: Path, manifest: dict, pipeline: str,
                            jobs: list[tuple[str, str]]) -> dict:
    """Verify only selected document bytes, never open GT/content/annotations before inference."""
    listed = {f["path"]: f["sha256"] for f in manifest["files"]}
    documents = {d["doc_id"]: d for d in manifest["documents"]}
    checked = {}
    root = (dataset / "docs").resolve()
    for doc_id, rendition in jobs:
        if pipeline in ("A", "B-OCR", "C-ocr-rules"):
            if rendition == "pdf" or not any(
                    rel.startswith(f"docs/{rendition}/{doc_id}_p") for rel in listed):
                raise SystemExit(f"{pipeline} accepts image renditions listed in the dataset manifest only")
            paths = _pages(dataset, doc_id, rendition)
            if any(p.suffix.lower() not in (".png", ".jpg", ".jpeg") for p in paths):
                raise SystemExit("unsupported image format")
            if [int(p.stem.rsplit("_p", 1)[1]) for p in paths] != list(
                    range(1, documents[doc_id]["n_pages"] + 1)):
                raise SystemExit(f"missing or unexpected pages for {doc_id}")
        else:
            if pipeline != "B-textlayer" or rendition != "pdf":
                raise SystemExit(
                    "implemented pipelines: A (png/scan), B-textlayer (pdf), B-OCR/C-ocr-rules (png/scan)"
                )
            paths = [dataset / "docs" / "pdf" / f"{doc_id}.pdf"]
        for p in paths:
            if not p.resolve().is_relative_to(root):
                raise SystemExit(f"document escapes dataset docs: {p.name}")
            rel = p.relative_to(dataset).as_posix()
            if rel not in listed or not p.is_file() or sha256(p) != listed[rel]:
                raise SystemExit(f"document missing, unlisted or modified: {rel}")
            checked[rel] = listed[rel]
    return {"manifest_sha256": sha256(dataset / "manifest.json"), "files": dict(sorted(checked.items()))}


def _build_inputs(
    cfg: dict,
    prompt: str,
    dataset: Path,
    doc_id: str,
    rendition: str,
    run_dir: Path | None = None,
    ocr_engine: object | None = None,
    ocr_artifacts: Path | None = None,
    ocr_source_run: dict | None = None,
) -> tuple[list, list, float, dict | None]:
    """Return request contents, page numbers, preprocessing seconds and optional OCR provenance.

    Preprocessing (file read, base64 encoding, OCR, or text-layer extraction) is timed separately from inference.
    """
    t0 = time.perf_counter()
    if cfg["pipeline"] == "A":
        pages = _pages(dataset, doc_id, rendition)
        contents = [[image_part(p), {"type": "text", "text": prompt}] for p in pages]
        page_numbers = [int(p.stem.rsplit("_p", 1)[1]) for p in pages]
        artifact_info = None
    elif cfg["pipeline"] == "B-OCR":
        if rendition == "pdf":       # any image rendition in the manifest (png, scan, GritWorks lowlight)
            raise SystemExit("B-OCR applies to image renditions, not to the native PDF")
        if run_dir is None:
            raise ValueError("B-OCR requires a run directory for immutable OCR evidence")
        # Keep the optional OCR runtime entirely out of ordinary runner imports.
        from . import ocr

        pages = _pages(dataset, doc_id, rendition)
        reused = ocr_artifacts is not None
        if reused:
            artifact = _load_shared_ocr_artifact(ocr_artifacts, doc_id, rendition, pages, ocr_source_run)
        else:
            artifact = ocr.build_artifact(doc_id, rendition, pages,
                                          engine_factory=(lambda: ocr_engine) if ocr_engine is not None else None)
        artifact_path = run_dir / "ocr" / f"{doc_id}__{rendition}.ocr.json"
        ocr.save_artifact(artifact_path, artifact)       # persist before the LLM request
        text = ocr.layout_text(artifact)
        contents = [[{"type": "text", "text": f"{prompt}\n\nREPORT TEXT:\n{text}"}]]
        page_numbers = [None]
        artifact_info = {"path": artifact_path.relative_to(run_dir).as_posix(), "digest": artifact["digest"],
                         "n_pages": len(artifact["pages"]),
                         "source": "reused" if reused else "generated",
                         "page_input_hashes": {p["source_path"]: p["sha256"] for p in artifact["pages"]},
                         "page_skew_deg": _page_skews(artifact)}
    else:
        if rendition != "pdf":
            raise SystemExit("B-textlayer only applies to the pdf rendition")
        text = _pdf_text(dataset / "docs" / "pdf" / f"{doc_id}.pdf", cfg.get("text_mode", "layout"))
        contents = [[{"type": "text", "text": f"{prompt}\n\nREPORT TEXT:\n{text}"}]]
        page_numbers = [None]
        artifact_info = None
    elapsed = time.perf_counter() - t0
    if cfg["pipeline"] == "B-OCR" and ocr_artifacts is not None:
        # Reuse exact bytes, but retain the original measured OCR cost in end-to-end latency.
        elapsed += artifact["timing"]["total_seconds"]
    return contents, page_numbers, elapsed, artifact_info


def _ocr_source_dir(path: Path) -> Path:
    root = path.expanduser().resolve()
    return root / "ocr" if (root / "ocr").is_dir() else root


def _ocr_source_run(path: Path) -> dict:
    artifact_dir = _ocr_source_dir(path)
    run_file = artifact_dir.parent / "run.json"
    try:
        source_run = json.loads(run_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("--ocr-artifacts must reference a completed B-OCR run or its ocr directory") from exc
    # A source interrupted part-way (server crash) still ends with finished_utc; its missing artefacts become
    # per-job failures in every consumer, so all families keep the same job set and denominators.
    if source_run.get("pipeline") != "B-OCR" or not source_run.get("finished_utc"):
        raise ValueError("shared OCR source is not a finished B-OCR run")
    return source_run


def _ocr_artifact_filename(doc_id: str, rendition: str) -> str:
    return "__blank__.ocr.json" if doc_id == "__blank__" else f"{doc_id}__{rendition}.ocr.json"


def _verify_shared_ocr_source(source: Path, split: str, jobs: list[tuple[str, str]],
                              freeze: dict | None = None, pinned_run_sha256: str | None = None) -> dict:
    if freeze is not None and pinned_run_sha256 is not None:
        run_file = _ocr_source_dir(source).parent / "run.json"
        if not run_file.is_file() or sha256(run_file) != pinned_run_sha256:
            raise ValueError("shared OCR source metadata does not match the frozen run configuration")
    source_run = _ocr_source_run(source)
    if source_run.get("split") != split:
        raise ValueError(f"shared OCR source split {source_run.get('split')!r} does not match {split!r}")
    if (freeze is not None and pinned_run_sha256 is None
            and (source_run.get("freeze") or {}).get("commit") != freeze.get("commit")):
        raise ValueError("shared OCR source was produced under a different freeze commit")
    from .ocr import LINES_VERSION
    if source_run.get("ocr_lines_version", LINES_VERSION) != LINES_VERSION:
        raise ValueError(f"shared OCR source used line grouping {source_run.get('ocr_lines_version')}, "
                         f"this code uses {LINES_VERSION}")
    expected = {f"{doc_id}__{rendition}" for doc_id, rendition in jobs}
    recorded = set(source_run.get("ocr_artifacts") or {})
    ledger = _ocr_source_dir(source).parent / "jobs.json"
    planned = ({f"{j['doc_id']}__{j['rendition']}" for j in json.loads(ledger.read_text(encoding="utf-8"))["jobs"]}
               if ledger.exists() else recorded)
    not_planned = sorted(expected - planned)
    if not_planned:
        raise ValueError(f"shared OCR source is incomplete for this run (jobs it never planned): "
                         f"{', '.join(not_planned[:3])}")
    # Planned by the source but without an artefact (an OCR or infrastructure failure there): the consumer
    # runs and records those jobs as failures instead of refusing the whole run.
    source_run["_unavailable_artifacts"] = sorted((expected | {"__blank__"}) - recorded)
    return source_run


def _load_shared_ocr_artifact(source: Path, doc_id: str, rendition: str, pages: list[Path],
                              source_run: dict | None = None) -> dict:
    """Load an exact precomputed OCR artifact and bind it to the selected source page bytes."""
    from . import ocr

    source_run = source_run or _ocr_source_run(source)
    artifact = ocr.load_artifact(_ocr_source_dir(source) / _ocr_artifact_filename(doc_id, rendition))
    if artifact["doc_id"] != doc_id or artifact["rendition"] != rendition:
        raise ValueError("shared OCR artifact identity does not match the selected job")
    expected = {_relative_doc_label(path): sha256(path) for path in pages}
    observed = {page["source_path"]: page["sha256"] for page in artifact["pages"]}
    if observed != expected:
        raise ValueError("shared OCR artifact input pages do not match the selected document bytes")
    key = "__blank__" if doc_id == "__blank__" else f"{doc_id}__{rendition}"
    recorded = (source_run.get("ocr_artifacts") or {}).get(key)
    if not isinstance(recorded, dict) or recorded.get("digest") != artifact["digest"]:
        raise ValueError("shared OCR artifact digest is not bound to the source run metadata")
    return artifact


def _relative_doc_label(path: Path) -> str:
    parts = path.parts
    index = next((i for i, part in enumerate(parts) if part.casefold() == "docs"), None)
    return Path(*parts[index:]).as_posix() if index is not None else path.name


def _blank_inputs(cfg: dict, prompt: str, run_dir: Path) -> list:
    """Negative control for non-OCR paths; B-OCR must use ``_blank_ocr_inputs``."""
    if cfg["pipeline"] == "A":
        from PIL import Image
        blank = run_dir / "controls" / "blank_p1.png"
        blank.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (1654, 2339), "white").save(blank)
        return [[image_part(blank), {"type": "text", "text": prompt}]]
    if cfg["pipeline"] == "B-textlayer":
        return [[{"type": "text", "text": f"{prompt}\n\nREPORT TEXT:\n--- page 1 ---\n"}]]
    if cfg["pipeline"] == "B-OCR":
        raise ValueError("B-OCR blank control requires _blank_ocr_inputs and a cached OCR engine")
    raise ValueError(f"unsupported pipeline blank control: {cfg['pipeline']}")


def _blank_ocr_inputs(prompt: str, run_dir: Path, ocr_engine: object | None,
                      ocr_artifacts: Path | None = None,
                      ocr_source_run: dict | None = None) -> tuple[list, dict, int]:
    """Create and preserve B-OCR's blank-page evidence before its negative-control request."""
    from PIL import Image

    from . import ocr

    blank = run_dir / "controls" / "blank_p1.png"
    blank.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (1654, 2339), "white").save(blank)
    reused = ocr_artifacts is not None
    if reused:
        artifact = _load_shared_ocr_artifact(ocr_artifacts, "__blank__", "png", [blank], ocr_source_run)
    else:
        artifact = ocr.build_artifact("__blank__", "png", [blank], engine_factory=lambda: ocr_engine)
    artifact_path = run_dir / "ocr" / "__blank__.ocr.json"
    ocr.save_artifact(artifact_path, artifact)
    info = {"path": artifact_path.relative_to(run_dir).as_posix(), "digest": artifact["digest"],
            "n_pages": len(artifact["pages"]),
            "source": "reused" if reused else "generated",
            "page_input_hashes": {p["source_path"]: p["sha256"] for p in artifact["pages"]}}
    token_count = sum(len(page["tokens"]) for page in artifact["pages"])
    contents = [[{"type": "text", "text": f"{prompt}\n\nREPORT TEXT:\n{ocr.layout_text(artifact)}"}]]
    return contents, info, token_count


def _run_rules_pipeline(config_path: Path, cfg: dict, dataset: Path, manifest: dict, split: str,
                        out_root: Path, jobs: list[tuple[str, str]], rends: list[str], freeze: dict | None,
                        input_documents: dict, repeats: int, ocr_artifacts: Path, ocr_source_run: dict) -> Path:
    """Execute pipeline C from a precomputed, byte-identical OCR artifact set."""
    from . import ocr
    from .rules import PARSER_VERSION, parse_artifact

    if cfg.get("parser_version") != PARSER_VERSION:
        raise SystemExit(f"run config parser_version {cfg.get('parser_version')!r} != code {PARSER_VERSION!r}")

    # Official runs reserve their configuration after the pre-checks and before any output is produced.
    reservation = _reserve_official_run(out_root, cfg["id"], freeze["commit"]) if freeze else None
    run_id = f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}_{cfg['id']}_{split}_{uuid.uuid4().hex[:6]}"
    run_dir = out_root / run_id
    (run_dir / "predictions").mkdir(parents=True)
    _update_reservation(reservation, run_id=run_id, status="started")
    _write(run_dir / "jobs.json", {"jobs": [{"doc_id": d, "rendition": r} for d, r in jobs],
                                    "repeats": repeats})
    meta = {
        "run_id": run_id, "kind": "official" if split == "holdout" else "development",
        "official": split == "holdout", "pipeline": cfg["pipeline"], "run_config": cfg,
        "run_config_sha256": sha256(config_path), "model_config": None, "runtime_config": None,
        "runtime_check": None, "runtime_version_output": [], "server_args": [],
        "prompt_file": None, "prompt_sha256": None, "output_schema": cfg["output_schema"],
        "dataset": dataset.as_posix(), "dataset_manifest_sha256": sha256(dataset / "manifest.json"),
        "split": split, "input_documents": input_documents, "renditions": rends, "n_jobs": len(jobs),
        "repeats": repeats, "freeze": freeze, "decoding": None,
        "started_utc": datetime.now(UTC).isoformat(timespec="seconds"), "environment": snapshot(REPO),
        "ocr_source": {"mode": "reused exact artifact set", "path": redact_home(str(ocr_artifacts.resolve())),
                       "unavailable_artifacts": ocr_source_run.get("_unavailable_artifacts", [])},
        "ocr_artifacts": {}, "ocr_lines_version": ocr.LINES_VERSION, "parser_version": PARSER_VERSION,
    }
    measurements: dict = {
        "load_time_s": 0.0,
        "ocr_load_time_s": (ocr_source_run.get("measurements") or {}).get("ocr_load_time_s"),
        "ocr_process_peak_rss_bytes": (ocr_source_run.get("measurements") or {}).get("ocr_process_peak_rss_bytes"),
        "ocr_process_peak_rss_scope": "from the OCR source run (artefacts reused here)",
        "idle_vram_mib_before_load": None,
        "vram_peak_mib_during_load": None, "vram_peak_mib_overall": None, "vram_delta_mib_overall": None,
        "server_rss_peak_bytes": None, "gpu_sampling_error": None,
        "disk": {"model_files_bytes": 0, "runtime_dir_bytes": 0, "model_runtime_bytes": 0,
                 "ocr_model_bytes": _ocr_model_bytes(), "python_env_bytes": _dir_bytes(Path(sys.prefix))},
        "download_bytes": None, "download_scope": "Python OCR/parser packages; package downloads not measured",
        "download_missing_reason": "Python package downloads not measured", "download_total_bytes": None,
        "download_total_missing_reason": "Python package downloads not measured",
    }
    measurements["disk"]["deployment_bytes"] = measurements["disk"]["ocr_model_bytes"]
    measurements["disk"]["scope"] = ("deployment = OCR models (the parser is a few kB of code); python_env_bytes "
                                     "is the harness environment, reported separately")
    _write(run_dir / "run.json", meta)
    done: set[tuple[str, str]] = set()
    sampler = TreeRssSampler([os.getpid()])
    try:
        sampler.start()
        for index, (doc_id, rendition) in enumerate(jobs, start=1):
            artifact_info = None
            try:
                started = time.perf_counter()
                source_pages = _pages(dataset, doc_id, rendition)
                artifact = _load_shared_ocr_artifact(
                    ocr_artifacts, doc_id, rendition, source_pages, ocr_source_run)
                artifact_path = run_dir / "ocr" / f"{doc_id}__{rendition}.ocr.json"
                ocr.save_artifact(artifact_path, artifact)
                reuse_s = time.perf_counter() - started
                artifact_info = {
                    "path": artifact_path.relative_to(run_dir).as_posix(), "digest": artifact["digest"],
                    "n_pages": len(artifact["pages"]), "source": "reused",
                    "page_input_hashes": {p["source_path"]: p["sha256"] for p in artifact["pages"]},
                    "page_skew_deg": _page_skews(artifact),
                }
                meta["ocr_artifacts"][f"{doc_id}__{rendition}"] = artifact_info
                _write(run_dir / "run.json", meta)
                attempts = []
                for attempt in range(repeats):
                    parse_started = time.perf_counter()
                    output = parse_artifact(artifact)
                    structure_s = time.perf_counter() - parse_started
                    raw_output = json.dumps(output, ensure_ascii=False, separators=(",", ":"))
                    response = {"status": "ok", "raw_output": raw_output, "wall_s": structure_s,
                                "phase": "first_request_after_load" if index == 1 and attempt == 0 else "subsequent",
                                "t0": parse_started, "t1": time.perf_counter(), "vram_peak_mib": None,
                                "rss_peak_bytes": None, "usage": None}
                    _write(run_dir / "responses" / f"{doc_id}__{rendition}__a{attempt + 1}_p1.json", response)
                    attempts.append({"output": output, "raw_output": raw_output, "response": response,
                                     "structure_s": structure_s})
                first = attempts[0]
                n_pages = _source_page_count(manifest, doc_id, artifact_info)
                preprocess_s = artifact["timing"]["total_seconds"] + reuse_s
                e2e = preprocess_s + first["structure_s"]
                pred = {"doc_id": doc_id, "rendition": rendition, "status": "ok",
                        "raw_output": first["raw_output"], "output": first["output"], "row_pages": None,
                        "pages": [first["response"]], "n_pages": n_pages, "ocr_artifact": artifact_info,
                        "timing": {"preprocess_s": preprocess_s, "artifact_reuse_s": reuse_s,
                                   "inference_s": first["structure_s"], "structure_s": first["structure_s"],
                                   "end_to_end_s": e2e,
                                   "end_to_end_s_per_page": _per_page_seconds(e2e, n_pages),
                                   "first_request_after_load": index == 1,
                                   "warm_repeats_inference_s": [a["structure_s"] for a in attempts[1:]]},
                        "repeats_outputs_identical": all(a["raw_output"] == first["raw_output"]
                                                         for a in attempts[1:]) if repeats > 1 else None,
                        "wall_s": e2e}
            except SystemExit:
                raise
            except Exception as exc:
                pred = {"doc_id": doc_id, "rendition": rendition, "status": "error", "error": repr(exc),
                        "raw_output": None, "output": None}
                if artifact_info is not None:
                    pred["ocr_artifact"] = artifact_info
            _write(run_dir / "predictions" / f"{doc_id}__{rendition}.json", pred)
            done.add((doc_id, rendition))
            count = len(pred["output"].get("results") or []) if isinstance(pred.get("output"), dict) else None
            print(f"[{index}/{len(jobs)}] {doc_id} {rendition}: {pred['status']}, "
                  f"{pred.get('wall_s', 0):.1f}s, results={count}", flush=True)

        if "__blank__" in ocr_source_run.get("_unavailable_artifacts", []):
            # The source has no blank OCR: record the control as failed instead of aborting finished jobs.
            raise _BlankUnavailable()
        blank = run_dir / "controls" / "blank_p1.png"
        blank.parent.mkdir(parents=True, exist_ok=True)
        from PIL import Image
        Image.new("RGB", (1654, 2339), "white").save(blank)
        blank_artifact = _load_shared_ocr_artifact(
            ocr_artifacts, "__blank__", "png", [blank], ocr_source_run)
        blank_path = run_dir / "ocr" / "__blank__.ocr.json"
        ocr.save_artifact(blank_path, blank_artifact)
        blank_info = {"path": blank_path.relative_to(run_dir).as_posix(), "digest": blank_artifact["digest"],
                      "n_pages": len(blank_artifact["pages"]), "source": "reused",
                      "page_input_hashes": {p["source_path"]: p["sha256"] for p in blank_artifact["pages"]}}
        meta["ocr_artifacts"]["__blank__"] = blank_info
        blank_output = parse_artifact(blank_artifact)
        blank_raw = json.dumps(blank_output, ensure_ascii=False, separators=(",", ":"))
        _write(run_dir / "responses" / "__blank____png__a1_p1.json",
               {"status": "ok", "raw_output": blank_raw, "wall_s": 0.0, "phase": "subsequent"})
        measurements["blank_control"] = {
            "status": "ok", "n_results": len(blank_output["results"]),
            "n_document_fields_fabricated": sum(v is not None for v in blank_output["document"].values()),
            "raw_output": blank_raw,
            "ocr_token_count": sum(len(page["tokens"]) for page in blank_artifact["pages"]),
            "ocr_artifact_digest": blank_artifact["digest"],
        }
    except _BlankUnavailable:
        measurements["blank_control"] = {"status": "error", "error": "blank OCR artefact unavailable in the source run"}
    except BaseException as exc:
        measurements["failure"] = repr(exc)
        for doc_id, rendition in jobs:
            if (doc_id, rendition) not in done:
                _write(run_dir / "predictions" / f"{doc_id}__{rendition}.json",
                       {"doc_id": doc_id, "rendition": rendition, "status": "not_run", "error": repr(exc),
                        "raw_output": None, "output": None})
        _abort_reservation(reservation)
        raise
    finally:
        sampler.stop()
        measurements["pipeline_rss_peak_bytes"] = max((v for _, v in sampler.samples), default=None)
        measurements["pipeline_rss_scope"] = "sum of process-tree RSS, includes artifact loading and parsing"
        meta |= {"measurements": measurements, "finished_utc": datetime.now(UTC).isoformat(timespec="seconds")}
        _write(run_dir / "run.json", meta)
        try:
            score_run(run_dir, dataset)
        except BaseException as scoring_error:
            measurements["scoring_failure"] = repr(scoring_error)
            _write(run_dir / "run.json", meta)
            if "failure" not in measurements:
                _abort_reservation(reservation)
                raise
    _update_reservation(reservation, status="completed")
    aggregate = json.loads((run_dir / "scores" / "aggregate.json").read_text(encoding="utf-8"))
    overall = aggregate["strict_end_to_end"]["overall"]
    print(json.dumps({key: overall[key] for key in (
        "n_documents", "n_status_ok", "n_schema_valid", "n_gt_records", "n_record_correct", "critical", "anomalies"
    )}, indent=1))
    print(f"blank control: {measurements.get('blank_control')}")
    print(f"run dir: {run_dir}")
    return run_dir


def run(config_path: Path, dataset: Path, split: str, out_root: Path, docs: list[str] | None,
        renditions: list[str] | None, allow_holdout: bool, limit: int | None, repeats: int = 1,
        runtime_config: str | None = None, ocr_artifacts: Path | None = None) -> Path:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    if repeats < 1 or (limit is not None and limit < 1):
        raise SystemExit("--repeats and --limit must be positive")
    manifest = json.loads((dataset / "manifest.json").read_text(encoding="utf-8"))
    freeze = None
    if split == "holdout":
        if not allow_holdout:
            raise SystemExit("refusing to run on holdout without --allow-holdout (see PROTOCOL section 5)")
        if docs or limit or renditions or repeats != 1:
            raise SystemExit("holdout runs are complete runs only: --docs, --limit, --renditions and --repeats "
                             "are not allowed (see PROTOCOL section 5)")
        plan_path = REPO / cfg.get("official_plan", OFFICIAL_PLAN)   # an extension batch names its own plan
        defining = [config_path, dataset / "manifest.json", plan_path]
        if cfg["pipeline"] != "C-ocr-rules":
            defining += [Path(cfg["prompt"]), Path(cfg["model_config"]), Path(runtime_config or cfg["runtime_config"])]
            if cfg.get("grammar"):
                defining.append(Path(cfg["grammar"]))
        freeze = _freeze_check(defining)
        freeze["official_plan"] = _official_plan(plan_path, cfg["id"])
        freeze["scoring"] = _frozen_scoring(cfg["output_schema"])
        official_root = REPO / "experiments" / "EXP-001" / "runs" / "official"
        if out_root.resolve() != official_root.resolve():
            raise SystemExit(f"holdout runs write only to {official_root.relative_to(REPO).as_posix()} "
                             "(one place, so that every attempt is visible)")
        _refuse_second_official_run(out_root, cfg["id"], freeze["commit"])        # fail fast; the lock is below
    selected = [d for d in manifest["documents"] if d["split"] == split and (not docs or d["doc_id"] in docs)]
    if docs and len(selected) != len(set(docs)):
        raise SystemExit(f"some requested documents are not in split {split}")
    rends = renditions or cfg["renditions"]
    jobs = [(d["doc_id"], r) for d in selected for r in rends]
    if limit:
        jobs = jobs[:limit]
    if not jobs:
        raise SystemExit("nothing to run")

    input_documents = _verify_input_documents(dataset, manifest, cfg["pipeline"], jobs)
    pinned_ocr = cfg.get("shared_ocr_run_sha256")
    if freeze is not None and pinned_ocr is not None and ocr_artifacts is None:
        raise SystemExit("this frozen configuration requires its pinned --ocr-artifacts source")
    shared_ocr_run = (_verify_shared_ocr_source(ocr_artifacts, split, jobs, freeze, pinned_ocr)
                      if ocr_artifacts is not None else None)

    if cfg["pipeline"] == "C-ocr-rules":
        if ocr_artifacts is None:
            raise SystemExit("C-ocr-rules requires --ocr-artifacts from a completed B-OCR run")
        if runtime_config is not None:
            raise SystemExit("C-ocr-rules does not use --runtime-config")
        return _run_rules_pipeline(config_path, cfg, dataset, manifest, split, out_root, jobs, rends, freeze,
                                   input_documents, repeats, ocr_artifacts, shared_ocr_run)
    if cfg["pipeline"] not in ("A", "B-textlayer", "B-OCR"):
        raise SystemExit(f"unsupported pipeline: {cfg['pipeline']}")

    mcfg = json.loads(Path(cfg["model_config"]).read_text(encoding="utf-8"))
    rcfg = json.loads(Path(runtime_config or cfg["runtime_config"]).read_text(encoding="utf-8"))

    engine = rcfg.get("runtime_engine", "llama.cpp")
    if engine not in ("llama.cpp", "strata"):
        raise SystemExit(f"unsupported runtime engine: {engine}")
    structured = cfg.get("structured_output", "json_schema_constrained")
    if structured not in STRUCTURED_OUTPUT_MODES:
        raise SystemExit(f"unsupported structured_output: {structured!r} (one of {sorted(STRUCTURED_OUTPUT_MODES)})")
    if engine == "strata" and structured in CONSTRAINED_MODES:
        raise SystemExit("Strata cannot constrain decoding to a JSON schema; use structured_output "
                         "'schema_in_prompt' or 'runtime_json_schema' and declare it")
    if engine != "strata" and structured == "runtime_json_schema":
        raise SystemExit("runtime_json_schema is Strata's JSON mode; on llama.cpp use json_schema_constrained "
                         "or gbnf_constrained")
    if (structured == "gbnf_constrained") != bool(cfg.get("grammar")):
        raise SystemExit("a run config names a grammar file if and only if structured_output is 'gbnf_constrained'")
    grammar_path = Path(cfg["grammar"]) if cfg.get("grammar") else None
    grammar = grammar_path.read_text(encoding="utf-8") if grammar_path else None
    request_cfg = mcfg.get("request") or {}
    prefill = request_cfg.get("assistant_prefill")
    if prefill is not None and not isinstance(prefill, str):
        raise SystemExit("model config request.assistant_prefill must be a string")
    extra_body = request_cfg.get("extra_body") or None

    strata_cfg = mcfg.get("strata") or {}
    if cfg["pipeline"] == "A" and (mcfg.get("vision") is False
                                   or (engine == "strata" and (strata_cfg.get("vision", "off") == "off"
                                                               or not strata_cfg.get("vision_reader")))):
        raise SystemExit(f"{mcfg['id']} has no picture reader; pipeline A is not available for it "
                         "(on Strata it needs Strata's picture reader, with vision on)")
    strata_path = mcfg["weights"].get("strata_path")
    weights = strata_root(rcfg) / strata_path if engine == "strata" and strata_path else model_path(mcfg, "weights")
    mmproj = vision_reader = None
    if cfg["pipeline"] == "A":
        if engine == "llama.cpp":
            mmproj = model_path(mcfg, "mmproj")
        else:
            vision_reader = strata_root(rcfg) / strata_cfg["vision_reader"]["path"]
    extra_files = [(strata_root(rcfg) / f["path"], f["sha256"]) for f in strata_cfg.get("extra_files", [])]
    used_model_files = [p for p in (weights, mmproj, vision_reader, *(p for p, _ in extra_files)) if p is not None]
    for p, digest in ((weights, mcfg["weights"]["sha256"]),
                      (mmproj, (mcfg.get("mmproj") or {}).get("sha256")),
                      (vision_reader, (strata_cfg.get("vision_reader") or {}).get("sha256")), *extra_files):
        if p is not None:
            if not p.exists():
                raise SystemExit(f"missing {p}; run: uv run omai fetch-model --config {cfg['model_config']}")
            if sha256(p) != digest:
                raise SystemExit(f"sha256 mismatch for {p}")
    if engine == "llama.cpp":
        rdir = runtime_dir(rcfg)
        runtime_check = verify_runtime(rdir)      # raises if any runtime file differs from its manifest
        exe = server_executable(rdir)
        runtime_dirs = [rdir]
    else:
        root = strata_root(rcfg)
        runtime_check = verify_strata_runtime(rcfg)   # raises if the launcher or any engine file differs
        if not (mcfg.get("strata") or {}).get("pack"):
            raise SystemExit("the Strata model config must name its pack (strata.pack)")
        strata_pack = pack_digest(root, mcfg["strata"]["pack"])
        exe = None
        runtime_dirs = [root / rcfg["terminal"]["dir"], root / rcfg["engine_component"]["dir"]]

    schema = load_schema(cfg["output_schema"])
    directive = (SCHEMA_DIRECTIVE + json.dumps(schema, ensure_ascii=False, separators=(",", ":"))
                 if structured == "schema_in_prompt" else None)
    prompt = Path(cfg["prompt"]).read_text(encoding="utf-8")
    if cfg["pipeline"] in ("B-textlayer", "B-OCR"):
        if TEXT_PROMPT_SWAP[0] not in prompt:
            raise SystemExit("text pipeline prompt is missing the expected image-input instruction")
        prompt = prompt.replace(*TEXT_PROMPT_SWAP)
    # Official runs reserve their configuration after the pre-checks and before the server starts.
    reservation = _reserve_official_run(out_root, cfg["id"], freeze["commit"]) if freeze else None
    run_id = f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}_{cfg['id']}_{split}_{uuid.uuid4().hex[:6]}"
    run_dir = out_root / run_id
    (run_dir / "predictions").mkdir(parents=True)
    _update_reservation(reservation, run_id=run_id, status="started")
    _write(run_dir / "jobs.json", {"jobs": [{"doc_id": d, "rendition": r} for d, r in jobs], "repeats": repeats})
    if engine == "llama.cpp":
        scfg = ServerConfig(executable=exe, model=weights, mmproj=mmproj, ctx_size=mcfg["server"]["ctx_size"],
                            gpu_layers=mcfg["server"]["gpu_layers"], extra_args=list(mcfg["server"]["extra_args"]))
        server_args = scfg.args(0)[1:]
        version_cmd, version_cwd = [str(exe), "--version"], exe.parent
    else:
        st = mcfg["strata"]
        scfg = StrataConfig(root=root, terminal_dir=rcfg["terminal"]["dir"], model=weights, family=st["family"],
                            preset=f"omai-{cfg['id']}", ctx_size=st["ctx_size"], kv=st["kv"],
                            vision=st["vision"] if cfg["pipeline"] == "A" else "off",
                            settings=list(st.get("settings", [])), model_name=st.get("model_name"),
                            extra_launch_args=list(st.get("launch_args", [])))
        server_args = scfg.launch_args(0)[2:]
        version_cmd, version_cwd = [str(scfg.python), str(scfg.script), "--version"], scfg.script.parent
    json_validator = None
    if engine == "strata" and structured == "runtime_json_schema":
        try:
            probe = subprocess.run([str(scfg.python), "-c", "import jsonschema"], capture_output=True, timeout=60,
                                   cwd=str(scfg.script.parent), env={**os.environ, "PYTHONUTF8": "1"})
            json_validator = "jsonschema" if probe.returncode == 0 else "object_only"
        except (OSError, subprocess.TimeoutExpired):
            json_validator = "unknown"

    dec = cfg["decoding"]
    try:
        out = subprocess.run(version_cmd, capture_output=True, text=True, timeout=60, cwd=str(version_cwd),
                             env={**os.environ, "PYTHONUTF8": "1"})
        version = (out.stderr.strip() or out.stdout.strip()).splitlines()
    except (OSError, subprocess.TimeoutExpired) as e:
        version = [repr(e)]
    meta = {
        "run_id": run_id, "kind": "official" if split == "holdout" else "development",
        "official": split == "holdout", "pipeline": cfg["pipeline"], "run_config": cfg,
        "run_config_sha256": sha256(config_path), "model_config": mcfg, "runtime_config": rcfg,
        "runtime_engine": engine, "runtime_check": runtime_check, "runtime_version_output": version,
        "server_args": server_args, "prompt_file": cfg["prompt"],
        "prompt_sha256": sha256(Path(cfg["prompt"])),
        "output_schema": cfg["output_schema"], "dataset": dataset.as_posix(),
        "dataset_manifest_sha256": sha256(dataset / "manifest.json"), "split": split,
        "input_documents": input_documents,
        "renditions": rends, "n_jobs": len(jobs), "repeats": repeats, "freeze": freeze,
        "decoding": {"temperature": 0, "top_k": 1, **dec,
                     "json_schema_constrained": structured in CONSTRAINED_MODES,
                     "structured_output": structured,
                     "runtime_output_extraction": structured == "runtime_json_schema",
                     "runtime_json_validator": json_validator,
                     "grammar_file": grammar_path.as_posix() if grammar_path else None,
                     "grammar_sha256": sha256(grammar_path) if grammar_path else None,
                     "schema_directive_sha256": (hashlib.sha256(directive.encode("utf-8")).hexdigest()
                                                 if directive else None),
                     "assistant_prefill": prefill, "request_extra_body": extra_body},
        "started_utc": datetime.now(UTC).isoformat(timespec="seconds"), "environment": snapshot(REPO),
    }
    if engine == "strata":
        if isinstance(meta["runtime_check"], dict):
            meta["runtime_check"]["strata_pack"] = strata_pack
        else:
            meta["strata_pack"] = strata_pack
        shared = scfg.root / "launch" / f"{scfg.preset.lower()}.shared-settings.json"
        try:
            shared_settings = json.loads(shared.read_text(encoding="utf-8")) if shared.exists() else None
        except (OSError, ValueError) as e:
            shared_settings = {"unreadable": repr(e)}
        meta["runtime_properties"] = {"shared_settings": shared_settings}
    if cfg["pipeline"] == "B-OCR":
        from .ocr import LINES_VERSION

        meta["ocr_artifacts"] = {}
        meta["ocr_lines_version"] = LINES_VERSION
        meta["ocr_source"] = {"mode": "reused exact artifact set", "path": redact_home(str(ocr_artifacts.resolve())),
                              "unavailable_artifacts": shared_ocr_run.get("_unavailable_artifacts", [])} \
            if ocr_artifacts is not None else {"mode": "generated in this run"}
    _write(run_dir / "run.json", meta)

    gpu = GpuSampler()
    idle = max((v for _, v in gpu.samples), default=None)
    t_start = time.perf_counter()
    measurements: dict = {
        "idle_vram_mib_before_load": idle,
        "disk": {"model_files_bytes": sum(p.stat().st_size for p in used_model_files),
                 "runtime_dir_bytes": sum(_dir_bytes(d) for d in runtime_dirs)},
    }
    if cfg["pipeline"] == "B-OCR" and ocr_artifacts is not None:
        src_m = shared_ocr_run.get("measurements") or {}
        measurements["ocr_load_time_s"] = src_m.get("ocr_load_time_s")
        # OCR memory is not re-measured when artefacts are reused: carried over from the source run, labelled.
        measurements["ocr_process_peak_rss_bytes"] = src_m.get("ocr_process_peak_rss_bytes")
        measurements["ocr_process_peak_rss_scope"] = "from the OCR source run (artefacts reused here)"
    measurements["disk"]["model_runtime_bytes"] = sum(measurements["disk"].values())
    # Deployment = what the pipeline itself needs (models + runtime, + OCR models for B-OCR). The Python
    # environment depends on what happens to be installed, so it is reported separately and never added.
    measurements["disk"]["ocr_model_bytes"] = _ocr_model_bytes() if cfg["pipeline"] == "B-OCR" else 0
    measurements["disk"]["python_env_bytes"] = _dir_bytes(Path(sys.prefix))
    measurements["disk"]["deployment_bytes"] = (measurements["disk"]["model_runtime_bytes"]
                                               + (measurements["disk"]["ocr_model_bytes"] or 0))
    measurements["disk"]["scope"] = ("deployment = used model files + runtime directory (+ OCR models for B-OCR); "
                                     "python_env_bytes is the harness environment, reported separately")
    assets = rcfg.get("assets", [])
    sizes_known = bool(assets) and all(isinstance(a.get("bytes"), int) and a["bytes"] >= 0 for a in assets)
    measurements["download_bytes"] = (measurements["disk"]["model_files_bytes"] + sum(a["bytes"] for a in assets)
                                      if sizes_known else None)
    measurements["download_scope"] = "used model files + runtime archives; excludes Python packages"
    measurements["download_missing_reason"] = None if sizes_known else (
        "Strata is installed by its own installer; its download size is not recorded" if engine == "strata"
        else "runtime archive sizes not fully recorded")
    measurements["download_total_bytes"] = None
    measurements["download_total_missing_reason"] = "Python package downloads not measured"
    n_req = 0
    done: set[tuple[str, str]] = set()

    def request(srv, content):
        nonlocal n_req
        res = srv.chat(build_messages(content, directive, prefill),
                       json_schema=schema if structured in ("json_schema_constrained", "runtime_json_schema") else None,
                       max_tokens=dec["max_tokens"], seed=dec["seed"], timeout_s=dec.get("timeout_s", 900),
                       extra_body=extra_body, grammar=grammar)
        res["vram_peak_mib"] = gpu.peak_between(res["t0"], res["t1"])
        res["rss_peak_bytes"] = srv.rss.peak_between(res["t0"], res["t1"]) if srv.rss else None
        res["phase"] = "first_request_after_load" if n_req == 0 else "subsequent"
        n_req += 1
        return res

    pipeline_rss = TreeRssSampler([os.getpid()])
    srv = (LlamaServer(scfg, run_dir / "llama-server.log", gpu) if engine == "llama.cpp"
           else StrataServer(scfg, run_dir / "strata-launch.log", gpu))
    try:
        gpu.start()
        deadline = time.perf_counter() + 10
        while len(gpu.samples) < 3 and time.perf_counter() < deadline and not gpu.error:
            time.sleep(0.2)
        idle = max((v for _, v in gpu.samples), default=None)
        measurements["idle_vram_mib_before_load"] = idle
        pipeline_rss.start()       # root descendants include llama-server as soon as it starts
        t_start = time.perf_counter()
        with srv:
            if engine == "strata" and srv.t_start is not None:
                t_start = srv.t_start        # the successful launch attempt only, not failed attempts and waits
            measurements |= {"load_time_s": srv.load_time_s,
                             "vram_peak_mib_during_load": gpu.peak_between(t_start, time.perf_counter())}
            if engine == "strata":
                measurements["strata_time_to_validated_ready_s"] = srv.time_to_ready_s
                derived = srv.derived_run_config or {}
                meta["runtime_properties"] = (meta.get("runtime_properties") or {}) | {
                    "status": srv.status, "engine_args": derived.get("args"),
                    "engine_env": derived.get("env"), "model_name": derived.get("model_name"),
                    "arch": derived.get("arch"), "engine_pid_found": srv.engine_pid is not None,
                    "launch_attempts": srv.launch_attempts}
                _write(run_dir / "run.json", meta)
            ocr_engine = None
            if cfg["pipeline"] == "B-OCR" and ocr_artifacts is None:
                from . import ocr

                ocr_started = time.perf_counter()
                try:
                    ocr_engine = ocr.create_engine()
                finally:
                    measurements["ocr_load_time_s"] = time.perf_counter() - ocr_started
            for i, (doc_id, rendition) in enumerate(jobs, start=1):
                if not srv.alive():
                    raise RuntimeError(srv.exit_description())
                artifact_info = None
                try:
                    contents, page_numbers, prep_s, artifact_info = _build_inputs(
                        cfg, prompt, dataset, doc_id, rendition, run_dir, ocr_engine, ocr_artifacts,
                        shared_ocr_run)
                    if artifact_info is not None:
                        meta["ocr_artifacts"][f"{doc_id}__{rendition}"] = artifact_info
                        _write(run_dir / "run.json", meta)
                    attempts = []
                    for attempt in range(repeats):    # repeats run in the SAME server session (warm)
                        t0 = time.perf_counter()
                        pages = []
                        for page, content in enumerate(contents, start=1):
                            response = request(srv, content)
                            # Persist each response immediately, including warm repeats, before parsing/merging.
                            _write(run_dir / "responses" / f"{doc_id}__{rendition}__a{attempt + 1}_p{page}.json",
                                   response)
                            pages.append(response)
                        attempts.append({"pages": pages, "inference_s": time.perf_counter() - t0})
                    pages = attempts[0]["pages"]       # the first attempt is the one that is scored
                    parsed = [_parse(p["raw_output"]) for p in pages]
                    statuses = [p["status"] if p["status"] != "ok" else (err or "ok")
                                for p, (_, err) in zip(pages, parsed, strict=True)]
                    status = next((s for s in statuses if s != "ok"), "ok")
                    output = _merge([o for o, _ in parsed]) if status == "ok" else None
                    row_pages = None
                    if output is not None and cfg["pipeline"] == "A":
                        row_pages = [n for (o, _), n in zip(parsed, page_numbers, strict=True)
                                     for _ in (o.get("results") or [])]
                    n_responses = len(pages)
                    # One text request may contain every page of a native PDF or OCR artifact.
                    # Use the manifest's source-page count, never the number of LLM requests.
                    n_pages = _source_page_count(manifest, doc_id, artifact_info)
                    e2e = prep_s + attempts[0]["inference_s"]
                    pred = {"doc_id": doc_id, "rendition": rendition, "status": status,
                            "raw_output": pages[0]["raw_output"] if n_responses == 1 else None,
                            "output": output, "row_pages": row_pages, "pages": pages, "n_pages": n_pages,
                            "timing": {"preprocess_s": prep_s, "inference_s": attempts[0]["inference_s"],
                                       "end_to_end_s": e2e,
                                       "end_to_end_s_per_page": _per_page_seconds(e2e, n_pages),
                                       "first_request_after_load": pages[0]["phase"] == "first_request_after_load",
                                       "warm_repeats_inference_s": [a["inference_s"] for a in attempts[1:]]},
                            "repeats_outputs_identical": all(
                                [p["raw_output"] for p in a["pages"]] == [p["raw_output"] for p in pages]
                                for a in attempts[1:]) if repeats > 1 else None,
                            "wall_s": e2e}
                    if artifact_info is not None:
                        pred["ocr_artifact"] = artifact_info
                    if cfg["pipeline"] in ("B-textlayer", "B-OCR"):     # the exact text the model received
                        pred["input_text_sha256"] = hashlib.sha256(
                            contents[0][0]["text"].encode("utf-8")).hexdigest()
                except SystemExit:
                    raise
                except Exception as e:  # a failing job is a result, never dropped
                    pred = {"doc_id": doc_id, "rendition": rendition, "status": "error", "error": repr(e),
                            "raw_output": None, "output": None}
                    if artifact_info is not None:
                        pred["ocr_artifact"] = artifact_info
                _write(run_dir / "predictions" / f"{doc_id}__{rendition}.json", pred)
                done.add((doc_id, rendition))
                n = len(pred["output"].get("results") or []) if isinstance(pred.get("output"), dict) else None
                print(f"[{i}/{len(jobs)}] {doc_id} {rendition}: {pred['status']}, "
                      f"{pred.get('wall_s', 0):.1f}s, results={n}", flush=True)
            # Negative control, inside the same session and after all jobs.
            blank_ocr_info, blank_ocr_tokens = None, None
            if cfg["pipeline"] == "B-OCR" and ocr_artifacts is not None \
                    and "__blank__" in shared_ocr_run.get("_unavailable_artifacts", []):
                measurements["blank_control"] = {"status": "error",
                                                 "error": "blank OCR artefact unavailable in the source run"}
            elif cfg["pipeline"] == "B-OCR":
                blank_contents, blank_ocr_info, blank_ocr_tokens = _blank_ocr_inputs(
                    prompt, run_dir, ocr_engine, ocr_artifacts, shared_ocr_run)
                meta["ocr_artifacts"]["__blank__"] = blank_ocr_info
                _write(run_dir / "run.json", meta)
                if ocr_artifacts is None:
                    # OCR ran inside the runner process; llama-server is a separate process (server_rss).
                    measurements["ocr_process_peak_rss_bytes"] = _process_peak_rss_bytes()
                    measurements["ocr_process_peak_rss_scope"] = "runner process lifetime peak (Python + OCR)"
            else:
                blank_contents = _blank_inputs(cfg, prompt, run_dir)
            if "blank_control" not in measurements:
                ctrl = request(srv, blank_contents[0])
                ctrl_out, ctrl_err = _parse(ctrl["raw_output"])
                measurements["blank_control"] = {
                    "status": ctrl["status"] if ctrl["status"] != "ok" else (ctrl_err or "ok"),
                    "n_results": len(ctrl_out.get("results") or []) if isinstance(ctrl_out, dict) else None,
                    "n_document_fields_fabricated": sum(
                        v is not None for v in (ctrl_out.get("document") or {}).values())
                    if isinstance(ctrl_out, dict) else None,
                    "raw_output": ctrl["raw_output"]}
            if blank_ocr_info is not None:
                measurements["blank_control"] |= {"ocr_token_count": blank_ocr_tokens,
                                                  "ocr_artifact_digest": blank_ocr_info["digest"]}
    except BaseException as e:  # includes interruption: preserve ledger outcomes, then re-raise
        measurements["failure"] = repr(e)
        if engine == "strata" and getattr(srv, "launch_attempts", None):
            meta["runtime_properties"] = (meta.get("runtime_properties") or {}) | {
                "launch_attempts": srv.launch_attempts}      # run.json is written in the finally block below
        for doc_id, rendition in jobs:
            if (doc_id, rendition) not in done:
                _write(run_dir / "predictions" / f"{doc_id}__{rendition}.json",
                       {"doc_id": doc_id, "rendition": rendition, "status": "not_run", "error": repr(e),
                        "raw_output": None, "output": None})
        _abort_reservation(reservation)
        raise
    finally:
        pipeline_rss.stop()
        gpu.stop()
        measurements["server_rss_peak_bytes"] = max((v for _, v in srv.rss.samples), default=None) if srv.rss else None
        measurements["pipeline_rss_peak_bytes"] = max((v for _, v in pipeline_rss.samples), default=None)
        measurements["pipeline_rss_scope"] = "sum of process-tree RSS, includes load; shared pages may be counted twice"
        measurements["gpu_sampling_error"] = gpu.error
        measurements["vram_peak_mib_overall"] = max((v for _, v in gpu.samples), default=None)
        if measurements["vram_peak_mib_overall"] is not None and idle is not None:
            measurements["vram_delta_mib_overall"] = measurements["vram_peak_mib_overall"] - idle
        meta |= {"measurements": measurements, "finished_utc": datetime.now(UTC).isoformat(timespec="seconds")}
        _write(run_dir / "run.json", meta)
        for log in sorted(run_dir.glob("*.log")):
            log.write_text(redact_home(log.read_text(encoding="utf-8", errors="replace")), encoding="utf-8",
                           newline="\n")
        try:
            score_run(run_dir, dataset)
        except BaseException as scoring_error:
            measurements["scoring_failure"] = repr(scoring_error)
            _write(run_dir / "run.json", meta)
            if "failure" not in measurements:
                _abort_reservation(reservation)
                raise
    _update_reservation(reservation, status="completed")
    agg = json.loads((run_dir / "scores" / "aggregate.json").read_text(encoding="utf-8"))["strict_end_to_end"]
    o = agg["overall"]
    print(json.dumps({k: o[k] for k in ("n_documents", "n_status_ok", "n_schema_valid", "n_gt_records",
                                        "n_record_correct", "critical", "anomalies")}, indent=1))
    print(f"blank control: {measurements.get('blank_control')}")
    print(f"run dir: {run_dir}")
    return run_dir


def register(sub) -> None:
    p = sub.add_parser("run", help="run a pipeline configuration on a dataset split (then score it)")
    p.add_argument("--config", required=True, help="experiments/EXP-001/configs/runs/<id>.json")
    p.add_argument("--dataset", default="datasets/labsynth/v1")
    p.add_argument("--split", default="dev", choices=["dev", "holdout", "external"])
    p.add_argument("--out", default=None,
                   help="parent directory (default experiments/EXP-001/runs/{dev,official,external})")
    p.add_argument("--docs", default=None, help="comma-separated doc ids (default: whole split)")
    p.add_argument("--renditions", default=None, help="comma-separated, default from the run config")
    p.add_argument("--limit", type=int, default=None, help="run only the first N (doc, rendition) jobs")
    p.add_argument("--repeats", type=int, default=1,
                   help="executions of each job in the same server session (latency study); first is scored")
    p.add_argument("--runtime-config", default=None,
                   help="override the run config's runtime (e.g. the Linux CUDA config)")
    p.add_argument("--ocr-artifacts", default=None,
                   help="completed B-OCR run or its ocr/ directory; reuse exact verified artifacts")
    p.add_argument("--allow-holdout", action="store_true")
    p.set_defaults(func=lambda a: run(Path(a.config), Path(a.dataset).expanduser(), a.split,
                                      Path(a.out or f"experiments/EXP-001/runs/{OUT_BY_SPLIT[a.split]}"),
                                      a.docs.split(",") if a.docs else None,
                                      a.renditions.split(",") if a.renditions else None,
                                      a.allow_holdout, a.limit, a.repeats, a.runtime_config,
                                      Path(a.ocr_artifacts) if a.ocr_artifacts else None) and 0)
