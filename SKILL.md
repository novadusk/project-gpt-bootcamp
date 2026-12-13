---
name: project-gpt-bootcamp
description: >-
  Turn any codebase or a candidate's resume-scoped projects into a structured,
  diagram-heavy, 1-chat-per-lesson ChatGPT Web Project learning pack with
  line-numbered Markdown source bundles, anti-hallucination Project
  Instructions, inline end-of-line code comments, interactive grilling, and
  optional Google Drive direct-link indexing. Supports Resume-First Claim-Sliced
  Mode (extracting only resume-claimed call chains, drilling pain points/role
  boundaries, and bridging to target career directions across multiple repos),
  Single-Project Interview Mode, and Architecture Deep-Dive Mode.
---

# Project GPT Bootcamp

Transform either a candidate's **resume-claimed project chains (across one or multiple repos)** or a standalone codebase into a self-contained ChatGPT Web Project learning system—complete with an architecture/claim guide, line-numbered Markdown source bundles (`8–16` files recommended, `<= 20` default cap), scope-locked anti-hallucination Project Instructions, per-lesson starter prompts, and optional Google Drive packaging.

## When to Use vs. Skip

- **Use** when the user wants to systematically master their **resume projects/internships** for interviews (especially large shared repos where only specific chains belong to the resume), receive a new codebase and learn it lesson-by-lesson on ChatGPT Web, or package readable source bundles onto Google Drive.
- **Skip** for single-file quick questions, isolated bug-fixing, or when the user only wants a brief inline answer in the current chat.

## Learning Modes (Select Mode 1 First When Resume/Interview Is Involved)

1. **Mode 1 — Resume-First Claim-Sliced Mode (`简历驱动精准通关模式`, Default for Resume/Job Prep)**:
   - Follow [references/resume-slicing-playbook.md](references/resume-slicing-playbook.md).
   - **Never dump an entire shared internship/project repo.** Extract claims (`C1, C2, ...`) from the user's finalized resume first (including **open-source patches/PRs** as a dedicated `★★★` high-priority track when present), assign explicit priority stars (`★★★` Core Must-Master / `★★` Supporting & Transfer / `★` Black-Box Overview), reverse-map only the **Minimal Call-Chain Allowlist** (using `--repos` and `:start-end` line slicing when needed), and lock every unmentioned module into `Out-of-Scope`.
   - Explicitly amplify **pain points / high-risk role & metric boundaries** and add a **target career direction transfer bridge** at the end of lessons.
2. **Mode 2 — Single-Project Interview Mastery Mode (`单项目面试深挖模式`)**:
   - Used when studying one complete project end-to-end for interview defense without slicing by a multi-project resume.
3. **Mode 3 — Architecture Deep-Dive Mode (`纯架构吃透模式`)**:
   - Used for pure engineering onboarding or secondary development; focuses on control flow, invariants, and extension points.

## 5-Stage Workflow

### Stage 1: Audit Resume Claims / Codebase & Lock Scope Boundaries

1. **In Mode 1 (Resume-First)**:
   - Read the user's finalized resume (HTML / PDF / Markdown) and extract every technical claim (`C1, C2, ...`) along with its numbers, denominators, and environment conditions.
   - Ask/confirm **at most 2 things if missing**: (a) current pain points or weak/high-risk claims (e.g., team-repo boundaries, unverified edges), and (b) target career direction for cross-domain bridging.
   - For each claim, trace only the minimal **entry → core mechanism/struct → sync/error handling → verification test** across the relevant repo(s), and record everything else in an explicit `Out-of-Scope` list.
2. **In Modes 2 & 3**:
   - Inspect repository layout, build/entry files (`CMakeLists.txt`, `package.json`, `pyproject.toml`, `Makefile`), core execution paths, tests, and existing docs.
3. Never fabricate metrics, line numbers, or test results. Record all verified vs. unverified boundaries explicitly so the downstream ChatGPT tutor enforces them too.

### Stage 2: Build Master Guide & Line-Numbered Source Bundles

Follow [references/source-bundle-spec.md](references/source-bundle-spec.md):
1. Generate a master guide `导学-<Project>.md` covering: positioning (or full-resume narrative arc), architecture/call-chain Mermaid diagrams, **key design decision trade-off table**, **honest boundary table**, build/test entry points, and common pitfalls.
2. Pack core source files (or exact line-range slices) into **`00`～`N` flat `.md` bundles** (`8–16` files recommended, `<= 20` default cap for ChatGPT Plus compatibility):
   - `00`: Master guide (`导学-<Project>.md`).
   - `01`:
     - **Mode 1**: `01-简历主张切片与过关矩阵.md` (Claim-to-Allowlist/Out-of-Scope table, Verified-vs-Boundary redline table, Pain-Point & Target-Direction transfer table).
     - **Mode 2/3**: Resume/JD mapping card or Core Glossary & Entry Map.
   - `02`～`N`: Topic-grouped source bundles generated via `scripts/pack_repo_bundles.py` (supports `--repo` or multi-repo `--repos alias=/path`, `:start-end` line slicing preserving original 1-based `L0001:` numbers, bundle-level `claims`/`focus_points`/`out_of_scope` headers, SHA-256, dynamic code fences, and built-in PII scanning).

### Stage 3: Generate Project Instructions & Per-Lesson Starter Prompts

Create `GPT网页端学习手册-项目指令与N课开课指令.md` using [references/project-instructions-template.md](references/project-instructions-template.md):
1. Populate all template placeholders (`{{PROJECT_NAME}}`, `{{LEARNING_MODE}}`, `{{BOUNDARY_VERIFIED}}`, `{{BOUNDARY_LIMITS}}`, `{{OUT_OF_SCOPE}}`, `{{PAIN_POINTS}}`, `{{CAREER_TARGET}}`, `{{PACK_RANGE}}`, `{{SOURCE_DIR_NAME}}`, `{{GRILLING_RULE}}`).
2. Design `N` lessons (typically `6–10`; in Mode 1, **start each project with a brief Project Global Overview lesson/segment** explaining the complete system's purpose, end-to-end architecture, and where the resume-claimed modules sit with their upstream/downstream interfaces—treating out-of-scope modules as black boxes—before mapping 1–2 resume bullets per deep-dive lesson, and conclude with a cross-project synthesis & mock interview lesson). Give each lesson a suggested chat title, target resume claim(s), 4-subsection outline (`X.1`–`X.3` + `X.4` grilling), required bundle IDs, and copy-paste starter prompt targeting `X.1`.
3. Include quick interaction commands (including 90-second first-person oral script generation and role/metric boundary grilling) and instruct the user to paste Instructions into **Project Instructions** (not Memory) and attach `00`～`N` bundles to **Project Sources** via *either* Google Drive *or* local upload (never duplicate both).

### Stage 4: Optional Google Drive Packaging & Direct-Link Indexing

Only execute when the user asks to upload to Google Drive. Follow [references/gdrive-upload-playbook.md](references/gdrive-upload-playbook.md):
1. **Safety Rules**: keep all files private to the user's account (never run public share commands), and **never trash or delete existing Drive folders** without explicit item-by-item user confirmation.
2. Use `scripts/upload_to_gdrive.py` (supports `--parent-id`, optional `--repo` to skip full raw trees in Resume-First mode, `--allowlist bundles.json` to upload only allowlisted raw files, resumable manifest, `readonly ls` deduplication, `mutate update`, and rate-limit backoff) and pass `--top-file` for root entry docs.
3. Embed real `https://drive.google.com/file/d/<ID>/view` URLs into each lesson's starter prompt, update the manual in-place, and generate/upload `云端直达索引-<Project>.md`.

### Stage 5: Optional ChatGPT Web Automation, Quality Gate & Honest Delivery

1. **Local & Cloud Verification**:
   - **Local Check**: verify bundle count `<= 20` (unless `--max-files` overridden), 0 PII matches from `pack_repo_bundles.py`, and all embedded Drive URLs exist in the manifest.
   - **Cloud Read-Back Check** (if uploaded): run `gdrive readonly ls` on root and `01-GPT项目来源直连包` (verify exact counts, 0 duplicates); if raw source tree was uploaded, run `gdrive readonly info` on `2–3` raw source files (verify `text/plain` MIME and exact byte size).
2. **Optional ChatGPT Web Automation & 6-Point Quality Gate** (only when the user asks to create Projects and/or pre-run lessons in the browser):
   - Follow [references/chatgpt-web-automation-playbook.md](references/chatgpt-web-automation-playbook.md) using the user's logged-in browser tool (e.g., `ego-browser`).
   - Create fresh isolated Projects without touching old courses, apply uniform naming prefix and icon color (e.g., yellow if requested), fill **Project Instructions** (not Memory), attach **Project Sources** (either Drive or local, resolving any "partially synced" warning), and optionally pre-run lessons `X.1`–`X.3` + prime `X.4` Question 1 while enforcing the **6-point Quality Audit Gate** (source-read confirmation, `★★★/★★/★` priority stars, dual diagrams with zero garbled chars, `Lxxxx` end-of-line Chinese comments + fault-deletion analysis, zero Out-of-Scope drift/hallucination, single-section interactive pacing) with resumable state in `web-run-state.json`.
3. **Honest Status Report**: explicitly separate:
   - Local study pack & archive verification
   - Google Drive upload & read-back verification (or skipped if local-only)
   - ChatGPT Web Project creation, source sync, and per-lesson Quality Audit results (or pending user action if browser automation was not requested)
