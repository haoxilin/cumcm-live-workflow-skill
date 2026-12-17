# cumcm-live-workflow-skill

一套面向 AI Agent 的数学建模竞赛全流程 Skill，支持**国赛（CUMCM）**与**美赛（MCM/ICM）**自动切换。涵盖环境自检、读题建模、出图排版（LaTeX）、交叉审阅、结果表校验、AI 合规自查与打包提交。

## 核心功能

- **全流程执行**：环境自检 → 读题与格式核对 → 逐问建模与出图 → LaTeX 论文撰写 → 交叉审阅 → 填写结果表 → AI 合规终审 → 清理打包。
- **国赛 / 美赛自适应**：技能名保持 `cumcm-live-workflow` 不变，按对话指令或 `.mcm_env.json` / `.competition` 自动切换 `cumcm` 或 `mcm` 模式（未指定时只追问一次）。语言、页数限制、字号、首页与目录要求、附录源码策略及 AI 使用说明位置会随模式联动切换，避免混用格式。
- **双引擎环境自检**：通过 `scripts/env_check.ps1` 实测本机 MATLAB（`matlab -batch`）和 Python 科学计算栈、LaTeX 及 PDF 工具链，并将结果写入 `.mcm_env.json`；发现缺失依赖时，经确认后引导安装。
- **内置质检与去 AI 味**：提供结果表行映射校验、PDF 排版与关键数字体检、敏感性实验框架与引用检查脚本，配合去 AIGC 特征清单和 AI 自查表终审框架。

## 快速开始

### 1. 准备本地环境

- **计算引擎（二选一）**：
  - **MATLAB**（推荐，脚本会自动探测可用性）
  - **Python 3.12+**：常用依赖 `numpy`、`scipy`、`pandas`、`matplotlib`、`openpyxl`（可选 `scikit-learn`、`black`）
  > 国内 pip 可使用清华镜像：`pip install <包名> -i https://pypi.tuna.tsinghua.edu.cn/simple`
- **论文排版**：**MiKTeX** 或 **TeX Live**（含 `xelatex` 与 `ctex` 宏包；中文排版需系统自带宋体/黑体）。可选安装 `poppler`（`pdftotext` / `pdftoppm`）用于 PDF 文本与页面提取检查。

### 2. 安装 Skill

#### 方式一：让 Agent 自己装（推荐）

不用手动拷贝文件，把下面这段直接发给你的 Agent：

```text
请把数学建模 Skill 装到你自己的 skills 目录，并自证装好：
1) 把 https://github.com/haoxilin/cumcm-live-workflow-skill 克隆到临时目录（只需 cumcm-live-workflow/ 子目录）；
2) 复制到你的 skills 根目录（如 ~/.dsh/skills/cumcm-live-workflow），然后重载技能列表；
3) 确认你能列出 skill 名 `cumcm-live-workflow`；
4) 跑 `scripts/env_check.ps1 -ProjectRoot <我的题目目录>`，把「竞赛模式 / 推荐引擎 / 缺失项」报给我。
```

装完让它自证三件事，缺一件就是没装好：**技能名可见 → 脚本能跑 → `.mcm_env.json` 已生成**。

#### 方式二：手动放进 skills 目录

把 `cumcm-live-workflow/` 整个文件夹复制到对应目录，然后重载（如 `/reload-skills`、重启会话或重开 IDE）：

| Agent | 常见 skills 目录 |
|---|---|
| **DeepSeek Harness（DSH）** | `~/.dsh/skills/` |
| **Claude Code** | `~/.claude/skills/` 或项目内 `.claude/skills/` |
| **Codex CLI（OpenAI）** | `~/.codex/skills/` |
| **opencode** | 项目内 `.opencode/`，全局 `~/.config/opencode/`（agent / skill 定义在此，具体子目录以官方文档为准） |
| **Cursor** | 项目内 `.cursor/skills/` |
| **Windsurf** | 项目内 `.windsurf/skills/` |
| **Google Antigravity** | 项目内 `.agents/`（`AGENTS.md`、`rules/`；skills 子目录以官方文档为准） |
| **Cline** | `~/.cline/skills/` |
| **Roo Code** | `~/.roo/skills/` |
| **Gemini CLI** | 走扩展机制（`gemini extensions install <仓库地址>`），目录以其官方文档为准 |
| **WorkBuddy** | 以官方文档为准（多为 `~/.workbuddy/skills/` 一类约定） |
| **zcode** | 以官方文档为准（多为 `~/.zcode/skills/` 一类约定） |
| **Trae / Qwen Code / 通义灵码等** | `~/.<agent>/skills/` 一类约定，以其官方文档为准 |
| **Hermes** | 桌面版 `data\hermes-home\skills\software-development\`；CLI 版 `~/.hermes/skills/` |

> 各 Agent 的目录名和重载方式随版本变化，**以官方文档为准**；装完用一句「列一下你读到的 skill 名」验证最稳。

#### 方式三：不安装，直接加载

Agent 不支持 skills 机制时，在对话开头让它读取 `cumcm-live-workflow/SKILL.md` 并按其中流程执行即可（功能等价，只是不会自动出现在技能列表里）。

### 3. 开始使用

把题面、官方格式要求和附件放到项目目录（例如 `2024A/`），然后向 Agent 发起任务，例如：

> 按 `cumcm-live-workflow` 技能执行，本次是国赛（或美赛）。材料在 `2024A/` 目录下，请先检查环境，再开始读题并完成全流程。

常见触发场景：
- 完整做真题或备赛模拟（“按竞赛标准走完流程”“完整做真题”）
- 单独检查本地工具链（“环境检查”“准备环境”）
- 对已有成稿做合规检查与整改（“按 AI 自查表审查”“论文终审整改”）

## 使用前需要自己准备的材料

仓库里的 `硬性要求/` 和 `参考材料/` 默认是空的。因为每届比赛的格式规范和 AI 使用规定都会调整，本仓库不打包往届官方文件，以免误用旧规则导致整篇返工。开跑前请按参赛模式自行补充：

| 材料 | 放置位置 | 说明 |
|---|---|---|
| 当届官方格式规范、AI 使用规定、提交说明 | `硬性要求/` | 国赛从 `www.mcm.edu.cn` 获取，美赛从 `contest.comap.com` 获取 |
| 赛题原文（PDF/Word）、附件与结果模板（如 `result*.xlsx`） | `参考材料/` | 模板文件只读，填写时另存，不覆盖原附件 |
| 2 篇以上同类型获奖论文、核心方法学文献 | `参考材料/` | 用于对齐结构规范与参数出处 |
| 队友或指导老师的审阅意见（可选） | `评审处置.md` | 供后期多轮修改对照落实 |

## 实战建议

- **分轮迭代**：第一轮先跑通“数据 → 模型 → 图表 → PDF”并保留 `main_R1.pdf` 作为可提交底稿；第二轮对照获奖论文补强验证、敏感性分析与读图结论；第三轮结合人工意见逐条修改。
- **人工把关**：AI 可以搭好骨架、跑完数值计算并生成初稿，但题意判断、核心假设的取舍、篇幅裁剪以及最终结论仍需参赛者亲自确认。

## 目录结构

```text
cumcm-live-workflow-skill/
├── cumcm-live-workflow/
│   ├── SKILL.md                           # 主技能说明（模式判定、环境自检、全流程与终审框架）
│   ├── 开场白.md                           # 启用后首次回复的模板
│   ├── scripts/
│   │   ├── env_check.ps1                  # 环境自检与双引擎探测脚本
│   │   └── audit_refs.py                  # 文档引用与凭证残留检查
│   ├── references/
│   │   ├── verify_xlsx_rows.py            # 结果模板行映射与数值校验
│   │   ├── verify_pdf_metrics.py          # PDF 结构、main.log、bib引用、字号与去AI体检
│   │   ├── mcm_deai_review_prompt.md      # 美赛英文论文去 AI 化外审提示词
│   │   └── sensitivity_framework.py       # 敏感性分析批量运行框架
│   ├── 硬性要求/                           # 当届官方规则（需自行放入）
│   └── 参考材料/                           # 赛题、附件、获奖论文与文献（需自行放入）
├── WORKED_EXAMPLE.md                      # 最小工作示例（水箱注水：从题面到可验证结果）
└── CHANGELOG.md                           # 版本更新日志
```

## 更新日志与许可

- 完整版本变更记录见 [CHANGELOG.md](./CHANGELOG.md)（当前版本为 v5.3）。
- 许可协议：MIT © 2026 haoxilin
