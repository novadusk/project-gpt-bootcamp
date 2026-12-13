# project-gpt-bootcamp

> **一句话介绍**：把你的**简历核心项目/实习链路（支持跨多仓库精准切片）**或任意代码仓库，一键打包成 **ChatGPT 网页端「一个对话学一课」** 的沉浸式通关资料包——带精确原行号、双轨图解、代码行尾中文注释、口播示范与高压连环拷问，不再被网页端文件上限、无关冗余代码和 AI 胡编乱造坑到。

---

## 1. 为什么做这个工具？

直接把一个几十上百个文件的代码仓库（尤其是多人协作的实习大仓库）丢给 ChatGPT 网页端学习，通常会遇到四个痛点：
1. **学偏了、摊大饼**：真实实习仓库上千个文件，简历只写了其中两三条底层链路；全仓传上去后，复习精力全被外围无关模块摊薄；
2. **传不上去**：ChatGPT Project 来源限制在 **20～25 个文件**左右，源码一多根本传不全；
3. **容易胡编**：文件太多或只读到片段时，AI 经常自己编造函数名、行号和运行结果；
4. **讲不出口**：要么一次吐出几千字抓不住重点，要么没有逐行注释、边界防守和 90 秒第一人称口播训练，面试官一追问就露馅。

**`project-gpt-bootcamp` 提供三种模式，求职备战默认优先走「简历驱动精准通关模式（Resume-First）」：**

```mermaid
flowchart LR
    A["简历原句 + 痛点/目标方向"] --> B["1. 反推最小源码白名单 + 锁定 Out-of-Scope"]
    B --> C["2. 多仓/行区间精准打包 (<=20 份带 Lxxxx 行号 .md)"]
    C --> D["3. 生成防发散项目指令与逐课开课词"]
    D --> E{"选择接入方式"}
    E -- "本地直传" --> F["拖进 ChatGPT Project 开始学"]
    E -- "云盘直连" --> G["4. 断点续传到 Google Drive 并回填直链"]
    G --> F
```

---

## 2. 学起来是什么体验？

- **先全局鸟瞰，再精准切片，星级标重点（Resume-First）**：每个项目先安排 1 节「项目全局总览」（讲清完整项目做什么、整体架构与你负责模块的上下游坐标，外围模块只讲黑盒职责），随后严格以定稿简历的每一条 bullet 为大纲深钻白名单源码，并用 **`★★★ / ★★ / ★`** 标清面试权重；支持**开源贡献 Patch 5 维专项拆解**、跨多仓库联合打包（`--repos`）和行区间切片（`:start-end`，保留原文件 `Lxxxx` 行号），未写在简历里的模块内部代码一律列为 `Out-of-Scope` 不发散。
- **可选网页端全自动建项、预跑课程与 6 项硬质检**：支持配合已登录浏览器（如 `ego-browser`）自动在 ChatGPT 网页端独立新建新版 Project（保留旧课不动、统一自定义项目图标颜色）、写入项目指令、挂载来源，并可按课自动预跑 `X.1`～`X.3`、停在 `X.4` 第 1 问等你上线互动，且每小节强制过 6 项质量审查闸门（真实读源、星级标注、双图无乱码、行尾注释、零越界幻觉、单节互动感），断点续跑不重做。
- **痛点补强 + 目标方向迁移**：针对薄弱点、团队仓库角色边界、指标统计口径专门强化；每课结尾可横向映射到你的下一阶段目标方向（如驱动/系统向更高阶硬件或架构迁移）。
- **1 个对话 = 1 堂课**：每课拆成 4 小节（`X.1`～`X.3` 讲原理与源码，`X.4` 做连环拷问），每次只讲一个小节，等你回复 `继续` 再往下走。
- **双图配合，不靠脑补**：每节至少配 2 张图（Mermaid 宏观架构/时序图 + 对齐的字符框线图展示内存/结构体/时间轴），彻底告别看不懂的纯文字和方框乱码。
- **代码行尾直接写中文注释**：保留原始代码和 `L0001:` 行号，直接在每一行关键代码末尾用 `//` 或 `#` 写清“这行干嘛、为什么这么写”，底下再附 2~3 条“删掉/写错会出什么 Bug”。
- **三种模式自由切换**：
  - **简历驱动精准通关模式（Resume-First）**：按“90 秒第一人称口播 → 机制取舍与删行破坏 → 行级与数字口径核查 → 角色边界防守与目标方向迁移”4 阶高压检验，输出可背诵的【简历口播通关卡】；
  - **单项目面试深挖模式**：单仓库完整项目答辩，3 层连环追问 + STAR 口播示范；
  - **纯架构吃透模式**：不强行套面试话术，专注控制流、并发边界与二次开发改造。
- **自动防泄密**：打包脚本默认扫描手机号、邮箱、本机绝对路径和常见 Token，防止隐私不小心传出去。

---

## 3. 快速安装（给你的 AI Agent 用）

把仓库克隆到你使用的 Agent 技能目录即可（支持 Antigravity、Gemini CLI、OpenAI Codex、DeepSeek Harness 等）：

```bash
# 1. 安装到 Antigravity / Gemini CLI
git clone https://github.com/novadusk/project-gpt-bootcamp.git ~/.gemini/config/skills/project-gpt-bootcamp

# 2. 如果你同时用 OpenAI Codex (GPT) 或 DeepSeek Harness，建个软链接共享即可
ln -s ~/.gemini/config/skills/project-gpt-bootcamp ~/.codex/skills/project-gpt-bootcamp
ln -s ~/.gemini/config/skills/project-gpt-bootcamp ~/.dsh/skills/project-gpt-bootcamp
```

**怎么触发？**
- 针对简历备战（推荐）：
  > “用 `project-gpt-bootcamp` 按我现在的简历做 Resume-First 精准切片课程，重点补强我的角色边界和底层链路，把无关模块排除掉。”
- 针对单个新项目：
  > “用 `project-gpt-bootcamp` 帮我把这个项目整理成 ChatGPT 网页端学习资料包。”

---

## 4. 单独使用打包/上传脚本

如果你只想自己手动运行里面的 Python 工具（只需 Python 3，无额外第三方包依赖）：

### 4.1 单仓或多仓 + 行区间切片打包成带行号的 Markdown 分册（默认 `<= 20` 个文件）

先写一个 `bundles.json` 分组清单（`claims`、`focus_points`、`out_of_scope` 与 `:start-end` 行区间均可选）：

```json
[
  {
    "filename": "02-core-sync.md",
    "title": "第 2 课：核心调度与并发同步",
    "claims": ["简历原句 1：基于原子 CAS 自旋锁保障多核互斥..."],
    "focus_points": ["Acquire/Release 内存序", "区分团队底座与个人实现边界"],
    "out_of_scope": ["外围业务协议栈", "无关仿真脚本"],
    "files": [
      "repo_a:src/spinlock.c",
      "repo_a:src/lockstep.c:1-220",
      {"repo": "repo_b", "path": "driver/pci_dev.c", "lines": [1, 275], "note": "核心 PCIe 驱动"}
    ]
  }
]
```

运行打包脚本（自动保留真实 `Lxxxx:` 行号、算 SHA-256、跳过二进制文件、并做隐私扫描）：

```bash
# 多仓精准切片模式（单仓也可继续用 --repo /path/to/repo）
python3 scripts/pack_repo_bundles.py \
  --repos repo_a=/path/to/repo_a \
  --repos repo_b=/path/to/repo_b \
  --spec bundles.json \
  --out ./gpt-upload-pack
```

### 4.2 上传到 Google Drive（可选，需本机已配好 `gdrive` CLI）

支持断点续传、修改后原地更新（保持原链接不变）、挂载到指定父目录（`--parent-id`）、跳过全量源码树或仅传白名单文件（`--allowlist`）：

```bash
# Resume-First 精简上传（只传分册与入口文档，挂到指定父文件夹，不扫全量无关仓库）
python3 scripts/upload_to_gdrive.py \
  --folder-name "Resume-GPT通关课程" \
  --parent-id "<可选父文件夹ID>" \
  --pack-dir ./gpt-upload-pack \
  --top-file ./导学-简历通关.md \
  --top-file ./GPT网页端学习手册.md \
  --manifest ./gdrive-manifest.json
```

---

## 5. 目录结构

```text
project-gpt-bootcamp/
├── SKILL.md                                    # Skill 入口、3 种模式与 5 步工作流
├── README.md                                   # 中文使用说明（本文件）
├── LICENSE                                     # MIT 开源协议
├── references/
│   ├── resume-slicing-playbook.md              # 简历精准切片、星级优先级与开源补丁专项规范
│   ├── project-instructions-template.md        # ChatGPT 项目指令通用模板（含范围锁定与 3 套拷问预设）
│   ├── source-bundle-spec.md                   # 多仓/行区间切片、分册命名与脱敏规范
│   ├── gdrive-upload-playbook.md               # Google Drive 安全上传（支持 --parent-id / --allowlist）与核验
│   └── chatgpt-web-automation-playbook.md      # ChatGPT 网页端独立建项、统一图标、逐课预跑与 6 项质检规范
└── scripts/
    ├── pack_repo_bundles.py                    # 支持多仓与行区间切片的 Lxxxx 分册打包 + 脱敏扫描器
    └── upload_to_gdrive.py                     # 断点续传 Google Drive 上传脚本
```

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
