"""Strata (https://github.com/Niko1221/Strata) as a harness-managed local runtime.

Strata serves through its own launcher (``strata launch``), which starts a host process (the OpenAI-compatible
server) and an engine process, then returns. The harness therefore:

* verifies the pinned launcher version, the terminal commit and every file of the pinned engine component;
* starts one launch under a fixed preset name, loopback only, one slot, no drafter, no tuning;
* waits for ``/health``, records ``/v1/status`` and the run config Strata derived (expert placement);
* uses Strata's JSON mode (``response_format`` json_schema) when the run config asks for ``runtime_json_schema``:
  Strata adds the schema directive to the prompt, generates without constrained decoding, extracts the first JSON
  object from the model's text, validates it and returns it re-serialised (HTTP 502 if it cannot). The model's own
  text is therefore not returned, and the runner records that. ``schema_in_prompt`` remains available: the runner
  then adds the directive itself and sends no ``response_format`` (see ``omai.runner``);
* for page images, requires ``/v1/status`` to report the picture reader active: Strata drops ``--vision`` silently
  when its probe of the engine times out (low free RAM), so a start without the reader is stopped and repeated
  (``launch_attempts`` in total) before any request is sent;
* stops the launch and copies its logs into the run directory (only what this run wrote, not earlier sessions of
  the same preset).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

import psutil

from ..fetch import sha256
from .llamacpp import TreeRssSampler, chat_body, free_port, post_chat


def strata_root(rcfg: dict) -> Path:
    """The Strata install folder (``%LOCALAPPDATA%\\Strata`` on Windows); override with ``OMAI_STRATA_DIR``."""
    override = os.environ.get(rcfg.get("env_override", "OMAI_STRATA_DIR"))
    if override:
        return Path(override).expanduser()
    return Path(os.path.expandvars(rcfg["install_dir_default"])).expanduser()


def _tree_files(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): sha256(p) for p in sorted(root.rglob("*")) if p.is_file()}


def pack_digest(root: Path, pack: str) -> dict:
    """The sha256 of every file of a model pack's tokenizer folder (tokenizer and chat template Strata loads)."""
    tok = root / "Strata-data" / "packs" / pack / "tokenizer"
    if not tok.is_dir():
        raise SystemExit(f"Strata pack tokenizer folder missing: {tok}")
    return {"pack": pack, "tokenizer_files": _tree_files(tok)}


def verify_strata_runtime(rcfg: dict) -> dict:
    """Check the launcher version and commit and re-hash every file of the pinned engine component."""
    root = strata_root(rcfg)
    terminal = root / rcfg["terminal"]["dir"]
    for name, expected in (("VERSION", rcfg["terminal"]["build"]), ("COMMIT", rcfg["terminal"]["commit"])):
        path = terminal / name
        got = path.read_text(encoding="utf-8").strip() if path.exists() else None
        if got != expected:
            raise SystemExit(f"Strata terminal {name} is {got!r}, the runtime config pins {expected!r}")
    engine = root / rcfg["engine_component"]["dir"]
    if not engine.is_dir():
        raise SystemExit(f"Strata engine component missing: {engine}")
    files = _tree_files(engine)
    expected_files = rcfg["engine_component"]["files"]
    bad = sorted(set(files) ^ set(expected_files)) + sorted(
        rel for rel in set(files) & set(expected_files) if files[rel] != expected_files[rel])
    if bad:
        raise SystemExit(f"Strata engine files differ from the runtime config: {bad[:5]}")
    return {"n_engine_files_verified": len(files), "terminal_build": rcfg["terminal"]["build"],
            "terminal_commit": rcfg["terminal"]["commit"]}


@dataclass
class StrataConfig:
    root: Path
    terminal_dir: str
    model: Path
    family: str
    preset: str
    ctx_size: int = 16384
    kv: str = "fp16"
    vision: str = "off"                     # "off" for text pipelines, "cpu"/"gpu" for page images
    settings: list[str] = field(default_factory=list)   # ``--set KEY=VALUE`` entries, declared in the model config
    load_timeout_s: float = 900.0
    launch_attempts: int = 3                # a start that needs the picture reader is retried up to this many times
    retry_wait_s: float = 30.0
    model_name: str | None = None           # Strata's own run config for an official build (``--model NAME``)
    extra_launch_args: list[str] = field(default_factory=list)   # declared in the model config, before the settings

    @property
    def python(self) -> Path:
        return self.root / self.terminal_dir / "python" / "python.exe"

    @property
    def script(self) -> Path:
        return self.root / self.terminal_dir / "strata.py"

    def launch_args(self, port: int) -> list[str]:
        model = ["--model", self.model_name] if self.model_name else ["--model-path", str(self.model)]
        a = [str(self.python), str(self.script), "launch", *model,
             "--family", self.family, "--context", str(self.ctx_size), "--kv", self.kv, "--vision", self.vision,
             "--parallel", "1", "--drafting", "off", "--tune", "skip", "--access", "local", "--port", str(port),
             "--no-api-key", *self.extra_launch_args]
        for setting in self.settings:
            a += ["--set", setting]
        return a + ["--save-preset", self.preset, "--restart", "--no-tui", "--yes"]

    def stop_args(self) -> list[str]:
        return [str(self.python), str(self.script), "launch", "--stop", "--preset", self.preset, "--no-tui", "--yes"]


class StrataServer:
    """Same interface as ``LlamaServer`` for the runner: context manager, ``alive``, ``rss``, ``chat``."""

    def __init__(self, cfg: StrataConfig, log_path: Path, gpu=None):
        self.cfg = cfg
        self.log_path = log_path
        self.port = free_port()
        self.gpu = gpu
        self.rss: TreeRssSampler | None = None
        self.load_time_s: float | None = None
        self.t_start: float | None = None
        self.host_pid: int | None = None
        self.engine_pid: int | None = None
        self.derived_run_config: dict | None = None
        self.status: dict | None = None
        self.launch_epoch: float = 0.0
        self.launch_attempts: list[dict] = []
        self.time_to_ready_s: float | None = None     # first attempt start to the accepted attempt, with retries
        self._log_offsets: dict[Path, int] = {}       # size of each preset log before this run's first launch

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def _env(self) -> dict:
        return {**os.environ, "PYTHONUTF8": "1"}

    def _launch_name(self) -> str:
        return self.cfg.preset.lower()

    def _log_sources(self) -> list[tuple[Path, str]]:
        name = self._launch_name()
        return [(self.cfg.root / "launch" / f"{name}.engine.log", "strata-engine.log"),
                (self.cfg.root / "runtime" / f"launch-{name}.server.log", "strata-server.log"),
                (self.cfg.root / "runtime" / f"launch-{name}.host.log", "strata-host.log")]

    def _find_pids(self) -> None:
        """The newest engine process record (``procs/<pid>.json``) of this launch names its host as parent.
        Records can outlive their process, so only a record written after this launch started is used."""
        procs = self.cfg.root / "procs"
        newest = None
        for rec in sorted(procs.glob("*.json")) if procs.is_dir() else []:
            try:
                data = json.loads(rec.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if data.get("role") != "engine" or data.get("profile") != f"launch-{self._launch_name()}":
                continue
            if (data.get("written_at") or 0) < self.launch_epoch:
                continue
            if newest is None or data.get("written_at", 0) > newest.get("written_at", 0):
                newest = data
        if newest:
            self.engine_pid = newest.get("pid")
            self.host_pid = (newest.get("parent") or {}).get("pid")

    @staticmethod
    def vision_enabled(status: object) -> bool:
        """True only if ``/v1/status`` says the picture reader is active; any other shape counts as not active."""
        vision = status.get("vision") if isinstance(status, dict) else None
        return isinstance(vision, dict) and vision.get("enabled") is True

    @staticmethod
    def model_loaded(status: object) -> bool:
        return isinstance(status, dict) and status.get("loaded") is True

    def _vision_note(self) -> str | None:
        """The text of Strata's "without the image reader" line in the copied server logs, if there is one."""
        for name in ("strata-server.log", "strata-host.log", "strata-engine.log"):
            path = self.log_path.parent / name
            if not path.exists():
                continue
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                if "without the image reader" in line:
                    return line.strip()
        return None

    def start(self) -> StrataServer:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        need_vision = self.cfg.vision != "off"
        total = max(1, self.cfg.launch_attempts) if need_vision else 1
        self.launch_attempts = []
        self._log_offsets = {src: (src.stat().st_size if src.exists() else 0) for src, _ in self._log_sources()}
        first_start = time.perf_counter()
        for attempt in range(1, total + 1):
            try:
                self._launch_once(append=attempt > 1)
            except BaseException as exc:      # a failed start is recorded and not retried
                self.launch_attempts.append({"attempt": attempt, "vision_enabled": False, "loaded": None,
                                             "load_time_s": None, "error": repr(exc)})
                raise
            vision = self.status.get("vision") if isinstance(self.status, dict) else None
            loaded = self.model_loaded(self.status)
            active = self.vision_enabled(self.status)
            record = {"attempt": attempt, "vision_enabled": active, "loaded": loaded,
                      "load_time_s": self.load_time_s}
            self.launch_attempts.append(record)
            if not need_vision or (active and loaded):
                self.time_to_ready_s = time.perf_counter() - first_start
                return self
            record["status_vision"] = vision
            self.stop()
            record["server_log_line"] = self._vision_note()
            with self.log_path.open("a", encoding="utf-8", errors="replace") as log:
                log.write(f"[omai] attempt {attempt} of {total}: Strata reports the picture reader inactive or the "
                          f"model not loaded (loaded: {loaded}, vision status: {vision!r})\n")
            if attempt < total:
                if not self._wait_until_gone():
                    raise RuntimeError("previous Strata start did not stop; not relaunching")
                time.sleep(self.cfg.retry_wait_s)
            self._reset_attempt()
        raise RuntimeError(f"Strata started without the picture reader in {total} attempts; "
                           "see strata-launch.log")

    def _wait_until_gone(self, polls: int = 60) -> bool:
        """After ``stop()``: /health no longer answers and the recorded host and engine pids no longer exist."""
        for _ in range(polls):
            pids = [p for p in (self.host_pid, self.engine_pid) if p]
            if not self.alive() and not any(psutil.pid_exists(p) for p in pids):
                return True
            time.sleep(1.0)
        return False

    def _reset_attempt(self) -> None:
        self.rss = None
        self.load_time_s = None
        self.t_start = None
        self.host_pid = None
        self.engine_pid = None
        self.derived_run_config = None
        self.status = None
        self.time_to_ready_s = None

    def _launch_once(self, append: bool) -> None:
        self.t_start = time.perf_counter()
        self.launch_epoch = time.time() - 5
        try:
            with self.log_path.open("a" if append else "w", encoding="utf-8", errors="replace") as log:
                log.write("$ " + " ".join(self.cfg.launch_args(self.port)) + "\n")
                log.flush()
                done = subprocess.run(self.cfg.launch_args(self.port), stdout=log, stderr=subprocess.STDOUT,
                                      cwd=str(self.cfg.script.parent), env=self._env(),
                                      timeout=self.cfg.load_timeout_s)
            if done.returncode != 0:
                raise RuntimeError(f"strata launch exited with code {done.returncode}; see {self.log_path}")
            deadline = self.t_start + self.cfg.load_timeout_s
            while time.perf_counter() < deadline:
                try:
                    with urllib.request.urlopen(self.base_url + "/health", timeout=2) as r:
                        if r.status == 200:
                            self.load_time_s = time.perf_counter() - self.t_start
                            break
                except (urllib.error.URLError, ConnectionError, TimeoutError):
                    pass
                time.sleep(0.2)
            else:
                raise TimeoutError("Strata did not become healthy in time")
            self._find_pids()
            pids = [p for p in (self.host_pid, self.engine_pid) if p]
            try:
                self.rss = TreeRssSampler(pids).start() if pids else None
            except psutil.Error:          # a stale or vanished pid: memory is then not measured (recorded as None)
                self.rss = None
            run_config = self.cfg.root / "launch" / f"{self._launch_name()}.json"
            if run_config.exists():
                self.derived_run_config = json.loads(run_config.read_text(encoding="utf-8"))
            self.status = self.get_json("/v1/status")
        except BaseException:
            self.stop()
            raise

    def get_json(self, path: str) -> dict | None:
        try:
            with urllib.request.urlopen(self.base_url + path, timeout=10) as r:
                return json.loads(r.read())
        except (urllib.error.URLError, ConnectionError, TimeoutError, ValueError) as exc:
            return {"unavailable": repr(exc)}

    def alive(self) -> bool:
        try:
            with urllib.request.urlopen(self.base_url + "/health", timeout=5) as r:
                return r.status == 200
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            return False

    def exit_description(self) -> str:
        return "Strata stopped answering /health"

    def stop(self) -> None:
        if self.rss:
            self.rss.stop()
        try:
            with self.log_path.open("a", encoding="utf-8", errors="replace") as log:
                log.write("$ " + " ".join(self.cfg.stop_args()) + "\n")
                log.flush()
                subprocess.run(self.cfg.stop_args(), stdout=log, stderr=subprocess.STDOUT,
                               cwd=str(self.cfg.script.parent), env=self._env(), timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            pass
        self._copy_logs()

    def _copy_logs(self) -> None:
        """Copy the bytes each preset log gained since ``start()``; a log now smaller than before is copied whole."""
        for src, dst in self._log_sources():
            if not src.exists():
                continue
            offset = self._log_offsets.get(src, 0)
            if src.stat().st_size < offset:
                offset = 0
            with src.open("rb") as fin, (self.log_path.parent / dst).open("wb") as fout:
                fin.seek(offset)
                shutil.copyfileobj(fin, fout)

    def __enter__(self) -> StrataServer:
        return self.start()

    def __exit__(self, *exc) -> None:
        self.stop()

    def chat(self, messages: list[dict], *, json_schema: dict | None, max_tokens: int,
             seed: int = 42, timeout_s: float = 600.0, extra_body: dict | None = None,
             grammar: str | None = None) -> dict:
        if grammar is not None:
            raise ValueError("Strata has no grammar-constrained decoding")
        body = chat_body(messages, json_schema=json_schema, max_tokens=max_tokens, seed=seed, extra_body=extra_body)
        return post_chat(self.base_url, body, timeout_s)
