---
name: project-gpt-bootcamp
description: >-
  Turn any unfamiliar codebase or project into a structured, diagram-heavy,
  1-chat-per-lesson ChatGPT Web Project learning pack with line-numbered
  Markdown source bundles, anti-hallucination Project Instructions, inline
  end-of-line code comments, interactive grilling, and optional Google Drive
  direct-link indexing. Use when the user wants to systematically master a
  codebase on ChatGPT Web, prepare for technical interviews on a project, or
  package docs and source files onto Google Drive for ChatGPT connector access.
---

# Project GPT Bootcamp

Transform any repository or project directory into a self-contained ChatGPT Web Project learning system—complete with an architecture guide, line-numbered Markdown source bundles (`8–16` files recommended, `<= 20` default cap), anti-hallucination Project Instructions, per-lesson starter prompts, and optional Google Drive packaging.

## When to Use vs. Skip

- **Use** when the user receives a new project/repo and wants to master it systematically lesson-by-lesson on ChatGPT Web, defend it in technical interviews, or package its readable source tree onto Google Drive.
- **Skip** for single-file quick questions, isolated bug-fixing, or when the user only wants a brief inline answer in the current chat.

## 5-Stage Workflow

### Stage 1: Audit Codebase & Establish Honest Boundaries

1. Inspect repository layout, build/entry files (`CMakeLists.txt`, `package.json`, `pyproject.toml`, `Makefile`), core execution paths, tests, and existing docs.
2. Determine the user's **learning mode**:
   - **Interview Mastery Mode** (when preparing for job interviews or aligning with a resume/JD): map each claim to verified implementation/test evidence vs. unverified/pre-research boundaries.
   - **Architecture Deep-Dive Mode** (when learning a codebase purely for engineering/research): focus on end-to-end call chains, design trade-offs, and runtime boundaries.
3. Never fabricate metrics, line numbers, or test results. Record all evidence boundaries explicitly so the downstream ChatGPT tutor enforces them too.

### Stage 2: Build Master Guide & Line-Numbered Source Bundles

Follow [references/source-bundle-spec.md](references/source-bundle-spec.md):
1. Generate a master guide `导学-<Project>.md` covering: project positioning, architecture layers, end-to-end call chains (with Mermaid diagrams), design trade-off table, honest boundary table, build/test entry points, and common pitfalls.
2. Pack core source files into **`00`～`N` flat `.md` bundles** (`8–16` files recommended, `<= 20` default cap for ChatGPT Plus compatibility):
   - `00`: Master guide (`导学-<Project>.md`).
   - `01`: Resume/Goal mapping & Honest Boundary card (or Core Glossary & Entry Map for non-interview mode).
   - `02`～`N`: Topic-grouped source bundles generated via `scripts/pack_repo_bundles.py` (carries repo-relative path, SHA-256, byte/line count, `L0001:` line numbers, dynamic code fences, and built-in PII scanning).

### Stage 3: Generate Project Instructions & Per-Lesson Starter Prompts

Create `GPT网页端学习手册-项目指令与N课开课指令.md` using [references/project-instructions-template.md](references/project-instructions-template.md):
1. Populate all template placeholders (`{{PROJECT_NAME}}`, `{{LEARNING_MODE}}`, `{{BOUNDARY_VERIFIED}}`, `{{BOUNDARY_LIMITS}}`, `{{PACK_RANGE}}`, `{{SOURCE_DIR_NAME}}`, `{{GRILLING_RULE}}`).
2. Design `N` lessons (typically `6–8`, aligned with data-flow stages or resume bullets), each with a suggested chat title, 4-subsection outline (`X.1`–`X.3` + `X.4` grilling), required bundle IDs, and copy-paste starter prompt targeting `X.1`.
3. Include in-lesson quick interaction commands (`继续`, `画成字节框线图`, `进入高压面试拷问`, `生成本课通关卡片`) and instruct the user to paste Instructions into **Project Instructions** (not Memory) and attach `00`～`N` bundles to **Project Sources** via *either* Google Drive *or* local upload (never duplicate both).

### Stage 4: Optional Google Drive Packaging & Direct-Link Indexing

Only execute when the user asks to upload to Google Drive. Follow [references/gdrive-upload-playbook.md](references/gdrive-upload-playbook.md):
1. **Safety Rules**: keep all files private to the user's account (never run public share commands), and **never trash or delete existing Drive folders** without explicit item-by-item user confirmation.
2. Use `scripts/upload_to_gdrive.py` (resumable manifest, `readonly ls` deduplication, `mutate update` for modified files, rate-limit backoff) to populate `<Project>-GPT学习资料包与源码-<YYYYMMDD>/` with `01-GPT项目来源直连包/`, `02-<Project>核心源码目录树/`, root entry docs (`--top-file`), and optional `<Project>-source.zip`.
3. Embed real `https://drive.google.com/file/d/<ID>/view` URLs into each lesson's starter prompt, update the manual in-place, and generate/upload `云端直达索引-<Project>.md`.

### Stage 5: Verification & Honest Multi-Stage Delivery

1. **Local Check**: verify bundle count `<= 20` (unless `--max-files` overridden), 0 PII matches from `pack_repo_bundles.py`, and all embedded Drive URLs exist in the manifest.
2. **Cloud Read-Back Check** (if uploaded): run `gdrive readonly ls` on root and `01-GPT项目来源直连包` (verify exact counts, 0 duplicates), and `gdrive readonly info` on `2–3` raw source files (verify `text/plain` MIME and exact byte size).
3. **Honest Status Report**: explicitly separate:
   - Local study pack & archive verification
   - Google Drive upload & read-back verification (or skipped if local-only)
   - ChatGPT Web Project attachment & Lesson 1 smoke test (pending user action unless verified in browser, including the "partially synced" single-file fallback tip)
