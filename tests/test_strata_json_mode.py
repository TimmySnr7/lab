"""Strata's JSON mode (runtime_json_schema), logs of this run only, and the tokenizer/template pack digest."""

from __future__ import annotations

import json
import types
import urllib.error
from pathlib import Path

import pytest

from omai.runner import REPO, _parse, run
from omai.runtime.llamacpp import chat_body, post_chat
from omai.runtime.strata import StrataConfig, StrataServer, pack_digest

CFG = REPO / "experiments" / "EXP-001" / "configs"
INK = CFG / "inkling"
DATASET = REPO / "datasets" / "labsynth" / "v1"
B_CONFIG = INK / "B-textlayer-inkling2-mini-iq1-s-strata.json"
SCHEMA = {"type": "object", "properties": {"a": {"type": "string"}}}


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _dev_doc() -> str:
    return next(d["doc_id"] for d in _load(DATASET / "manifest.json")["documents"] if d["split"] == "dev")


def test_chat_body_sets_response_format_with_the_schema():
    body = chat_body([], json_schema=SCHEMA, max_tokens=8, seed=1)
    assert body["response_format"] == {"type": "json_schema",
                                       "json_schema": {"name": "extraction", "schema": SCHEMA, "strict": True}}


def test_strata_chat_sends_the_schema_and_still_refuses_a_grammar(tmp_path, monkeypatch):
    import omai.runtime.strata as st

    sent = {}
    monkeypatch.setattr(st, "post_chat", lambda url, body, timeout: sent.update(body=body) or {"status": "ok"})
    srv = StrataServer(StrataConfig(root=tmp_path, terminal_dir="t", model=Path("m"), family="f", preset="p"),
                       tmp_path / "log")
    srv.chat([], json_schema=SCHEMA, max_tokens=4)
    assert sent["body"]["response_format"]["json_schema"]["schema"] == SCHEMA
    with pytest.raises(ValueError, match="grammar"):
        srv.chat([], json_schema=None, max_tokens=4, grammar="root ::= \"x\"")


def _stub_run(tmp_path, monkeypatch, *, mcfg_edit=None, config=B_CONFIG, structured=None):
    """Patch the pre-checks of a Strata text run; returns the path of the run config to use."""
    import omai.runner as r

    cfg = _load(config)
    mcfg = _load(REPO / cfg["model_config"])
    if mcfg_edit:
        mcfg_edit(mcfg)
    model_file = tmp_path / "model.json"
    model_file.write_text(json.dumps(mcfg), encoding="utf-8")
    cfg["model_config"] = str(model_file)
    if structured:
        cfg["structured_output"] = structured
    cfg_file = tmp_path / "run.json"
    cfg_file.write_text(json.dumps(cfg), encoding="utf-8")
    weights = tmp_path / "weights.gguf"
    weights.write_bytes(b"w")
    original_sha = r.sha256
    monkeypatch.setattr(r, "model_path", lambda _cfg, key: weights if key == "weights" else pytest.fail(key))
    monkeypatch.setattr(r, "strata_root", lambda _rcfg: tmp_path)
    monkeypatch.setattr(r, "sha256", lambda p: mcfg["weights"]["sha256"] if p == weights else original_sha(p))
    monkeypatch.setattr(r, "verify_strata_runtime", lambda _rcfg: {"verified": True})
    monkeypatch.setattr(r, "pack_digest", lambda _root, pack: {"pack": pack, "tokenizer_files": {}})
    original_run = r.subprocess.run
    probe_ok = types.SimpleNamespace(returncode=0, stdout="", stderr="")
    monkeypatch.setattr(r.subprocess, "run",
                        lambda args, **kw: probe_ok if "import jsonschema" in args else original_run(args, **kw))
    return cfg_file


def test_runtime_json_schema_is_refused_on_llamacpp(tmp_path):
    cfg = _load(INK / "B-textlayer-inkling2-mini-iq1-s-llamacpp.json")
    cfg["structured_output"] = "runtime_json_schema"
    cfg.pop("grammar", None)
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    with pytest.raises(SystemExit, match="Strata's JSON mode"):
        run(path, DATASET, "dev", tmp_path / "runs", [_dev_doc()], ["pdf"], False, 1)


def test_runtime_json_schema_sends_no_directive_and_response_format(tmp_path, monkeypatch):
    seen = {}

    def fake_start(self):
        return self

    def fake_chat(self, messages, **kw):
        seen["messages"], seen["kw"] = messages, kw
        seen["body"] = chat_body(messages, json_schema=kw["json_schema"], max_tokens=kw["max_tokens"], seed=kw["seed"])
        raise RuntimeError("stop after the first request")

    monkeypatch.setattr(StrataServer, "start", fake_start)
    monkeypatch.setattr(StrataServer, "stop", lambda self: None)
    monkeypatch.setattr(StrataServer, "alive", lambda self: True)
    monkeypatch.setattr(StrataServer, "chat", fake_chat)
    path = _stub_run(tmp_path, monkeypatch)
    with pytest.raises(RuntimeError, match="stop after"):
        run(path, DATASET, "dev", tmp_path / "runs", [_dev_doc()], ["pdf"], False, 1)
    assert all(m["role"] != "system" for m in seen["messages"])
    assert seen["body"]["response_format"]["type"] == "json_schema" and seen["kw"]["grammar"] is None
    run_dir = next((tmp_path / "runs").iterdir())
    decoding = _load(run_dir / "run.json")["decoding"]
    assert decoding["runtime_output_extraction"] is True and decoding["json_schema_constrained"] is False
    assert decoding["structured_output"] == "runtime_json_schema" and decoding["schema_directive_sha256"] is None
    assert decoding["runtime_json_validator"] == "jsonschema"


def test_strata_model_config_must_name_its_pack(tmp_path, monkeypatch):
    path = _stub_run(tmp_path, monkeypatch, mcfg_edit=lambda m: m["strata"].pop("pack"))
    with pytest.raises(SystemExit, match="strata.pack"):
        run(path, DATASET, "dev", tmp_path / "runs", [_dev_doc()], ["pdf"], False, 1)


def test_a_502_from_the_runtime_is_a_failed_prediction_not_a_crash(monkeypatch):
    import omai.runtime.llamacpp as lc

    class Body:
        def read(self):
            return b"no JSON object"

    monkeypatch.setattr(lc.urllib.request, "urlopen", lambda req, timeout=None: (_ for _ in ()).throw(
        urllib.error.HTTPError(req.full_url, 502, "Bad Gateway", {}, Body())))
    res = post_chat("http://127.0.0.1:1", {}, 1.0)
    assert res["status"] == "http_error" and res["raw_output"] is None and "502" in res["error"]
    assert _parse(res["raw_output"]) == (None, "no_output")


def test_copy_logs_keeps_only_what_this_run_wrote(tmp_path, monkeypatch):
    import omai.runtime.strata as st

    cfg = StrataConfig(root=tmp_path, terminal_dir="t", model=Path("m"), family="f", preset="omai-x")
    srv = StrataServer(cfg, tmp_path / "run" / "strata-launch.log")
    (tmp_path / "launch").mkdir()
    (tmp_path / "runtime").mkdir()
    engine = tmp_path / "launch" / "omai-x.engine.log"
    server = tmp_path / "runtime" / "launch-omai-x.server.log"
    engine.write_bytes(b"old engine\n")
    server.write_bytes(b"old server\n")                 # the host log does not exist yet
    monkeypatch.setattr(st.subprocess, "run", lambda *a, **k: types.SimpleNamespace(returncode=0))
    monkeypatch.setattr(srv, "_launch_once", lambda append: (_ for _ in ()).throw(RuntimeError("no launch")))
    with pytest.raises(RuntimeError, match="no launch"):
        srv.start()
    with engine.open("ab") as f:
        f.write(b"new engine\n")
    (tmp_path / "runtime" / "launch-omai-x.host.log").write_bytes(b"new host\n")
    srv._copy_logs()
    out = tmp_path / "run"
    assert (out / "strata-engine.log").read_bytes() == b"new engine\n"
    assert (out / "strata-server.log").read_bytes() == b""
    assert (out / "strata-host.log").read_bytes() == b"new host\n"
    engine.write_bytes(b"x\n")                          # truncated below the recorded offset: copied whole
    srv._copy_logs()
    assert (out / "strata-engine.log").read_bytes() == b"x\n"


def test_pack_digest_hashes_every_tokenizer_file(tmp_path):
    tok = tmp_path / "Strata-data" / "packs" / "p1" / "tokenizer"
    (tok / "sub").mkdir(parents=True)
    (tok / "tokenizer.json").write_bytes(b"tok")
    (tok / "sub" / "chat_template.jinja").write_bytes(b"tpl")
    (tmp_path / "Strata-data" / "packs" / "p1" / "other.bin").write_bytes(b"not hashed")
    digest = pack_digest(tmp_path, "p1")
    assert digest["pack"] == "p1" and list(digest["tokenizer_files"]) == ["sub/chat_template.jinja", "tokenizer.json"]
    assert all(len(v) == 64 for v in digest["tokenizer_files"].values())
    with pytest.raises(SystemExit, match="tokenizer folder missing"):
        pack_digest(tmp_path, "absent")
