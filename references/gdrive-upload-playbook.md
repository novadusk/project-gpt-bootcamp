# Google Drive 上传、直连与只读核验手册

## 1. 安全边界（必须遵守）

1. **绝不自动删除或移入回收站已有云盘目录**：除非用户明确逐项点名要删的文件夹/文件，否则新建独立顶层目录（如 `<Project>-GPT学习资料包与源码-<YYYYMMDD>`），原样保留云盘现有文件。
2. **绝不公开分享**：不执行 `gdrive mutate share`；所有文件保持用户账号私有（ChatGPT Google Drive 连接器使用用户本人账号权限读取）。
3. **显式可读 MIME**：代码/配置/脚本文件上传时显式指定 `--mime-type`（`.md` → `text/markdown`，`.json` → `application/json`，`.xml/.arxml` → `text/xml`，`.svg` → `image/svg+xml`，其余 `.c/.h/.py/.yaml/.cmake/.sh/.conf/.service/.sql/.toml/.txt`/无后缀 `Makefile` 等 → `text/plain`），避免连接器识别为不可读二进制流。

## 2. 云端目录三层结构

```text
<Project>-GPT学习资料包与源码-<YYYYMMDD>/
├── 01-GPT项目来源直连包/                 # 仅挂接此目录到 ChatGPT Project Sources（<=20 个 .md）
│   ├── 00-导学-<Project>.md
│   ├── 01-诚实边界对照卡.md
│   ├── 02-...md ~ N-...md
│   └── (N+1)-云端直达索引-<Project>.md
├── 02-<Project>核心源码目录树/            # 保持原仓库相对路径，按需通过单文件链接读取
│   └── ...
├── 导学-<Project>.md                     # 通过 --top-file 同步至根目录
├── GPT网页端学习手册-项目指令与N课开课指令.md
├── 云端直达索引-<Project>.md
└── <Project>-source.zip                 # 可选全量源码归档（排除 .git / 构建缓存 / node_modules）
```

## 3. 断点续传、防重复与防限流

使用 `scripts/upload_to_gdrive.py`：
- **增量 Manifest 断点续传**：本地 JSON manifest 记录每个文件的 `sha256`、`id`、`url`、`bytes`，中断后重跑自动跳过未修改文件；
- **修改原地更新**：当本地文件 `sha256` 变化且 manifest 中已有 `id` 时，自动调用 `gdrive mutate update <FILE_ID> <FILEPATH> --mime-type <MIME> --json`，原地替换内容并保持原有分享链接不变，不产生重名副本；
- **重试与创建前查重**：遇 `timeout` / `EOF` / `RATE_LIMIT_EXCEEDED` 重试或新建前，先用 `gdrive readonly ls <PARENT_ID> --json` 核查远端是否已存在同名文件夹或文件并直接复用；
- **低并发节流与退避**：默认 `workers=1`、`0.5s` 请求间隔、带随机 jitter 的指数退避，大幅降低个人 OAuth 触发 Google Drive `defaultPerMinutePerProject` 限流的概率；
- **根目录入口同步**：通过 `--top-file` 参数将 `导学`、学习手册与云端索引一并同步至根目录并记录到 manifest。

## 4. 只读回读核验与网页“已部分同步”兜底

1. 上传完成后，使用 `gdrive readonly ls <ROOT_ID> --max 20 --json` 与 `gdrive readonly ls <PACK_FOLDER_ID> --max 30 --json` 核验数量精确一致且无重名。
2. 使用 `gdrive readonly info <RAW_SRC_ID> --json` 抽查 `2–3` 个源码文件，确认 `mimeType == "text/plain"` 且云端 `size` 等于本地字节数。
3. **网页端兜底**：若 ChatGPT 挂接 `01-GPT项目来源直连包` 时提示“已部分同步 / partially synced”，让用户打开 `(N+1)-云端直达索引-<Project>.md`，复制缺失分册的单文件链接逐个补挂，或在每课开课消息里直接附上该课对应分册及核心源码链接。
