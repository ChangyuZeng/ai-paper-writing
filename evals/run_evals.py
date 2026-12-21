#!/usr/bin/env python3
"""Automated evaluation and regression test runner for ai-paper-writing v0.2.0.

Zero-dependency Python 3 standard-library runner. Executes:
  1. All four synthetic evaluation cases (risky inputs + clean zero-FP controls)
  2. CLI format/exit-code tests (Markdown output, --fail-on, missing path exit 2)
  3. Asset template self-checks (booktabs template, mplstyle syntax, plot_helpers)
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
from typing import Any, Dict, List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_ROOT = REPO_ROOT / "ai-paper-writing"
AUDIT_TEX = SKILL_ROOT / "scripts" / "audit_tex.py"
CHECK_FIGS = SKILL_ROOT / "scripts" / "check_figures_tables.py"
BOOKTABS_TEMPLATE = SKILL_ROOT / "assets" / "table_booktabs_template.tex"
MPLSTYLE_FILE = SKILL_ROOT / "assets" / "academic_plot.mplstyle"
PLOT_HELPERS = SKILL_ROOT / "assets" / "plot_helpers.py"
EVALS_DIR = REPO_ROOT / "evals"


def run_tool(script: Path, args: Sequence[str]) -> Tuple[int, str, str]:
    proc = subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def run_json(script: Path, target_paths: Sequence[Path], extra_args: Sequence[str] = ()) -> Tuple[int, Dict[str, Any]]:
    code, out, err = run_tool(script, ["--json", *extra_args, *(str(p) for p in target_paths)])
    if not out.strip():
        raise AssertionError(f"{script.name} produced empty stdout (exit {code}, stderr={err!r})")
    data = json.loads(out)
    return code, data


def check_case(case_dir: Path) -> List[str]:
    errors: List[str] = []
    spec = json.loads((case_dir / "expected.json").read_text(encoding="utf-8"))
    name = spec["name"]
    risky_paths = [case_dir / rel for rel in spec["risky_files"]]
    clean_paths = [case_dir / rel for rel in spec["clean_files"]]

    tool_map = [
        ("audit_tex", AUDIT_TEX),
        ("check_figures_tables", CHECK_FIGS),
    ]

    for key, script in tool_map:
        if key not in spec:
            continue
        cfg = spec[key]

        # 1. Risky input checks
        code, payload = run_json(script, risky_paths)
        found_rules = {f["rule_id"] for f in payload["findings"]}
        expected_rules = set(cfg.get("expected_rules", []))
        missing = sorted(expected_rules - found_rules)
        if missing:
            errors.append(f"[{name}/{key}] Missing expected rules: {missing} (got {sorted(found_rules)})")
        if "expected_exit_code" in cfg and code != cfg["expected_exit_code"]:
            errors.append(
                f"[{name}/{key}] Risky exit code mismatch: expected {cfg['expected_exit_code']}, got {code}"
            )

        # Also verify Markdown output succeeds with same exit code
        md_code, md_out, md_err = run_tool(script, [*(str(p) for p in risky_paths)])
        if md_code != code or not md_out.strip():
            errors.append(
                f"[{name}/{key}] Markdown mode failed (code={md_code}, expected={code}, stderr={md_err!r})"
            )

        # 2. Clean control checks (zero false positives)
        clean_code, clean_payload = run_json(script, clean_paths)
        summary = clean_payload["summary"]
        if clean_code != 0:
            errors.append(
                f"[{name}/{key}] Clean control exited {clean_code} (expected 0); findings={clean_payload['findings']}"
            )
        if summary["error"] > cfg.get("clean_max_errors", 0):
            errors.append(f"[{name}/{key}] Clean control had errors: {clean_payload['findings']}")
        if summary["warning"] > cfg.get("clean_max_warnings", 0):
            errors.append(f"[{name}/{key}] Clean control had warnings: {clean_payload['findings']}")
        if "clean_max_info" in cfg and summary["info"] > cfg["clean_max_info"]:
            errors.append(f"[{name}/{key}] Clean control had info findings: {clean_payload['findings']}")

    return errors


def check_extra_behaviors() -> List[str]:
    errors: List[str] = []

    # 1. Missing file must return exit code 2
    for script in (AUDIT_TEX, CHECK_FIGS):
        code, _, err = run_tool(script, [str(EVALS_DIR / "does-not-exist.tex")])
        if code != 2 or not err.strip():
            errors.append(f"[{script.name}] Missing path should exit 2 with stderr; got {code}, {err!r}")

    # 2. --fail-on info behavior on raster-only figure
    case3_input = EVALS_DIR / "03-figure-caption-audit" / "input.tex"
    code_err_only, payload_err_only = run_json(CHECK_FIGS, [case3_input], extra_args=("--fail-on", "error"))
    if code_err_only != 1 or payload_err_only["summary"]["error"] < 1:
        errors.append("[check_figures_tables] --fail-on error should exit 1 on missing label")

    # 3. Booktabs template self-check
    bt_audit_code, bt_audit = run_json(AUDIT_TEX, [BOOKTABS_TEMPLATE])
    if bt_audit_code != 0 or bt_audit["summary"]["total"] != 0:
        errors.append(f"[booktabs template] audit_tex.py flagged issues: {bt_audit['findings']}")

    _, bt_fig = run_json(CHECK_FIGS, [BOOKTABS_TEMPLATE])
    unexpected_bt = [f for f in bt_fig["findings"] if f["rule_id"] != "float-unreferenced-label"]
    if unexpected_bt:
        errors.append(f"[booktabs template] check_figures_tables.py unexpected issues: {unexpected_bt}")

    # 4. mplstyle key/value sanity check (works even without matplotlib)
    mpl_lines = [
        ln.strip()
        for ln in MPLSTYLE_FILE.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    bad_mpl = [ln for ln in mpl_lines if ":" not in ln]
    if bad_mpl or len(mpl_lines) < 10:
        errors.append(f"[mplstyle] Malformed or too short style file: bad={bad_mpl}")
    style_text = MPLSTYLE_FILE.read_text(encoding="utf-8")
    for required in ("pdf.fonttype: 42", "ps.fonttype: 42", "axes.spines.top: False", "savefig.bbox: tight"):
        if required not in style_text:
            errors.append(f"[mplstyle] Missing required setting: {required}")

    # 5. plot_helpers.py import & non-matplotlib API check
    code_ph, out_ph, err_ph = run_tool(
        Path("-c"), []
    ) if False else (
        subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    f"import sys; sys.path.insert(0, {str(PLOT_HELPERS.parent)!r}); "
                    "import plot_helpers as ph; "
                    "assert ph.set_figsize('icml', 1) == (3.25, 2.21); "
                    "assert ph.set_figsize('cvpr', 2)[0] == 6.875; "
                    "assert ph.set_figsize('neurips', 1)[0] == 5.5; "
                    "assert len(ph.OKABE_ITO) == 8; "
                    "print('OK')"
                ),
            ],
            capture_output=True,
            text=True,
            check=False,
        ).returncode,
        "",
        "",
    )
    if code_ph != 0:
        errors.append("[plot_helpers] Basic import/set_figsize check failed")

    return errors


def main() -> int:
    case_dirs = sorted(p for p in EVALS_DIR.iterdir() if p.is_dir() and (p / "expected.json").is_file())
    if len(case_dirs) < 4:
        print(f"Error: Expected at least 4 eval cases in {EVALS_DIR}, found {len(case_dirs)}", file=sys.stderr)
        return 1

    all_errors: List[str] = []
    for case_dir in case_dirs:
        errs = check_case(case_dir)
        status = "PASS" if not errs else "FAIL"
        print(f"[{status}] {case_dir.name}")
        for e in errs:
            print(f"  - {e}")
        all_errors.extend(errs)

    extra_errs = check_extra_behaviors()
    extra_status = "PASS" if not extra_errs else "FAIL"
    print(f"[{extra_status}] extra-cli-and-asset-checks")
    for e in extra_errs:
        print(f"  - {e}")
    all_errors.extend(extra_errs)

    if all_errors:
        print(f"\nEval suite FAILED with {len(all_errors)} issue(s).", file=sys.stderr)
        return 1

    print(f"\nAll {len(case_dirs)} eval cases and extra checks PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
