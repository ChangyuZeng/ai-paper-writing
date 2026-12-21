<div align="center">

# 📝 AI Paper Writing

[English](README.md) | 简体中文

**从摘要到图注，让每项主张都有证据支撑。**

[![Release v0.1.0](https://img.shields.io/badge/release-v0.1.0-2459a6)](https://github.com/ChangyuZeng/ai-paper-writing/releases/tag/v0.1.0) [![CC BY 4.0](https://img.shields.io/badge/license-CC_BY_4.0-087568)](LICENSE)

[使用示例](#examples) · [Agent](#agent) · [终端](#terminal) · [ZIP](#zip) · [署名](#credits)

</div>

把草稿、图或实验表交给 Codex。[技能](ai-paper-writing/SKILL.md) 默认用中文解释、用英文改稿，保留数字、LaTeX 和引用键，指出证据缺口。可指定其他语言。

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

## 📦 安装 v0.1.0 · 三选一

<a name="agent"></a>

### 🤖 Agent

复制给有联网和本地写入权限的 Agent。

```text
从 https://github.com/ChangyuZeng/ai-paper-writing 取 v0.1.0 标签，
在临时目录检查，不执行仓库脚本。
仅将 ai-paper-writing/ 子目录的内容安装到
${CODEX_HOME:-$HOME/.codex}/skills/ai-paper-writing/
目标已存在（含符号链接）就停止，不覆盖、合并或嵌套。
新建目标并复制内容，逐一比对 SKILL.md、LICENSE、
NOTICE.md、references/writing.md 和 references/figures.md 与原件。
报告路径、版本和核对结果。
```

<a name="terminal"></a>

### 💻 终端

macOS / Linux · POSIX shell · Python 3 · 需联网且有下列本地 [Codex 安装器](https://developers.openai.com/codex/skills/)。目标已存在时会退出。找不到脚本时请用 ZIP。

```sh
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo ChangyuZeng/ai-paper-writing --ref v0.1.0 --path ai-paper-writing
```

<a name="zip"></a>

### 🗂️ ZIP

1. [下载 v0.1.0](https://github.com/ChangyuZeng/ai-paper-writing/releases/download/v0.1.0/ai-paper-writing-0.1.0.zip)，解压到空目录。
2. 打开或创建 `~/.codex/skills/`（自定义时用 `$CODEX_HOME/skills/`）。已有同名项 `ai-paper-writing` 就停止。
3. 将直接包含 `SKILL.md`、`references/`、`LICENSE` 和 `NOTICE.md` 的内层 `ai-paper-writing` 文件夹整体放进去。

### ✅ 首次调用

确认 `skills/ai-paper-writing/SKILL.md` 存在且没有多嵌套一层。新开 Codex 会话试用示例 2，预期会指出缺少等预算对照。

<a name="credits"></a>

## 📚 署名与许可

ChangyuZeng 将普林斯顿大学 Zhuang Liu Lab 的 [Zhuang Liu](https://liuzhuang13.github.io/)（liuzhuang13）所著 [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) 和 [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide/tree/fe165c7f57435746b57cd152ecc771f93e936ebd) 改编为中文工作流，新增证据核对与原创教学场景。`assets/` 中四张中英文对比图原样取自后者的图 3 和图 9。改编不代表原作者背书。

Writing Guide 致谢 Simon Peyton Jones、Bill Freeman、Jitendra Malik、Jia-Bin Huang 和 Andrej Karpathy。

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 分享时保留署名、许可链接并说明改动。不提供担保。[许可全文](LICENSE) · [安装包署名](ai-paper-writing/NOTICE.md)
