<div align="center">

# 📝 AI Paper Writing

English | [简体中文](README_zh.md)

**Keep every claim within the evidence, from abstract to caption.**

[![Release v0.3.0](https://img.shields.io/badge/release-v0.3.0-2459a6)](https://github.com/ChangyuZeng/ai-paper-writing/releases/tag/v0.3.0) [![CC BY 4.0](https://img.shields.io/badge/license-CC_BY_4.0-087568)](LICENSE)

[Examples](#examples) · [Tools & Assets](#tools) · [Install](#install) · [Credits](#credits) · [Changelog](CHANGELOG.md)

</div>

Use [AI Paper Writing](ai-paper-writing/SKILL.md) on its own for ML prose, evidence checks and figures. Feedback defaults to Simplified Chinese and paper edits to English. Specify a different language or output format if needed.

## One entry, optional specialists in v0.3.0

> Use $ai-paper-writing to check this paragraph against the attached table. Keep all numbers and citation keys. Reply in English, in chat only.

The skill follows the current request. A venue mentioned in a quote or a future plan does not trigger a transfer. Review alone leaves the draft untouched. An edit in chat does not authorize a file write, build, upload or submission.

| Current task | Guidance selected when available |
| --- | --- |
| Polish a passage or check a caption | Local writing or figure guide. Read both for cross-checks. |
| Rebuild the argument of a title, abstract or introduction | `bestpaper-writing` |
| Transfer a manuscript or meet a hard page limit | `ccf-paper-writer` with `ccf-humanization` and `ccf-common` |
| Conduct a systematic review, citation audit or simulated peer review | The relevant workflow in `ars-codex:academic-research-suite` |

[Handoffs](ai-paper-writing/references/handoffs.md) select one lead. No other package is installed or required. If a specialist is missing, expect a scoped local alternative with its limits stated. If you required that specialist exclusively, that part stops. The host agent follows this guidance without starting a background dispatcher.

**For automatic selection**, try “Check the caption against the results in my ML paper.” The client and model decide whether to load the skill. [Codex CLI 0.176.0 and later](https://learn.chatgpt.com/docs/build-skills) list only names and paths by default. Start a session with `codex --disable omit_skill_descriptions` to include skill descriptions. Long lists can truncate them. Use `$ai-paper-writing` to select this skill explicitly.

A clean static report does not reconcile values or measure pages. Provide matching sources for cross-file checks. A page budget remains an estimate until a permitted build establishes the counted body pages under the target rules.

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

<a name="tools"></a>

## 🛠️ Optional checks and assets

### 🔍 Zero-dependency LaTeX static pre-checks (`scripts/`)

Run directly with Python 3 standard library on a single `.tex` file, multiple files, or a paper directory. Both scripts emit Markdown (default) or `--json` reports with exit code `0` (clean), `1` (findings at or above `--fail-on`), or `2` (invalid path).

```sh
python3 ai-paper-writing/scripts/audit_tex.py path/to/paper/
python3 ai-paper-writing/scripts/check_figures_tables.py path/to/paper/ --json
```

- [`audit_tex.py`](ai-paper-writing/scripts/audit_tex.py): flags overclaim & AI-cliche risks (`significantly` without nearby p-value/CI/`±`/test cues, `novel`, `state-of-the-art`/`SOTA`, `clearly demonstrates`, `proves`, `groundbreaking`, `dramatically`, `effortlessly`), unclosed/mismatched LaTeX environments, duplicate or orphan `\label`/`\ref`, mixed `\cite` vs. `\citet`/`\citep`, leftover `TODO`/`FIXME`/red author notes, `%` vs. percentage-point (`pp`) ambiguity, and mixed decimal precision.
- [`check_figures_tables.py`](ai-paper-writing/scripts/check_figures_tables.py): checks `figure`/`figure*`/`table`/`table*` for missing or unreferenced `\label`, `\label` placed before `\caption`, overly short captions, vertical rules (`|`) and `\hline` instead of `booktabs`, and `.png`/`.jpg` raster figures (gentle vector `.pdf` hint).

### 🎨 Publication-ready plotting & table assets (`assets/`)

- [`academic_plot.mplstyle`](ai-paper-writing/assets/academic_plot.mplstyle): colorblind-safe Okabe-Ito palette, hidden top/right spines, light gray grid, conference-scaled typography, and Type 42 vector PDF font embedding (`pdf.fonttype: 42`).
- [`plot_helpers.py`](ai-paper-writing/assets/plot_helpers.py): minimal helpers (lazy optional `matplotlib` import) for NeurIPS/ICML/CVPR/ACL/IEEE column widths (`set_figsize`), axis cleanup (`style_axes`), zero-baseline grouped bar charts (`plot_grouped_bars`), grayscale-readable dumbbell dot plots (`plot_dumbbell`), and error-bar + sample-size annotations (`annotate_error_note`).
- [`table_booktabs_template.tex`](ai-paper-writing/assets/table_booktabs_template.tex): vertical-rule-free `booktabs` template with units and direction arrows (`↑`/`↓`) in headers and protocol-scoped bold/underline highlights.

### 🔗 Review and evaluation

After a handoff, check claim strength, attribution, failure cases and consistency across data, visuals, captions and text. The [evaluation suite](evals/README.md) includes four static fixtures and [22 session checks](evals/routing.md). Only the fixtures run with `python3 evals/run_evals.py`. Neither suite is installed.

<a name="install"></a>

## 📦 Install v0.3.0 · Choose one route

Before upgrading, back up each existing directory outside skill discovery paths and compare local changes. Test a clean install first. To roll back, restore the saved directory and verify the loaded path in a fresh session.

<a name="installer"></a>

### 🚀 One-click installer (`install.sh`)

Clone or fetch tag `v0.3.0` and run [`install.sh`](install.sh) to install only `ai-paper-writing/` into one or more agent skill directories. By default it refuses to overwrite any existing destination (including symlinks) unless `--force` is passed, and verifies every installed file via SHA-256.

```sh
git clone --branch v0.3.0 --depth 1 https://github.com/ChangyuZeng/ai-paper-writing.git /tmp/ai-paper-writing
cd /tmp/ai-paper-writing

./install.sh --codex              # ${CODEX_HOME:-$HOME/.codex}/skills/ai-paper-writing
./install.sh --claude             # $HOME/.claude/skills/ai-paper-writing
./install.sh --agents             # $HOME/.agents/skills/ai-paper-writing
./install.sh --kimi               # $HOME/.kimi-code/skills/ai-paper-writing (legacy ~/.kimi/skills only if present and ~/.kimi-code is absent)
./install.sh --all                # Install to all four user directories above
./install.sh --project            # Project-local ./.claude/skills and ./.agents/skills
./install.sh --codex --force      # Replace an existing installation
```

<a name="agent"></a>

### 🤖 Agent

Paste into an agent with network and local write access.

```text
Fetch tag v0.3.0 from https://github.com/ChangyuZeng/ai-paper-writing
in a temporary directory. Inspect it without running repository scripts.
Install only the ai-paper-writing/ subdirectory into
${CODEX_HOME:-$HOME/.codex}/skills/ai-paper-writing/
Stop if that path exists, including a symlink. Do not merge or nest folders.
Create the destination and copy the contents. Compare SKILL.md, LICENSE,
NOTICE.md, references/, scripts/ and assets/ against the source.
Report the path, version and verification results.
```

<a name="terminal"></a>

### 💻 Codex Terminal

macOS / Linux · POSIX shell · Python 3 · Internet access. Requires the local [Codex installer](https://developers.openai.com/codex/skills/) below. It stops if the target exists. Use `install.sh` or ZIP if the script is missing.

```sh
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo ChangyuZeng/ai-paper-writing --ref v0.3.0 --path ai-paper-writing
```

<a name="zip"></a>

### 🗂️ ZIP

1. [Download v0.3.0](https://github.com/ChangyuZeng/ai-paper-writing/releases/download/v0.3.0/ai-paper-writing-0.3.0.zip) and extract into an empty folder.
2. Open or create your agent's skills directory (for example `~/.codex/skills/`, `~/.claude/skills/`, `~/.agents/skills/`, or `~/.kimi-code/skills/`). Stop if an entry named `ai-paper-writing` already exists.
3. Copy the extracted `ai-paper-writing/` folder containing `SKILL.md`, `references/`, `scripts/`, `assets/`, `LICENSE`, and `NOTICE.md` into that directory.

### ✅ First run

Check that `skills/ai-paper-writing/SKILL.md` exists without an extra folder level. Open a new agent session and try prompt 2. Expect a request for an equal-budget comparison.

<a name="credits"></a>

## 📚 Credits and license

ChangyuZeng adapted [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide/tree/a5977531beadef318079e446663279f99b07744d) and [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide/tree/fe165c7f57435746b57cd152ecc771f93e936ebd) by [Zhuang Liu](https://liuzhuang13.github.io/) (liuzhuang13), Zhuang Liu Lab at Princeton University, into Chinese workflows with evidence checks and original teaching scenarios. The four localized comparison images in `assets/` are unchanged copies of Figs. 3 and 9 from the latter guide. The v0.2.0 static audit scripts, plotting/table templates, installer, and evaluation cases are original works by ChangyuZeng. No endorsement implied.

Writing Guide acknowledges Simon Peyton Jones, Bill Freeman, Jitendra Malik, Jia-Bin Huang and Andrej Karpathy.

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Retain credit, link the license and indicate changes. Provided without warranties. [License text](LICENSE) · [Installed skill credits](ai-paper-writing/NOTICE.md) · [Changelog](CHANGELOG.md)
