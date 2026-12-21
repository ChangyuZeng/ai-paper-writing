# Evaluation Suite (`evals/`)

Original, synthetic, anonymized test cases (CC BY 4.0) for validating the `ai-paper-writing` static audit scripts (`audit_tex.py`, `check_figures_tables.py`) and agent review workflows.

This directory lives at the repository root and is intentionally excluded from the installed `ai-paper-writing/` skill package to keep the skill lightweight.

## Cases

| Case | Focus | Automated Script Checks | Agent / Semantic Checks |
| --- | --- | --- | --- |
| `01-abstract-overclaim` | Single-run `significantly`, generic `novel`, hype phrasing vs. calibrated control | `audit_tex.py` (overclaim rules + zero false positives on statistical cues & technical terms) | Causal softening, missing equal-budget control |
| `02-table-text-conflict` | `%` vs. `pp`, mixed decimal precision, mixed `\cite`/`\citep`, prose-table mismatch | `audit_tex.py` + `check_figures_tables.py` | Reconciling prose (78.4%) vs. table (77.9%) and denominators (12/120 vs. 6/60) |
| `03-figure-caption-audit` | Missing/unreferenced `\label`, `\label` before `\caption`, short caption, vertical rules, `\hline`, `.png` plot | `check_figures_tables.py` (including `--fail-on info` vs. default) | Self-contained caption rewrite and vector plot recommendation |
| `04-pre-submit-check` | Multi-file `TODO`/red notes, unclosed env, orphan `\ref`, duplicate `\label`, bad vs. good tables + clean multi-file control | `audit_tex.py` + `check_figures_tables.py` (cross-file label resolution) | Appendix promises, anonymity, final release readiness |

## Run

```sh
python3 evals/run_evals.py
```
