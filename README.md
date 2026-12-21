<div align="center">

# AI Paper Writing

**把 AI 论文里的每个结论写到证据能支持的程度，从摘要到图注。**

[![Release v0.1.0](https://img.shields.io/badge/release-v0.1.0-2459a6)](https://github.com/ChangyuZeng/ai-paper-writing/releases/tag/v0.1.0) [![CC BY 4.0](https://img.shields.io/badge/license-CC_BY_4.0-087568)](ai-paper-writing/LICENSE)

[Agent 安装](#agent) · [终端安装](#terminal) · [手动 ZIP](#zip) · [看示例](#examples) · [English](#english)

</div>

给 Codex 一段原稿、一张图或一组实验读数。默认用中文解释问题，给出英文候选稿，保留数字、LaTeX 和引用键。缺少对照或原图时，会标明哪些判断仍需作者核实。

## Examples

以下为虚构教学案例。

### 01　摘要里的因果归因

> **原稿**　Our sampler improves accuracy from 74% to 78%.

同一验证集上，新采样器和两倍训练预算一起启用。只换采样器的结果还没测。

> **建议稿**　On the validation set, accuracy rose from 74% to 78% when we switched samplers and doubled the training budget.

**还差哪一步？** 固定训练预算再比较两种采样器，才能单独讨论采样器的贡献。

### 02　图注里的分母

> **原图注**　The model halves the failure rate.

图中只画了失败次数。A 失败 12 次，共 120 次测试。B 失败 6 次，共 60 次测试。

> **建议图注**　Both models failed on 10% of trials (A, 12/120; B, 6/60).

把纵轴改为 **Failure rate (%)**，两根柱都画到 10%，柱顶标出各自的分子和分母。正文同步撤回“失败率减半”的说法。

## 安装 · Choose one

任选一种安装 v0.1.0。三种方式都只装仓库内的 [ai-paper-writing](ai-paper-writing/) 子目录。同名目录已存在时停止，避免覆盖或嵌套。

### Agent

把整段交给有联网和本地写入权限的 Agent。

```text
请从 https://github.com/ChangyuZeng/ai-paper-writing 取 v0.1.0 标签，
仅安装仓库中的 ai-paper-writing/ 子目录，不执行仓库脚本。
目标为 $CODEX_HOME/skills/ai-paper-writing/，CODEX_HOME 未设或为空时
用 ~/.codex/skills/ai-paper-writing/。目标已存在（含符号链接）就停止并报告，
不要覆盖、合并或嵌套。先在临时目录检查来源，再新建目标并复制子目录内容。
核对目标下的 SKILL.md、references/writing.md、references/figures.md、
LICENSE 和 NOTICE.md 与原件一致，报告安装路径、版本和核对结果。
```

### Terminal

macOS / Linux · POSIX shell · Python 3 · 需联网且本机有下列 [Codex 安装器](https://developers.openai.com/codex/skills/)。脚本不存在时改用 ZIP。已有同名安装时安装器会退出。

```sh
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo ChangyuZeng/ai-paper-writing --ref v0.1.0 --path ai-paper-writing
```

### ZIP

1. [下载 v0.1.0 ZIP](https://github.com/ChangyuZeng/ai-paper-writing/releases/download/v0.1.0/ai-paper-writing-0.1.0.zip)，解压到空目录。
2. 找到直接包含 `SKILL.md` 的 `ai-paper-writing` 文件夹。打开 `~/.codex/skills/`（自定义时用 `$CODEX_HOME/skills/`），没有则创建。
3. 确认没有同名项后，把整个文件夹放进去。保留 `references/`、`LICENSE` 和 `NOTICE.md`。

## 首次调用

确认 `skills/ai-paper-writing/SKILL.md` 直接可见，目录名只出现一次。新开 Codex 会话，复制下面的例子。

```text
$ai-paper-writing 请改写 “Our sampler improves accuracy from 74% to 78%.”
同一验证集，新采样器的训练预算翻倍。保留数字，给英文改稿和中文补证建议。
```

预期会同时提到两处变化，并指出缺少等预算对照。审图时可附上图、图注和原始数据，要求逐项核对。

## English

Review AI papers for unsupported claims and mismatches between figures and captions. Use the [terminal command](#terminal) on macOS or Linux with Python 3 and the bundled Codex installer, or [download the ZIP](https://github.com/ChangyuZeng/ai-paper-writing/releases/download/v0.1.0/ai-paper-writing-0.1.0.zip). Extract it and copy the inner `ai-paper-writing` folder into `~/.codex/skills/` (or `$CODEX_HOME/skills/`). Stop if the destination exists. Check that [SKILL.md](ai-paper-writing/SKILL.md) sits directly inside the installed folder. Start a new Codex session and try this prompt.

```text
$ai-paper-writing Check “The model halves the failure rate.”
A failed 12/120 trials and B failed 6/60. Suggest a caption and axis label in English.
```

Expect equal rates of 10% and a label that distinguishes rates from counts. Verify the suggestions against your data.

## Attribution and license / 署名与许可

改编者 · Adaptation by ChangyuZeng.

Adapted from two guides by [Zhuang Liu](https://liuzhuang13.github.io/) (liuzhuang13), Zhuang Liu Lab @ Princeton University, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) · a5977531beadef318079e446663279f99b07744d
- [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide/tree/fe165c7f57435746b57cd152ecc771f93e936ebd) · fe165c7f57435746b57cd152ecc771f93e936ebd

重组并改写为中文工作流，新增证据核对、图文一致性检查和虚构教学案例。This independent adaptation reorganizes and paraphrases the guidance, adding evidence checks, cross-checks and original fictional examples. No endorsement implied. Upstream illustrations, code, templates and separately credited materials are excluded. Writing Guide acknowledges Simon Peyton Jones, Bill Freeman, Jitendra Malik, Jia-Bin Huang and Andrej Karpathy.

This adaptation is licensed under CC BY 4.0 and provided without warranties. Retain credit, link the license and indicate changes when sharing.

[Full license](ai-paper-writing/LICENSE) · [Installed credits](ai-paper-writing/NOTICE.md)
