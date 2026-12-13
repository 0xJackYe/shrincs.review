# FND-005003 evidence. Python standard library only. Runs no upstream code and no Rocq.
#
# My own model of two source-text gates of SHRINCS/libshrincs proof/audit/check.sh at
# e33b4a62a686330f68b043e1c75ff70deeb8db71, and of how Rocq cuts a source into commands:
#
#   gate 1      check.sh L99-100: grep -nE with one pattern, line by line, on the raw source text
#   gate 2      declarations.awk L25-50 and L52-97: complete commands with comments and strings
#               removed, a fixed list of prefixes stripped, then one pattern on the command start
#   sentences   Rocq lexer (remix7531/rocq e90f1ee7, parsing/cLexer.ml L626-646, L686-695):
#               blanks and comments are skipped before every token; a "." followed by a blank
#               or end of file ends the command
#   proposal    the fix suggested in the finding: look for the gap words in complete commands
#
# Usage:
#   python -I gate1_model.py                     samples only
#   python -I gate1_model.py <libshrincs>/proof  samples, then the tree read as data
#
# The samples are text. Nothing here checks that Rocq accepts them; that is read from the
# pinned grammar and stated as an assumption in the finding.
import pathlib
import re
import sys

# ---- gate 1 (check.sh L99-100) ---------------------------------------------------------------
GAP_RE = re.compile(r"(^|[^A-Za-z_.])(Admitted|admit|give_up)\.")


def gate1(text):
    return [n for n, line in enumerate(text.split("\n"), 1) if GAP_RE.search(line)]


# ---- gate 2 (declarations.awk) ---------------------------------------------------------------
PREFIX = re.compile(r"^(#\[|Local |Global |Polymorphic |Monomorphic |Time |Timeout [0-9]+ |Redirect STRING )")
ASSUME = re.compile(r"^(Axioms?|Conjectures?|Parameters?|Hypothesis|Hypotheses) ")


def awk_commands(text):
    """Commands as declarations.awk L52-97 cuts them. Returns (commands, errors)."""
    commands, errors = [], []
    command, depth, comment_string, in_string = "", 0, False, False
    for line in text.split("\n"):
        source = line + "\n"
        i = 0
        while i < len(source):
            ch, pair = source[i], source[i:i + 2]
            if depth:
                if comment_string:
                    if pair == '""':
                        i += 1
                    elif ch == '"':
                        comment_string = False
                elif ch == '"':
                    comment_string = True
                elif pair == "(*":
                    depth += 1
                    i += 1
                elif pair == "*)":
                    depth -= 1
                    i += 1
            elif in_string:
                if pair == '""':
                    i += 1
                elif ch == '"':
                    in_string = False
            elif pair == "(*":
                depth += 1
                command += " "
                i += 1
            elif ch == '"':
                in_string = True
                command += " STRING "
            elif ch == "." and (source[i + 1:i + 2].isspace() or source[i + 1:i + 3] == "(*"):
                commands.append(command)
                command = ""
            else:
                command += ch
            i += 1
    if comment_string:
        errors.append("unclosed string in comment")
    if depth:
        errors.append("unclosed comment")
    if in_string:
        errors.append("unclosed string")
    if command.strip():
        errors.append("unfinished Rocq command")
    return commands, errors


def gate2(text):
    """Rejections as declarations.awk L25-50 produces them (forbid_internal off)."""
    commands, errors = awk_commands(text)
    hits = list(errors)
    for command in commands:
        t = re.sub(r"\s+", " ", command).strip()
        while PREFIX.match(t):
            if t.startswith("#["):
                depth, k = 1, 2
                while k < len(t) and depth:
                    depth += {"[": 1, "]": -1}.get(t[k], 0)
                    k += 1
                if depth:
                    hits.append("unclosed declaration attribute")
                    t = ""
                    break
                t = t[k:].lstrip(" ")
            elif t.startswith("Timeout "):
                t = re.sub(r"^Timeout [0-9]+ +", "", t)
            elif t.startswith("Redirect "):
                t = re.sub(r"^Redirect STRING +", "", t)
            else:
                t = re.sub(r"^[A-Za-z]+ +", "", t)
        if ASSUME.match(t):
            hits.append("assumption declared: " + t)
    return hits


# ---- Rocq sentences (cLexer.ml) --------------------------------------------------------------
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_']*")


def rocq_sentences(text):
    """Token lists, one per command. Blanks and nested comments are skipped before each token;
    '.' followed by a blank or end of file ends the command."""
    sentences, tokens, i, n = [], [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch in " \t\r\n":
            i += 1
        elif text.startswith("(*", i):
            depth, i = 1, i + 2
            while i < n and depth:
                if text.startswith("(*", i):
                    depth, i = depth + 1, i + 2
                elif text.startswith("*)", i):
                    depth, i = depth - 1, i + 2
                else:
                    i += 1
        elif ch == '"':
            i += 1
            while i < n:
                if text.startswith('""', i):
                    i += 2
                elif text[i] == '"':
                    i += 1
                    break
                else:
                    i += 1
            tokens.append("STRING")
        elif ch == "." and (i + 1 == n or text[i + 1] in " \t\r\n"):
            sentences.append(tokens)
            tokens = []
            i += 1
        else:
            m = IDENT.match(text, i)
            if m:
                tokens.append(m.group())
                i = m.end()
            else:
                tokens.append(ch)
                i += 1
    if tokens:
        sentences.append(tokens + ["<no final dot>"])
    return sentences


def gap_command(tokens):
    """Which command of the pinned grammar a token list is, if it leaves a proof admitted."""
    if tokens == ["Admitted"]:
        return "Admitted (g_proofs.mlg L70)"
    if tokens == ["Admit", "Obligations"] or (
            len(tokens) == 4 and tokens[:3] == ["Admit", "Obligations", "of"]):
        return "Admit Obligations (g_obligations.mlg L95-97)"
    return None


# ---- proposal: the same words, looked for in complete commands -------------------------------
def proposal(text):
    hits = []
    for tokens in rocq_sentences(text):
        pairs = list(zip(tokens, tokens[1:]))
        if "Admitted" in tokens or "admit" in tokens or "give_up" in tokens \
                or ("Admit", "Obligations") in pairs:
            hits.append(" ".join(tokens))
    return hits


# ---- samples ---------------------------------------------------------------------------------
CONTROLS = [
    ("C1 Admitted.", "Lemma gap : False.\nProof.\nAdmitted.\n"),
    ("C2 admit. then Admitted.", "Lemma gap : False.\nProof. admit.\nAdmitted.\n"),
    ("C3 give_up. then Admitted.", "Lemma gap : False.\nProof. give_up.\nAdmitted.\n"),
    ("C4 indented Admitted.", "Lemma gap : False.\nProof.\n  Admitted.\n"),
]
CLEAN = [
    ("N1 proof closed with Qed", "Lemma fine : True.\nProof. exact I. Qed.\n"),
]
MISSED = [
    ("M1 Admit Obligations.", "Program Definition gap : False := _.\nAdmit Obligations.\n"),
    ("M2 Admit Obligations of gap.", "Program Definition gap : False := _.\nAdmit Obligations of gap.\n"),
    ("M3 Admitted, space, dot", "Lemma gap : False.\nProof.\nAdmitted .\n"),
    ("M4 Admitted, tab, dot", "Lemma gap : False.\nProof.\nAdmitted\t.\n"),
    ("M5 Admitted, comment, dot", "Lemma gap : False.\nProof.\nAdmitted(* todo *).\n"),
    ("M6 Admitted, newline, dot", "Lemma gap : False.\nProof.\nAdmitted\n.\n"),
]
GATE2_CONTROL = [
    ("A1 Axiom (gate 2 control)", "Axiom gap : False.\n"),
]


def show(group, rows):
    print(group)
    for name, text in rows:
        last = rocq_sentences(text)[-1]
        print("  %-30s gate1 hits=%d  gate2 hits=%d  proposal hits=%d  last command=%-22r is: %s" % (
            name, len(gate1(text)), len(gate2(text)), len(proposal(text)),
            " ".join(last), gap_command(last) or "not a gap command"))


def main():
    print("== A. samples ==")
    show("controls: gate 1 must hit", CONTROLS)
    show("clean control: nothing must hit", CLEAN)
    show("missed: an admitted proof that gate 1 and gate 2 both pass", MISSED)
    show("gate 2 control: gate 2 must hit", GATE2_CONTROL)

    ok = (all(gate1(t) for _, t in CONTROLS)
          and all(not gate1(t) and not gate2(t) and not proposal(t) for _, t in CLEAN)
          and all(not gate1(t) and not gate2(t) for _, t in MISSED)
          and all(gap_command(rocq_sentences(t)[-1]) for _, t in MISSED)
          and all(proposal(t) for _, t in CONTROLS + MISSED)
          and all(gate2(t) for _, t in GATE2_CONTROL))
    print("summary: controls caught by gate 1: %d/%d; missed samples passing gate 1 and gate 2: %d/%d; "
          "controls and missed samples caught by the proposal: %d/%d; self-check %s" % (
              sum(bool(gate1(t)) for _, t in CONTROLS), len(CONTROLS),
              sum(not gate1(t) and not gate2(t) for _, t in MISSED), len(MISSED),
              sum(bool(proposal(t)) for _, t in CONTROLS + MISSED), len(CONTROLS + MISSED),
              "PASS" if ok else "FAIL"))

    if len(sys.argv) > 1:
        root = pathlib.Path(sys.argv[1])
        files = sorted(p for p in root.rglob("*.v"))
        theory = [p for p in files if "audit" not in p.relative_to(root).parts[:1]]
        word = re.compile(r"\b(Admitted|admit|give_up|Admit|Obligations?|Program)\b")
        g1 = g2 = prop = 0
        prose = []
        for p in theory:
            text = p.read_text(encoding="utf-8")
            g1 += len(gate1(text))
            g2 += len(gate2(text))
            prop += len(proposal(text))
            for n, line in enumerate(text.split("\n"), 1):
                if word.search(line):
                    prose.append("%s:%d" % (p.relative_to(root).as_posix(), n))
        print("== B. the tree, read as data ==")
        print(".v files under proof/: %d; scanned by gates 1 and 2 (audit/ excluded, check.sh L68): %d" % (
            len(files), len(theory)))
        print("gate 1 hits: %d; gate 2 hits: %d; proposal hits: %d" % (g1, g2, prop))
        print("raw lines with the word Admitted, admit, give_up, Admit, Obligation(s) or Program: %d %s" % (
            len(prose), prose))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
