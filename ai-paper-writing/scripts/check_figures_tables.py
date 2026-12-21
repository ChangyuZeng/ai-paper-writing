#!/usr/bin/env python3
"""Pre-submission static checker for LaTeX figures and booktabs tables.

Zero-dependency Python 3 standard-library tool that checks:
  1. Missing \\label, \\label placed before \\caption, or unreferenced figures/tables
  2. Missing or overly short captions (object, condition, panel decoding check)
  3. Vertical rules (|) and \\hline usage instead of booktabs in tables
  4. Raster images (.png/.jpg/.jpeg) in \\includegraphics (gentle vector-.pdf hint)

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
from typing import List, Optional, Sequence, Set, Tuple

SEVERITY_ORDER = {"info": 0, "warning": 1, "error": 2}
FIGURE_ENVS = {"figure", "figure*", "wrapfigure", "sidewaysfigure"}
TABLE_ENVS = {"table", "table*", "wraptable", "sidewaystable"}
FLOAT_ENVS = FIGURE_ENVS | TABLE_ENVS
TABULAR_ENVS = {"tabular", "tabular*", "tabularx", "tabulary", "longtable"}
TABULAR_WIDTH_ARG_ENVS = {"tabular*", "tabularx", "tabulary"}
RASTER_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".gif"}

ENV_TOKEN_RE = re.compile(r"\\(begin|end)\{([^}]+)\}")
LABEL_RE = re.compile(r"\\label\{([^}]+)\}")
REF_RE = re.compile(
    r"\\(?:(?:eq|auto|page|v|name|C|c)?ref\*?|"
    r"(?:Fig|fig|Tab|tab|Sec|sec|Eq|eq|Alg|alg)ref)\{([^}]+)\}"
)
INCLUDEGRAPHICS_RE = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
HLINE_RE = re.compile(r"\\hline\b")
CAPTION_CMD_RE = re.compile(r"\\caption\*?(?:\[[^\]]*\])?\s*\{")
LATEX_CMD_RE = re.compile(r"\\[a-zA-Z@]+\*?(?:\[[^\]]*\])?")


@dataclass
class Finding:
    file: str
    line: int
    severity: str
    rule_id: str
    category: str
    message: str
    snippet: str


@dataclass
class FloatBlock:
    file: str
    env: str
    start_line: int
    end_line: int
    content: str
    line_offsets: List[int]


def strip_latex_comment(line: str) -> str:
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "%":
            return line[:i]
        i += 1
    return line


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


def make_snippet(text: str, limit: int = 120) -> str:
    s = " ".join(text.strip().split())
    if len(s) <= limit:
        return s
    return s[: limit - 3] + "..."


def extract_brace_arg(text: str, open_brace_idx: int) -> Optional[Tuple[str, int]]:
    """Return (inner_content, end_index_after_closing_brace) starting at '{'."""
    if open_brace_idx >= len(text) or text[open_brace_idx] != "{":
        return None
    depth = 0
    i = open_brace_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[open_brace_idx + 1 : i], i + 1
        i += 1
    return None


def skip_ws_and_optional(text: str, idx: int) -> int:
    n = len(text)
    while idx < n and text[idx].isspace():
        idx += 1
    while idx < n and text[idx] == "[":
        depth = 0
        while idx < n:
            if text[idx] == "\\":
                idx += 2
                continue
            if text[idx] == "[":
                depth += 1
            elif text[idx] == "]":
                depth -= 1
                if depth == 0:
                    idx += 1
                    break
            idx += 1
        while idx < n and text[idx].isspace():
            idx += 1
    return idx


def offset_to_line(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def line_at(lines: Sequence[str], lineno: int) -> str:
    if 1 <= lineno <= len(lines):
        return make_snippet(lines[lineno - 1])
    return ""


def strip_braces_in_colspec(spec: str) -> str:
    """Remove brace-enclosed arguments like @{...}, >{...}, p{...} so only top-level spec remains."""
    out: List[str] = []
    depth = 0
    i = 0
    n = len(spec)
    while i < n:
        ch = spec[i]
        if ch == "\\":
            if depth == 0:
                out.append(ch)
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            if depth > 0:
                depth -= 1
        elif depth == 0:
            out.append(ch)
        i += 1
    return "".join(out)


def caption_word_count(caption_body: str) -> int:
    cleaned = LATEX_CMD_RE.sub(" ", caption_body)
    cleaned = re.sub(r"[{}~$^_\\]", " ", cleaned)
    words = re.findall(r"[A-Za-z0-9]+(?:['\-][A-Za-z0-9]+)*|[\u4e00-\u9fff]", cleaned)
    return len(words)


def check_files(files: Sequence[Path], min_caption_words: int = 6) -> List[Finding]:
    findings: List[Finding] = []
    all_refs: Set[str] = set()
    file_texts: List[Tuple[Path, str, List[str]]] = []

    for path in files:
        try:
            raw = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            raise OSError(f"Cannot read {path}: {exc}") from exc
        raw_lines = raw.splitlines()
        stripped = "\n".join(strip_latex_comment(line) for line in raw_lines)
        file_texts.append((path, stripped, raw_lines))

        for m_ref in REF_RE.finditer(stripped):
            for key in (k.strip() for k in m_ref.group(1).split(",") if k.strip()):
                all_refs.add(key)

    for path, text, raw_lines in file_texts:
        file_str = str(path)

        # 1. Scan all float environments (figure/figure*/table/table*)
        float_stack: List[Tuple[str, int]] = []
        floats: List[Tuple[str, int, int]] = []  # (env, start_offset, end_offset)
        tabular_stack: List[Tuple[str, int]] = []
        tabulars: List[Tuple[str, int, int]] = []

        for m in ENV_TOKEN_RE.finditer(text):
            kind, env = m.group(1), m.group(2).strip()
            if env in FLOAT_ENVS:
                if kind == "begin":
                    float_stack.append((env, m.start()))
                elif float_stack and float_stack[-1][0] == env:
                    start_env, start_off = float_stack.pop()
                    floats.append((start_env, start_off, m.end()))
            if env in TABULAR_ENVS:
                if kind == "begin":
                    tabular_stack.append((env, m.start()))
                elif tabular_stack and tabular_stack[-1][0] == env:
                    start_env, start_off = tabular_stack.pop()
                    tabulars.append((start_env, start_off, m.end()))

        for env, start_off, end_off in floats:
            block = text[start_off:end_off]
            start_line = offset_to_line(text, start_off)
            kind_label = "Figure" if env in FIGURE_ENVS else "Table"

            # Labels inside float
            label_matches = list(LABEL_RE.finditer(block))
            caption_matches = list(CAPTION_CMD_RE.finditer(block))

            if not label_matches:
                findings.append(
                    Finding(
                        file=file_str,
                        line=start_line,
                        severity="error",
                        rule_id="float-missing-label",
                        category="float",
                        message=f"{kind_label} environment (\\begin{{{env}}}) is missing a \\label{{...}}.",
                        snippet=line_at(raw_lines, start_line),
                    )
                )
            else:
                # Check if any label in this float is referenced
                keys = [m.group(1).strip() for m in label_matches]
                for m_lbl, key in zip(label_matches, keys):
                    lbl_line = offset_to_line(text, start_off + m_lbl.start())
                    if key not in all_refs:
                        findings.append(
                            Finding(
                                file=file_str,
                                line=lbl_line,
                                severity="warning",
                                rule_id="float-unreferenced-label",
                                category="float",
                                message=(
                                    f"{kind_label} label \\label{{{key}}} is never referenced in the scanned text "
                                    "(add a \\ref or pass the main .tex file)."
                                ),
                                snippet=line_at(raw_lines, lbl_line),
                            )
                        )
                # Check if the first label precedes the first caption (LaTeX numbering pitfall)
                if caption_matches and label_matches[0].start() < caption_matches[0].start():
                    lbl_line = offset_to_line(text, start_off + label_matches[0].start())
                    findings.append(
                        Finding(
                            file=file_str,
                            line=lbl_line,
                            severity="warning",
                            rule_id="float-label-before-caption",
                            category="float",
                            message=(
                                f"\\label{{{keys[0]}}} appears before \\caption in \\begin{{{env}}}; "
                                "place \\label after \\caption so cross-references bind to the float number."
                            ),
                            snippet=line_at(raw_lines, lbl_line),
                        )
                    )

            # Caption presence and length heuristic
            if not caption_matches:
                findings.append(
                    Finding(
                        file=file_str,
                        line=start_line,
                        severity="error",
                        rule_id="float-missing-caption",
                        category="caption",
                        message=f"{kind_label} environment (\\begin{{{env}}}) is missing a \\caption{{...}}.",
                        snippet=line_at(raw_lines, start_line),
                    )
                )
            else:
                # Inspect the main caption (longest caption if subfigures have sub-captions, or first \caption)
                m_cap = caption_matches[0]
                cap_open = m_cap.end() - 1
                extracted = extract_brace_arg(block, cap_open)
                if extracted is not None:
                    cap_body, _ = extracted
                    words = caption_word_count(cap_body)
                    cap_line = offset_to_line(text, start_off + m_cap.start())
                    if words < min_caption_words:
                        findings.append(
                            Finding(
                                file=file_str,
                                line=cap_line,
                                severity="warning",
                                rule_id="float-short-caption",
                                category="caption",
                                message=(
                                    f"{kind_label} caption is very short ({words} words, threshold {min_caption_words}); "
                                    "verify it states the object, experimental condition, symbol/panel decoding, and bounded takeaway."
                                ),
                                snippet=make_snippet(cap_body) or line_at(raw_lines, cap_line),
                            )
                        )

        # 2. Scan tabular environments for vertical rules and \hline
        for env, start_off, end_off in tabulars:
            block = text[start_off:end_off]
            start_line = offset_to_line(text, start_off)

            # Parse column spec right after \begin{tabular...}
            begin_prefix = f"\\begin{{{env}}}"
            idx = len(begin_prefix)
            idx = skip_ws_and_optional(block, idx)
            if env in TABULAR_WIDTH_ARG_ENVS:
                width_arg = extract_brace_arg(block, idx)
                if width_arg is not None:
                    _, idx = width_arg
                    idx = skip_ws_and_optional(block, idx)
            colspec_arg = extract_brace_arg(block, idx)
            if colspec_arg is not None:
                colspec, _ = colspec_arg
                top_spec = strip_braces_in_colspec(colspec)
                if "|" in top_spec:
                    findings.append(
                        Finding(
                            file=file_str,
                            line=start_line,
                            severity="warning",
                            rule_id="table-vertical-rules",
                            category="table",
                            message=(
                                f'Tabular column spec "{colspec}" contains vertical rule(s) "|"; '
                                "prefer clean booktabs three-line tables with whitespace grouping instead of vertical lines."
                            ),
                            snippet=line_at(raw_lines, start_line),
                        )
                    )

            m_hline = HLINE_RE.search(block)
            if m_hline:
                hline_line = offset_to_line(text, start_off + m_hline.start())
                findings.append(
                    Finding(
                        file=file_str,
                        line=hline_line,
                        severity="warning",
                        rule_id="table-hline-used",
                        category="table",
                        message=(
                            "Table uses \\hline; prefer booktabs rules "
                            "(\\toprule, \\midrule, \\bottomrule) for cleaner spacing and typography."
                        ),
                        snippet=line_at(raw_lines, hline_line),
                    )
                )

        # 3. Scan \includegraphics for raster formats
        for m_img in INCLUDEGRAPHICS_RE.finditer(text):
            img_path = m_img.group(1).strip()
            ext = Path(img_path).suffix.lower()
            if ext in RASTER_EXTS:
                img_line = offset_to_line(text, m_img.start())
                findings.append(
                    Finding(
                        file=file_str,
                        line=img_line,
                        severity="info",
                        rule_id="figure-raster-image",
                        category="figure",
                        message=(
                            f'Raster image "{img_path}" ({ext}) included; if this is a line plot, bar chart, '
                            "or schematic diagram, prefer vector .pdf for crisp scaling (photos/renders are fine as bitmaps)."
                        ),
                        snippet=line_at(raw_lines, img_line),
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
        "# Figure & Table Pre-Check Report (`check_figures_tables.py`)",
        "",
        f"- Scanned files: {len(files)}",
        f"- Findings: {counts['total']} (errors: {counts['error']}, warnings: {counts['warning']}, info: {counts['info']})",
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
        description="Zero-dependency static pre-checker for LaTeX figures and tables."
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
        "--min-caption-words",
        type=int,
        default=6,
        help="Minimum word count before flagging a caption as overly short (default: 6).",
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
        findings = check_files(files, min_caption_words=args.min_caption_words)
    except OSError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    threshold = SEVERITY_ORDER[args.fail_on]
    has_failure = any(SEVERITY_ORDER[f.severity] >= threshold for f in findings)
    exit_code = 1 if has_failure else 0

    if args.json:
        payload = {
            "tool": "check_figures_tables.py",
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
