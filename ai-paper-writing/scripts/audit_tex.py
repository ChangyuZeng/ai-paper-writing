#!/usr/bin/env python3
"""Static risk audit for LaTeX ML/AI paper drafts.

Zero-dependency Python 3 standard-library tool that flags:
  1. Overclaiming and AI-cliche wording risks (for author verification, not blind deletion)
  2. LaTeX structural & cross-reference integrity issues
  3. Numeric precision and unit (% vs percentage points) risks

Exit codes:
  0  No findings at or above the configured --fail-on severity threshold
  1  One or more findings at or above the configured threshold
  2  Invalid CLI usage or unreadable input path
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sys
from typing import Iterable, List, Sequence, Tuple

SEVERITY_ORDER = {"info": 0, "warning": 1, "error": 2}
VERBATIM_ENVS = {"verbatim", "verbatim*", "lstlisting", "minted", "comment"}
PROOF_ENVS = {"proof", "theorem", "lemma", "proposition", "corollary", "claim"}

STAT_CUE_RE = re.compile(
    r"(?:"
    r"\bp\s*[<≤=]\s*0?\.\d"
    r"|\bp[-\s]*values?\b"
    r"|\bt[-\s]*tests?\b"
    r"|\bwilcoxon\b"
    r"|\bmann[-\s]*whitney\b"
    r"|\bbootstrap(?:ped|ping)?\b"
    r"|\banova\b"
    r"|\bconfidence\s+intervals?\b"
    r"|\bCI\b"
    r"|\\pm\b"
    r"|±"
    r"|\bstd\b"
    r"|\bstandard\s+(?:deviation|error)\b"
    r"|\bSEM\b"
    r"|\bsignificance\s+(?:test|level)\b"
    r"|\bstatistically\b"
    r"|\bsignificant\s+at\b"
    r"|\bpaired\s+(?:permutation|sign|t)?\s*test\b"
    r"|\\alpha\s*="
    r")",
    re.IGNORECASE,
)

# Commands whose brace arguments hold identifiers/paths rather than prose.
MASK_ARG_CMD_RE = re.compile(
    r"\\(?:label|(?:eq|auto|page|v|name|C|c)?ref\*?|"
    r"(?:Fig|fig|Tab|tab|Sec|sec|Eq|eq|Alg|alg)ref|"
    r"cite[a-zA-Z*]*|url|includegraphics|input|include|texttt|"
    r"bibliography|bibliographystyle|documentclass|usepackage|begin|end)"
    r"(?:\[[^\]]*\])*\{[^}]*\}"
)

HREF_URL_RE = re.compile(r"\\href\{[^}]*\}")

OVERCLAIM_RULES: Sequence[Tuple[str, re.Pattern[str], str]] = (
    (
        "overclaim-novel",
        re.compile(
            r"\bnovel\b(?!\s+(?:view|views|class|classes|object|objects|category|categories|task|tasks|domain|domains|scene|scenes|pose|poses|environment|environments)\b)(?!-view\b)",
            re.IGNORECASE,
        ),
        '"novel" is vague without concrete comparison; specify the exact mechanism or difference from prior work.',
    ),
    (
        "overclaim-sota",
        re.compile(r"\b(?:state[- ]of[- ]the[- ]art|SOTA)\b", re.IGNORECASE),
        '"state-of-the-art/SOTA" requires specifying the exact benchmark, split, protocol, and compared citations.',
    ),
    (
        "overclaim-clearly-demonstrates",
        re.compile(r"\bclearly\s+(?:demonstrates?|shows?|proves?|establishes?)\b", re.IGNORECASE),
        'Review strong phrasing ("clearly demonstrates/shows"); state the observed metric and condition directly.',
    ),
    (
        "overclaim-proves",
        re.compile(r"\b(?:proves?|proven)\b", re.IGNORECASE),
        '"proves/proven" outside a formal proof is usually too strong for empirical results; consider "indicates" or "is consistent with".',
    ),
    (
        "overclaim-groundbreaking",
        re.compile(r"\bgroundbreaking\b", re.IGNORECASE),
        '"groundbreaking" is promotional phrasing; replace with a factual statement of capability or gain.',
    ),
    (
        "overclaim-dramatically",
        re.compile(r"\bdramatically\b", re.IGNORECASE),
        '"dramatically" is subjective; report the exact magnitude, baseline, and unit instead.',
    ),
    (
        "overclaim-effortlessly",
        re.compile(r"\beffortlessly\b", re.IGNORECASE),
        '"effortlessly" is promotional phrasing; specify the actual computational or engineering cost.',
    ),
    (
        "overclaim-hype",
        re.compile(r"\b(?:unprecedented|revolutionary|undeniably|decisively)\b", re.IGNORECASE),
        "Promotional adverb/adjective detected; verify whether concrete numbers or controls make the point better.",
    ),
)

SIGNIFICANTLY_RE = re.compile(r"\bsignificantly\b", re.IGNORECASE)

ENV_TOKEN_RE = re.compile(r"\\(begin|end)\{([^}]+)\}")
LABEL_RE = re.compile(r"\\label\{([^}]+)\}")
REF_RE = re.compile(
    r"\\(?:(?:eq|auto|page|v|name|C|c)?ref\*?|"
    r"(?:Fig|fig|Tab|tab|Sec|sec|Eq|eq|Alg|alg)ref)\{([^}]+)\}"
)
BARE_CITE_RE = re.compile(r"\\cite(?:\[[^\]]*\])*\{[^}]+\}")
NATBIB_CITE_RE = re.compile(r"\\cite[tp]\*?(?:\[[^\]]*\])*\{[^}]+\}")

TODO_RAW_RE = re.compile(r"\b(?:TODO|FIXME|TBD|XXX)\b")
AUTHOR_NOTE_RE = re.compile(
    r"\\(?:todo|fixme|marginpar)(?:\[[^\]]*\])?\{|\\textcolor\{red\}|\\color\{red\}"
)

# Percentage vs percentage points ambiguity patterns.
PCT_VS_PP_PATTERNS: Sequence[re.Pattern[str]] = (
    re.compile(
        r"\b(?:improv\w*|increas\w*|decreas\w*|reduc\w*|dropp?\w*|gain\w*|boost\w*|rais\w*|lower\w*)"
        r"(?:\s+[\w\-]+){0,5}\s+by\s+(\d+(?:\.\d+)?)\s*\\?%"
        r"[^.\n]{0,50}?\bfrom\s+(\d+(?:\.\d+)?)\s*\\?%\s+to\s+(\d+(?:\.\d+)?)\s*\\?%",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bfrom\s+(\d+(?:\.\d+)?)\s*\\?%\s+to\s+(\d+(?:\.\d+)?)\s*\\?%"
        r"[^.\n]{0,40}?(?:by\s+|an?\s+(?:gain|increase|drop|decrease|improvement|reduction)\s+of\s+|\(\s*[+\-])"
        r"(\d+(?:\.\d+)?)\s*\\?%",
        re.IGNORECASE,
    ),
)

PROSE_PAIR_PCT_RE = re.compile(
    r"\bfrom\s+(\d+\.\d+)\s*\\?%\s+to\s+(\d+\.\d+)\s*\\?%"
    r"|(\d+\.\d+)\s*\\?%\s+(?:vs\.?|versus)\s+(\d+\.\d+)\s*\\?%",
    re.IGNORECASE,
)

TABULAR_BEGIN_RE = re.compile(r"\\begin\{(tabular\*?|tabularx|tabulary|longtable)\}")
TABULAR_END_RE = re.compile(r"\\end\{(tabular\*?|tabularx|tabulary|longtable)\}")
CELL_DECIMAL_RE = re.compile(
    r"^\s*(?:\\(?:textbf|underline|textit|emph|num)\{)*\s*[+\-]?\$?[+\-]?(\d+)\.(\d+)(?:\s*\\?%|\s*\$?(?:\\pm|±)[^&]*)?\}*\s*$"
)


@dataclass
class Finding:
    file: str
    line: int
    severity: str
    rule_id: str
    category: str
    message: str
    snippet: str


def strip_latex_comment(line: str) -> Tuple[str, str]:
    """Split a LaTeX line into (code, comment) respecting escaped \\%."""
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "%":
            return line[:i], line[i:]
        i += 1
    return line, ""


def mask_non_prose(code: str) -> str:
    """Replace identifiers inside non-prose commands with spaces."""
    masked = HREF_URL_RE.sub(lambda m: " " * len(m.group(0)), code)
    masked = MASK_ARG_CMD_RE.sub(lambda m: " " * len(m.group(0)), masked)
    return masked


def collect_tex_files(paths: Sequence[str]) -> List[Path]:
    files: List[Path] = []
    seen = set()
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            raise FileNotFoundError(f"Path not found: {raw}")
        if p.is_dir():
            for child in sorted(p.rglob("*.tex")):
                resolved = child.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    files.append(child)
        else:
            resolved = p.resolve()
            if resolved not in seen:
                seen.add(resolved)
                files.append(p)
    return files


def make_snippet(line: str, limit: int = 120) -> str:
    s = line.strip()
    if len(s) <= limit:
        return s
    return s[: limit - 3] + "..."


def audit_files(files: Sequence[Path]) -> List[Finding]:
    findings: List[Finding] = []

    # Cross-file registries
    labels: dict[str, Tuple[str, int]] = {}
    refs: List[Tuple[str, int, str, str]] = []  # (file, line, key, snippet)
    bare_cites: List[Tuple[str, int, str]] = []
    natbib_cites: List[Tuple[str, int, str]] = []

    for path in files:
        file_str = str(path)
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            raise OSError(f"Cannot read {path}: {exc}") from exc

        raw_lines = text.splitlines()
        code_lines = [strip_latex_comment(line)[0] for line in raw_lines]

        env_stack: List[Tuple[str, int, str]] = []
        in_verbatim: str | None = None

        # Tabular decimal precision state
        in_tabular = False
        tabular_start_line = 0
        tabular_seen_midrule = False
        tabular_col_decimals: dict[int, List[Tuple[int, int, str, str]]] = {}
        tabular_row_buf: List[Tuple[int, str]] = []

        def flush_tabular() -> None:
            nonlocal tabular_col_decimals, tabular_row_buf
            for col_idx, entries in sorted(tabular_col_decimals.items()):
                precisions = {prec for _, prec, _, _ in entries}
                if len(precisions) > 1:
                    examples = ", ".join(val for _, _, val, _ in entries[:4])
                    first_line = entries[0][0]
                    first_snip = entries[0][3]
                    findings.append(
                        Finding(
                            file=file_str,
                            line=first_line,
                            severity="warning",
                            rule_id="numeric-mixed-precision",
                            category="numeric",
                            message=(
                                f"Table column {col_idx + 1} mixes decimal precisions "
                                f"({sorted(precisions)} decimal places, e.g. {examples}); "
                                "verify whether precision should be standardized."
                            ),
                            snippet=first_snip,
                        )
                    )
            tabular_col_decimals = {}
            tabular_row_buf = []

        def process_tabular_row(row_line: int, row_text: str) -> None:
            if "\\multicolumn" in row_text or "\\toprule" in row_text or "\\bottomrule" in row_text:
                return
            if "\\midrule" in row_text or "\\hline" in row_text:
                return
            cells = row_text.split("&")
            if len(cells) < 2:
                return
            parsed_cells: List[Tuple[int, int, str]] = []
            for idx, cell in enumerate(cells):
                m = CELL_DECIMAL_RE.match(cell)
                if m:
                    int_part, dec_part = m.group(1), m.group(2)
                    parsed_cells.append((idx, len(dec_part), f"{int_part}.{dec_part}"))
            if not parsed_cells:
                return
            for idx, dec_len, val in parsed_cells:
                tabular_col_decimals.setdefault(idx, []).append(
                    (row_line, dec_len, val, make_snippet(row_text))
                )

        for idx, raw_line in enumerate(raw_lines):
            lineno = idx + 1
            code = code_lines[idx]
            snippet = make_snippet(raw_line)

            # 1. TODO / FIXME / author-note checks (run even on comments, outside verbatim)
            if in_verbatim is None:
                m_todo = TODO_RAW_RE.search(raw_line)
                if m_todo:
                    findings.append(
                        Finding(
                            file=file_str,
                            line=lineno,
                            severity="warning",
                            rule_id="latex-leftover-todo",
                            category="structure",
                            message=f'Leftover "{m_todo.group(0)}" marker found; resolve or remove before submission.',
                            snippet=snippet,
                        )
                    )
                else:
                    m_note = AUTHOR_NOTE_RE.search(code)
                    if m_note:
                        findings.append(
                            Finding(
                                file=file_str,
                                line=lineno,
                                severity="warning",
                                rule_id="latex-author-note",
                                category="structure",
                                message=f'Author annotation macro "{m_note.group(0)}" found; clean up before submission.',
                                snippet=snippet,
                            )
                        )

            # 2. Environment tracking
            for m_env in ENV_TOKEN_RE.finditer(code):
                kind, env_name = m_env.group(1), m_env.group(2).strip()
                if in_verbatim is not None:
                    if kind == "end" and env_name == in_verbatim:
                        in_verbatim = None
                        if env_stack and env_stack[-1][0] == env_name:
                            env_stack.pop()
                    continue

                if kind == "begin":
                    env_stack.append((env_name, lineno, snippet))
                    if env_name in VERBATIM_ENVS:
                        in_verbatim = env_name
                else:
                    if not env_stack:
                        findings.append(
                            Finding(
                                file=file_str,
                                line=lineno,
                                severity="error",
                                rule_id="latex-env-mismatch",
                                category="structure",
                                message=f"Unexpected \\end{{{env_name}}} with no matching \\begin{{{env_name}}}.",
                                snippet=snippet,
                            )
                        )
                    elif env_stack[-1][0] == env_name:
                        env_stack.pop()
                    else:
                        open_env, open_line, _ = env_stack[-1]
                        # Check if env_name is deeper in stack
                        deeper_idx = next(
                            (k for k in range(len(env_stack) - 1, -1, -1) if env_stack[k][0] == env_name),
                            None,
                        )
                        findings.append(
                            Finding(
                                file=file_str,
                                line=lineno,
                                severity="error",
                                rule_id="latex-env-mismatch",
                                category="structure",
                                message=(
                                    f"Environment mismatch: found \\end{{{env_name}}} "
                                    f"while \\begin{{{open_env}}} (line {open_line}) is still open."
                                ),
                                snippet=snippet,
                            )
                        )
                        if deeper_idx is not None:
                            del env_stack[deeper_idx:]

            if in_verbatim is not None:
                continue

            # 3. Labels, refs, and cites
            for m_lbl in LABEL_RE.finditer(code):
                key = m_lbl.group(1).strip()
                if key in labels:
                    prev_file, prev_line = labels[key]
                    findings.append(
                        Finding(
                            file=file_str,
                            line=lineno,
                            severity="error",
                            rule_id="latex-duplicate-label",
                            category="structure",
                            message=f'Duplicate \\label{{{key}}} (first defined at {prev_file}:{prev_line}).',
                            snippet=snippet,
                        )
                    )
                else:
                    labels[key] = (file_str, lineno)

            for m_ref in REF_RE.finditer(code):
                raw_keys = m_ref.group(1)
                for key in (k.strip() for k in raw_keys.split(",") if k.strip()):
                    refs.append((file_str, lineno, key, snippet))

            if BARE_CITE_RE.search(code):
                bare_cites.append((file_str, lineno, snippet))
            if NATBIB_CITE_RE.search(code):
                natbib_cites.append((file_str, lineno, snippet))

            # 4. Tabular precision tracking
            if TABULAR_BEGIN_RE.search(code):
                if in_tabular:
                    flush_tabular()
                in_tabular = True
                tabular_start_line = lineno
                tabular_seen_midrule = False
                tabular_col_decimals = {}
                tabular_row_buf = []
            elif TABULAR_END_RE.search(code):
                if in_tabular:
                    if tabular_row_buf:
                        joined = " ".join(part for _, part in tabular_row_buf)
                        process_tabular_row(tabular_row_buf[0][0], joined)
                    flush_tabular()
                    in_tabular = False
            elif in_tabular:
                if "\\midrule" in code:
                    tabular_seen_midrule = True
                if "\\\\" in code:
                    parts = code.split("\\\\")
                    for p_i, part in enumerate(parts[:-1]):
                        if p_i == 0 and tabular_row_buf:
                            full_row = " ".join(x for _, x in tabular_row_buf) + " " + part
                            row_l = tabular_row_buf[0][0]
                            tabular_row_buf = []
                        else:
                            full_row = part
                            row_l = lineno
                        if tabular_seen_midrule or "&" in full_row:
                            process_tabular_row(row_l, full_row)
                    tail = parts[-1].strip()
                    if tail:
                        tabular_row_buf = [(lineno, tail)]
                else:
                    if code.strip():
                        tabular_row_buf.append((lineno, code.strip()))

            # 5. Prose checks (masked to avoid matching keys/paths)
            prose = mask_non_prose(code)
            in_proof = any(e in PROOF_ENVS for e, _, _ in env_stack)

            # 5a. "significantly" without nearby statistical cues
            if SIGNIFICANTLY_RE.search(prose):
                win_start = max(0, idx - 2)
                win_end = min(len(code_lines), idx + 3)
                window_text = " ".join(code_lines[win_start:win_end])
                if not STAT_CUE_RE.search(window_text):
                    findings.append(
                        Finding(
                            file=file_str,
                            line=lineno,
                            severity="warning",
                            rule_id="overclaim-significantly",
                            category="overclaim",
                            message=(
                                'Risk check: "significantly" appears without nearby statistical evidence '
                                "(p-value, CI, ±/std, or test name). Verify statistical testing or state the factual gain."
                            ),
                            snippet=snippet,
                        )
                    )

            # 5b. Other overclaim / AI-cliche risk terms
            for rule_id, pattern, hint in OVERCLAIM_RULES:
                if rule_id == "overclaim-proves" and in_proof:
                    continue
                if pattern.search(prose):
                    findings.append(
                        Finding(
                            file=file_str,
                            line=lineno,
                            severity="warning",
                            rule_id=rule_id,
                            category="overclaim",
                            message=f"Risk check: {hint}",
                            snippet=snippet,
                        )
                    )

            # 5c. Percentage (%) vs percentage points (pp) ambiguity
            if not re.search(r"\b(?:pp|percentage\s+points?|relative)\b", code, re.IGNORECASE):
                for pat in PCT_VS_PP_PATTERNS:
                    m_pp = pat.search(code)
                    if m_pp:
                        findings.append(
                            Finding(
                                file=file_str,
                                line=lineno,
                                severity="warning",
                                rule_id="numeric-pct-vs-pp",
                                category="numeric",
                                message=(
                                    'Possible "%" vs percentage-point ("pp") ambiguity: when reporting a change '
                                    'between two percentage metrics, distinguish absolute percentage points ("pp") '
                                    'from relative "%" change.'
                                ),
                                snippet=snippet,
                            )
                        )
                        break

            # 5d. Prose adjacent percentage precision mismatch
            for m_pair in PROSE_PAIR_PCT_RE.finditer(code):
                a = m_pair.group(1) or m_pair.group(3)
                b = m_pair.group(2) or m_pair.group(4)
                if a and b:
                    dec_a = len(a.split(".")[1])
                    dec_b = len(b.split(".")[1])
                    if dec_a != dec_b:
                        findings.append(
                            Finding(
                                file=file_str,
                                line=lineno,
                                severity="warning",
                                rule_id="numeric-mixed-precision",
                                category="numeric",
                                message=(
                                    f"Adjacent percentage values ({a}% vs {b}%) use different decimal "
                                    f"precisions ({dec_a} vs {dec_b} decimal places); verify consistency."
                                ),
                                snippet=snippet,
                            )
                        )

        # Unclosed environments at EOF
        if in_tabular:
            flush_tabular()
        for open_env, open_line, open_snip in env_stack:
            findings.append(
                Finding(
                    file=file_str,
                    line=open_line,
                    severity="error",
                    rule_id="latex-env-unclosed",
                    category="structure",
                    message=f"Unclosed environment \\begin{{{open_env}}} (no matching \\end{{{open_env}}}).",
                    snippet=open_snip,
                )
            )

    # Cross-file orphan references
    for ref_file, ref_line, key, ref_snip in refs:
        if key not in labels:
            findings.append(
                Finding(
                    file=ref_file,
                    line=ref_line,
                    severity="error",
                    rule_id="latex-orphan-ref",
                    category="structure",
                    message=(
                        f"Orphan reference to undefined label \\label{{{key}}} "
                        "(check spelling or pass all project .tex files)."
                    ),
                    snippet=ref_snip,
                )
            )

    # Mixed \cite and \citet/\citep
    if bare_cites and natbib_cites:
        first_file, first_line, first_snip = bare_cites[0]
        findings.append(
            Finding(
                file=first_file,
                line=first_line,
                severity="warning",
                rule_id="latex-mixed-cite",
                category="structure",
                message=(
                    f"Mixed citation commands detected across scanned files: "
                    f"{len(bare_cites)} line(s) with \\cite and {len(natbib_cites)} line(s) "
                    "with \\citet/\\citep. Standardize citation style (e.g., natbib \\citet/\\citep)."
                ),
                snippet=first_snip,
            )
        )

    findings.sort(key=lambda f: (f.file, f.line, -SEVERITY_ORDER[f.severity], f.rule_id))
    return findings


def summarize(findings: Sequence[Finding]) -> dict[str, int]:
    counts = {"total": len(findings), "error": 0, "warning": 0, "info": 0}
    for f in findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
    return counts


def format_markdown(files: Sequence[Path], findings: Sequence[Finding]) -> str:
    counts = summarize(findings)
    lines = [
        "# LaTeX Static Audit Report (`audit_tex.py`)",
        "",
        f"- Scanned files: {len(files)}",
        f"- Findings: {counts['total']} (errors: {counts['error']}, warnings: {counts['warning']}, info: {counts['info']})",
        "- Note: Overclaiming and numeric items are risk prompts for author verification, not automatic deletions.",
        "",
    ]
    if not findings:
        lines.append("No issues detected.")
        return "\n".join(lines) + "\n"

    for f in findings:
        lines.append(
            f"- **[{f.severity.upper()}]** `{f.file}:{f.line}` (`{f.rule_id}`): {f.message}"
        )
        if f.snippet:
            lines.append(f"  - Context: `{f.snippet}`")
    return "\n".join(lines) + "\n"


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Zero-dependency static risk audit for LaTeX AI/ML papers."
    )
    parser.add_argument(
        "paths",
        nargs="+",
        help="One or more .tex files or directories containing .tex files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON instead of Markdown report.",
    )
    parser.add_argument(
        "--fail-on",
        choices=("error", "warning", "info"),
        default="warning",
        help="Minimum severity that triggers exit code 1 (default: warning).",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        files = collect_tex_files(args.paths)
    except (FileNotFoundError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if not files:
        print("Error: No .tex files found in the given paths.", file=sys.stderr)
        return 2

    try:
        findings = audit_files(files)
    except OSError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    threshold = SEVERITY_ORDER[args.fail_on]
    has_failure = any(SEVERITY_ORDER[f.severity] >= threshold for f in findings)
    exit_code = 1 if has_failure else 0

    if args.json:
        payload = {
            "tool": "audit_tex.py",
            "scanned_files": [str(p) for p in files],
            "summary": summarize(findings),
            "fail_on": args.fail_on,
            "exit_code": exit_code,
            "findings": [asdict(f) for f in findings],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(files, findings), end="")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
