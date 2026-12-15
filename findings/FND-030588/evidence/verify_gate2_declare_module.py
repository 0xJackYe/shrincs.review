#!/usr/bin/env python3
"""Clean-room Python 3 stdlib model of libshrincs proof/audit/check.sh Gate 1 and declarations.awk Gate 2."""
import re

GAP_RE = re.compile(r"\b(Admitted|admit|give_up)\b")
PREFIX_RE = re.compile(r"^(Local |Global |Polymorphic |Monomorphic |Time |Timeout [0-9]+ |Redirect STRING )")
ASSUMPTION_RE = re.compile(r"^(Axioms?|Conjectures?|Parameters?|Hypothesis|Hypotheses) ")


def scan_declarations_awk_model(source: str) -> list[str]:
    """Mirror proof/audit/declarations.awk L25-97 command splitting, stripping, and L48 check."""
    rejections: list[str] = []
    cmd = ""
    comment_depth = 0
    comment_str = False
    in_str = False

    def check_cmd(raw: str) -> None:
        text = re.sub(r"\s+", " ", raw).strip()
        while True:
            if text.startswith("#["):
                depth = 1
                idx = 2
                while idx < len(text) and depth > 0:
                    if text[idx] == "[":
                        depth += 1
                    elif text[idx] == "]":
                        depth -= 1
                    idx += 1
                if depth > 0:
                    rejections.append("unclosed declaration attribute")
                    return
                text = text[idx:].lstrip()
            elif m := PREFIX_RE.match(text):
                text = text[m.end():].lstrip()
            else:
                break
        if ASSUMPTION_RE.match(text):
            rejections.append(f"assumption declared: {text}")

    src = source + "\n"
    i = 0
    while i < len(src):
        ch = src[i]
        pair = src[i : i + 2]
        if comment_depth:
            if comment_str:
                if pair == '""':
                    i += 2
                    continue
                if ch == '"':
                    comment_str = False
            else:
                if ch == '"':
                    comment_str = True
                elif pair == "(*":
                    comment_depth += 1
                    i += 2
                    continue
                elif pair == "*)":
                    comment_depth -= 1
                    i += 2
                    continue
            i += 1
            continue
        if in_str:
            if pair == '""':
                i += 2
                continue
            if ch == '"':
                in_str = False
            i += 1
            continue
        if pair == "(*":
            comment_depth += 1
            cmd += " "
            i += 2
            continue
        if ch == '"':
            in_str = True
            cmd += " STRING "
            i += 1
            continue
        nxt = src[i + 1 : i + 2]
        nxt2 = src[i + 1 : i + 3]
        if ch == "." and (nxt.isspace() or nxt2 == "(*"):
            check_cmd(cmd)
            cmd = ""
        else:
            cmd += ch
        i += 1
    return rejections


CONTROL_WORDSIZE = """
Module Type WORDSIZE.
Parameter
  wordsize : nat.
Axiom wordsize_not_zero : wordsize <> 0%nat.
End WORDSIZE.
"""

PAYLOAD_DECLARE_MODULE = """
From Stdlib Require Import Numbers.NatInt.NZAxioms.
Module FalseTyp.
  Definition t : Type := False.
End FalseTyp.
Declare Module Boom : ZeroSuccPred FalseTyp.
Lemma vacuous_false : False.
Proof. exact Boom.zero. Qed.
"""


def main() -> None:
    ctrl_hits = scan_declarations_awk_model(CONTROL_WORDSIZE)
    assert len(ctrl_hits) == 2, f"Expected 2 rejections on test.sh control, got {ctrl_hits}"
    gap_hits = GAP_RE.findall(PAYLOAD_DECLARE_MODULE)
    awk_hits = scan_declarations_awk_model(PAYLOAD_DECLARE_MODULE)
    assert gap_hits == [], f"Unexpected Gate 1 hits: {gap_hits}"
    assert awk_hits == [], f"Unexpected Gate 2 hits: {awk_hits}"
    print(f"Control rejections (test.sh WORDSIZE): {len(ctrl_hits)} (PASS)")
    print(f"Payload Gate 1 hits: {len(gap_hits)}, Gate 2 hits: {len(awk_hits)} (BYPASS CONFIRMED)")


if __name__ == "__main__":
    main()
