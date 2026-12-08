# project-gpt-bootcamp

Turn any unfamiliar codebase or project into a structured, diagram-heavy, **1-chat-per-lesson** ChatGPT Web Project learning pack—complete with line-numbered Markdown source bundles (`<= 20` files for Plus compatibility), anti-hallucination Project Instructions, inline end-of-line code comments, interactive 3-layer grilling, and optional Google Drive direct-link indexing.

## Why This Skill Exists

When onboarding onto a large codebase or preparing for deep technical interviews using **ChatGPT Web Projects**, uploading 100+ raw source files often hits the Project Sources file-count cap (`20–25` files) or causes "partially synced" retrieval gaps and line-number hallucinations.

`project-gpt-bootcamp` solves this with a 5-stage workflow:

```mermaid
flowchart LR
    R["Target Repository"] --> A["Stage 1: Audit & Honest Boundaries"]
    A --> B["Stage 2: Master Guide + <=20 Line-Numbered .md Bundles"]
    B --> C["Stage 3: Project Instructions + N Lesson Prompts"]
    C --> D{"Cloud Sync?"}
    D -- "Local Upload" --> E["Stage 5: PII Scrub & Ready for ChatGPT Web"]
    D -- "Google Drive" --> F["Stage 4: Resumable Upload + Direct-Link Index"]
    F --> E
```

## Key Features

- **ChatGPT Project Compatible Bundles (`<= 20` files)**: `scripts/pack_repo_bundles.py` merges source files by lesson/module into flat Markdown bundles with `L0001:` 1-based line numbers, SHA-256 checksums, dynamic backtick fencing (safe for embedded `.md` docs), binary auto-skipping, and built-in PII/secret scanning.
- **Anti-Hallucination Project Instructions**: Enforces citing `repo/path` + `Lxxxx`, listing actually read files (`full / snippet / unread`), and separating verified implementation evidence from unverified/stub boundaries.
- **Dual-Track Visuals + Inline End-of-Line Comments**:
  - Macro architecture/sequence diagrams via Mermaid (`flowchart` / `sequenceDiagram`) + aligned Unicode/ASCII box diagrams for structs, memory layouts, and timelines (zero CJK garbled boxes; `matplotlib` optional).
  - Real code snippets keep original `Lxxxx` line numbers with concise Chinese end-of-line comments (`// ...` or `# ...`) explaining *what + why*, followed by 2–3 failure/interview takeaways.
- **Two Learning Modes**:
  - **Interview Mastery Mode**: 3-layer one-question-at-a-time grilling (`Design & Trade-offs` -> `Struct/Metric Deep-Dive` -> `Fault Injection & Honest Boundary`) with `0–10` scoring and first-person STAR/engineering model answers.
  - **Architecture Deep-Dive Mode**: Control-flow, concurrency/edge-case, and extensibility grilling for pure engineering onboarding.
- **Resumable Google Drive Uploader**: `scripts/upload_to_gdrive.py` uses the `gdrive` CLI with incremental JSON manifests, `readonly ls` deduplication, in-place `mutate update` for modified files, explicit readable MIME types (`text/plain`, `text/markdown`), and jittered rate-limit backoff.

## Repository Layout

```text
project-gpt-bootcamp/
├── SKILL.md                                    # Agent skill entrypoint & 5-stage workflow
├── README.md                                   # Documentation
├── LICENSE                                     # MIT License
├── .gitignore
├── references/
│   ├── project-instructions-template.md        # Copy-paste ChatGPT Project Instructions template
│   ├── source-bundle-spec.md                   # Bundle numbering, L0001 format, & PII scrub rules
│   └── gdrive-upload-playbook.md               # Safe Drive layout, MIME rules, & read-back checks
└── scripts/
    ├── pack_repo_bundles.py                    # Line-numbered Markdown bundler + PII scanner
    └── upload_to_gdrive.py                     # Resumable, rate-limit-aware Google Drive uploader
```

## Installation (Agent Skill)

Clone into your agent's global skills directory (or symlink it):

```bash
# Antigravity / Gemini CLI
git clone https://github.com/novadusk/project-gpt-bootcamp.git ~/.gemini/config/skills/project-gpt-bootcamp

# Codex (optional symlink)
ln -s ~/.gemini/config/skills/project-gpt-bootcamp ~/.codex/skills/project-gpt-bootcamp
```

## Standalone CLI Usage

### 1. Pack Repository into Line-Numbered Bundles

Create a `bundles.json` spec:

```json
[
  {
    "filename": "02-core-engine.md",
    "title": "Lesson 2: Core Engine & State Machine",
    "summary": "Core runtime loop and persistence state machine.",
    "files": ["src/engine.c", "include/engine.h"]
  }
]
```

Run the packer (enforces `<= 20` files and scans for PII/secrets by default):

```bash
python3 scripts/pack_repo_bundles.py \
  --repo /path/to/repo \
  --spec bundles.json \
  --out ./gpt-upload-pack
```

### 2. Optional Google Drive Upload (`gdrive` CLI required)

```bash
python3 scripts/upload_to_gdrive.py \
  --folder-name "MyProject-GPT-Study-Pack" \
  --pack-dir ./gpt-upload-pack \
  --repo /path/to/repo \
  --top-file ./导学-MyProject.md \
  --top-file ./GPT网页端学习手册.md \
  --manifest ./gdrive-manifest.json
```

## License

[MIT](LICENSE)
