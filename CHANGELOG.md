# 更新日志（Changelog）

## v5.3（2026-12-17）· 2026A 美赛全流程实战经验与硬门禁升级

### 美赛硬门禁与物理严谨性（新增 §3.5）
- 新增 `SKILL.md` §3.5：**JSON 宏 `\edef` 预展开**（根治 `siunitx` 6 位未舍入小数泄漏）、`main.log` 零 `Overfull` 与 `100% \bibitem` 引用强制门禁、分段 Arrhenius $C^0$ 拼接、PMIC 事件边界不截断、以及“Calibration vs Out-of-Sample Dynamic Holdout”公开实测外部验证规范。
- 强化去 AI 化写作规范：除 T1–T4 / A1–A6 外禁用 `\item \textbf{...}:` 列表、清除 `First,/Second,/Third,` 序数支架与正文 Unicode `—`、并在改写前后强制断言 **`100%` 宏键不变性**。

### 工具脚本与模板同步升级
- 升级 `cumcm-live-workflow/references/verify_pdf_metrics.py`：支持 `--mode auto|cumcm|mcm`、`--log <main.log>`、`--tex-dir <paper/>`，一次自动校验美赛 AI 报告豁免页数、`main.log` Overfull/Undefined、`\bibitem` 零漏引、5+ 位小数泄漏、PyMuPDF `<6 pt` 图内字号与去 AI 指纹。
- 新增 `cumcm-live-workflow/references/mcm_deai_review_prompt.md`：沉淀独立去 AI 化外审提示词，可配合 `audit_refs.py` 一键体检。

## v5.2.4（2026-12-11）· 安装表格补充 Agent

- 新增 **opencode**（`.opencode/` / `~/.config/opencode/`，已核对官方 docs/agents 页）、**Google Antigravity**（`.agents/`，含 `AGENTS.md` 与 `rules/`，已核对官方 docs/rules 页）
- 新增 **WorkBuddy**、**zcode**（目录约定未在公开文档中确认，标注"以官方文档为准"）
- 版本号同步为 v5.2.4

---

## v5.2.3（2026-12-11）· README 安装章节重排

- **「让 Agent 自己装」升为方式一（推荐）**：给出可直接粘贴的安装提示词，并要求 Agent 自证三件事——技能名可见 → `env_check.ps1` 能跑 → `.mcm_env.json` 已生成
- 方式二（手动复制）表格更新为常用 Agent：DSH `~/.dsh/skills/`、Claude Code、Codex CLI、Cursor、Windsurf、Cline、Roo Code、Gemini CLI（扩展机制）、Trae/Qwen Code 等（标注"以官方文档为准"）
- 方式三（不安装直接加载 SKILL.md）保留，说明其与安装版的功能差异
- 版本号同步为 v5.2.3

---

## v5.2（2026-12-11）· 竞赛模式自适应 + 环境自检脚本化

### 竞赛模式（国赛 / 美赛自动切换）
- **技能名不变**（`cumcm-live-workflow`），新增 `mode` 概念：`cumcm` / `mcm`
- 判定优先级：用户明说 > `.mcm_env.json` 的 `mode` > 根目录 `.competition` 文件 > **只追问一次**（答案写回 json，此后不再问）
- SKILL.md 新增 **§-1 竞赛模式判定**：优先级表 + 8 项格式差异速查（语言/篇幅/字号/首页/目录/附录/AI/提交）+ 「经验值可被 `硬性要求/` 覆盖，表里没有的规则标待核验，不许套用另一竞赛默认值」
- 用户中途改口 → 改 mode 并列出需重排章节（摘要、参考文献、图表题注措辞），正文模型与结果可复用

### 环境自检（脚本化 + 双引擎）
- 新增 `scripts/env_check.ps1`：一次完成 **模式判定 → 引擎探测 → 工具链检查 → 写 `.mcm_env.json` → 打印当前模式格式要点**
- 引擎判定为**实跑**而非查 PATH：`matlab -batch` 能正常退出 → `matlab`；否则 `python import numpy/scipy/matplotlib` 成功 → `python`；都不行 → `none` 并报阻塞
- §0.1 由「手敲一串检测命令」改为「先跑一个脚本」，检测表补 MATLAB 行；明确「引擎只决定用什么算，不决定格式」
- 探测项：MATLAB 版本、Python 版本与 11 个包的安装情况、xelatex/latexmk、pdfinfo/pdftotext/pdffonts/pdftoppm、git/node

### 目录调整（不再自带官方模板）
- 删除 `templates/` 下 5 份国赛文件：格式规范.pdf、AI工具使用规定(2026试行).pdf、2026数学建模国赛AI自查表.docx、2026数学建模国赛标准论文Word模板.doc、2026国赛国奖级论文AI自动优化升级提示词.docx
- 新建空目录 `参考材料/`、`硬性要求/`（各含 `_说明.md`），并**移入 skill 目录内部**，保证安装后路径不断
- **明确决定：本版不随技能分发官方 PDF**（官方文件逐年更新，自带旧版会被当成当届规则误用，代价是整篇返工）；README 写明从 `www.mcm.edu.cn` / `contest.comap.com` 自取的入口

### README 强化
- 新增四节（置于 H1 之后）：**本版两条新增能力**、**外部补充材料的重要性（读三遍）**（五行"缺什么会怎样"表）、**多轮迭代的重要性**（R1/R2/R3 + checkpoint / 每轮引入新信息 / 必须有指标）、**人工优化不可替代**（判断题意 / 选择假设 / 决定取舍 / 承担结论）
- 技能结构树、`参考文件怎么用` 两处同步改写，说明模板不再自带的理由

### 开场白
- 新增 `开场白.md`：四套模板（国赛×MATLAB、美赛×MATLAB、仅 Python、**模式未定**）+ 模式切换声明格式
- 开场白必含：模式与来源、SKILL_ROOT、PROJECT_ROOT、引擎与版本、缺失项、当届硬性要求状态、当前阶段、下一步

### 命名与安装
- 技能名保持 `cumcm-live-workflow`；H1 由「CUMCM 真题全流程实战手册」改为「数学建模竞赛真题全流程实战手册（国赛 / 美赛自适应）」
- 安装位置：`~/.dsh/skills/cumcm-live-workflow`（含 SKILL.md、scripts/、references/、参考材料/、硬性要求/、开场白.md）
- 撤销本轮误装的 GitHub 克隆版 `math-modeling-skill`（安装副本与工作区副本均已删除）

### 验证记录
- `-Mode mcm` → 模式 mcm；推荐引擎 MATLAB 25.1.0.2943329；格式要点输出"英文 / 25 页 / ≥12 pt / Summary Sheet / AI 报告不计页"
- `-Mode cumcm` → 模式 cumcm；格式要点输出"中文 / 页数以当届规范为准 / 附录=支撑材料清单+全部源码"
- 环境探测：Python 3.12.10（缺 statsmodels、pulp、SALib）、LaTeX 通过、PDF 工具通过

---

## v5.1（2026-08-25）· 实战排版细节修订（2024A 真题打磨沉淀）

### 编号与题注（评阅实测修订）
- **列表编号改阿拉伯**：`enumerate` 用 `label=(\arabic*)` (1)(2)(3)，经咨询相关人员确认与公式编号 (n) 不会混淆；正式取代原罗马 (i)(ii) 方案（SKILL §3 唯一权威同步为 v8）
- **图表题注编号后不加冒号**：`\captionsetup{labelsep=space}` → "图1 标题/表2 标题"；题注正文也用括号式"（0、60、120 s，单位：m）"替代冒号
- **公式编号完整性**：正文每个展示公式都编号（含证明中间盘算），禁止 `\[...\]` 裸公式；编译后程序提取 `(n)` 校验 1..N 连续无缺号

### 表格排版
- **全篇表格统一 `tabularx{\textwidth}` 撑满版心**，数据列居中 X，左右对齐正文、无大留白
- **禁用 `\resizebox` 压缩表**（字号与其他表不一致）；太宽的表按时刻/列组拆分分表（6列拆 3+3、5列拆 3+2），标题"表X（一）/（二）"，字号统一 footnotesize
- 程序化表格体检：booktabs 横线 bbox 对齐版心、单元格字号一致（PyMuPDF）

### 验证与来源表述
- **验证板块数据"文内联动"**：指向正文前文图表/式（"与表\ref/式\eqref 一致/互证"），不写"由附录脚本算得/存于支撑材料"式原始出处

### LaTeX 附录与字体
- **lstlisting 换 Consolas**：lmtt 缺希腊/数学符号字形渲染空白；XeLaTeX 下 listings `literate` 对 UTF-8 失效，改用 `\newfontfamily\listingmono{Consolas}`（代码注释里的 ∈ 改 ASCII）
- 附录小节标题过长溢出时括号前加 `\\` 换行

## v5.0（2026-08-25）· 一次发布（含全部历史迭代）

本版将 v1-v4 的历史迭代与今日全部增量统一为一次版本发布，主页只展示最终形态。

### 启动与环境
- **启动关键词**：流程/环境/终审三类触发词（国赛、完整做真题、环境检查、按自查表审查等），命中即启动
- **启用后自动环境检测**：输出前置条件完成度清单（Python/依赖库/LaTeX/ctex/poppler 逐项 ✓/✗）
- **确认后自动安装**：用户确认后自动补齐缺失组件（pip 清华镜像 / winget LaTeX），装后复测到就绪
- 红线：未获确认不安装任何软件

### 质量与规范
- 顶刊级图表规范：图表文字强制中文（SimHei）、全文统一配色（蓝橙绿 / Nature / 美赛 O 奖）
- 五段式摘要：背景段 + 逐问"针对问题X"独立段 + 收尾段，≤1000 字符、量化数字≥8
- 论文成品结构模板：完整 9 章骨架，每问固定"模型建立/模型求解/结果与分析"三小节；编号规则唯一权威（章节/列表罗马/公式三档）
- 文献与公式扩充标准：参考文献 15-25 篇（真实、近5年≥60%、中英文混合）、编号公式≥15
- 降重四层法（词汇<句法<逻辑<证据）与九类 AI 痕迹自查、把 AI 当审稿人
- 国奖级硬性指标清单：三类检验缺一最高省二、正文 25-30 页、表格≥18 张
- 2026 AI 合规：AI 工具使用声明、AI 详情 PDF、论文/支撑材料/附录三处对齐、26 条自查表终审

### 配套文件
- **references/ 可执行验证模板**：`verify_xlsx_rows.py`（模板行映射校验）、`verify_pdf_metrics.py`（PDF 结构/越界/匿名/关键数字体检）、`sensitivity_framework.py`（敏感性跑批）
- **WORKED_EXAMPLE.md**：水箱注水最小工作示例（从题面到可验证结果的完整链路）
- **templates/ 参考材料**：格式规范.pdf、AI工具使用规定(2026试行).pdf、AI自查表.docx、标准论文Word模板.doc、国奖级论文AI优化升级提示词.docx

### 附录与支撑材料规范（强化）
- 附录结构模板：支撑材料文件列表（三线表）+ 每个源程序独立附录小节，`\lstinputlisting` 全文
- 代码完整性铁律：附录脚本必须可直接运行复现论文结果，禁止省略/截断/伪代码/用"见代码文件"代替
- 文件列表一致性铁律：附录列表与压缩包逐项对齐（数量、名称一致）
- 提交前一致性检查：逐文件比对、抽查 2-3 个脚本实际运行复现、覆盖全部建模脚本（含图表/检验/敏感性）

### 历史里程碑（已并入本版）
- v1 全流程框架 → v2 质量与规范 → v3 AI合规与终审 → v4 开源仓库化（详见 git 历史）
