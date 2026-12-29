# Evaluation Suite (`evals/`)

Original, synthetic, anonymized test cases (CC BY 4.0) for validating the `ai-paper-writing` static audit scripts (`audit_tex.py`, `check_figures_tables.py`) and agent review workflows.

This directory lives at the repository root and is intentionally excluded from the installed `ai-paper-writing/` skill package to keep the skill lightweight.

## Cases

| Case | Focus | Automated Script Checks | Agent / Semantic Checks |
| --- | --- | --- | --- |
| `01-abstract-overclaim` | Single-run `significantly`, generic `novel`, hype phrasing vs. calibrated control | `audit_tex.py` (overclaim rules + zero false positives on statistical cues & technical terms) | Causal softening, missing equal-budget control |
| `02-table-text-conflict` | `%` vs. `pp`, mixed decimal precision, mixed `\cite`/`\citep`, prose-table mismatch | `audit_tex.py` + `check_figures_tables.py` | Flagging prose (78.45%) vs. table (77.93%) and distinguishing counts from rates (12/120 vs. 6/60) |
| `03-figure-caption-audit` | Missing/unreferenced `\label`, `\label` before `\caption`, short caption, vertical rules, `\hline`, `.png` plot | `check_figures_tables.py` (including `--fail-on info` vs. default) | Self-contained caption rewrite and vector plot recommendation |
| `04-pre-submit-check` | Multi-file `TODO`/red notes, unclosed env, orphan `\ref`, duplicate `\label`, bad vs. good tables + clean multi-file control | `audit_tex.py` + `check_figures_tables.py` (cross-file label resolution) | Appendix promises, anonymity, final release readiness |

## Run

```sh
python3 evals/run_evals.py
```

## Session checks

[Routing and evidence checks](routing.md) are separate from the static runner. Use isolated sessions and record actual guide reads, the resulting draft or decision, and any side effects. Keep model, package availability and manual versus automatic invocation explicit. A static pass is not evidence of skill selection.

For a build check, use a disposable TeX document with a label defined in an included file and a reference in the main file. Confirm that checking only the main file can flag that reference while checking both resolves it. Add an appendix after a page break, compile with references resolved and compare counted body pages with total pages. With the compiler unavailable, require an estimate or a missing-input notice and no claim of a measured result.
