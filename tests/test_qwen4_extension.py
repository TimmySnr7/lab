"""Qwen4-35B-A3B (Strata Compact build) extension: model name launch, extra files, text-only model."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from omai.runner import REPO, _official_plan, run
from omai.runtime.strata import StrataConfig, verify_strata_runtime

CFG = REPO / "experiments" / "EXP-001" / "configs"
QWEN = CFG / "qwen4"
DATASET = REPO / "datasets" / "labsynth" / "v1"
B_CONFIG = QWEN / "B-textlayer-qwen4-35b-a3b-compact-strata.json"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _dev_doc() -> str:
    return next(d["doc_id"] for d in _load(DATASET / "manifest.json")["documents"] if d["split"] == "dev")


def test_qwen4_launch_uses_the_model_name_and_declared_flags():
    mcfg = _load(CFG / "models" / "qwen4-35b-a3b-compact-strata.json")
    st = mcfg["strata"]
    cfg = StrataConfig(root=Path("S"), terminal_dir="terminal/0.1.77", model=Path("m.strata"), family=st["family"],
                       preset="omai-x", ctx_size=st["ctx_size"], kv=st["kv"], vision=st["vision"],
                       settings=list(st["settings"]), model_name=st["model_name"],
                       extra_launch_args=list(st["launch_args"]))
    args = cfg.launch_args(8123)
    joined = " ".join(args)
    assert args[args.index("--model") + 1] == "Compact" and "--model-path" not in args
    for part in ("--family qwen4-35b-a3b", "--context 16384", "--kv fp16", "--vision off", "--parallel 1",
                 "--mtp off", "--drafting off", "--tune skip", "--access local", "--port 8123", "--no-api-key",
                 "--set conversation_cache_gb=0", "--save-preset omai-x", "--restart", "--no-tui", "--yes"):
        assert part in joined
    assert args.index("--mtp") < args.index("--set")           # extra launch flags come before the settings


def test_inkling_launch_arguments_are_unchanged():
    cfg = StrataConfig(root=Path("S"), terminal_dir="terminal/0.1.77", model=Path("m.gguf"), family="inkling-2-mini",
                       preset="omai-x", settings=["draft=off", "STRATA_INK_EXACT=0"])
    assert cfg.launch_args(8123)[2:] == [
        "launch", "--model-path", "m.gguf", "--family", "inkling-2-mini", "--context", "16384", "--kv", "fp16",
        "--vision", "off", "--parallel", "1", "--drafting", "off", "--tune", "skip", "--access", "local",
        "--port", "8123", "--no-api-key", "--set", "draft=off", "--set", "STRATA_INK_EXACT=0",
        "--save-preset", "omai-x", "--restart", "--no-tui", "--yes"]


def test_official_plan_lists_the_configuration_and_records_a_relative_path():
    plan_path = QWEN / "official-plan.json"
    plan = _load(plan_path)
    assert plan["batch"] == "qwen4-extension" and len(plan["configurations"]) == 1
    entry = plan["configurations"][0]
    cfg = _load(REPO / entry["config"])
    assert cfg["id"] == entry["id"]
    assert cfg["official_plan"] == (CFG / "official-plan-strata-json-1.json").relative_to(REPO).as_posix()
    assert cfg["pipeline"] == "B-textlayer" and cfg["structured_output"] == "runtime_json_schema"
    assert _official_plan(plan_path, cfg["id"])["path"] == "experiments/EXP-001/configs/qwen4/official-plan.json"
    with pytest.raises(SystemExit, match="not in the official plan"):
        _official_plan(plan_path, "A-gemma4-e2b")


def test_qwen4_shares_prompt_decoding_and_schema_with_the_inkling_strata_run():
    cfg = _load(B_CONFIG)
    inkling = _load(CFG / "inkling" / "B-textlayer-inkling2-mini-iq1-s-strata.json")
    for key in ("prompt", "output_schema", "decoding", "structured_output", "text_mode", "renditions"):
        assert cfg[key] == inkling[key]
    mcfg = _load(REPO / cfg["model_config"])
    assert mcfg["request"]["extra_body"] == {"reasoning_effort": "none"} and mcfg["vision"] is False
    assert mcfg["weights"]["strata_path"].startswith("Strata-data/models/qwen4-35b-a3b/")


def test_runtime_config_pins_the_q4_lite_engine_component(tmp_path):
    rcfg = _load(CFG / "runtime-strata-0.2.29-q4lite-0.1.77-win-cuda13.json")
    assert rcfg["runtime_engine"] == "strata" and rcfg["engine_component"]["dir"].startswith(
        "components/shapes/q4_lite/engine/0.1.77-")
    terminal = tmp_path / rcfg["terminal"]["dir"]
    terminal.mkdir(parents=True)
    (terminal / "VERSION").write_text(rcfg["terminal"]["build"] + "\n", encoding="utf-8")
    (terminal / "COMMIT").write_text(rcfg["terminal"]["commit"] + "\n", encoding="utf-8")
    engine = tmp_path / rcfg["engine_component"]["dir"]
    engine.mkdir(parents=True)
    rcfg["install_dir_default"] = str(tmp_path)
    rcfg["env_override"] = "OMAI_TEST_STRATA_DIR_UNSET"
    with pytest.raises(SystemExit, match="engine files differ"):        # an empty component is not the pinned one
        verify_strata_runtime(rcfg)


def test_pipeline_a_is_refused_for_the_text_only_model(tmp_path):
    cfg = _load(B_CONFIG)
    cfg["id"] = "A-qwen4-35b-a3b-compact-strata"
    cfg["pipeline"] = "A"
    cfg["renditions"] = ["png"]
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    with pytest.raises(SystemExit, match="no picture reader"):
        run(path, DATASET, "dev", tmp_path / "runs", [_dev_doc()], ["png"], False, 1)


def _stub_run(tmp_path, monkeypatch, *, extra_bytes: bytes):
    import omai.runner as r

    mcfg = _load(REPO / _load(B_CONFIG)["model_config"])
    weights = tmp_path / mcfg["weights"]["strata_path"]
    extra = tmp_path / mcfg["strata"]["extra_files"][0]["path"]
    weights.parent.mkdir(parents=True)
    weights.write_bytes(b"w")
    extra.write_bytes(extra_bytes)
    original_sha = r.sha256
    monkeypatch.setattr(r, "model_path", lambda _cfg, key: pytest.fail(key))
    monkeypatch.setattr(r, "strata_root", lambda _rcfg: tmp_path)
    monkeypatch.setattr(r, "sha256", lambda p: mcfg["weights"]["sha256"] if p == weights else original_sha(p))
    monkeypatch.setattr(r, "verify_strata_runtime", lambda _rcfg: (_ for _ in ()).throw(RuntimeError("stop")))
    return mcfg


def test_extra_file_sha256_mismatch_raises(tmp_path, monkeypatch):
    _stub_run(tmp_path, monkeypatch, extra_bytes=b"not the PLE table")
    with pytest.raises(SystemExit, match="sha256 mismatch"):
        run(B_CONFIG, DATASET, "dev", tmp_path / "runs", [_dev_doc()], ["pdf"], False, 1)


def test_missing_extra_file_raises(tmp_path, monkeypatch):
    mcfg = _stub_run(tmp_path, monkeypatch, extra_bytes=b"x")
    (tmp_path / mcfg["strata"]["extra_files"][0]["path"]).unlink()
    with pytest.raises(SystemExit, match="missing"):
        run(B_CONFIG, DATASET, "dev", tmp_path / "runs", [_dev_doc()], ["pdf"], False, 1)


def test_weights_and_extra_files_resolve_under_the_strata_root_before_the_runtime_check(tmp_path, monkeypatch):
    import omai.runner as r

    mcfg = _stub_run(tmp_path, monkeypatch, extra_bytes=b"ple")
    extra_sha = mcfg["strata"]["extra_files"][0]["sha256"]
    extra = tmp_path / mcfg["strata"]["extra_files"][0]["path"]
    original = r.sha256
    monkeypatch.setattr(r, "sha256", lambda p: extra_sha if p == extra else original(p))
    with pytest.raises(RuntimeError, match="stop"):                    # reaches the runtime check: files verified
        run(B_CONFIG, DATASET, "dev", tmp_path / "runs", [_dev_doc()], ["pdf"], False, 1)
