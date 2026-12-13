#!/usr/bin/env python3
"""
Clean-room verification of the libshrincs Gate 2 assumption scanner bypasses.

Models the tokenizer, prefix stripper, and keyword matcher in
SHRINCS/libshrincs proof/audit/declarations.awk (commit e33b4a62a686330f68b043e1c75ff70deeb8db71,
blob f892433550476735600e45881ef055e6a5f79fbe, L8-99), and tests valid Rocq 9.2
assumption declarations against grammar rules in remix7531/rocq
(commit e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2, vernac/g_vernac.mlg L98-150, L257-262, L631-639;
vernac/vernacControl.ml L192-201, L232-237; vernac/vernacentries.ml L127, L148-151, L974-980, L2673-2679).

No upstream scripts or Rocq binaries are executed.
"""

from __future__ import annotations
import re
import sys


def strip_prefixes(text: str) -> tuple[str, str | None]:
    """Clean-room model of prefix stripping in proof/audit/declarations.awk L30-44."""
    prefix_re = re.compile(
        r"^(#\[|Local |Global |Polymorphic |Monomorphic |Time |Timeout [0-9]+ |Redirect STRING )"
    )
    while prefix_re.match(text):
        if text.startswith("#["):
            depth = 1
            idx = 2
            while idx < len(text) and depth:
                if text[idx] == "[":
                    depth += 1
                elif text[idx] == "]":
                    depth -= 1
                idx += 1
            if depth:
                return text, "unclosed declaration attribute"
            text = re.sub(r"^ *", "", text[idx:])
        elif text.startswith("Timeout "):
            text = re.sub(r"^Timeout [0-9]+ +", "", text)
        elif text.startswith("Redirect "):
            text = re.sub(r"^Redirect STRING +", "", text)
        else:
            text = re.sub(r"^[A-Za-z]+ +", "", text)
    return text, None


def imports_internal_module(text: str) -> bool:
    """Clean-room model of `imports_internal_module` in proof/audit/declarations.awk L8-23."""
    prefix = ""
    if re.match(r"^From [^ ]+ Require ", text):
        parts = text.split(" ")
        prefix = parts[1] + "."
        text = re.sub(r"^From [^ ]+ Require ", "", text)
    elif re.match(r"^(Require|Import|Export) ", text):
        text = re.sub(r"^[A-Za-z]+ ", "", text)
    else:
        return False
    text = re.sub(r"^(Import|Export) ", "", text)
    return any(re.match(r"^Shrincs[.]internal([.]|$)", prefix + mod) for mod in text.split(" "))


def scan_declarations_awk(source_text: str, forbid_internal: bool = False) -> list[str]:
    """Clean-room model of proof/audit/declarations.awk L25-98."""
    rejections: list[str] = []
    command = ""
    command_line = 1
    comment_depth = 0
    comment_string = False
    in_string = False

    def check_command(cmd: str, line_no: int) -> None:
        text = re.sub(r"[ \t\r\n\f\v]+", " ", cmd).strip()
        text, err = strip_prefixes(text)
        if err:
            rejections.append(f"{line_no}: {err}")
            return
        if forbid_internal and imports_internal_module(text):
            rejections.append(f"{line_no}: internal import in public definition: {text}")
        if not re.match(r"^(Axioms?|Conjectures?|Parameters?|Hypothesis|Hypotheses) ", text):
            return
        rejections.append(f"{line_no}: assumption declared: {text}")

    for fnr, raw_line in enumerate(source_text.splitlines(), start=1):
        line = raw_line + "\n"
        pos = 0
        while pos < len(line):
            ch = line[pos]
            pair = line[pos : pos + 2]
            if comment_depth:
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
            if not re.search(r"\S", command) and re.search(r"\S", ch):
                command_line = fnr
            next_ch = line[pos + 1 : pos + 2]
            next_pair = line[pos + 1 : pos + 3]
            if ch == "." and (re.match(r"\s", next_ch) is not None or next_pair == "(*"):
                check_command(command, command_line)
                command = ""
            else:
                command += ch
            pos += 1

    if comment_string:
        rejections.append("EOF: unclosed string in comment")
    if comment_depth:
        rejections.append("EOF: unclosed comment")
    if in_string:
        rejections.append("EOF: unclosed string")
    if re.search(r"\S", command):
        rejections.append("EOF: unfinished Rocq command")
    return rejections


def main() -> int:
    # Control cases: must be rejected (matches proof/audit/test.sh).
    control_cases = [
        "Axiom hidden : False.\n",
        "Timeout 5 Time #[local] Axiom hidden : False.\n",
        "Parameter wordsize : nat.\n",
        "Conjecture P : False.\n",
        "Hypothesis H : False.\n",
    ]
    for src in control_cases:
        res = scan_declarations_awk(src)
        assert len(res) == 1, f"expected control case to be rejected: {src!r} -> {res}"

    # Bypass Class A: Parenthesized `assum_coe` immediately after keyword (no space before `(`).
    class_a_bypasses = [
        "Axiom(hidden : False).\n",
        "Axioms(a : True)(b : False).\n",
        "Parameter(x : nat).\n",
        "Parameters(x : nat)(y : bool).\n",
        "Conjecture(P : False).\n",
        "Conjectures(P : False)(Q : False).\n",
        "Hypothesis(H : False).\n",
        "Hypotheses(H1 : True)(H2 : False).\n",
        "#[local] Axiom(hidden : False).\n",
    ]

    # Bypass Class B: Omitted Rocq 9.2 control flags (`Instructions`, `Profile`) and legacy `Program` prefix.
    class_b_bypasses = [
        "Instructions Axiom hidden : False.\n",
        "Profile Axiom hidden : False.\n",
        'Profile "prof.out" Axiom hidden : False.\n',
        "Program Axiom hidden : False.\n",
    ]

    for src in class_a_bypasses:
        res = scan_declarations_awk(src)
        assert res == [], f"expected Class A bypass to pass gate 2: {src!r} -> {res}"

    for src in class_b_bypasses:
        res = scan_declarations_awk(src)
        assert res == [], f"expected Class B bypass to pass gate 2: {src!r} -> {res}"

    # Bonus verification: `Instructions` and `Profile` also bypass Gate 6 on explicit internal imports.
    gate6_prefix_bypasses = [
        "Instructions From Shrincs.internal Require Import common.bytes.\n",
        "Profile From Shrincs.internal Require Import common.bytes.\n",
    ]
    for src in gate6_prefix_bypasses:
        res = scan_declarations_awk(src, forbid_internal=True)
        assert res == [], f"expected control-flag Gate 6 bypass: {src!r} -> {res}"

    print(f"Control cases rejected by gate 2:        {len(control_cases)} / {len(control_cases)}")
    print(f"Class A bypasses (no space before '('):  {len(class_a_bypasses)} / {len(class_a_bypasses)} passed gate 2")
    print(f"Class B bypasses (unstripped prefixes):  {len(class_b_bypasses)} / {len(class_b_bypasses)} passed gate 2")
    print(f"Control-flag Gate 6 bypasses:            {len(gate6_prefix_bypasses)} / {len(gate6_prefix_bypasses)} passed gate 6")
    return 0


if __name__ == "__main__":
    sys.exit(main())
