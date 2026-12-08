# project-gpt-bootcamp

> **一句话介绍**：把任何陌生代码仓库一键打包成 **ChatGPT 网页端「一个对话学一课」** 的沉浸式学习资料包——自动带精确行号、多图讲解、代码行尾中文注释和面试连环拷问，不再被网页端上传文件上限和 AI 胡编乱造坑到。

---

## 1. 为什么做这个工具？

直接把一个几十上百个文件的代码仓库丢给 ChatGPT 网页端学习，通常会遇到三个痛点：
1. **传不上去**：ChatGPT Project 来源限制在 **20～25 个文件**左右，源码一多根本传不全；
2. **容易胡编**：文件太多或只读到片段时，AI 经常自己编造函数名、行号和运行结果；
3. **学不透、讲不干脆**：要么一次吐出几千字抓不住重点，要么只贴干巴巴的文字和裸代码，没有流程图、没有逐行注释，面试一追问就露馅。

**`project-gpt-bootcamp` 帮你自动搞定这整套流程：**

```mermaid
flowchart LR
    A["任意本地代码仓库"] --> B["1. 盘点源码与真实边界"]
    B --> C["2. 打包成 <=20 份带行号 Markdown"]
    C --> D["3. 生成项目指令与逐课开课词"]
    D --> E{"选择接入方式"}
    E -- "本地直传" --> F["拖进 ChatGPT Project 开始学"]
    E -- "云盘直连" --> G["4. 断点续传到 Google Drive 并生成索引"]
    G --> F
```

---

## 2. 学起来是什么体验？

- **1 个对话 = 1 堂课**：每课拆成 4 小节（`X.1`～`X.3` 讲原理与源码，`X.4` 做三层连环拷问），每次只讲一个小节，等你回复 `继续` 再往下走。
- **双图配合，不靠脑补**：每节至少配 2 张图（Mermaid 宏观架构/时序图 + 对齐的字符框线图展示内存/结构体/时间轴），彻底告别看不懂的纯文字和方框乱码。
- **代码行尾直接写中文注释**：保留原始代码和 `L0001:` 行号，直接在每一行关键代码末尾用 `//` 或 `#` 写清“这行干嘛、为什么这么写”，底下再附 2~3 条“写错会出什么 Bug”。
- **两种模式切换**：
  - **面试通关模式**：`X.4` 由 AI 扮演严格面试官，一次一问连环追问 3 层，打分并给可背诵的 STAR 口播示范；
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

**怎么触发？** 打开任意新项目目录，直接对你的 AI 说：
> “用 `project-gpt-bootcamp` 帮我把这个项目整理成 ChatGPT 网页端学习资料包。”

---

## 4. 单独使用打包/上传脚本

如果你只想自己手动运行里面的 Python 工具（只需 Python 3，无额外第三方包依赖）：

### 4.1 把源码打包成带行号的 Markdown 分册（默认 `<= 20` 个文件）

先写一个 `bundles.json` 分组清单：

```json
[
  {
    "filename": "02-core-engine.md",
    "title": "第 2 课：核心引擎与状态机",
    "summary": "包含主循环与持久化状态机实现。",
    "files": ["src/engine.c", "include/engine.h"]
  }
]
```

然后运行打包脚本（自动加 `L0001:` 行号、算 SHA-256、跳过二进制文件、并做隐私扫描）：

```bash
python3 scripts/pack_repo_bundles.py \
  --repo /path/to/your-repo \
  --spec bundles.json \
  --out ./gpt-upload-pack
```

### 4.2 上传到 Google Drive（可选，需本机已配好 `gdrive` CLI）

支持断点续传、修改后原地更新（保持原链接不变）和防限流自动重试：

```bash
python3 scripts/upload_to_gdrive.py \
  --folder-name "MyProject-GPT学习资料包" \
  --pack-dir ./gpt-upload-pack \
  --repo /path/to/your-repo \
  --top-file ./导学-MyProject.md \
  --top-file ./GPT网页端学习手册.md \
  --manifest ./gdrive-manifest.json
```

---

## 5. 目录结构

```text
project-gpt-bootcamp/
├── SKILL.md                                    # Skill 入口与 5 步工作流
├── README.md                                   # 中文使用说明（本文件）
├── LICENSE                                     # MIT 开源协议
├── references/
│   ├── project-instructions-template.md        # ChatGPT 项目指令通用模板
│   ├── source-bundle-spec.md                   # 分册命名、行号格式与脱敏规范
│   └── gdrive-upload-playbook.md               # Google Drive 安全上传与核验规范
└── scripts/
    ├── pack_repo_bundles.py                    # 带行号 Markdown 分册打包 + 脱敏扫描器
    └── upload_to_gdrive.py                     # 断点续传 Google Drive 上传脚本
```

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
