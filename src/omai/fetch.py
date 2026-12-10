"""``omai fetch-runtime`` / ``omai fetch-model``: download pinned artefacts and verify sha256.

Nothing is installed system-wide. Defaults:
* runtimes -> ``~/.cache/ondevice-med-ai/runtimes/<runtime id>`` (override: OMAI_LLAMACPP_DIR)
* models   -> the Hugging Face hub cache layout (``~/.cache/huggingface/hub``, override: HF_HUB_CACHE),
  so files already downloaded with ``hf download`` are reused.
Downloaded archives are extracted into a NEW directory only after their hash is verified.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tarfile
import urllib.request
import zipfile
from pathlib import Path

CACHE = Path.home() / ".cache" / "ondevice-med-ai"


def hf_cache() -> Path:
    return Path(os.environ.get("HF_HUB_CACHE", Path.home() / ".cache" / "huggingface" / "hub"))


def runtime_dir(runtime_cfg: dict) -> Path:
    return Path(os.environ.get("OMAI_LLAMACPP_DIR", CACHE / "runtimes" / runtime_cfg["id"]))


def model_path(model_cfg: dict, key: str) -> Path:
    repo = "models--" + model_cfg["source"]["repo"].replace("/", "--")
    return hf_cache() / repo / "snapshots" / model_cfg["source"]["revision"] / model_cfg[key]["file"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dst: Path, expected_sha: str | None) -> None:
    if dst.exists() and expected_sha and sha256(dst) == expected_sha:
        print(f"ok (cached) {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + ".part")
    print(f"downloading {url}")
    with urllib.request.urlopen(url, timeout=120) as r, tmp.open("wb") as fh:
        total, done = int(r.headers.get("Content-Length") or 0), 0
        while chunk := r.read(1 << 22):
            fh.write(chunk)
            done += len(chunk)
            if total:
                print(f"\r  {done / 2**20:,.0f} / {total / 2**20:,.0f} MiB", end="", flush=True)
    print()
    got = sha256(tmp)
    if expected_sha and got != expected_sha:
        tmp.unlink()
        raise SystemExit(f"sha256 mismatch for {url}: got {got}, expected {expected_sha}")
    tmp.replace(dst)
    print(f"ok {dst} sha256={got}")


RUNTIME_MANIFEST = "omai-runtime-manifest.json"


def _links(archive: Path) -> dict[str, str]:
    """Symbolic links in a .tar.gz archive (e.g. libggml.so -> libggml.so.1 on Linux): path -> target."""
    if archive.suffix == ".zip":
        return {}
    with tarfile.open(archive, "r:gz") as t:
        return {Path(m.name).as_posix(): m.linkname for m in t.getmembers() if m.issym()}


def _members(archive: Path):
    """Yield (relative path, bytes) of regular files in a .zip or .tar.gz archive."""
    if archive.suffix == ".zip":
        with zipfile.ZipFile(archive) as z:
            for m in z.namelist():
                if not m.endswith("/"):
                    yield Path(m).as_posix(), z.read(m)
    else:
        with tarfile.open(archive, "r:gz") as t:
            for m in t.getmembers():
                if m.isfile():
                    yield Path(m.name).as_posix(), t.extractfile(m).read()


def _extract(archive: Path, dest: Path) -> None:
    if archive.suffix == ".zip":
        with zipfile.ZipFile(archive) as z:
            for m in z.namelist():                     # refuse path traversal
                if m.startswith(("/", "\\")) or ".." in Path(m).parts:
                    raise SystemExit(f"unsafe path in archive: {m}")
            z.extractall(dest)
    else:
        with tarfile.open(archive, "r:gz") as t:
            t.extractall(dest, filter="data")          # rejects absolute paths, '..', devices, unsafe links


def server_executable(target: Path) -> Path:
    for name in ("llama-server.exe", "llama-server"):
        found = sorted(target.rglob(name))
        if found:
            return found[0]
    raise SystemExit(f"llama-server not found in {target}; run: uv run omai fetch-runtime")


def _write_runtime_manifest(target: Path, archives: list[Path]) -> None:
    """Hash every extracted file and require it to equal the corresponding member of the verified archives."""
    expected: dict[str, str] = {}
    for archive in archives:
        for rel, data in _members(archive):
            expected[rel] = hashlib.sha256(data).hexdigest()
    files = {}
    for rel, digest in expected.items():
        got = sha256(target / rel)
        if got != digest:
            raise SystemExit(f"runtime file {rel} differs from the verified archive")
        files[rel] = digest
    links = {rel: tgt for archive in archives for rel, tgt in _links(archive).items()}
    for rel, tgt in links.items():
        if not (target / rel).is_symlink() or os.readlink(target / rel) != tgt:
            raise SystemExit(f"runtime link {rel} differs from the verified archive")
    (target / RUNTIME_MANIFEST).write_text(json.dumps({"files": files, "links": links}, indent=1) + "\n",
                                           encoding="utf-8", newline="\n")


def verify_runtime(target: Path) -> dict:
    """Re-hash every runtime file listed in the manifest (written by fetch-runtime). Raises on mismatch."""
    mf = target / RUNTIME_MANIFEST
    if not mf.exists():
        raise SystemExit(f"no runtime manifest in {target}; run: uv run omai fetch-runtime")
    manifest = json.loads(mf.read_text(encoding="utf-8"))
    files, links = manifest["files"], manifest.get("links", {})
    bad = [rel for rel, digest in files.items()
           if (target / rel).is_symlink() or not (target / rel).exists() or sha256(target / rel) != digest]
    bad += [rel for rel, tgt in links.items()
            if not (target / rel).is_symlink() or os.readlink(target / rel) != tgt]
    if bad:
        raise SystemExit(f"runtime files modified or missing: {bad[:5]}")
    entries = [f for f in target.rglob("*") if f.is_symlink() or f.is_file()]
    present = {f.relative_to(target).as_posix() for f in entries} - {RUNTIME_MANIFEST}
    extra = sorted(present - set(files) - set(links))
    if extra:
        raise SystemExit(f"unexpected files in the runtime directory (not in the verified archives): {extra[:5]}")
    return {"n_files_verified": len(files), "n_links_verified": len(links), "manifest_sha256": sha256(mf)}


def asset_url(cfg: dict, asset: dict) -> str:
    """An asset's explicit ``url`` (a build published outside ggml-org), else the official release download."""
    url = asset.get("url")
    if url is not None:
        if not isinstance(url, str) or not url.startswith("https://github.com/"):
            raise SystemExit(f"runtime asset url must be a https://github.com/ release download: {url!r}")
        if not url.endswith("/" + asset["name"]):
            raise SystemExit(f"runtime asset url does not end with its file name {asset['name']}: {url}")
        return url
    return f"https://github.com/ggml-org/llama.cpp/releases/download/{cfg['release']}/{asset['name']}"


def fetch_runtime(cfg_path: Path) -> Path:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    dl = CACHE / "downloads" / cfg["id"]
    for a in cfg["assets"]:
        download(asset_url(cfg, a), dl / a["name"], a["sha256"])
    archives = [dl / a["name"] for a in cfg["assets"]]
    target = runtime_dir(cfg)
    if target.exists() and any(target.rglob("llama-server*")):
        _write_runtime_manifest(target, archives)
        print(f"runtime already extracted in {target}; all files verified against the archives")
        return target
    staging = target.with_name(target.name + ".staging")
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    for archive in archives:
        _extract(archive, staging)
    staging.replace(target)
    _write_runtime_manifest(target, archives)
    print(f"runtime ready and verified: {target}")
    return target


def fetch_model(cfg_path: Path) -> None:
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    for key in ("weights", "mmproj"):
        if not cfg.get(key):
            continue
        if cfg[key].get("strata_path"):
            print(f"{key}: installed by Strata ({cfg[key]['strata_path']}); not fetched by omai")
            continue
        rel = cfg[key]["file"]
        url = f"https://huggingface.co/{cfg['source']['repo']}/resolve/{cfg['source']['revision']}/{rel}"
        download(url, model_path(cfg, key), cfg[key]["sha256"])


def register(sub) -> None:
    p = sub.add_parser("fetch-runtime", help="download + verify + extract the pinned llama.cpp build")
    p.add_argument("--config", default="experiments/EXP-001/configs/runtime-llamacpp-b12686.json",
                   help="Linux: experiments/EXP-001/configs/runtime-llamacpp-b12686-linux-cuda-12.8-x64.json")
    p.set_defaults(func=lambda a: fetch_runtime(Path(a.config)) and 0)
    m = sub.add_parser("fetch-model", help="download + verify the GGUF files of a model config")
    m.add_argument("--config", required=True)
    m.set_defaults(func=lambda a: fetch_model(Path(a.config)) or 0)
