"""Inkling 2 Mini extension: Strata runtime, assistant prefill, schema-in-prompt, pinned non-ggml-org runtime."""

from __future__ import annotations

import json
import types
from pathlib import Path

import pytest

from omai.fetch import asset_url
from omai.runner import REPO, SCHEMA_DIRECTIVE, _official_plan, build_messages, run
from omai.runtime.llamacpp import ServerConfig, chat_body
from omai.runtime.strata import StrataConfig, StrataServer, verify_strata_runtime

CFG = REPO / "experiments" / "EXP-001" / "configs"
INK = CFG / "inkling"
DATASET = REPO / "datasets" / "labsynth" / "v1"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_build_messages_orders_directive_user_and_prefill():
    content = [{"type": "text", "text": "x"}]
    assert build_messages(content, None, None) == [{"role": "user", "content": content}]
    msgs = build_messages(content, "SCHEMA", " ")
    assert [m["role"] for m in msgs] == ["system", "user", "assistant"]
    assert msgs[0]["content"] == "SCHEMA" and msgs[2]["content"] == " "


def test_chat_body_keeps_greedy_decoding_and_rejects_overrides():
    body = chat_body([], json_schema={"type": "object"}, max_tokens=10, seed=42,
                     extra_body={"reasoning_effort": "none"})
    assert body["temperature"] == 0.0 and body["top_k"] == 1 and body["cache_prompt"] is False
    assert body["response_format"]["type"] == "json_schema" and body["reasoning_effort"] == "none"
    assert "response_format" not in chat_body([], json_schema=None, max_tokens=10, seed=42)
    for key in ("temperature", "response_format", "max_tokens"):
        with pytest.raises(ValueError, match="may not override"):
            chat_body([], json_schema=None, max_tokens=10, seed=42, extra_body={key: 1})


def test_server_config_without_gpu_layers_leaves_placement_to_fit():
    base = {"executable": Path("llama-server"), "model": Path("m.gguf")}
    assert "-ngl" not in ServerConfig(**base, gpu_layers=None).args(1)
    args = ServerConfig(**base).args(1)                     # unchanged order for the original configurations
    assert args[args.index("-c"):args.index("-np") + 2] == ["-c", "16384", "-ngl", "99", "-np", "1"]


def test_asset_url_defaults_to_ggml_org_and_checks_explicit_urls():
    cfg = {"release": "b1"}
    assert asset_url(cfg, {"name": "a.zip"}) == "https://github.com/ggml-org/llama.cpp/releases/download/b1/a.zip"
    good = "https://github.com/unslothai/llama.cpp/releases/download/x/a.zip"
    assert asset_url(cfg, {"name": "a.zip", "url": good}) == good
    with pytest.raises(SystemExit, match="github.com"):
        asset_url(cfg, {"name": "a.zip", "url": "http://example.org/a.zip"})
    with pytest.raises(SystemExit, match="file name"):
        asset_url(cfg, {"name": "a.zip", "url": "https://github.com/o/r/releases/download/x/b.zip"})


def _strata_tree(tmp_path: Path) -> dict:
    terminal = tmp_path / "terminal" / "9.9"
    terminal.mkdir(parents=True)
    (terminal / "VERSION").write_text("9.9\n", encoding="utf-8")
    (terminal / "COMMIT").write_text("abc\n", encoding="utf-8")
    engine = tmp_path / "components" / "engine"
    (engine / "licenses").mkdir(parents=True)
    (engine / "engine.exe").write_bytes(b"engine")
    (engine / "licenses" / "l.txt").write_bytes(b"license")
    from omai.fetch import sha256
    return {"install_dir_default": str(tmp_path), "env_override": "OMAI_TEST_STRATA_DIR_UNSET",
            "terminal": {"dir": "terminal/9.9", "build": "9.9", "commit": "abc"},
            "engine_component": {"dir": "components/engine", "files": {
                "engine.exe": sha256(engine / "engine.exe"), "licenses/l.txt": sha256(engine / "licenses" / "l.txt")}}}


def test_strata_runtime_verification_rejects_changes(tmp_path):
    rcfg = _strata_tree(tmp_path)
    assert verify_strata_runtime(rcfg)["n_engine_files_verified"] == 2
    (tmp_path / "components" / "engine" / "engine.exe").write_bytes(b"other")
    with pytest.raises(SystemExit, match="engine files differ"):
        verify_strata_runtime(rcfg)
    rcfg = _strata_tree(tmp_path / "b")
    (tmp_path / "b" / "components" / "engine" / "extra.dll").write_bytes(b"x")
    with pytest.raises(SystemExit, match="engine files differ"):
        verify_strata_runtime(rcfg)
    rcfg = _strata_tree(tmp_path / "c")
    rcfg["terminal"]["commit"] = "def"
    with pytest.raises(SystemExit, match="COMMIT"):
        verify_strata_runtime(rcfg)


def test_strata_launch_is_local_single_slot_and_declared():
    cfg = StrataConfig(root=Path("S"), terminal_dir="terminal/0.1.77", model=Path("m.gguf"), family="inkling-2-mini",
                       preset="omai-x", vision="off", settings=["STRATA_INK_EXACT=0"])
    args = cfg.launch_args(8123)
    joined = " ".join(args)
    for part in ("--access local", "--port 8123", "--parallel 1", "--drafting off", "--tune skip",
                 "--vision off", "--kv fp16", "--set STRATA_INK_EXACT=0", "--save-preset omai-x", "--no-api-key"):
        assert part in joined
    assert cfg.stop_args()[-5:] == ["--stop", "--preset", "omai-x", "--no-tui", "--yes"]


def test_strata_server_refuses_a_grammar(tmp_path):
    cfg = StrataConfig(root=tmp_path, terminal_dir="t", model=Path("m"), family="f", preset="p")
    with pytest.raises(ValueError, match="grammar"):
        StrataServer(cfg, tmp_path / "log").chat([], json_schema=None, max_tokens=1, grammar="root ::= \"x\"")


def test_extension_plan_lists_its_configurations_and_records_a_relative_path():
    plan_path = INK / "official-plan.json"
    plan = _load(plan_path)
    ids = [c["id"] for c in plan["configurations"]]
    assert len(ids) == 4
    for entry in plan["configurations"]:
        cfg = _load(REPO / entry["config"])
        rerun = cfg["id"] == "A-inkling2-mini-iq1-s-strata"      # re-planned after the first attempt failed at start
        expected = (INK / ("official-plan-rerun-1.json" if rerun else "official-plan.json")).relative_to(REPO)
        if "strata" in cfg["id"]:         # the Strata configurations were re-planned for Strata's JSON mode
            expected = (CFG / "official-plan-strata-json-1.json").relative_to(REPO)
        assert cfg["id"] == entry["id"] and cfg["official_plan"] == expected.as_posix()
    recorded = _official_plan(plan_path, ids[0])
    assert recorded["path"] == "experiments/EXP-001/configs/inkling/official-plan.json"
    with pytest.raises(SystemExit, match="not in the official plan"):
        _official_plan(plan_path, "A-gemma4-e2b")


def test_rerun_plan_lists_only_the_strata_page_image_configuration():
    plan_path = INK / "official-plan-rerun-1.json"
    plan = _load(plan_path)
    assert plan["batch"] == "inkling-extension-rerun-1"
    assert [c["id"] for c in plan["configurations"]] == ["A-inkling2-mini-iq1-s-strata"]
    cfg = _load(REPO / plan["configurations"][0]["config"])
    assert cfg["official_plan"].endswith("official-plan-strata-json-1.json")     # re-planned for Strata's JSON mode
    assert _official_plan(plan_path, cfg["id"])["path"].endswith("official-plan-rerun-1.json")


def _fake_strata(monkeypatch, tmp_path, vision, enabled_by_attempt, loaded_by_attempt=(True,), launch_rc=0,
                 lingers=False):
    """A StrataServer whose subprocess, HTTP and sleep calls are replaced; returns it with the call records."""
    import omai.runtime.strata as st

    calls = {"launch": 0, "stop": 0, "sleeps": [], "requests": []}
    state = {"running": False}

    def run_proc(args, **_kw):
        stopping = "--stop" in args
        calls["stop" if stopping else "launch"] += 1
        state["running"] = (not stopping and launch_rc == 0) or (stopping and lingers)
        return types.SimpleNamespace(returncode=0 if stopping else launch_rc)

    class Reply:
        status = 200

        def __init__(self, body=b"{}"):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

        def read(self):
            return self.body

    def urlopen(url, timeout=None):
        calls["requests"].append(url)
        if url.endswith("/health") and not state["running"]:
            raise st.urllib.error.URLError("down")
        if url.endswith("/v1/status"):
            n = calls["launch"] - 1
            status = {"loaded": loaded_by_attempt[min(n, len(loaded_by_attempt) - 1)],
                      "vision": {"enabled": enabled_by_attempt[min(n, len(enabled_by_attempt) - 1)]}}
            return Reply(json.dumps(status).encode())
        return Reply()

    monkeypatch.setattr(st.subprocess, "run", run_proc)
    monkeypatch.setattr(st.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(st.time, "sleep", lambda s: calls["sleeps"].append(s))
    monkeypatch.setattr(st.psutil, "pid_exists", lambda _pid: lingers)
    cfg = StrataConfig(root=tmp_path, terminal_dir="t", model=Path("m"), family="f", preset="p", vision=vision)
    return StrataServer(cfg, tmp_path / "run" / "strata-launch.log"), calls


def test_strata_start_retries_until_the_picture_reader_is_active(tmp_path, monkeypatch):
    srv, calls = _fake_strata(monkeypatch, tmp_path, "cpu", [False, True])
    srv.start()
    assert calls["launch"] == 2 and calls["stop"] == 1 and 30.0 in calls["sleeps"]
    assert [a["vision_enabled"] for a in srv.launch_attempts] == [False, True]
    assert [a["attempt"] for a in srv.launch_attempts] == [1, 2]
    assert srv.load_time_s is not None and srv.launch_attempts[1]["load_time_s"] == srv.load_time_s
    assert all(a["loaded"] is True for a in srv.launch_attempts)
    assert srv.time_to_ready_s is not None and srv.time_to_ready_s >= srv.load_time_s
    log = (tmp_path / "run" / "strata-launch.log").read_text(encoding="utf-8")
    assert log.count("$ ") == 3 and "picture reader inactive" in log     # both launches and the stop are kept


def test_strata_start_retries_when_the_model_is_not_loaded(tmp_path, monkeypatch):
    srv, calls = _fake_strata(monkeypatch, tmp_path, "cpu", [True], loaded_by_attempt=[False, True])
    srv.start()
    assert calls["launch"] == 2
    assert [(a["vision_enabled"], a["loaded"]) for a in srv.launch_attempts] == [(True, False), (True, True)]


def test_strata_start_records_a_failed_start_and_does_not_retry(tmp_path, monkeypatch):
    srv, calls = _fake_strata(monkeypatch, tmp_path, "cpu", [True], launch_rc=3)
    with pytest.raises(RuntimeError, match="exited with code 3"):
        srv.start()
    assert calls["launch"] == 1 and calls["sleeps"] == []
    [attempt] = srv.launch_attempts
    assert attempt["attempt"] == 1 and attempt["vision_enabled"] is False and attempt["loaded"] is None
    assert attempt["load_time_s"] is None and "exited with code 3" in attempt["error"]


def test_strata_start_does_not_relaunch_while_the_previous_server_is_alive(tmp_path, monkeypatch):
    srv, calls = _fake_strata(monkeypatch, tmp_path, "cpu", [False], lingers=True)
    with pytest.raises(RuntimeError, match="previous Strata start did not stop; not relaunching"):
        srv.start()
    assert calls["launch"] == 1 and calls["stop"] == 1
    assert 30.0 not in calls["sleeps"]


def test_strata_page_image_run_needs_the_picture_reader_in_the_model_config(tmp_path, monkeypatch):
    import omai.runner as r

    cfg_path = INK / "A-inkling2-mini-iq1-s-strata.json"
    mcfg = _load(REPO / _load(cfg_path)["model_config"])
    mcfg["strata"]["vision"] = "off"
    model_path = tmp_path / "model.json"
    model_path.write_text(json.dumps(mcfg), encoding="utf-8")
    cfg = _load(cfg_path) | {"model_config": str(model_path)}
    path = tmp_path / "run.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setattr(r, "model_path", lambda *_a: pytest.fail("checked the model before the vision setting"))
    doc_id = next(d["doc_id"] for d in _load(DATASET / "manifest.json")["documents"] if d["split"] == "dev")
    with pytest.raises(SystemExit, match="needs Strata's picture reader"):
        run(path, DATASET, "dev", tmp_path / "runs", [doc_id], ["png"], False, 1)


def test_strata_start_without_the_picture_reader_fails_before_any_request(tmp_path, monkeypatch):
    srv, calls = _fake_strata(monkeypatch, tmp_path, "cpu", [False])
    with pytest.raises(RuntimeError, match="without the picture reader in 3 attempts"):
        srv.start()
    assert calls["launch"] == 3 and len(srv.launch_attempts) == 3
    assert not any(url.endswith("/v1/chat/completions") for url in calls["requests"])


def test_strata_text_start_is_one_attempt_without_a_picture_check(tmp_path, monkeypatch):
    srv, calls = _fake_strata(monkeypatch, tmp_path, "off", [False])
    srv.start()
    assert calls["launch"] == 1 and calls["stop"] == 0 and calls["sleeps"] == []
    assert len(srv.launch_attempts) == 1


def test_engines_share_weights_prompt_decoding_and_schema():
    configs = [_load(INK / f"{p}-inkling2-mini-iq1-s-{e}.json")
               for p in ("A", "B-textlayer") for e in ("llamacpp", "strata")]
    original = _load(CFG / "runs" / "A-gemma4-e2b.json")
    for cfg in configs:
        assert cfg["prompt"] == original["prompt"] and cfg["output_schema"] == original["output_schema"]
        assert cfg["decoding"] == configs[0]["decoding"]
    llama_model = _load(REPO / configs[0]["model_config"])
    strata_model = _load(REPO / configs[1]["model_config"])
    assert llama_model["weights"] == strata_model["weights"] and llama_model["source"] == strata_model["source"]
    assert {c["structured_output"] for c in configs if "llamacpp" in c["id"]} == {"gbnf_constrained"}
    assert {c.get("grammar") for c in configs if "llamacpp" in c["id"]} == {
        "experiments/EXP-001/configs/inkling/extraction-1-inkling-answer.gbnf"}
    assert {c["structured_output"] for c in configs if "strata" in c["id"]} == {"runtime_json_schema"}
    def image_cap(model: dict) -> str:
        args = model["server"]["extra_args"]
        return args[args.index("--image-max-tokens") + 1]

    assert image_cap(llama_model) == image_cap(_load(REPO / original["model_config"]))
    assert SCHEMA_DIRECTIVE.startswith("OUTPUT FORMAT REQUIREMENT")


def test_strata_configuration_cannot_ask_for_constrained_decoding(tmp_path):
    cfg = _load(INK / "A-inkling2-mini-iq1-s-strata.json")
    cfg["structured_output"] = "json_schema_constrained"
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    doc_id = next(d["doc_id"] for d in _load(DATASET / "manifest.json")["documents"] if d["split"] == "dev")
    with pytest.raises(SystemExit, match="cannot constrain"):
        run(path, DATASET, "dev", tmp_path / "runs", [doc_id], ["png"], False, 1)


def test_strata_a_run_checks_the_picture_reader_not_an_mmproj(tmp_path, monkeypatch):
    import omai.runner as r

    cfg_path = INK / "A-inkling2-mini-iq1-s-strata.json"
    mcfg = _load(REPO / _load(cfg_path)["model_config"])
    weights = tmp_path / "weights.gguf"
    weights.write_bytes(b"w")
    reader = tmp_path / mcfg["strata"]["vision_reader"]["path"]
    reader.parent.mkdir(parents=True)
    reader.write_bytes(b"r")
    original_sha = r.sha256
    monkeypatch.setattr(r, "model_path", lambda _cfg, key: weights if key == "weights" else pytest.fail(key))
    monkeypatch.setattr(r, "strata_root", lambda _rcfg: tmp_path)
    monkeypatch.setattr(r, "sha256", lambda p: {weights: mcfg["weights"]["sha256"],
                                                reader: mcfg["strata"]["vision_reader"]["sha256"]}.get(p)
                        or original_sha(p))
    monkeypatch.setattr(r, "verify_strata_runtime", lambda _rcfg: (_ for _ in ()).throw(RuntimeError("stop")))
    doc_id = next(d["doc_id"] for d in _load(DATASET / "manifest.json")["documents"] if d["split"] == "dev")
    with pytest.raises(RuntimeError, match="stop"):
        run(cfg_path, DATASET, "dev", tmp_path / "runs", [doc_id], ["png"], False, 1)


def test_strata_start_failure_ends_the_run_with_the_attempts_recorded(tmp_path, monkeypatch):
    import omai.runner as r
    import omai.runtime.strata as st

    cfg_path = INK / "A-inkling2-mini-iq1-s-strata.json"
    mcfg = _load(REPO / _load(cfg_path)["model_config"])
    weights = tmp_path / "weights.gguf"
    weights.write_bytes(b"w")
    reader = tmp_path / mcfg["strata"]["vision_reader"]["path"]
    reader.parent.mkdir(parents=True)
    reader.write_bytes(b"r")
    original_sha = r.sha256
    monkeypatch.setattr(r, "model_path", lambda _cfg, key: weights if key == "weights" else pytest.fail(key))
    monkeypatch.setattr(r, "strata_root", lambda _rcfg: tmp_path)
    monkeypatch.setattr(r, "sha256", lambda p: {weights: mcfg["weights"]["sha256"],
                                                reader: mcfg["strata"]["vision_reader"]["sha256"]}.get(p)
                        or original_sha(p))
    monkeypatch.setattr(r, "verify_strata_runtime", lambda _rcfg: {"verified": True})
    monkeypatch.setattr(r, "pack_digest", lambda _root, pack: {"pack": pack, "tokenizer_files": {}})
    attempts = [{"attempt": i, "vision_enabled": False, "load_time_s": 1.0} for i in (1, 2, 3)]
    chats = []

    def failing_start(self):
        self.launch_attempts = attempts
        raise RuntimeError("Strata started without the picture reader in 3 attempts")

    monkeypatch.setattr(StrataServer, "start", failing_start)
    monkeypatch.setattr(StrataServer, "chat", lambda self, *a, **k: chats.append(a) or pytest.fail("chat sent"))
    monkeypatch.setattr(st, "post_chat", lambda *a, **k: chats.append(a) or pytest.fail("chat sent"))
    doc_id = next(d["doc_id"] for d in _load(DATASET / "manifest.json")["documents"] if d["split"] == "dev")
    with pytest.raises(RuntimeError, match="without the picture reader in 3 attempts"):
        run(cfg_path, DATASET, "dev", tmp_path / "runs", [doc_id], ["png"], False, 1)
    run_dir = next((tmp_path / "runs").iterdir())
    prediction = _load(next((run_dir / "predictions").glob("*.json")))
    meta = _load(run_dir / "run.json")
    assert chats == []
    assert prediction["status"] == "not_run" and "without the picture reader" in prediction["error"]
    assert meta["runtime_properties"]["launch_attempts"] == attempts
    assert "without the picture reader" in meta["measurements"]["failure"]


def test_inkling_grammar_keeps_only_the_answer():
    text = (INK / "extraction-1-inkling-answer.gbnf").read_text(encoding="utf-8")
    rules = {line.split(" ::= ")[0]: line.split(" ::= ", 1)[1]
             for line in text.splitlines() if " ::= " in line and not line.startswith("#")}
    assert rules["root"] == "response-format <[200010]>"
    assert "thinking" not in rules and "response-format" in rules
    assert chr(13) not in text


def test_chat_body_sends_a_grammar_and_refuses_both_constraints():
    from omai.runtime.llamacpp import chat_body

    body = chat_body([], json_schema=None, max_tokens=8, seed=42, grammar="root ::= \"x\"")
    assert body["grammar"] == "root ::= \"x\"" and "response_format" not in body
    with pytest.raises(ValueError):
        chat_body([], json_schema={"type": "object"}, max_tokens=8, seed=42, grammar="root ::= \"x\"")
    with pytest.raises(ValueError):
        chat_body([], json_schema=None, max_tokens=8, seed=42, extra_body={"grammar": "root ::= \"x\""})


@pytest.mark.parametrize("drop", ["grammar", "mode"])
def test_grammar_file_and_gbnf_mode_go_together(tmp_path, drop):
    cfg = _load(INK / "A-inkling2-mini-iq1-s-llamacpp.json")
    if drop == "grammar":
        del cfg["grammar"]
    else:
        cfg["structured_output"] = "json_schema_constrained"
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    doc_id = next(d["doc_id"] for d in _load(DATASET / "manifest.json")["documents"] if d["split"] == "dev")
    with pytest.raises(SystemExit, match="if and only if"):
        run(path, DATASET, "dev", tmp_path / "runs", [doc_id], ["png"], False, 1)
