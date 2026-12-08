#!/usr/bin/env python3
"""
Pack repository source files into line-numbered (L0001:) Markdown bundles
for ChatGPT Project Sources (default cap <= 20 flat files for Plus compatibility).

Usage:
  python3 pack_repo_bundles.py --repo /path/to/repo --spec bundles.json --out ./GPT项目来源上传包
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

LANG_MAP = {
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".cc": "cpp",
    ".py": "python",
    ".rs": "rust",
    ".go": "go",
    ".js": "javascript",
    ".ts": "typescript",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".xml": "xml",
    ".arxml": "xml",
    ".svg": "xml",
    ".md": "markdown",
    ".sh": "bash",
    ".cmake": "cmake",
    ".toml": "toml",
    ".sql": "sql",
    ".dts": "dts",
    ".dtsi": "dts",
    ".conf": "ini",
    ".ini": "ini",
    ".cfg": "ini",
    ".service": "ini",
    ".txt": "text",
}

SPECIAL_NAMES = {
    "CMakeLists.txt": "cmake",
    "Makefile": "makefile",
    "Dockerfile": "dockerfile",
    ".gitignore": "text",
}

PII_PATTERNS = [
    ("personal_home_unix", re.compile(r"(?:/Users/|/home/)[A-Za-z0-9._-]+/")),
    ("personal_home_win", re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\")),
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("cn_mobile", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    ("secret_token", re.compile(r"\b(?:gho_|ghp_|sk-|AIza|AKIA)[A-Za-z0-9_-]{12,}\b")),
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def guess_lang(path: Path) -> str:
    if path.name in SPECIAL_NAMES:
        return SPECIAL_NAMES[path.name]
    return LANG_MAP.get(path.suffix.lower(), "text")


def dynamic_fence(text: str) -> str:
    max_run = max((len(m) for m in re.findall(r"`+", text)), default=2)
    return "`" * max(3, max_run + 1)


def is_binary_bytes(raw: bytes) -> bool:
    return b"\x00" in raw[:8192]


def scan_pii(text: str) -> list[tuple[str, str]]:
    hits: list[tuple[str, str]] = []
    for label, pat in PII_PATTERNS:
        for match in pat.findall(text):
            val = match if isinstance(match, str) else "".join(match)
            if "example.com" in val or "<user>" in val:
                continue
            hits.append((label, val))
    return hits


def render_file_section(repo: Path, rel_path: str, max_file_bytes: int) -> str:
    full = repo / rel_path
    if not full.is_file():
        raise FileNotFoundError(f"Source file not found: {full}")
    raw = full.read_bytes()
    digest = sha256_bytes(raw)
    if is_binary_bytes(raw):
        print(f"[WARN] Skipped binary file: {rel_path} ({len(raw):,} B)")
        return "\n".join([
            f"## 文件：`{rel_path}`",
            f"- **SHA-256**: `{digest}`",
            f"- **大小**: {len(raw):,} B | **状态**: 已跳过（检测到二进制内容）",
            "",
        ])

    truncated_note = ""
    if len(raw) > max_file_bytes:
        print(f"[WARN] Truncated large file ({len(raw):,} B > {max_file_bytes:,} B): {rel_path}")
        raw_view = raw[:max_file_bytes]
        truncated_note = f"（已截断至前 {max_file_bytes:,} B）"
    else:
        raw_view = raw

    text = raw_view.decode("utf-8-sig", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.splitlines()
    numbered = "\n".join(f"L{i:04d}: {line}" for i, line in enumerate(lines, 1))
    lang = guess_lang(full)
    fence = dynamic_fence(numbered)
    return "\n".join([
        f"## 文件：`{rel_path}`",
        f"- **SHA-256**: `{digest}`",
        f"- **大小**: {len(raw):,} B | **总行数**: {len(lines)} {truncated_note}".rstrip(),
        "",
        f"{fence}{lang}",
        numbered,
        fence,
        "",
    ])


def main() -> None:
    parser = argparse.ArgumentParser(description="Pack repo files into L0001-numbered Markdown bundles.")
    parser.add_argument("--repo", required=True, help="Repository root directory")
    parser.add_argument("--spec", required=True, help="JSON spec: [{\"filename\": \"02-...md\", \"title\": \"...\", \"files\": [\"rel/path\", ...]}]")
    parser.add_argument("--out", required=True, help="Output bundle directory")
    parser.add_argument("--max-files", type=int, default=20, help="Maximum bundle count (default 20 for ChatGPT Plus)")
    parser.add_argument("--max-file-bytes", type=int, default=262144, help="Max bytes per embedded source file (default 256 KiB)")
    parser.add_argument("--bundle-warn-kb", type=int, default=150, help="Warn when a single bundle exceeds this size in KiB")
    parser.add_argument("--pii-check", action=argparse.BooleanOptionalAction, default=True, help="Scan generated bundles for PII/secrets (default enabled)")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if len(spec) > args.max_files:
        raise ValueError(f"Bundle count ({len(spec)}) exceeds --max-files limit ({args.max_files}).")

    pii_total = 0
    for entry in spec:
        parts = [f"# {entry['title']}", ""]
        if entry.get("summary"):
            parts.extend([entry["summary"], ""])
        parts.append("## 本册收录文件清单")
        for rel in entry["files"]:
            parts.append(f"- `{rel}`")
        parts.append("")
        for rel in entry["files"]:
            parts.append(render_file_section(repo, rel, args.max_file_bytes))

        content = "\n".join(parts)
        out_path = out_dir / entry["filename"]
        out_path.write_text(content, encoding="utf-8")
        size_b = out_path.stat().st_size
        print(f"[OK] {out_path.name} ({len(entry['files'])} files, {size_b:,} B)")
        if size_b > args.bundle_warn_kb * 1024:
            print(f"[WARN] {out_path.name} exceeds {args.bundle_warn_kb} KiB; consider splitting into 2 lessons/bundles.")

        if args.pii_check:
            hits = scan_pii(content)
            if hits:
                pii_total += len(hits)
                for label, val in hits[:5]:
                    print(f"[PII-ALERT] {out_path.name} matched {label}: {val}")

    if args.pii_check and pii_total > 0:
        raise SystemExit(f"PII/secret scan found {pii_total} potential match(es). Scrub or pass --no-pii-check to bypass.")


if __name__ == "__main__":
    main()
