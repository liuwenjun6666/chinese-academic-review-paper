# Chinese Academic Review Paper Skill

一个面向中文综述论文的 Codex / DeepSeek Harness Skill，用于起草、修订和自动校验约 3500 字的学术综述。

当前版本为 **v1.5.0**。版本遵循语义化版本规则，记录见 [CHANGELOG.md](CHANGELOG.md)，机器可读版本号见 [VERSION](VERSION)。

## 版本与下载

| 版本 | 状态 | 发布日期 | 下载 | 主要变化 |
| --- | --- | --- | --- | --- |
| **v1.5.0** | **最新稳定版** | 2026-12-30 | [下载 ZIP](https://github.com/liuwenjun6666/chinese-academic-review-paper/archive/refs/tags/v1.5.0.zip) · [Release](https://github.com/liuwenjun6666/chinese-academic-review-paper/releases/tag/v1.5.0) | 主文参考文献不显示 DOI，另建同编号文献与 DOI 清单并自动校验 |
| v1.4.0 | 历史版本 | 2026-12-30 | [下载 ZIP](https://github.com/liuwenjun6666/chinese-academic-review-paper/archive/refs/tags/v1.4.0.zip) · [Release](https://github.com/liuwenjun6666/chinese-academic-review-paper/releases/tag/v1.4.0) | 除引言和结尾收束节外设置二级标题，并检查每个二级标题下是否有内容 |
| v1.3.0 | 历史版本 | 2026-12-27 | [下载 ZIP](https://github.com/liuwenjun6666/chinese-academic-review-paper/archive/refs/tags/v1.3.0.zip) · [Release](https://github.com/liuwenjun6666/chinese-academic-review-paper/releases/tag/v1.3.0) | 规范正文主题式标题，将结论与展望或建议合并为结尾收束节 |
| v1.2.0 | 历史版本 | 2026-12-27 | [下载 ZIP](https://github.com/liuwenjun6666/chinese-academic-review-paper/archive/refs/tags/v1.2.0.zip) · [Release](https://github.com/liuwenjun6666/chinese-academic-review-paper/releases/tag/v1.2.0) | 增加近五年文献硬性检查，支持在用户原 Word 文件上保留格式并做最小范围修改 |
| v1.1.1 | 历史版本 | 2026-12-26 | [下载 ZIP](https://github.com/liuwenjun6666/chinese-academic-review-paper/archive/refs/tags/v1.1.1.zip) · [Release](https://github.com/liuwenjun6666/chinese-academic-review-paper/releases/tag/v1.1.1) | 新增版本状态、发布日期、ZIP 下载和主要变化汇总表 |
| v1.1.0 | 历史版本 | 2026-12-26 | [下载 ZIP](https://github.com/liuwenjun6666/chinese-academic-review-paper/archive/refs/tags/v1.1.0.zip) · [Release](https://github.com/liuwenjun6666/chinese-academic-review-paper/releases/tag/v1.1.0) | 强化摘要逻辑、正文证据和空泛表达检查规则 |
| v1.0.0 | 历史版本 | 2026-12-26 | [下载 ZIP](https://github.com/liuwenjun6666/chinese-academic-review-paper/archive/refs/tags/v1.0.0.zip) · [Release](https://github.com/liuwenjun6666/chinese-academic-review-paper/releases/tag/v1.0.0) | 首次公开发布中文综述论文写作与校验 Skill |

## Skill 功能

- 生成 10 至 20 个字的陈述式标题，避免冒号和破折号式副标题。
- 正文使用简洁的主题式章节标题，直接标明对象、技术路线或验证环节。
- 不把“研究进展、挑战与展望”等总题语言机械复制到每节，不用评价性谓语或口号命名章节。
- 除引言及结论、展望、结语等结尾收束节外，每个正文部分均设置二级标题，并为每个二级标题写出对应内容。
- 将结论、应用瓶颈、建议和未来方向按内容合并为“结论与建议”或“结论与展望”等结尾收束节。
- 同时生成中文摘要、英文摘要、中文关键词和英文关键词。
- 按背景、本文工作、比较对象、主要发现、限制与建议组织摘要，减少名词堆叠。
- 要求正文写清具体场景、方法、结果和局限，并用动词交代研究过程。
- 默认校验中英文关键词各 5 个，并保留“关键词：”和“Keywords:”标签。
- 按课程评分标准控制格式结构、文献质量、文献数量和综述内容四类质量。
- 要求正式出版文献，默认总量至少 8 篇、外文文献至少 3 篇，并优先 EI、SCI、一级核心或领域权威期刊。
- 默认要求全部参考文献位于当前年份及之前四个日历年内，自动报告超出近五年范围的条目。
- 按正文首次出现顺序编排参考文献，检查跳号、漏引和文后未引用条目。
- 主文参考文献不显示 DOI，并按相同编号另建“参考文献与DOI清单”记录核验后的 DOI。
- 检查结论是否包含作者自己的比较判断，避免只复述文献。
- 修改用户提供的 Word 文档时保留其摘要、关键词、图片、目录、段落样式和非目标内容，只改任务相关部分。
- 附带只依赖 Python 标准库的 Markdown 校验脚本。

## 目录说明

```text
.
├── SKILL.md
├── VERSION
├── CHANGELOG.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   └── scoring-rubric.md
└── scripts/
    └── validate_review.py
```

`SKILL.md` 是 Skill 的工作指令。`references/scoring-rubric.md` 保存评分权重、文献门槛、核验方法和观点质量要求。`scripts/validate_review.py` 负责确定性结构校验。

## 安装到 Codex

Codex 默认从 `$CODEX_HOME/skills` 读取用户级 Skill，未设置 `CODEX_HOME` 时通常为 `~/.codex/skills`。

### macOS 或 Linux

```bash
codex_home="${CODEX_HOME:-$HOME/.codex}"
mkdir -p "$codex_home/skills"
git clone https://github.com/liuwenjun6666/chinese-academic-review-paper.git \
  "$codex_home/skills/chinese-academic-review-paper"
```

### Windows PowerShell

```powershell
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$skillTarget = Join-Path $codexHome "skills\chinese-academic-review-paper"
New-Item -ItemType Directory -Force (Split-Path $skillTarget) | Out-Null
git clone https://github.com/liuwenjun6666/chinese-academic-review-paper.git $skillTarget
```

安装后开启新的 Codex 会话，或刷新当前会话的 Skill 列表。显式调用方式如下。

```text
使用 $chinese-academic-review-paper 撰写一篇约3500字的中文综述论文。
```

## 安装到 DeepSeek Harness

DeepSeek Harness 的命令行工具为 `dsh`。用户级 Skill 目录为 `$DSH_HOME/skills`，未设置 `DSH_HOME` 时默认是 `~/.dsh/skills`。项目级目录是当前项目下的 `.dsh/skills`。

### 安装到用户级目录

macOS 或 Linux 可执行以下命令。

```bash
dsh_home="${DSH_HOME:-$HOME/.dsh}"
mkdir -p "$dsh_home/skills"
git clone https://github.com/liuwenjun6666/chinese-academic-review-paper.git \
  "$dsh_home/skills/chinese-academic-review-paper"
```

Windows PowerShell 可执行以下命令。

```powershell
$dshHome = if ($env:DSH_HOME) { $env:DSH_HOME } else { Join-Path $HOME ".dsh" }
$skillTarget = Join-Path $dshHome "skills\chinese-academic-review-paper"
New-Item -ItemType Directory -Force (Split-Path $skillTarget) | Out-Null
git clone https://github.com/liuwenjun6666/chinese-academic-review-paper.git $skillTarget
```

### 安装到单个项目

在目标项目根目录运行以下命令。

```bash
mkdir -p .dsh/skills
git clone https://github.com/liuwenjun6666/chinese-academic-review-paper.git \
  .dsh/skills/chinese-academic-review-paper
```

安装后启动新的 `dsh` 会话或重启 DeepSeek Harness。可在会话中明确要求它使用 `chinese-academic-review-paper`。

## 使用方法

可直接提出完整论文任务。

```text
使用 $chinese-academic-review-paper，围绕某个现代农业或工程技术主题，写一篇约3500字综述论文，并生成 Word 文档。
```

也可要求 Skill 只修订已有稿件。

```text
使用 $chinese-academic-review-paper 修改这篇综述。标题改为10至20字的陈述式短语，补齐英文摘要，中英文关键词各5个，并检查引用首次出现顺序。
```

## 自动校验

校验脚本需要 Python 3.9 或更高版本，不依赖第三方包。将论文保存为 Markdown 后运行以下命令。

```bash
python scripts/validate_review.py path/to/review.md
```

脚本默认检查标题 10 至 20 字、中英文摘要、中英文关键词各 5 个、标题和正文标点限制、正文标题是否照搬“研究进展”后缀、除引言和结尾收束节外各正文部分是否设置二级标题且标题下有内容、相邻的结论与展望或建议是否合并、参考文献编号完整性、主文参考文献是否显示 DOI、参考文献是否位于近五个日历年内，以及正文首次引用是否始终按 1、2、3 连续排列。

若用户明确要求不同数量，可通过参数调整本次校验目标。

```bash
python scripts/validate_review.py path/to/review.md \
  --title-min 12 \
  --title-max 18 \
  --keywords 4 \
  --recent-years 5 \
  --current-year 2026
```

校验通过时会输出 `PASS`。修改论文后应重新运行。结构校验不能替代文献元数据和收录等级的来源核验。

## 更新

仓库主分支保存当前版本，每个发布版本使用 `v主版本.次版本.修订版本` 标签。

```bash
git -C path/to/chinese-academic-review-paper pull --ff-only
```

版本号采用语义化版本规则。

- 修订版本用于文字修正、错别字修复和兼容性小改动。
- 次版本用于新增写作规则、校验能力或兼容的参数。
- 主版本用于规则发生不兼容变化或指定兼容基线升级。

更新后请记录在 `CHANGELOG.md` 中，并同步修改 `VERSION`、`SKILL.md` 的 `metadata.version` 和 GitHub 发布标签。
