<div align="center">

# 📝 AI Paper Writing

English | [简体中文](README_zh.md)

**Keep every claim within the evidence, from abstract to caption.**

[![Release v0.1.0](https://img.shields.io/badge/release-v0.1.0-2459a6)](https://github.com/ChangyuZeng/ai-paper-writing/releases/tag/v0.1.0) [![CC BY 4.0](https://img.shields.io/badge/license-CC_BY_4.0-087568)](LICENSE)

[Examples](#examples) · [Agent](#agent) · [Terminal](#terminal) · [ZIP](#zip) · [Credits](#credits)

</div>

Give Codex a draft, a figure or a results table. The [skill](ai-paper-writing/SKILL.md) proposes English edits, preserves numbers, LaTeX and citation keys, and flags missing evidence. Feedback defaults to Chinese. Ask for English as in the prompts below.

<a name="examples"></a>

## 🧪 Five ways to review a paper

The prompts and numerical scenarios below are illustrative. Linked guide excerpts and figures are credited separately.

### 🧭 1. Give the introduction a question

[Writing Guide · G.3](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) — “Tell a story with a conflict.” Start with the tradeoff a reader needs to understand.

```text
$ai-paper-writing Rebuild my introduction in English. Reranking improves recall
but exceeds our 50 ms budget. We propose selective reranking. No results yet.
Give a three-paragraph outline and one research question.
```

**Output** · Explain why recall matters, show where latency blocks deployment, then ask whether selective reranking can meet the budget without sacrificing recall. Leave the answer open.

### ✂️ 2. Tighten an abstract without adding causality

[Writing Guide · L.1](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) gives two edits. Keep the qualifications that change the meaning.

| Before | After |
| --- | --- |
| xx is a method that does ... | xx does ... |
| in order to | to |

```text
$ai-paper-writing Edit this abstract sentence and explain in English.
“Our sampler improves accuracy from 74% to 78%.”
We also doubled the training budget on the same split. What control is missing?
```

> Accuracy rose from 74% to 78% when we switched samplers and doubled the training budget.

**Next check** · Compare samplers at equal budgets before attributing the gain to sampling alone.

### 🔀 3. Sketch the mechanism behind a busy diagram

![Detailed training pipeline and compact student–teacher diagram](assets/compare_pipeline_en.png)

[Figure & Table Guide · Fig. 3](https://github.com/zlab-princeton-internal/figure-guide/blob/fe165c7f57435746b57cd152ecc771f93e936ebd/examples/compare_pipeline_en.png) · Zhuang Liu · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · unchanged

```text
$ai-paper-writing Review the attached training diagram in English.
Separate forward passes from teacher updates. What belongs in the appendix?
```

**Layout** · Follow the right panel. Route two views to student and teacher, then compare outputs. Draw the exponential moving average update from student to teacher as a dashed arrow. Move crop settings and the learning rate schedule to the appendix.

### 📊 4. Make a results table easier to compare

![Dense ruled table and aligned columns with units](assets/compare_table_en.png)

[Figure & Table Guide · Fig. 9](https://github.com/zlab-princeton-internal/figure-guide/blob/fe165c7f57435746b57cd152ecc771f93e936ebd/examples/compare_table_en.png) · Zhuang Liu · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · unchanged

```text
$ai-paper-writing Review my attached ImageNet table in English. Keep every value.
Suggest headers, spacing and emphasis. Flag any change in precision.
```

**Review** · Align numeric columns, remove vertical rules and put units in headers. Highlight the best comparable accuracy. The example rounds 76.13 to 76.1. Ask before changing precision in the manuscript.

### 🔎 5. Audit the plot, caption and appendix

[Writing Guide · AP.4](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) asks authors to reconcile appendix references and numbers. Apply that check to the denominator behind each bar.

```text
$ai-paper-writing Audit “The model halves the failure rate” in English.
The plot shows 12 vs 6 failures. Appendix B reports A 12/120 and B 6/60.
Give a corrected caption, axis label and a change for the main text.
```

> Both models failed on 10% of trials (A, 12/120 and B, 6/60).

**Correction** · Plot both bars at 10% under **Failure rate (%)**, label the counts and denominators, and retract the claim of a lower rate in the text.

## 📦 Install v0.1.0 · Choose one route

<a name="agent"></a>

### 🤖 Agent

Paste into an agent with network and local write access.

```text
Fetch tag v0.1.0 from https://github.com/ChangyuZeng/ai-paper-writing
in a temporary directory. Inspect it without running repository scripts.
Install only the ai-paper-writing/ subdirectory into
${CODEX_HOME:-$HOME/.codex}/skills/ai-paper-writing/
Stop if that path exists, including a symlink. Do not merge or nest folders.
Create the destination and copy the contents. Compare SKILL.md, LICENSE,
NOTICE.md, references/writing.md and references/figures.md against the source.
Report the path, version and verification results.
```

<a name="terminal"></a>

### 💻 Terminal

macOS / Linux · POSIX shell · Python 3 · Internet access. Requires the local [Codex installer](https://developers.openai.com/codex/skills/) below. It stops if the target exists. Use ZIP if the script is missing.

```sh
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo ChangyuZeng/ai-paper-writing --ref v0.1.0 --path ai-paper-writing
```

<a name="zip"></a>

### 🗂️ ZIP

1. [Download v0.1.0](https://github.com/ChangyuZeng/ai-paper-writing/releases/download/v0.1.0/ai-paper-writing-0.1.0.zip) and extract into an empty folder.
2. Open or create `~/.codex/skills/` (or `$CODEX_HOME/skills/` if configured). Stop if an entry named `ai-paper-writing` exists.
3. Copy the inner `ai-paper-writing` folder containing `SKILL.md`, `references/`, `LICENSE` and `NOTICE.md` into that directory.

### ✅ First run

Check that `skills/ai-paper-writing/SKILL.md` exists without an extra folder level. Open a new Codex session and try prompt 2. Expect a request for an equal-budget comparison.

<a name="credits"></a>

## 📚 Credits and license

ChangyuZeng adapted [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) and [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide/tree/fe165c7f57435746b57cd152ecc771f93e936ebd) by [Zhuang Liu](https://liuzhuang13.github.io/) (liuzhuang13), Zhuang Liu Lab at Princeton University, into Chinese workflows with evidence checks and original teaching scenarios. The four localized comparison images in `assets/` are unchanged copies of Figs. 3 and 9 from the latter guide. No endorsement implied.

Writing Guide acknowledges Simon Peyton Jones, Bill Freeman, Jitendra Malik, Jia-Bin Huang and Andrej Karpathy.

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Retain credit, link the license and indicate changes. Provided without warranties. [License text](LICENSE) · [Installed skill credits](ai-paper-writing/NOTICE.md)
