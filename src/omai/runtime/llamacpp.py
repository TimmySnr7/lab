"""Minimal llama.cpp ``llama-server`` lifecycle manager and client.

The harness STARTS the server itself (instead of attaching to a GUI-managed one) so
that model load time ("cold start") is measurable and every server flag is declared
in versioned configuration. Only loopback binding is used; no remote inference.

Resource measurements:
* VRAM: device-level ``memory.used`` sampled by ``nvidia-smi -lms``. On Windows/WDDM
  per-process VRAM is not available, so the idle baseline is recorded and subtracted
  explicitly in reports (both numbers are stored).
* RAM: peak RSS (working set) of the llama-server process, sampled with psutil.
"""

from __future__ import annotations

import base64
import json
import socket
import subprocess
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

import psutil


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class GpuSampler:
    """Samples device memory.used (MiB) with nvidia-smi every ``interval_ms``."""

    def __init__(self, interval_ms: int = 200):
        self.interval_ms = interval_ms
        self.samples: list[tuple[float, int]] = []
        self._proc: subprocess.Popen | None = None
        self._thread: threading.Thread | None = None
        self.error: str | None = None

    def start(self) -> GpuSampler:
        try:
            self._proc = subprocess.Popen(
                ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits",
                 f"-lms={self.interval_ms}"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        except OSError as e:
            self.error = repr(e)
            return self
        self._thread = threading.Thread(target=self._read, daemon=True)
        self._thread.start()
        return self

    def _read(self) -> None:
        assert self._proc and self._proc.stdout
        for line in self._proc.stdout:
            try:
                self.samples.append((time.perf_counter(), int(line.strip().split(",")[0])))
            except ValueError:
                pass

    def stop(self) -> None:
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=10)
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)
        if self._proc and self._proc.stdout:
            self._proc.stdout.close()
        if not self.samples and not self.error:
            self.error = "nvidia-smi produced no samples"

    def peak_between(self, t0: float, t1: float) -> int | None:
        vals = [v for t, v in self.samples if t0 <= t <= t1]
        return max(vals) if vals else None


class RssSampler:
    def __init__(self, pid: int, interval_s: float = 0.2):
        self.proc = psutil.Process(pid)
        self.interval_s = interval_s
        self.samples: list[tuple[float, int]] = []
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> RssSampler:
        self._thread.start()
        return self

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                self.samples.append((time.perf_counter(), self.proc.memory_info().rss))
            except psutil.Error:
                return
            self._stop.wait(self.interval_s)

    def stop(self) -> None:
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join(timeout=5)

    def peak_between(self, t0: float, t1: float) -> int | None:
        vals = [v for t, v in self.samples if t0 <= t <= t1]
        return max(vals) if vals else None


class TreeRssSampler(RssSampler):
    """Sum of the resident memory of several root processes and all their descendants, sampled together.
    Used for the whole pipeline (runner process with any in-process OCR + llama-server)."""

    def __init__(self, pids: list[int], interval_s: float = 0.2):
        self.roots = [psutil.Process(pid) for pid in pids]
        self.interval_s = interval_s
        self.samples = []
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        while not self._stop.is_set():
            total, seen = 0, set()
            for root in self.roots:
                try:
                    procs = [root, *root.children(recursive=True)]
                except psutil.Error:
                    continue
                for proc in procs:
                    if proc.pid in seen:
                        continue
                    seen.add(proc.pid)
                    try:
                        total += proc.memory_info().rss
                    except psutil.Error:
                        pass
            self.samples.append((time.perf_counter(), total))
            self._stop.wait(self.interval_s)


@dataclass
class ServerConfig:
    executable: Path
    model: Path
    mmproj: Path | None = None
    ctx_size: int = 16384
    gpu_layers: int | None = 99          # None: no -ngl, so ``--fit on`` may place layers (declared in extra_args)
    extra_args: list[str] = field(default_factory=list)
    load_timeout_s: float = 300.0

    def args(self, port: int) -> list[str]:
        a = [str(self.executable), "-m", str(self.model), "--host", "127.0.0.1", "--port", str(port),
             "-c", str(self.ctx_size)]
        if self.gpu_layers is not None:
            a += ["-ngl", str(self.gpu_layers)]
        a += ["-np", "1"]
        if self.mmproj:
            a += ["--mmproj", str(self.mmproj)]
        return a + list(self.extra_args)


class LlamaServer:
    def __init__(self, cfg: ServerConfig, log_path: Path, gpu: GpuSampler | None = None):
        self.cfg = cfg
        self.log_path = log_path
        self.port = free_port()
        self.proc: subprocess.Popen | None = None
        self.gpu = gpu
        self.rss: RssSampler | None = None
        self.load_time_s: float | None = None
        self.t_start: float | None = None

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> LlamaServer:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.t_start = time.perf_counter()
        try:
            # Popen duplicates the handle; the parent must close its copy on every path.
            with self.log_path.open("w", encoding="utf-8", errors="replace") as log:
                self.proc = subprocess.Popen(self.cfg.args(self.port), stdout=log, stderr=subprocess.STDOUT,
                                             cwd=str(self.cfg.executable.parent))
            self.rss = RssSampler(self.proc.pid).start()
            deadline = self.t_start + self.cfg.load_timeout_s
            while time.perf_counter() < deadline:
                if self.proc.poll() is not None:
                    raise RuntimeError(f"llama-server exited with code {self.proc.returncode}; "
                                       f"see {self.log_path}")
                try:
                    with urllib.request.urlopen(self.base_url + "/health", timeout=2) as r:
                        if r.status == 200:
                            self.load_time_s = time.perf_counter() - self.t_start
                            return self
                except (urllib.error.URLError, ConnectionError, TimeoutError):
                    pass
                time.sleep(0.1)
            raise TimeoutError("llama-server did not become healthy in time")
        except BaseException:
            # __exit__ is not called if __enter__/start raises.
            self.stop()
            raise

    def stop(self) -> None:
        if self.rss:
            self.rss.stop()
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=20)

    def __enter__(self) -> LlamaServer:
        return self.start()

    def __exit__(self, *exc) -> None:
        self.stop()

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def exit_description(self) -> str:
        return f"llama-server exited with code {self.proc.returncode if self.proc else None}"

    def props(self) -> dict:
        with urllib.request.urlopen(self.base_url + "/props", timeout=10) as r:
            return json.loads(r.read())

    def chat(self, messages: list[dict], *, json_schema: dict | None, max_tokens: int,
             seed: int = 42, timeout_s: float = 600.0, extra_body: dict | None = None,
             grammar: str | None = None) -> dict:
        """Non-streaming chat completion. Returns raw content, server timings and wall time."""
        body = chat_body(messages, json_schema=json_schema, max_tokens=max_tokens, seed=seed,
                         extra_body=extra_body, grammar=grammar)
        return post_chat(self.base_url, body, timeout_s)


RESERVED_BODY_KEYS = {"messages", "temperature", "top_k", "top_p", "min_p", "seed", "max_tokens", "stream",
                      "cache_prompt", "response_format", "grammar"}


def chat_body(messages: list[dict], *, json_schema: dict | None, max_tokens: int, seed: int,
              extra_body: dict | None = None, grammar: str | None = None) -> dict:
    """The request body shared by every OpenAI-compatible runtime: greedy decoding, no prompt cache reuse.
    ``json_schema`` constrains decoding through response_format; ``grammar`` (llama.cpp only) constrains it
    through a GBNF grammar instead. At most one of the two."""
    if json_schema is not None and grammar is not None:
        raise ValueError("pass either a JSON schema or a grammar, not both")
    body = {"messages": messages, "temperature": 0.0, "top_k": 1, "top_p": 1.0, "min_p": 0.0,
            "seed": seed, "max_tokens": max_tokens, "stream": False, "cache_prompt": False}
    if json_schema is not None:
        body["response_format"] = {"type": "json_schema",
                                   "json_schema": {"name": "extraction", "schema": json_schema, "strict": True}}
    if grammar is not None:
        body["grammar"] = grammar
    clash = sorted(set(extra_body or {}) & RESERVED_BODY_KEYS)
    if clash:
        raise ValueError(f"request extras may not override decoding or format keys: {clash}")
    return body | dict(extra_body or {})


def post_chat(base_url: str, body: dict, timeout_s: float, headers: dict | None = None) -> dict:
    """POST /v1/chat/completions and return raw content, finish reason, usage, timings and wall time."""
    req = urllib.request.Request(base_url + "/v1/chat/completions",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **(headers or {})})
    t0 = time.perf_counter()
    status, err, data = "ok", None, None
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as r:
            data = json.loads(r.read())
    except TimeoutError as e:
        status, err = "timeout", repr(e)
    except urllib.error.HTTPError as e:
        status, err = "http_error", f"{e.code}: {e.read()[:2000]!r}"
    except (urllib.error.URLError, ConnectionError) as e:
        status, err = "error", repr(e)
    t1 = time.perf_counter()
    content = finish = reasoning = None
    if data:
        choice = data["choices"][0]
        content, finish = choice["message"].get("content"), choice.get("finish_reason")
        reasoning = choice["message"].get("reasoning_content")
    return {"status": status, "error": err, "raw_output": content, "finish_reason": finish,
            "reasoning_content": reasoning, "wall_s": t1 - t0, "t0": t0, "t1": t1,
            "usage": (data or {}).get("usage"), "timings": (data or {}).get("timings")}


def image_part(path: Path) -> dict:
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    b64 = base64.b64encode(path.read_bytes()).decode()
    return {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}
