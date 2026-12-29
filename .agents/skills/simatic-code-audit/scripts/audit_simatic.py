#!/usr/bin/env python3
"""
Automated SIMATIC PLC (SCL) & WinCC Unified (JS) Compliance Auditor.

Checks artifacts against the 4-tier workspace standard:
  Tier 1: Siemens Safety Guideline V1.6 (SAF-*)
  Tier 2: Siemens PLC Style Guide V2.1.0 (PLC-*) & WinCC Unified HMI V1.0 (HMI-*)
  Tier 3: Siemens Programming Guideline V1.6
  Tier 4: SIMATIC PLC Clean Code Guidelines V1.1 (CC001-CC032)

Usage:
  python3 audit_simatic.py <path> [<path> ...] [--stage DEV|FAT|SAT] [--format markdown|json]
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import pathlib
import re
import sys
from typing import Iterable

SUPPORTED_EXTS = {".scl", ".s7dcl", ".udt", ".db", ".js"}

TODO_VALID_RE = re.compile(r"\bTODO\s+\d{4}-\d{2}-\d{2}\s+[A-Za-z0-9_-]{2,8}:\s+\S+")
HUNGARIAN_RE = re.compile(r"^(bo|r32|r64|i16|i32|u16|u32|ibo|qbo|dw|str)[A-Z]")
NEG_BOOL_RE = re.compile(r"^(isNot|not[A-Z]|no(Error|Fault|Alarm|Ready)|disable[A-Z]|prevent[A-Z])")
LEGACY_BLOCK_PREFIX_RE = re.compile(r"^(FB|FC|DB)(_|[A-Z])")
VAGUE_BLOCK_RE = re.compile(r"^(Block\d+|MyFB|MyFC|Test\d*|TempBlock)$", re.I)
MARKER_MEM_RE = re.compile(r"(?<![A-Za-z0-9_])%M[BWDL]?\d+(?:\.\d+)?\b", re.I)
BOOL_CMP_RE = re.compile(r"(?<!:)(?:=|<>)\s*(?:TRUE|FALSE)\b", re.I)
EXT_STAT_RE = re.compile(r"\.stat[A-Z][A-Za-z0-9_]*\b")
DEAD_CODE_COMMENT_RE = re.compile(r"^\s*//.*\b(END_IF|END_CASE|END_FOR|END_WHILE)\s*;|^\s*//\s*#[A-Za-z0-9_]+\s*:=")
TIMER_TYPES_RE = re.compile(r"\b(TON_TIME|TOF_TIME|TP_TIME|TON|TOF|TP|R_TRIG|F_TRIG)\b", re.I)
LOGIC_OP_RE = re.compile(r"\b(AND|OR|XOR)\b", re.I)
TRAILING_LOGIC_OP_RE = re.compile(r"\b(AND|OR|XOR)\s*$", re.I)
REL_OP_RE = re.compile(r"<>|<=|>=|(?<![:<>=])=(?![>=])|<(?!=|>)|(?<![:=])>(?!=)")


def has_unparenthesized_comparison(expr: str) -> bool:
    """Return True if a relational comparison operator appears at parenthesis depth 0."""
    # Ignore function-call named parameter assignments ':=' and '=>'
    depth = 0
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch == "(":
            depth += 1
            i += 1
            continue
        if ch == ")":
            depth = max(0, depth - 1)
            i += 1
            continue
        if depth == 0:
            two = expr[i:i + 2]
            if two in {":=", "=>"}:
                i += 2
                continue
            if two in {"<>", "<=", ">="}:
                return True
            if ch in {"=", "<", ">"}:
                return True
        i += 1
    return False


@dataclasses.dataclass
class Finding:
    file: str
    line: int
    symbol: str
    rule_id: str
    tier: int
    severity: str  # "Tier 1 Safety Blocker" | "Release Blocker" | "Rule Violation" | "Recommendation"
    message: str
    fix: str


def strip_scl_line_comment(line: str) -> tuple[str, str]:
    """Split an SCL line into (code_part, comment_part), respecting single-quoted strings."""
    in_str = False
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == "'":
            in_str = not in_str
        elif not in_str and ch == "/" and i + 1 < len(line) and line[i + 1] == "/":
            return line[:i], line[i:]
        i += 1
    return line, ""


def iter_target_files(paths: Iterable[str]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for raw in paths:
        p = pathlib.Path(raw)
        if not p.exists():
            print(f"Warning: path not found: {raw}", file=sys.stderr)
            continue
        if p.is_file():
            if p.suffix.lower() in SUPPORTED_EXTS:
                files.append(p)
        else:
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTS:
                    files.append(child)
    return files


def audit_scl_file(path: pathlib.Path, stage: str) -> list[Finding]:
    findings: list[Finding] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    rel = str(path)

    in_var_section: str | None = None  # VAR_INPUT, VAR_OUTPUT, VAR_IN_OUT, VAR, VAR_TEMP, VAR CONSTANT
    in_body = False
    in_header_region = False
    current_block_type: str | None = None
    current_block_name: str = ""
    current_block_start_line = 0
    current_block_has_region = False

    timer_instances: set[str] = set()
    case_stack: list[tuple[int, bool]] = []  # (start_line, has_else)
    cond_depth = 0  # IF / CASE depth inside BEGIN..END_*
    in_if_cond = False
    if_cond_lines = 0
    in_while_start: int | None = None
    while_buf: list[str] = []

    is_s7dcl = path.suffix.lower() == ".s7dcl"
    is_s7dcl_scl = False
    is_safety_file = bool(re.search(r"(^|[_-])F[_A-Z]|SAFETY", path.stem, re.I))

    for lineno, raw_line in enumerate(lines, start=1):
        # TIA Portal Courier New / external source import breaks on non-ASCII punctuation
        line_without_wstring = re.sub(r"\bWSTRING#'[^']*'", "", raw_line, flags=re.I)
        if any(ord(ch) > 127 for ch in line_without_wstring):
            findings.append(Finding(
                file=rel, line=lineno, symbol="non-ASCII", rule_id="TIA-ASCII", tier=2,
                severity="Rule Violation",
                message="Non-ASCII character detected in SCL/UDT/DB source (breaks TIA Portal Courier New / external source import).",
                fix="Replace UTF-8 punctuation (e.g., em-dash, arrows, curly quotes) with plain 7-bit ASCII ('-', '->', '<=', '>=')."
            ))
        code, comment = strip_scl_line_comment(raw_line)
        code_s = code.strip()
        upper_s = code_s.upper()

        # Track Description header region to avoid false positives on example comments
        if re.match(r"^REGION\s+Description\s+header\b", code_s, re.I):
            in_header_region = True
        elif in_header_region and re.match(r"^END_REGION\b", code_s, re.I):
            in_header_region = False

        # --- Comment checks (TODO & dead code) ---
        if comment:
            if re.search(r"\bTODO\b", comment):
                if not TODO_VALID_RE.search(comment):
                    findings.append(Finding(
                        file=rel, line=lineno, symbol="TODO", rule_id="CC027", tier=4,
                        severity="Rule Violation",
                        message="Malformed TODO comment (must match 'TODO YYYY-MM-DD XXX: <description>').",
                        fix="Reformat to '// TODO YYYY-MM-DD XXX: <clear action>' and pair overrides with _TESTING."
                    ))
                elif stage in {"FAT", "SAT"}:
                    findings.append(Finding(
                        file=rel, line=lineno, symbol="TODO", rule_id="CC027", tier=4,
                        severity="Release Blocker",
                        message=f"Unresolved TODO comment present at {stage} release gate.",
                        fix="Resolve the pending task and remove the TODO comment before SAT handover."
                    ))
            if not in_header_region and DEAD_CODE_COMMENT_RE.search(comment):
                findings.append(Finding(
                    file=rel, line=lineno, symbol="comment", rule_id="CC022", tier=4,
                    severity="Rule Violation",
                    message="Commented-out SCL code detected (dead code).",
                    fix="Delete commented-out code; rely on version control (Git/VCI/Project Server)."
                ))

        # --- Test DB references (_TESTING / _TESTING_SAFETY) ---
        if "_TESTING_SAFETY" in code:
            findings.append(Finding(
                file=rel, line=lineno, symbol="_TESTING_SAFETY", rule_id="CC026", tier=1,
                severity="Tier 1 Safety Blocker",
                message="_TESTING_SAFETY reference requires safety-engineer sign-off and mandatory removal before SAT.",
                fix="Verify Tier 1 Safety isolation and delete _TESTING_SAFETY before SAT."
            ))
        elif re.search(r"\b_TESTING\b", code):
            sev = "Release Blocker" if stage in {"FAT", "SAT"} else "Recommendation"
            findings.append(Finding(
                file=rel, line=lineno, symbol="_TESTING", rule_id="CC026", tier=4,
                severity=sev,
                message=f"_TESTING DB reference detected (stage={stage}).",
                fix="Remove _TESTING DB and all references before FAT/SAT handover."
            ))

        # --- Block header detection ---
        m_blk = re.match(
            r'^(FUNCTION_BLOCK|FUNCTION|DATA_BLOCK|ORGANIZATION_BLOCK)\s+"?([A-Za-z0-9_]+)"?',
            code_s, re.I
        )
        if m_blk:
            current_block_type = m_blk.group(1).upper()
            current_block_name = m_blk.group(2)
            current_block_start_line = lineno
            current_block_has_region = False
            in_body = False
            in_var_section = None
            timer_instances.clear()
            cond_depth = 0

            if current_block_name not in {"_TESTING", "_TESTING_SAFETY"}:
                if LEGACY_BLOCK_PREFIX_RE.match(current_block_name):
                    findings.append(Finding(
                        file=rel, line=lineno, symbol=current_block_name, rule_id="CC002", tier=4,
                        severity="Rule Violation",
                        message=f"Legacy block-type prefix on '{current_block_name}'.",
                        fix="Remove FB_/FC_/DB_ prefix and use descriptive UpperCamelCase."
                    ))
                if VAGUE_BLOCK_RE.match(current_block_name):
                    findings.append(Finding(
                        file=rel, line=lineno, symbol=current_block_name, rule_id="CC002", tier=4,
                        severity="Rule Violation",
                        message=f"Vague/placeholder block name '{current_block_name}'.",
                        fix="Rename to a descriptive functional UpperCamelCase identifier."
                    ))
            continue

        # --- End of block ---
        if re.match(r"^END_(FUNCTION_BLOCK|FUNCTION|DATA_BLOCK|ORGANIZATION_BLOCK)\b", code_s, re.I):
            check_region = (not is_s7dcl) or is_s7dcl_scl
            if (
                current_block_type in {"FUNCTION_BLOCK", "FUNCTION", "ORGANIZATION_BLOCK"}
                and in_body
                and check_region
                and not current_block_has_region
            ):
                findings.append(Finding(
                    file=rel, line=current_block_start_line, symbol=current_block_name,
                    rule_id="CC021", tier=4, severity="Rule Violation",
                    message=f"Block '{current_block_name}' contains no REGION ... END_REGION blocks.",
                    fix="Organize SCL code into named REGION sections starting with 'REGION Description header'."
                ))
            current_block_type = None
            in_body = False
            in_var_section = None
            cond_depth = 0
            continue

        # Track SIMATIC SD (.s7dcl) language attributes
        if is_s7dcl and re.search(r"S7_Language\s*:=\s*'SCL'", code_s, re.I):
            is_s7dcl_scl = True
        if is_s7dcl and code_s.startswith("{") and code_s.endswith("}") and not in_body:
            # Skip standalone metadata attribute lines (still check safety writable above)
            pass

        # --- Safety attribute check ---
        if is_safety_file and re.search(r"ExternalWritable\s*:=\s*'True'|S7_HMI_Writable\s*:=\s*'True'", code_s, re.I):
            findings.append(Finding(
                file=rel, line=lineno, symbol="F-tag", rule_id="SAF-4.2", tier=1,
                severity="Tier 1 Safety Blocker",
                message="Fail-safe tag marked writable from HMI/OPC UA.",
                fix="Deactivate 'Writable from HMI/OPC UA' on all fail-safe tags."
            ))

        # --- VAR section tracking ---
        m_var = re.match(r"^(VAR_INPUT|VAR_OUTPUT|VAR_IN_OUT|VAR_TEMP|VAR\s+CONSTANT|VAR)\b", code_s, re.I)
        if m_var and not in_body:
            in_var_section = re.sub(r"\s+", " ", m_var.group(1).upper())
            continue
        if re.match(r"^END_VAR\b", code_s, re.I) and not in_body:
            in_var_section = None
            continue
        if re.match(r"^BEGIN\b", code_s, re.I) or (is_s7dcl and re.match(r"^NETWORK\b", code_s, re.I)):
            in_body = True
            in_var_section = None
            continue

        # --- Variable declaration checks ---
        if in_var_section and ":" in code_s:
            m_decl = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*(?:\{[^}]*\})?\s*:\s*([^;:=]+)", code_s)
            if m_decl:
                vname, vtype = m_decl.group(1), m_decl.group(2).strip()
                if in_var_section != "VAR CONSTANT":
                    if HUNGARIAN_RE.match(vname):
                        findings.append(Finding(
                            file=rel, line=lineno, symbol=vname, rule_id="PLC-NF007", tier=2,
                            severity="Rule Violation",
                            message=f"Hungarian data-type prefix detected on '{vname}'.",
                            fix="Remove type prefix (bo/r32/i16/etc.); use semantic lowerCamelCase with stat/temp/inst/ext as appropriate."
                        ))
                    if vtype.upper() == "BOOL" and NEG_BOOL_RE.match(vname):
                        findings.append(Finding(
                            file=rel, line=lineno, symbol=vname, rule_id="CC004", tier=4,
                            severity="Rule Violation",
                            message=f"Negative Boolean identifier '{vname}' risks double negatives.",
                            fix="Rename to a positive state/question (e.g., isReady, isEnabled, hasError)."
                        ))
                if in_var_section in {"VAR_INPUT", "VAR_OUTPUT", "VAR_IN_OUT"} and re.match(r"^Variant\b", vtype, re.I):
                    findings.append(Finding(
                        file=rel, line=lineno, symbol=vname, rule_id="PLC-PE004", tier=2,
                        severity="Recommendation",
                        message=f"Formal parameter '{vname}' uses Variant (runtime overhead).",
                        fix="Prefer ARRAY[*] (PLC-AL003) or typed PLC data types (PLC-DA004)."
                    ))
                if (
                    current_block_type == "FUNCTION"
                    and in_var_section in {"VAR_INPUT", "VAR_OUTPUT", "VAR_IN_OUT"}
                    and re.match(r"^W?String\s*\[", vtype, re.I)
                ):
                    findings.append(Finding(
                        file=rel, line=lineno, symbol=vname, rule_id="TIA-FC-STR", tier=2,
                        severity="Rule Violation",
                        message=f"FC formal parameter '{vname}' specifies a String/WString length ('{vtype}'), which TIA Portal rejects on FUNCTION interfaces.",
                        fix="Remove the [n] length specifier on FC VAR_INPUT/VAR_OUTPUT/VAR_IN_OUT (use unsized String or WString); keep String[n] on UDTs, DBs, VAR_TEMP, and FB interfaces (PLC-AL004)."
                    ))
                if in_var_section == "VAR" and TIMER_TYPES_RE.search(vtype):
                    timer_instances.add(vname)
            continue

        # --- Executable body checks ---
        if not in_body or not code_s:
            continue

        if re.match(r"^REGION\b", code_s, re.I):
            current_block_has_region = True

        # Legacy %M memory
        for m_mem in MARKER_MEM_RE.finditer(code_s):
            findings.append(Finding(
                file=rel, line=lineno, symbol=m_mem.group(0), rule_id="CC005", tier=4,
                severity="Rule Violation",
                message=f"Legacy marker memory '{m_mem.group(0)}' is prohibited.",
                fix="Replace %M memory with an optimized Global DB or local FB/FC interface variable."
            ))

        # Explicit = TRUE / = FALSE comparisons
        if BOOL_CMP_RE.search(code_s):
            findings.append(Finding(
                file=rel, line=lineno, symbol=code_s[:40], rule_id="CC014", tier=4,
                severity="Rule Violation",
                message="Explicit comparison against literal TRUE/FALSE.",
                fix="Use direct Boolean evaluation: 'IF #cond THEN' or 'IF NOT #cond THEN'."
            ))

        # External access to another block's .stat*
        for m_ext in EXT_STAT_RE.finditer(code_s):
            findings.append(Finding(
                file=rel, line=lineno, symbol=m_ext.group(0), rule_id="CC024", tier=2,
                severity="Rule Violation",
                message=f"External access to internal static variable '{m_ext.group(0)}' violates PLC-DA006 / CC024.",
                fix="Expose a semantic VAR_OUTPUT on the called FB instead of reading internal stat* variables."
            ))

        # Track IF / CASE depth & CASE..ELSE completeness
        if re.match(r"^IF\b", upper_s):
            cond_depth += 1
            in_if_cond = True
            if_cond_lines = 0
        elif re.match(r"^ELSIF\b", upper_s):
            in_if_cond = True
            if_cond_lines = 0
        elif re.match(r"^END_IF\b", upper_s):
            cond_depth = max(0, cond_depth - 1)
            in_if_cond = False

        # CC028 & CC029 checks inside IF / ELSIF condition headers
        if in_if_cond:
            if_cond_lines += 1
            ends_with_then = bool(re.search(r"\bTHEN\s*$", upper_s))
            expr_part = re.sub(r"^(?:IF|ELSIF)\b", "", code_s, flags=re.I).strip()
            expr_part = re.sub(r"\bTHEN\s*$", "", expr_part, flags=re.I).strip()

            if expr_part:
                if TRAILING_LOGIC_OP_RE.search(expr_part):
                    findings.append(Finding(
                        file=rel, line=lineno, symbol=expr_part[:40], rule_id="CC029", tier=4,
                        severity="Rule Violation",
                        message="Trailing logical operator (AND/OR/XOR) at end of IF/ELSIF condition line.",
                        fix="Place AND/OR/XOR at the start of the next line (PLC-NF014, CC029)."
                    ))
                body_after_lead = re.sub(r"^(?:AND|OR|XOR)\b", "", expr_part, flags=re.I).strip()
                if LOGIC_OP_RE.search(body_after_lead) and not TRAILING_LOGIC_OP_RE.search(expr_part):
                    findings.append(Finding(
                        file=rel, line=lineno, symbol=expr_part[:40], rule_id="CC029", tier=4,
                        severity="Rule Violation",
                        message="Multiple conditions on a single IF/ELSIF line or inline grouped parentheses.",
                        fix="Put each condition on its own line with leading AND/OR/XOR and place grouped (...) on new lines (CC029)."
                    ))
                if has_unparenthesized_comparison(body_after_lead):
                    findings.append(Finding(
                        file=rel, line=lineno, symbol=expr_part[:40], rule_id="CC028", tier=4,
                        severity="Rule Violation",
                        message="Comparison/relational expression is not encapsulated in parentheses ().",
                        fix="Wrap every comparison (=, <>, <, <=, >, >=) in parentheses: e.g. (#a > #b) (PLC-NF014, CC028)."
                    ))
                if ends_with_then and if_cond_lines > 1:
                    findings.append(Finding(
                        file=rel, line=lineno, symbol="THEN", rule_id="CC029", tier=4,
                        severity="Rule Violation",
                        message="Multi-line IF/ELSIF places THEN on the same line as a condition.",
                        fix="Place THEN on its own line aligned with IF/ELSIF (PLC-NF014, CC029)."
                    ))

            if ends_with_then:
                in_if_cond = False

        if re.match(r"^CASE\b", upper_s):
            cond_depth += 1
            case_stack.append((lineno, False))
        elif re.match(r"^ELSE\b", upper_s) and case_stack and cond_depth == len(case_stack):
            # Mark innermost CASE as having ELSE when ELSE is at CASE level
            start_ln, _ = case_stack[-1]
            case_stack[-1] = (start_ln, True)
        elif re.match(r"^ELSE\b", upper_s) and case_stack:
            # Also handle ELSE directly inside CASE when IFs are closed
            start_ln, _ = case_stack[-1]
            case_stack[-1] = (start_ln, True)
        elif re.match(r"^END_CASE\b", upper_s):
            cond_depth = max(0, cond_depth - 1)
            if case_stack:
                start_ln, has_else = case_stack.pop()
                if not has_else:
                    findings.append(Finding(
                        file=rel, line=start_ln, symbol="CASE", rule_id="PLC-DA017", tier=2,
                        severity="Rule Violation",
                        message="CASE statement is missing a mandatory ELSE branch.",
                        fix="Add an ELSE branch to handle unexpected/undefined states safely."
                    ))

        # Conditional timer / edge-detector calls (CC015)
        if cond_depth > 0 and timer_instances:
            for tname in timer_instances:
                if re.search(rf"#?{re.escape(tname)}\s*\(", code_s):
                    findings.append(Finding(
                        file=rel, line=lineno, symbol=tname, rule_id="CC015", tier=4,
                        severity="Rule Violation",
                        message=f"Timer/edge-detector '{tname}' invoked conditionally inside IF/CASE.",
                        fix="Move timer/edge call to an unconditional REGION executed every scan and gate its IN/CLK input."
                    ))

        # Unbounded WHILE / REPEAT check (CC017)
        if re.match(r"^(WHILE|REPEAT)\b", upper_s):
            in_while_start = lineno
            while_buf = [upper_s]
        elif in_while_start is not None:
            while_buf.append(upper_s)
            if re.match(r"^END_(WHILE|REPEAT)\b", upper_s):
                loop_txt = " ".join(while_buf)
                if not re.search(r"MAX_|ITER|LIMIT|GUARD", loop_txt):
                    findings.append(Finding(
                        file=rel, line=in_while_start, symbol="WHILE/REPEAT", rule_id="CC017", tier=4,
                        severity="Rule Violation",
                        message="WHILE/REPEAT loop lacks an obvious MAX_ITERATIONS watchdog guard.",
                        fix="Prefer a bounded FOR loop, or enforce an explicit MAX_ITERATIONS guard counter."
                    ))
                in_while_start = None
                while_buf = []

    return findings


def audit_js_file(path: pathlib.Path, stage: str) -> list[Finding]:
    findings: list[Finding] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    rel = str(path)

    # Check HMI-NF003 developer header
    header_window = "\n".join(lines[:30])
    if "Title:" not in header_window or "Author:" not in header_window:
        findings.append(Finding(
            file=rel, line=1, symbol=path.name, rule_id="HMI-NF003", tier=2,
            severity="Rule Violation",
            message="WinCC Unified script missing NF003 developer header (Title / Author).",
            fix="Add the standard HMI-NF003 header comment block at the top of the script."
        ))

    for lineno, raw_line in enumerate(lines, start=1):
        code, comment = strip_scl_line_comment(raw_line)
        if comment and re.search(r"\bTODO\b", comment):
            if not TODO_VALID_RE.search(comment):
                findings.append(Finding(
                    file=rel, line=lineno, symbol="TODO", rule_id="CC027", tier=4,
                    severity="Rule Violation",
                    message="Malformed TODO comment.",
                    fix="Use '// TODO YYYY-MM-DD XXX: <description>'."
                ))
            elif stage in {"FAT", "SAT"}:
                findings.append(Finding(
                    file=rel, line=lineno, symbol="TODO", rule_id="CC027", tier=4,
                    severity="Release Blocker",
                    message=f"Unresolved TODO present at {stage} release gate.",
                    fix="Resolve and remove before SAT."
                ))

        if re.search(r"\b(setInterval|Timers\.SetInterval)\s*\(", code):
            findings.append(Finding(
                file=rel, line=lineno, symbol="setInterval", rule_id="HMI-PE018", tier=2,
                severity="Rule Violation",
                message="Cyclic script trigger (setInterval / Timers.SetInterval) violates HMI-PE018.",
                fix="Trigger WinCC Unified scripts strictly on tag-change or UI events."
            ))

    return findings


def compute_verdict(findings: list[Finding], stage: str) -> tuple[str, int]:
    severities = {f.severity for f in findings}
    if "Tier 1 Safety Blocker" in severities or "Release Blocker" in severities:
        return f"BLOCKED FOR {stage}", 2
    if "Rule Violation" in severities:
        return f"FAIL (RULE VIOLATIONS — {stage})", 1
    if "Recommendation" in severities:
        return "PASS WITH RECOMMENDATIONS", 0
    return "PASS", 0


def format_markdown(files: list[pathlib.Path], findings: list[Finding], stage: str, verdict: str) -> str:
    counts = {
        "Tier 1 Safety Blocker": sum(1 for f in findings if f.severity == "Tier 1 Safety Blocker"),
        "Release Blocker": sum(1 for f in findings if f.severity == "Release Blocker"),
        "Rule Violation": sum(1 for f in findings if f.severity == "Rule Violation"),
        "Recommendation": sum(1 for f in findings if f.severity == "Recommendation"),
    }
    out = [
        f"# SIMATIC Code Audit Report ({stage})",
        "",
        f"- **Verdict:** `{verdict}`",
        f"- **Files Scanned:** {len(files)}",
        f"- **Summary:** Safety Blockers: **{counts['Tier 1 Safety Blocker']}** | "
        f"Release Blockers: **{counts['Release Blocker']}** | "
        f"Rule Violations: **{counts['Rule Violation']}** | "
        f"Recommendations: **{counts['Recommendation']}**",
        "",
    ]
    if not findings:
        out.append("All automated checks passed with zero findings.")
        return "\n".join(out)

    out += [
        "## Findings",
        "",
        "| File | Line | Symbol | Rule ID | Tier | Severity | Finding | Proposed Fix |",
        "| :--- | ---: | :--- | :--- | :-: | :--- | :--- | :--- |",
    ]
    for f in findings:
        out.append(
            f"| `{f.file}` | {f.line} | `{f.symbol}` | `{f.rule_id}` | T{f.tier} | {f.severity} | {f.message} | {f.fix} |"
        )
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="SIMATIC SCL & WinCC Unified Compliance Auditor")
    parser.add_argument("paths", nargs="+", help="Files or directories to audit (.scl, .s7dcl, .udt, .db, .js)")
    parser.add_argument("--stage", choices=["DEV", "FAT", "SAT"], default="SAT", help="Release stage gate")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown", help="Output format")
    args = parser.parse_args()

    files = iter_target_files(args.paths)
    if not files:
        print("No supported files (.scl, .s7dcl, .udt, .db, .js) found.", file=sys.stderr)
        return 1

    all_findings: list[Finding] = []
    for fpath in files:
        if fpath.suffix.lower() == ".js":
            all_findings.extend(audit_js_file(fpath, args.stage))
        else:
            all_findings.extend(audit_scl_file(fpath, args.stage))

    verdict, exit_code = compute_verdict(all_findings, args.stage)
    if args.format == "json":
        print(json.dumps({
            "stage": args.stage,
            "verdict": verdict,
            "files_scanned": [str(f) for f in files],
            "findings": [dataclasses.asdict(f) for f in all_findings],
        }, indent=2))
    else:
        print(format_markdown(files, all_findings, args.stage, verdict))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
