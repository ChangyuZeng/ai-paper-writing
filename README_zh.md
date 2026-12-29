<div align="center">

# 📝 AI Paper Writing

[English](README.md) | 简体中文

**从摘要到图注，让每项主张都有证据支撑。**

[![Release v0.3.0](https://img.shields.io/badge/release-v0.3.0-2459a6)](https://github.com/ChangyuZeng/ai-paper-writing/releases/tag/v0.3.0) [![CC BY 4.0](https://img.shields.io/badge/license-CC_BY_4.0-087568)](LICENSE)

[使用示例](#examples) · [脚本与模板](#tools) · [安装方式](#install) · [署名](#credits) · [更新日志](CHANGELOG.md)

</div>

[AI Paper Writing](ai-paper-writing/SKILL.md) 可独立完成论文写作、证据检查和配图。默认用简体中文解释，用英文改稿，可另行指定语言和格式。

## v0.3.0 统一入口，按需协作

> 请用 $ai-paper-writing 对照附表检查这一段，保留数字和引用键，只在聊天中回复。

按本轮要求选择材料。引文里的投稿计划或下一轮任务不会成为本轮指令。只审稿就不改稿。聊天改写不授权写文件、编译、上传或投稿。

| 当前任务 | 可用时选用的指南 |
| --- | --- |
| 局部润色、核对图注 | 按需读本地稿件或图表指南，跨图文才并读 |
| 重构标题、摘要或引言的叙事 | `bestpaper-writing` |
| 整稿转投或硬页限 | `ccf-paper-writer` 及前置 `ccf-humanization`、`ccf-common` |
| 系统综述、系统核引或模拟审稿 | `ars-codex:academic-research-suite` 中对应的单一工作流 |

[协作指南](ai-paper-writing/references/handoffs.md) 每次选一位主笔。外部包均为可选项，不会随本技能安装。缺包时说明限制并给本地替代；指定只能用某包时，缺包就停止该分支。这些指引由宿主 Agent 理解和执行，不会启动后台调度。

**未点名时**，可直接说“核对机器学习论文的图注和正文结论”。是否加载由客户端和模型决定。[Codex CLI 从 0.176.0 起](https://learn.chatgpt.com/docs/build-skills)默认只列出技能名和路径。用 `codex --disable omit_skill_descriptions` 启动新会话可让模型看见各技能的描述，列表过长时描述可能被截断。需要指定本入口时用 `$ai-paper-writing`。

静态零告警无法证明读数一致或满足页限。检查跨文件引用须提供定义和引用两端；未获准编译或缺少模板、引擎时，只给篇幅估算。正文页数须结合目标计页规则和实际构建结果核验。

<a name="examples"></a>

## 🧪 五个论文审改场景

提示词和实验情境为教学示例。引用的指南原文和图片分别标注来源。

### 🧭 1. 用问题串起引言

[Writing Guide · G.3](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) 建议先写出读者需要理解的矛盾。

```text
$ai-paper-writing 请重构引言。重排提高召回率，但延迟超过 50 ms 的预算。
我们提出选择性重排，还没有结果。给出三段提纲和一句研究问题。
不要提前写成已达到预算。
```

**预期输出** · 先说明召回率的重要性，再解释延迟如何阻碍部署，最后问选择性重排能否在保住召回率的同时满足预算。暂不预设答案。

### ✂️ 2. 精简摘要，避免误写因果

[Writing Guide · L.1](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) 给出两种删减方式。影响含义的条件仍需保留。

| 原文 | 精简后 |
| --- | --- |
| xx is a method that does ... | xx does ... |
| in order to | to |

```text
$ai-paper-writing 请润色这句摘要，保留数字并指出缺少的对照。
“Our sampler improves accuracy from 74% to 78%.”
在同一划分上，训练预算也翻倍了。
```

> Accuracy rose from 74% to 78% when we switched samplers and doubled the training budget.

**还需核对** · 固定训练预算比较两种采样器，才能单独讨论采样器的贡献。

### 🔀 3. 从复杂流程中提炼方法主图

![完整训练流程与精简师生模型示意图](assets/compare_pipeline_cn.png)

[Figure & Table Guide · 图 3](https://github.com/zlab-princeton-internal/figure-guide/blob/fe165c7f57435746b57cd152ecc771f93e936ebd/examples/compare_pipeline_cn.png) · Zhuang Liu · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 原图未改

```text
$ai-paper-writing 请审查所附训练图，给出主图布局。
区分前向传播和教师更新，列出哪些细节可以移到附录。
```

**布局建议** · 参照右图，两种视图分别进入学生和教师分支，再比较输出。学生到教师的指数移动平均更新用虚线箭头表示。裁剪参数和学习率计划移到附录。

### 📊 4. 让实验表更便于比较

![密集网格表与标明单位、列对齐的表格](assets/compare_table_cn.png)

[Figure & Table Guide · 图 9](https://github.com/zlab-princeton-internal/figure-guide/blob/fe165c7f57435746b57cd152ecc771f93e936ebd/examples/compare_table_cn.png) · Zhuang Liu · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 原图未改

```text
$ai-paper-writing 请审查所附 ImageNet 表格，保留全部数值。
建议表头、间距和强调方式，标出精度变化。
```

**审查结果** · 对齐数值列、去掉竖线、把单位放进表头，突出可比条件下的最佳准确率。示例把 76.13 舍入为 76.1，修改原稿精度前需确认。

### 🔎 5. 投稿前核查图、图注与附录

[Writing Guide · AP.4](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) 要求核对正文引用的附录及数字。这里把检查延伸到柱状图的分母。

```text
$ai-paper-writing 请核查图注 “The model halves the failure rate”。
图中失败次数为 12 和 6，附录 B 记录 A 12/120、B 6/60。
给出修订图注、纵轴标签和正文修改建议。
```

> Both models failed on 10% of trials (A, 12/120 and B, 6/60).

**修正** · 纵轴用 **Failure rate (%)**，两柱均为 10%，标明分子和分母，正文撤回失败率下降的结论。

<a name="tools"></a>

## 🛠️ 可选检查与模板

### 🔍 零依赖 Python 静态预检脚本（`scripts/`）

仅使用 Python 3 标准库，支持单文件、多文件或整个论文目录扫描，支持 Markdown（默认）与 `--json` 输出，退出码清晰（`0` 通过、`1` 检出风险、`2` 参数或路径错误）：

```sh
python3 ai-paper-writing/scripts/audit_tex.py path/to/paper/
python3 ai-paper-writing/scripts/check_figures_tables.py path/to/paper/ --json
```

- [`audit_tex.py`](ai-paper-writing/scripts/audit_tex.py)：扫描过度宣称与 AI 套话风险词（缺少 p 值 / CI / `±` / 统计检验提示的 `significantly`、`novel`、`state-of-the-art`/`SOTA`、`clearly demonstrates`、`proves`、`groundbreaking`、`dramatically`、`effortlessly`）、未闭合或错配的 LaTeX 环境、重复或孤立的 `\label`/`\ref`、`\cite` 与 `\citet`/`\citep` 混用、残留 `TODO`/`FIXME`/红字批注、`%` 与百分点（`pp`）歧义以及小数位数混用。
- [`check_figures_tables.py`](ai-paper-writing/scripts/check_figures_tables.py)：检查 `figure`/`figure*`/`table`/`table*` 是否缺失或未引用 `\label`、`\label` 误置于 `\caption` 之前、图注/表注过短、表格含竖线 `|` 或使用 `\hline` 而非 `booktabs`，以及 `\includegraphics` 引用 `.png`/`.jpg` 位图时的矢量 `.pdf` 建议提示。

### 🎨 开箱即用的科研绘图与三线表资产（`assets/`）

- [`academic_plot.mplstyle`](ai-paper-writing/assets/academic_plot.mplstyle)：Okabe-Ito 色盲友好调色板、隐藏上/右边框、淡灰细网格、适配顶会 100% 缩放的字号与线宽、默认矢量嵌字（`pdf.fonttype: 42`）与紧凑边距。
- [`plot_helpers.py`](ai-paper-writing/assets/plot_helpers.py)：极简辅助函数（延迟/可选导入 `matplotlib`），内置 NeurIPS / ICML / CVPR / ACL / IEEE 单双栏图幅换算（`set_figsize`）、坐标轴清理（`style_axes`）、零基线分组柱图（`plot_grouped_bars`）、灰度可辨哑铃点图（`plot_dumbbell`）以及误差棒与样本数（`n=...`）标注。
- [`table_booktabs_template.tex`](ai-paper-writing/assets/table_booktabs_template.tex)：标准无竖线 `booktabs` 三线表模板，单位和优劣方向（`↑`/`↓`）放表头，仅在同一协议内标最优加粗与次优下划线。

### 🔗 复核与评测

交接后按需检查主张强度、归因、失败案例和数据到正文的一致性。[评测集](evals/README.md) 包含四组静态样例和 [22 个会话用例](evals/routing.md)。`python3 evals/run_evals.py` 只运行静态样例及配套检查。评测集不随技能安装。

<a name="install"></a>

## 📦 安装 v0.3.0 · 四选一

升级前把各处原目录备份到技能发现路径之外，检查本地定制，先在空目录试装。回退时恢复对应原目录，并在新会话核对实际加载路径。

<a name="installer"></a>

### 🚀 一键安装脚本（`install.sh`）

拉取 `v0.3.0` 标签后运行 [`install.sh`](install.sh)，仅安装 `ai-paper-writing/` 技能本体。默认遇到已存在路径（含符号链接）拒绝覆盖，需显式传入 `--force` 才替换，安装后自动逐文件校验 SHA-256。

```sh
git clone --branch v0.3.0 --depth 1 https://github.com/ChangyuZeng/ai-paper-writing.git /tmp/ai-paper-writing
cd /tmp/ai-paper-writing

./install.sh --codex              # ${CODEX_HOME:-$HOME/.codex}/skills/ai-paper-writing
./install.sh --claude             # $HOME/.claude/skills/ai-paper-writing
./install.sh --agents             # $HOME/.agents/skills/ai-paper-writing
./install.sh --kimi               # $HOME/.kimi-code/skills/ai-paper-writing（仅已有 ~/.kimi/skills 且无 ~/.kimi-code 时使用旧目录）
./install.sh --all                # 一次安装到以上四个用户目录
./install.sh --project            # 安装到当前项目的 ./.claude/skills 与 ./.agents/skills
./install.sh --codex --force      # 显式覆盖已有安装
```

<a name="agent"></a>

### 🤖 Agent

复制给有联网和本地写入权限的 Agent。

```text
从 https://github.com/ChangyuZeng/ai-paper-writing 取 v0.3.0 标签，
在临时目录检查，不执行仓库脚本。
仅将 ai-paper-writing/ 子目录的内容安装到
${CODEX_HOME:-$HOME/.codex}/skills/ai-paper-writing/
目标已存在（含符号链接）就停止，不覆盖、合并或嵌套。
新建目标并复制内容，逐一比对 SKILL.md、LICENSE、
NOTICE.md、references/、scripts/ 和 assets/ 与原件。
报告路径、版本和核对结果。
```

<a name="terminal"></a>

### 💻 Codex 终端

macOS / Linux · POSIX shell · Python 3 · 需联网且有下列本地 [Codex 安装器](https://developers.openai.com/codex/skills/)。目标已存在时会退出。找不到脚本时请改用 `install.sh` 或 ZIP。

```sh
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo ChangyuZeng/ai-paper-writing --ref v0.3.0 --path ai-paper-writing
```

<a name="zip"></a>

### 🗂️ ZIP

1. [下载 v0.3.0](https://github.com/ChangyuZeng/ai-paper-writing/releases/download/v0.3.0/ai-paper-writing-0.3.0.zip)，解压到空目录。
2. 打开或创建对应 Agent 的技能目录（例如 `~/.codex/skills/`、`~/.claude/skills/`、`~/.agents/skills/` 或 `~/.kimi-code/skills/`）。已有同名项 `ai-paper-writing` 就停止。
3. 将包含 `SKILL.md`、`references/`、`scripts/`、`assets/`、`LICENSE` 和 `NOTICE.md` 的 `ai-paper-writing/` 文件夹整体放进去。

### ✅ 首次调用

确认 `skills/ai-paper-writing/SKILL.md` 存在且没有多嵌套一层。新开会话试用示例 2，预期会指出缺少等预算对照。

<a name="credits"></a>

## 📚 署名与许可

ChangyuZeng 将普林斯顿大学 Zhuang Liu Lab 的 [Zhuang Liu](https://liuzhuang13.github.io/)（liuzhuang13）所著 [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) 和 [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide/tree/fe165c7f57435746b57cd152ecc771f93e936ebd) 改编为中文工作流，新增证据核对与原创教学场景。`assets/` 中四张中英文对比图原样取自后者的图 3 和图 9。v0.2.0 新增的静态审查脚本、绘图与三线表模板、安装脚本与评测用例均为 ChangyuZeng 原创。改编不代表原作者背书。

Writing Guide 致谢 Simon Peyton Jones、Bill Freeman、Jitendra Malik、Jia-Bin Huang 和 Andrej Karpathy。

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 分享时保留署名、许可链接并说明改动。不提供担保。[许可全文](LICENSE) · [安装包署名](ai-paper-writing/NOTICE.md) · [更新日志](CHANGELOG.md)
