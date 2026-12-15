#!/usr/bin/env python3
"""
Clean-room model of proof/assumptions/check.sh Gate 2 (SHRINCS/libshrincs tutorial
commit 0c572e747430af5a4fa7ddd7d3089fdffeb59d7d, MIT, Copyright (c) 2026 remix7531)
versus full-command parsing as used in main proof/audit/declarations.awk.

Demonstrates why line-oriented grep with ASSUME_RE misses valid Rocq assumption
declarations split across lines or using parenthesised binders or plural Conjectures
or leading comments.
"""
import re

# Exact POSIX ERE pattern from tutorial proof/assumptions/check.sh L40:
# ASSUME_RE='^[[:space:]]*((#\[[^]]*\]|Local|Global|Polymorphic|Monomorphic)[[:space:]]+)*(Axioms?|Conjecture|Parameters?|Hypothesis|Hypotheses)[[:space:]]+[A-Za-z_][A-Za-z0-9_'\'' ]*:'
ASSUME_RE = re.compile(
    r"^[ \t]*((#\[[^\]\n]*\]|Local|Global|Polymorphic|Monomorphic)[ \t]+)*"
    r"(Axioms?|Conjecture|Parameters?|Hypothesis|Hypotheses)[ \t]+"
    r"[A-Za-z_][A-Za-z0-9_' ]*:"
)

SSPROVE_ALLOW_RE = re.compile(r"ssprove/axioms\.v:")

KEYWORDS = (
    "Axiom", "Axioms", "Conjecture", "Conjectures",
    "Parameter", "Parameters", "Hypothesis", "Hypotheses",
)

def gate2_tutorial_grep(filename: str, source_text: str) -> list[tuple[int, str]]:
    """Transcribed line-by-line grep -rnE ASSUME_RE | grep -vE allowed_re model."""
    hits = []
    for lineno, line in enumerate(source_text.splitlines(), 1):
        entry = f"{filename}:{lineno}:{line}"
        if ASSUME_RE.search(line) and not SSPROVE_ALLOW_RE.search(entry):
            hits.append((lineno, line))
    return hits

def strip_rocq_comments_and_strings(text: str) -> str:
    """Nested (* ... *) comments and '...' strings replaced with single space."""
    out = []
    i, n = 0, len(text)
    depth = 0
    in_str = False
    while i < n:
        ch = text[i]
        pair = text[i:i+2]
        if depth:
            if ch == '"':
                in_str = not in_str
            elif not in_str and pair == "(*":
                depth += 1
                i += 2
                continue
            elif not in_str and pair == "*)":
                depth -= 1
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
            depth += 1
            out.append(" ")
            i += 2
            continue
        if ch == '"':
            in_str = True
            out.append(" STRING ")
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)

def command_aware_gate2(filename: str, source_text: str) -> list[str]:
    """Reference command-accumulating check across lines and binder punctuation."""
    if SSPROVE_ALLOW_RE.search(filename + ":"):
        return []
    cleaned = strip_rocq_comments_and_strings(source_text)
    # Split on Rocq sentence-ending dot followed by whitespace or EOF
    cmds = [c.strip() for c in re.split(r"\.(?=\s|$)", cleaned) if c.strip()]
    hits = []
    prefix_re = re.compile(
        r"^(?:#\[[^\]]*\]|Local\b|Global\b|Polymorphic\b|Monomorphic\b|Program\b|"
        r"Instructions\b|Profile(?:\s+STRING)?\b|Time\b|Timeout\s+\d+|Redirect\s+STRING\b)\s*"
    )
    kw_re = re.compile(r"^(" + "|".join(KEYWORDS) + r")(?:[\s(]|$)")
    for cmd in cmds:
        norm = re.sub(r"\s+", " ", cmd).strip()
        while True:
            m = prefix_re.match(norm)
            if not m:
                break
            norm = norm[m.end():].lstrip()
        if kw_re.match(norm):
            hits.append(norm)
    return hits

SAMPLES = [
    ("control_single_line_parameter", "Parameter c1 : False."),
    ("control_single_line_axiom", "Axiom c2 : False."),
    ("control_local_hypothesis", "Local Hypothesis c3 : True."),
    ("control_attr_conjecture", "#[local] Conjecture c4 : False."),
    ("bypass_multiline_parameter_kw", "Parameter\n  smuggled_false : False."),
    ("bypass_multiline_axiom_kw", "Axiom\n  smuggled_ax : False."),
    ("bypass_multiline_before_colon", "Parameter smuggled_nl\n  : False."),
    ("bypass_parenthesised_binder", "Parameter (smuggled_paren : False)."),
    ("bypass_plural_conjectures", "Conjectures smuggled_conj : False."),
    ("bypass_leading_comment", "(* note *) Parameter smuggled_cmt : False."),
]

def main() -> int:
    target = "ssprove/lib/sig/eucma.v"
    controls_caught = 0
    bypasses_missed_by_tutorial = 0
    all_caught_by_reference = 0
    for name, snippet in SAMPLES:
        tut_hits = gate2_tutorial_grep(target, snippet)
        ref_hits = command_aware_gate2(target, snippet)
        is_control = name.startswith("control_")
        if is_control and tut_hits:
            controls_caught += 1
        if (not is_control) and not tut_hits:
            bypasses_missed_by_tutorial += 1
        if ref_hits:
            all_caught_by_reference += 1
        print(
            f"{name:32s} | tutorial_gate2_hits={len(tut_hits)} "
            f"| command_aware_hits={len(ref_hits)}"
        )
    print(f"Summary: controls_caught={controls_caught}/4, "
          f"bypasses_missed={bypasses_missed_by_tutorial}/6, "
          f"reference_caught={all_caught_by_reference}/10")
    assert controls_caught == 4
    assert bypasses_missed_by_tutorial == 6
    assert all_caught_by_reference == 10
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
