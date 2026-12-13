#!/usr/bin/env python3
"""
Clean-room Python 3 model of SHRINCS/libshrincs (e33b4a62)
proof/audit/declarations.awk (blob f8924335) for TASK-023970 / FND-011020.

Uses Python 3 standard library only (no upstream awk script or Rocq binary run,
protocol F2). Verifies:
  1. Control cases from proof/audit/test.sh (Axiom, Parameter, Conjecture,
     Hypothesis, Module Type Parameter) are rejected by the Gate 2 model.
  2. Set Warnings + Variable / Variables / Context outside any Section (top-level
     and inside Module Type) — which declare global kernel assumptions and
     typeclass Existing Instances in pinned Rocq 9.2 (remix7531/rocq e90f1ee7)
     once declaration-outside-section / context-outside-section are disabled —
     pass Gate 2 completely unflagged.
  3. Current state scan of all non-audit .v files in proof/ at e33b4a62.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import List, Tuple

PREFIX_RE = re.compile(
    r"^(#\[|Local |Global |Polymorphic |Monomorphic |Time |Timeout [0-9]+ |Redirect STRING )"
)
ASSUMPTION_RE = re.compile(r"^(Axioms?|Conjectures?|Parameters?|Hypothesis|Hypotheses) ")


def scan_declarations_awk(text: str, filename: str = "<input>") -> List[str]:
    """Faithful transcription of proof/audit/declarations.awk L25-99."""
    errors: List[str] = []
    command = ""
    command_line = 1
    comment_depth = 0
    comment_string = False
    in_string = False

    def reject(msg: str) -> None:
        errors.append(f"{filename}:{command_line}: {msg}")

    def check_declaration() -> None:
        t = re.sub(r"\s+", " ", command).strip()
        while PREFIX_RE.match(t):
            if t.startswith("#["):
                depth = 1
                idx = 2
                while idx < len(t) and depth > 0:
                    if t[idx] == "[":
                        depth += 1
                    elif t[idx] == "]":
                        depth -= 1
                    idx += 1
                if depth != 0:
                    reject("unclosed declaration attribute")
                    return
                t = t[idx:].lstrip(" ")
            elif t.startswith("Timeout "):
                t = re.sub(r"^Timeout [0-9]+ +", "", t)
            elif t.startswith("Redirect "):
                t = re.sub(r"^Redirect STRING +", "", t)
            else:
                t = re.sub(r"^[A-Za-z]+ +", "", t)
        if ASSUMPTION_RE.match(t):
            reject(f"assumption declared: {t}")

    for lineno, raw_line in enumerate(text.splitlines(), 1):
        source = raw_line + "\n"
        pos = 0
        n = len(source)
        while pos < n:
            ch = source[pos]
            pair = source[pos : pos + 2]
            if comment_depth > 0:
                if comment_string:
                    if pair == '""':
                        pos += 2
                        continue
                    if ch == '"':
                        comment_string = False
                elif ch == '"':
                    comment_string = True
                elif pair == "(*":
                    comment_depth += 1
                    pos += 2
                    continue
                elif pair == "*)":
                    comment_depth -= 1
                    pos += 2
                    continue
                pos += 1
                continue
            if in_string:
                if pair == '""':
                    pos += 2
                    continue
                if ch == '"':
                    in_string = False
                pos += 1
                continue
            if pair == "(*":
                comment_depth += 1
                command += " "
                pos += 2
                continue
            if ch == '"':
                in_string = True
                command += " STRING "
                pos += 1
                continue
            if not command.strip() and not ch.isspace():
                command_line = lineno
            nxt = source[pos + 1 : pos + 2]
            nxt2 = source[pos + 1 : pos + 3]
            if ch == "." and (nxt.isspace() or nxt2 == "(*"):
                check_declaration()
                command = ""
            else:
                command += ch
            pos += 1

    if comment_string:
        reject("unclosed string in comment")
    if comment_depth > 0:
        reject("unclosed comment")
    if in_string:
        reject("unclosed string")
    if command.strip():
        reject("unfinished Rocq command")
    return errors


def extract_commands(text: str) -> List[Tuple[int, str]]:
    """Strip nested comments/strings and return (lineno, normalized_cmd) pairs."""
    cmds: List[Tuple[int, str]] = []
    command = ""
    command_line = 1
    comment_depth = 0
    comment_string = False
    in_string = False
    for lineno, raw_line in enumerate(text.splitlines(), 1):
        source = raw_line + "\n"
        pos = 0
        n = len(source)
        while pos < n:
            ch = source[pos]
            pair = source[pos : pos + 2]
            if comment_depth > 0:
                if comment_string:
                    if pair == '""':
                        pos += 2
                        continue
                    if ch == '"':
                        comment_string = False
                elif ch == '"':
                    comment_string = True
                elif pair == "(*":
                    comment_depth += 1
                    pos += 2
                    continue
                elif pair == "*)":
                    comment_depth -= 1
                    pos += 2
                    continue
                pos += 1
                continue
            if in_string:
                if pair == '""':
                    pos += 2
                    continue
                if ch == '"':
                    in_string = False
                pos += 1
                continue
            if pair == "(*":
                comment_depth += 1
                command += " "
                pos += 2
                continue
            if ch == '"':
                in_string = True
                command += " STRING "
                pos += 1
                continue
            if not command.strip() and not ch.isspace():
                command_line = lineno
            nxt = source[pos + 1 : pos + 2]
            nxt2 = source[pos + 1 : pos + 3]
            if ch == "." and (nxt.isspace() or nxt2 == "(*"):
                norm = re.sub(r"\s+", " ", command).strip()
                if norm:
                    cmds.append((command_line, norm))
                command = ""
            else:
                command += ch
            pos += 1
    return cmds


def main() -> None:
    print("=== Part 1: Gate 2 model control cases (from proof/audit/test.sh) ===")
    controls = [
        ("Parameter with attr", "#[local, polymorphic]\nParameter hidden : nat.\n"),
        ("Axiom with comments", "(* outer (* inner *) *) #[local] Axiom (* gap *) hidden : True.\n"),
        ("Timeout+Time Axiom", "Timeout 5 Time #[local] Axiom hidden : True.\n"),
        ("Module Type Parameter+Axiom", "Module Type WORDSIZE.\nParameter wordsize : nat.\nAxiom w : wordsize <> 0.\nEnd WORDSIZE.\n"),
        ("Section Hypothesis", "Section AddrParams.\nHypothesis Hpb : True.\nEnd AddrParams.\n"),
    ]
    ctrl_rejected = 0
    for name, src in controls:
        errs = scan_declarations_awk(src, name)
        print(f"  [control] {name:30s} -> rejected={bool(errs)} ({len(errs)} hits)")
        if errs:
            ctrl_rejected += 1
    assert ctrl_rejected == len(controls)

    print("\n=== Part 2: Variable / Variables / Context Gate 2 bypasses ===")
    bypasses = [
        (
            "Top-level Variable + Set Warnings",
            'Set Warnings "-declaration-outside-section".\nVariable hidden_var : False.\n',
        ),
        (
            "Top-level Variables + Set Warnings",
            'Set Warnings "-declaration-outside-section".\nVariables (a : True) (hidden_vars : False).\n',
        ),
        (
            "Top-level Context + Set Warnings",
            'Set Warnings "-context-outside-section".\nContext (hidden_ctx : False).\n',
        ),
        (
            "Top-level Context typeclass instance",
            'Set Warnings "-context-outside-section".\nClass Fake := { fake_false : False }.\nContext `{Fake}.\n',
        ),
        (
            "Set Warnings none + Variable/Context",
            'Set Warnings "none".\nVariable v : False.\nContext (c : False).\n',
        ),
        (
            "Set Warnings -vernacular + Variable/Context",
            'Set Warnings "-vernacular".\nVariable v : False.\nContext (c : False).\n',
        ),
        (
            "Module Type Variable + Context",
            'Set Warnings "-declaration-outside-section,-context-outside-section".\n'
            'Module Type M.\nVariable v : False.\nContext (c : False).\nEnd M.\n',
        ),
    ]
    bypass_rejected = 0
    for name, src in bypasses:
        errs = scan_declarations_awk(src, name)
        print(f"  [bypass ] {name:44s} -> rejected={bool(errs)}")
        if errs:
            bypass_rejected += 1
    print(f"Summary: Controls rejected={ctrl_rejected}/{len(controls)}; Bypasses rejected={bypass_rejected}/{len(bypasses)}")
    assert bypass_rejected == 0

    proof_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("work/audit/libshrincs/proof")
    if proof_dir.exists():
        print(f"\n=== Part 3: Scan of pinned {proof_dir} sources (excluding proof/audit/) ===")
        v_files = sorted(p for p in proof_dir.rglob("*.v") if "proof/audit/" not in p.as_posix())
        total_var = 0
        total_ctx = 0
        outside_sec = []
        set_warnings = []
        unclosed_sections = []
        for vf in v_files:
            sec_stack: List[str] = []
            for lineno, cmd in extract_commands(vf.read_text(encoding="utf-8")):
                if re.match(r"^Set Warnings\b", cmd):
                    set_warnings.append((vf.relative_to(proof_dir), lineno, cmd))
                m_sec = re.match(r"^Section\s+([A-Za-z0-9_']+)", cmd)
                if m_sec:
                    sec_stack.append(m_sec.group(1))
                m_end = re.match(r"^End\s+([A-Za-z0-9_']+)", cmd)
                if m_end and sec_stack and sec_stack[-1] == m_end.group(1):
                    sec_stack.pop()
                if re.match(r"^Variables?\b", cmd):
                    total_var += 1
                    if not sec_stack:
                        outside_sec.append((vf.relative_to(proof_dir), lineno, cmd))
                if re.match(r"^Context\b", cmd):
                    total_ctx += 1
                    if not sec_stack:
                        outside_sec.append((vf.relative_to(proof_dir), lineno, cmd))
            if sec_stack:
                unclosed_sections.append((vf.relative_to(proof_dir), sec_stack))
        print(f"  Scanned non-audit .v files: {len(v_files)}")
        print(f"  Variable/Variables declarations: {total_var}; Context declarations: {total_ctx}")
        print(f"  Set Warnings commands: {len(set_warnings)}")
        print(f"  Variable/Context outside open Section: {len(outside_sec)}")
        print(f"  Unclosed Section blocks: {len(unclosed_sections)}")
        assert not set_warnings and not outside_sec and not unclosed_sections


if __name__ == "__main__":
    main()
