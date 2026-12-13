#!/usr/bin/env python3
"""
Generic resumable, rate-limit-aware Google Drive uploader for project-gpt-bootcamp.
Uses bare `gdrive` CLI only, sets explicit readable MIME types, supports in-place
`mutate update` when content changes, deduplicates via `readonly ls` before
retrying creates/uploads, and saves incremental progress to a JSON manifest.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BACKOFF_DELAYS = [8, 20, 40, 65, 90]
LINE_SLICE_RE = re.compile(r"^(.*):(\d+)-(\d+)$")
DEFAULT_TEXT_EXTS = {
    ".c", ".h", ".cpp", ".hpp", ".cc", ".s", ".S", ".ld", ".lds", ".py", ".rs", ".go", ".js", ".ts",
    ".yaml", ".yml", ".md", ".txt", ".xml", ".j2", ".cmake", ".proto",
    ".sh", ".ps1", ".bat", ".json", ".toml", ".arxml", ".ini", ".cfg",
    ".conf", ".service", ".sql", ".svg", ".ndjson", ".dts", ".dtsi", ".dtso",
}
DEFAULT_SPECIAL_NAMES = {"CMakeLists.txt", "Makefile", "Dockerfile", ".gitignore"}
DEFAULT_EXCLUDES = {".git", "__pycache__", "node_modules", ".deps_cache", ".venv", "venv", "build", "dist"}

manifest_lock = threading.Lock()
throttle_lock = threading.Lock()
last_api_ts = 0.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def guess_mime(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".md":
        return "text/markdown"
    if ext == ".json":
        return "application/json"
    if ext in (".xml", ".arxml"):
        return "text/xml"
    if ext == ".svg":
        return "image/svg+xml"
    if ext == ".zip":
        return "application/zip"
    return "text/plain"


def run_gdrive(args: list[str], *, check_parent: str | None = None, expected_name: str | None = None, expect_folder: bool = False) -> str:
    global last_api_ts
    for attempt in range(len(BACKOFF_DELAYS) + 1):
        with throttle_lock:
            now = time.monotonic()
            wait = 0.5 - (now - last_api_ts)
            if wait > 0:
                time.sleep(wait)
            last_api_ts = time.monotonic()

        res = subprocess.run(["gdrive"] + args, capture_output=True, text=True)
        out = (res.stdout or "") + "\n" + (res.stderr or "")
        if res.returncode == 0:
            return res.stdout.strip()

        transient = (
            "RATE_LIMIT_EXCEEDED", "rateLimitExceeded", "Quota exceeded",
            "429", "500", "502", "503", "backendError", "no such host", "timeout", "EOF",
        )
        if any(k in out for k in transient) and attempt < len(BACKOFF_DELAYS):
            delay = BACKOFF_DELAYS[attempt] + random.uniform(0.5, 3.0)
            print(f"[RETRY {attempt + 1}] sleeping {delay:.1f}s for {' '.join(args[:3])}...", flush=True)
            time.sleep(delay)
            if check_parent and expected_name:
                existing = find_remote_item(check_parent, expected_name, expect_folder=expect_folder)
                if existing:
                    return json.dumps(existing, ensure_ascii=False)
            continue
        raise RuntimeError(f"gdrive failed ({res.returncode}): {' '.join(args)}\n{out}")
    raise RuntimeError("Unreachable")


def list_remote_children(parent_id: str) -> list[dict]:
    if parent_id == "root":
        raw = run_gdrive(["readonly", "search", "--parent-id", "root", "--max", "200", "--json"])
    else:
        raw = run_gdrive(["readonly", "ls", parent_id, "--max", "200", "--json"])
    if not raw:
        return []
    data = json.loads(raw)
    if isinstance(data, dict) and "files" in data:
        return data["files"]
    return data if isinstance(data, list) else []


def find_remote_item(parent_id: str, name: str, *, expect_folder: bool) -> dict | None:
    try:
        items = list_remote_children(parent_id)
    except Exception:
        return None
    for item in items:
        is_folder = item.get("mimeType") == "application/vnd.google-apps.folder"
        if item.get("name") == name and is_folder == expect_folder:
            return item
    return None


def parse_id(output: str) -> str:
    try:
        data = json.loads(output)
        if isinstance(data, dict) and "id" in data:
            return data["id"]
    except Exception:
        pass
    for pat in (r"\(ID:\s*([A-Za-z0-9_-]+)\)", r"\bID:\s*([A-Za-z0-9_-]+)"):
        m = re.search(pat, output)
        if m:
            return m.group(1)
    raise ValueError(f"Could not extract Drive ID from: {output!r}")


def save_manifest(path: Path, m: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def ensure_folder(m: dict, m_path: Path, key: str, name: str, parent_id: str | None) -> str:
    with manifest_lock:
        if key in m["folders"]:
            return m["folders"][key]["id"]

    search_parent = parent_id or "root"
    existing = find_remote_item(search_parent, name, expect_folder=True)
    if existing:
        fid = existing["id"]
    else:
        cmd = ["mutate", "mkdir", name, "--json"]
        if parent_id:
            cmd.extend(["--parent", parent_id])
        fid = parse_id(run_gdrive(cmd, check_parent=search_parent, expected_name=name, expect_folder=True))

    with manifest_lock:
        m["folders"][key] = {
            "id": fid,
            "name": name,
            "parent_id": parent_id,
            "url": f"https://drive.google.com/drive/folders/{fid}",
        }
        save_manifest(m_path, m)
    return fid


def upload_one(m: dict, m_path: Path, key: str, local_path: Path, parent_id: str) -> None:
    file_sha = sha256_file(local_path)
    mime = guess_mime(local_path)
    with manifest_lock:
        prev = m["files"].get(key)

    if prev and prev.get("id"):
        if prev.get("sha256") == file_sha:
            return
        # Update in-place to preserve existing Drive ID and links
        run_gdrive(["mutate", "update", prev["id"], str(local_path), "--mime-type", mime, "--json"])
        with manifest_lock:
            prev["sha256"] = file_sha
            prev["bytes"] = local_path.stat().st_size
            prev["mime"] = mime
            save_manifest(m_path, m)
        return

    existing = find_remote_item(parent_id, local_path.name, expect_folder=False)
    if existing:
        fid = existing["id"]
        run_gdrive(["mutate", "update", fid, str(local_path), "--mime-type", mime, "--json"])
    else:
        fid = parse_id(
            run_gdrive(
                ["mutate", "upload", str(local_path), "--parent", parent_id, "--mime-type", mime, "--json"],
                check_parent=parent_id,
                expected_name=local_path.name,
                expect_folder=False,
            )
        )

    with manifest_lock:
        m["files"][key] = {
            "id": fid,
            "name": local_path.name,
            "parent_id": parent_id,
            "url": f"https://drive.google.com/file/d/{fid}/view",
            "sha256": file_sha,
            "bytes": local_path.stat().st_size,
            "mime": mime,
        }
        save_manifest(m_path, m)


def extract_allowlist_paths(allowlist_path: Path) -> set[str]:
    spec = json.loads(allowlist_path.read_text(encoding="utf-8"))
    allowed: set[str] = set()
    for entry in spec:
        for item in entry.get("files", []):
            raw_path = item["path"] if isinstance(item, dict) else str(item)
            m = LINE_SLICE_RE.match(raw_path)
            if m:
                raw_path = m.group(1)
            if ":" in raw_path and not isinstance(item, dict):
                _, raw_path = raw_path.split(":", 1)
            allowed.add(Path(raw_path).as_posix())
    return allowed


def collect_source_tree(repo: Path, pack_dir: Path, allowlist: set[str] | None = None) -> list[tuple[str, Path]]:
    items: list[tuple[str, Path]] = []
    pack_resolved = pack_dir.resolve()
    if allowlist is not None:
        for rel in sorted(allowlist):
            p = (repo / rel).resolve()
            if p.is_file():
                items.append((rel, p))
        return items

    for p in sorted(repo.rglob("*")):
        if not p.is_file():
            continue
        if any(part in DEFAULT_EXCLUDES for part in p.parts):
            continue
        if pack_resolved in p.resolve().parents:
            continue
        if p.suffix.lower() in DEFAULT_TEXT_EXTS or p.name in DEFAULT_SPECIAL_NAMES:
            items.append((p.relative_to(repo).as_posix(), p))
    return items


def main() -> None:
    parser = argparse.ArgumentParser(description="Resumable Google Drive uploader for project-gpt-bootcamp.")
    parser.add_argument("--folder-name", required=True, help="Top-level Google Drive folder name")
    parser.add_argument("--parent-id", help="Optional parent Google Drive folder ID (defaults to Drive root)")
    parser.add_argument("--pack-dir", required=True, help="Flat markdown bundles directory (00..N)")
    parser.add_argument("--repo", help="Optional repository root for raw readable source tree (omit in Resume-First bundle-only mode)")
    parser.add_argument("--allowlist", help="Optional bundles.json path; when paired with --repo, uploads only allowlisted source files")
    parser.add_argument("--src-folder-name", default="02-核心源码目录树", help="Drive folder name for raw source tree")
    parser.add_argument("--top-file", action="append", default=[], help="Root-level entry file(s) to upload/update (repeatable)")
    parser.add_argument("--zip-file", help="Optional full repository .zip archive path")
    parser.add_argument("--manifest", required=True, help="Path to incremental JSON manifest")
    parser.add_argument("--workers", type=int, default=1, help="Upload concurrency (default 1 to avoid Drive quota spikes)")
    args = parser.parse_args()

    m_path = Path(args.manifest).resolve()
    m = json.loads(m_path.read_text(encoding="utf-8")) if m_path.is_file() else {"folders": {}, "files": {}, "failures": []}
    m["failures"] = []

    root_id = ensure_folder(m, m_path, "root", args.folder_name, args.parent_id)
    m["root_folder_id"] = root_id
    m["root_folder_url"] = f"https://drive.google.com/drive/folders/{root_id}"
    save_manifest(m_path, m)

    pack_id = ensure_folder(m, m_path, "pack_folder", "01-GPT项目来源直连包", root_id)

    pack_dir = Path(args.pack_dir).resolve()
    src_files: list[tuple[str, Path]] = []
    src_root_id: str | None = None
    if args.repo:
        src_root_id = ensure_folder(m, m_path, "src_root", args.src_folder_name, root_id)
        repo = Path(args.repo).resolve()
        allowlist = extract_allowlist_paths(Path(args.allowlist).resolve()) if args.allowlist else None
        src_files = collect_source_tree(repo, pack_dir, allowlist=allowlist)

        all_dirs: set[Path] = set()
        for rel, _ in src_files:
            cur = Path(rel).parent
            while str(cur) != ".":
                all_dirs.add(cur)
                cur = cur.parent

        by_depth: dict[int, list[Path]] = {}
        for d in all_dirs:
            by_depth.setdefault(len(d.parts), []).append(d)

        for depth in sorted(by_depth):
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                futs = []
                for d in sorted(by_depth[depth]):
                    p_rel = d.parent
                    p_key = "src_root" if str(p_rel) == "." else f"src/{p_rel.as_posix()}"
                    p_id = m["folders"][p_key]["id"]
                    futs.append(pool.submit(ensure_folder, m, m_path, f"src/{d.as_posix()}", d.name, p_id))
                for fut in as_completed(futs):
                    fut.result()

    queue: list[tuple[str, Path, str]] = []
    for tf in args.top_file:
        tp = Path(tf).resolve()
        queue.append((f"top/{tp.name}", tp, root_id))
    if args.zip_file:
        zf = Path(args.zip_file).resolve()
        queue.append((f"top/{zf.name}", zf, root_id))
    for p in sorted(pack_dir.glob("*.md")):
        queue.append((f"pack/{p.name}", p, pack_id))
    if src_root_id:
        for rel, p in src_files:
            p_rel = Path(rel).parent
            p_id = src_root_id if str(p_rel) == "." else m["folders"][f"src/{p_rel.as_posix()}"]["id"]
            queue.append((f"src/{rel}", p, p_id))

    ok, failed = 0, []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        fmap = {pool.submit(upload_one, m, m_path, k, p, pid): k for k, p, pid in queue}
        for fut in as_completed(fmap):
            k = fmap[fut]
            try:
                fut.result()
                ok += 1
            except Exception as exc:
                failed.append({"key": k, "error": str(exc)})

    with manifest_lock:
        m["failures"] = failed
        save_manifest(m_path, m)
    print(f"Upload complete: ok={ok}, failed={len(failed)}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
