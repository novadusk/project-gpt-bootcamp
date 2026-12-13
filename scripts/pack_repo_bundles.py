#!/usr/bin/env python3
"""
Pack one or multiple repositories' selected source files (full files or exact
line-range slices) into line-numbered (L0001:) Markdown bundles for ChatGPT
Project Sources (default cap <= 20 flat files for Plus compatibility).

Supports both:
  1. Single-repo mode (backward compatible):
     python3 pack_repo_bundles.py --repo /path/to/repo --spec bundles.json --out ./out
  2. Multi-repo & Resume-First claim-sliced mode:
     python3 pack_repo_bundles.py \
       --repos repo_a=/path/to/repo_a --repos repo_b=/path/to/repo_b \
       --spec bundles.json --out ./out

Spec entry format:
  {
    "filename": "02-core-sync.md",
    "title": "02 核心调度与并发同步",
    "summary": "Optional short summary",
    "claims": ["简历原句 1 ...", "简历原句 2 ..."],
    "focus_points": ["Acquire/Release 内存序", "锁顺序与死锁检测"],
    "out_of_scope": ["外围协议栈", "无关仿真脚本"],
    "files": [
      "repo_a:src/spinlock.c",
      "repo_a:src/lockstep.c:1-220",
      {"repo": "repo_b", "path": "driver/pci_dev.c", "lines": [1, 275], "note": "完整 PCIe 驱动"}
    ]
  }
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

LANG_MAP = {
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".cc": "cpp",
    ".s": "asm",
    ".S": "asm",
    ".ld": "ld",
    ".lds": "ld",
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
    ".dtso": "dts",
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

LINE_SLICE_RE = re.compile(r"^(.*):(\d+)-(\d+)$")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def guess_lang(path: Path) -> str:
    if path.name in SPECIAL_NAMES:
        return SPECIAL_NAMES[path.name]
    if path.suffix in LANG_MAP:
        return LANG_MAP[path.suffix]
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


def parse_file_item(
    item: Any,
    repos: dict[str, Path],
    default_repo_alias: str | None,
) -> tuple[str, Path, str, tuple[int, int] | None, str]:
    """Return (display_path, full_path, repo_alias, line_range_1based_or_None, note)."""
    note = ""
    line_range: tuple[int, int] | None = None

    if isinstance(item, dict):
        alias = item.get("repo") or default_repo_alias
        raw_path = item["path"]
        note = item.get("note", "")
        if "lines" in item and item["lines"] is not None:
            start, end = int(item["lines"][0]), int(item["lines"][1])
            line_range = (start, end)
    elif isinstance(item, str):
        raw = item
        m = LINE_SLICE_RE.match(raw)
        if m:
            raw = m.group(1)
            line_range = (int(m.group(2)), int(m.group(3)))
        alias = default_repo_alias
        raw_path = raw
        if ":" in raw:
            cand_alias, cand_path = raw.split(":", 1)
            if cand_alias in repos:
                alias = cand_alias
                raw_path = cand_path
    else:
        raise TypeError(f"Unsupported file spec item: {item!r}")

    if not alias or alias not in repos:
        raise KeyError(
            f"Repository alias {alias!r} not found in configured repos {sorted(repos.keys())} for item {item!r}"
        )

    full = repos[alias] / raw_path
    display = f"{alias}/{raw_path}" if len(repos) > 1 else raw_path
    if line_range is not None:
        start, end = line_range
        if start < 1 or end < start:
            raise ValueError(f"Invalid line range {line_range} for {display}")
    return display, full, alias, line_range, note


def render_file_section(
    display_path: str,
    full: Path,
    line_range: tuple[int, int] | None,
    note: str,
    max_file_bytes: int,
) -> str:
    if not full.is_file():
        raise FileNotFoundError(f"Source file not found: {full}")
    raw = full.read_bytes()
    digest = sha256_bytes(raw)
    if is_binary_bytes(raw):
        print(f"[WARN] Skipped binary file: {display_path} ({len(raw):,} B)")
        return "\n".join([
            f"## 文件：`{display_path}`",
            f"- **SHA-256**: `{digest}`",
            f"- **大小**: {len(raw):,} B | **状态**: 已跳过（检测到二进制内容）",
            "",
        ])

    truncated_note = ""
    if line_range is None and len(raw) > max_file_bytes:
        print(f"[WARN] Truncated large file ({len(raw):,} B > {max_file_bytes:,} B): {display_path}")
        raw_view = raw[:max_file_bytes]
        truncated_note = f"（已截断至前 {max_file_bytes:,} B）"
    else:
        raw_view = raw

    text = raw_view.decode("utf-8-sig", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    all_lines = text.splitlines()
    total_lines = len(all_lines)

    if line_range is not None:
        start, end = line_range
        clamped_end = min(end, total_lines)
        selected = all_lines[start - 1 : clamped_end]
        numbered = "\n".join(f"L{i:04d}: {line}" for i, line in enumerate(selected, start))
        if len(numbered.encode("utf-8")) > max_file_bytes:
            print(f"[WARN] Sliced range for {display_path} exceeds {max_file_bytes:,} B")
        range_desc = f" | **切片行号**: `L{start:04d}`–`L{clamped_end:04d}`（原文件共 {total_lines} 行）"
    else:
        numbered = "\n".join(f"L{i:04d}: {line}" for i, line in enumerate(all_lines, 1))
        range_desc = f" | **总行数**: {total_lines} {truncated_note}".rstrip()

    lang = guess_lang(full)
    fence = dynamic_fence(numbered)
    meta = [
        f"## 文件：`{display_path}`",
        f"- **SHA-256**: `{digest}`",
        f"- **大小**: {len(raw):,} B{range_desc}",
    ]
    if note:
        meta.append(f"- **切片说明**: {note}")
    meta.extend(["", f"{fence}{lang}", numbered, fence, ""])
    return "\n".join(meta)


def parse_repos(single_repo: str | None, repo_mappings: list[str] | None) -> tuple[dict[str, Path], str | None]:
    repos: dict[str, Path] = {}
    default_alias: str | None = None
    if single_repo:
        repos["default"] = Path(single_repo).resolve()
        default_alias = "default"
    for item in repo_mappings or []:
        if "=" not in item:
            raise ValueError(f"--repos expects alias=/path/to/repo, got: {item!r}")
        alias, path_str = item.split("=", 1)
        alias = alias.strip()
        if not alias:
            raise ValueError(f"Empty repo alias in: {item!r}")
        repos[alias] = Path(path_str).expanduser().resolve()
        if default_alias is None:
            default_alias = alias
    if not repos:
        raise ValueError("Must provide --repo or at least one --repos alias=/path/to/repo")
    return repos, default_alias


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Pack one or more repos' selected files/slices into L0001-numbered Markdown bundles."
    )
    parser.add_argument("--repo", help="Single repository root directory (backward compatible)")
    parser.add_argument(
        "--repos",
        action="append",
        help="Multi-repo mapping in alias=/path/to/repo format (repeatable)",
    )
    parser.add_argument(
        "--spec",
        required=True,
        help='JSON spec: [{"filename": "02-...md", "title": "...", "claims": [...], "out_of_scope": [...], "files": [...]}]',
    )
    parser.add_argument("--out", required=True, help="Output bundle directory")
    parser.add_argument("--max-files", type=int, default=20, help="Maximum bundle count (default 20 for ChatGPT Plus)")
    parser.add_argument("--max-file-bytes", type=int, default=262144, help="Max bytes per embedded source file (default 256 KiB)")
    parser.add_argument("--bundle-warn-kb", type=int, default=150, help="Warn when a single bundle exceeds this size in KiB")
    parser.add_argument(
        "--pii-check",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Scan generated bundles for PII/secrets (default enabled)",
    )
    args = parser.parse_args()

    repos, default_alias = parse_repos(args.repo, args.repos)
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

        claims = entry.get("claims") or []
        if claims:
            parts.append("## 本册对应简历主张（必须讲透）")
            for c in claims:
                parts.append(f"- {c}")
            parts.append("")

        focus_points = entry.get("focus_points") or []
        if focus_points:
            parts.append("## 本册重点强化与痛点攻克")
            for fp in focus_points:
                parts.append(f"- {fp}")
            parts.append("")

        out_of_scope = entry.get("out_of_scope") or []
        if out_of_scope:
            parts.append("## 本册排除范围（禁止发散展开）")
            for oos in out_of_scope:
                parts.append(f"- {oos}")
            parts.append("")

        resolved_files = [parse_file_item(item, repos, default_alias) for item in entry["files"]]
        parts.append("## 本册收录白名单文件清单")
        for display, _, _, line_range, note in resolved_files:
            suffix = f" (`L{line_range[0]:04d}`–`L{line_range[1]:04d}`)" if line_range else ""
            note_part = f" — {note}" if note else ""
            parts.append(f"- `{display}`{suffix}{note_part}")
        parts.append("")

        for display, full, _, line_range, note in resolved_files:
            parts.append(render_file_section(display, full, line_range, note, args.max_file_bytes))

        content = "\n".join(parts)
        out_path = out_dir / entry["filename"]
        out_path.write_text(content, encoding="utf-8")
        size_b = out_path.stat().st_size
        print(f"[OK] {out_path.name} ({len(resolved_files)} files, {size_b:,} B)")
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
