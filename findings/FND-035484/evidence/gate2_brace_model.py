"""Own Python model of libshrincs proof/audit/declarations.awk (blob f8924335, e33b4a62).

Re-implemented from the awk text only (L8-23 imports_internal_module(), L25-50 declaration(), L60-90 splitter,
L92-97 end-of-file checks); the awk itself is never run.
Usage: python3 -I model.py <proof-dir>   (scans every .v under it, read-only)
"""
import os
import re
import sys

PREFIX_RE = re.compile(r'^(#\[|Local |Global |Polymorphic |Monomorphic |Time |Timeout [0-9]+ |Redirect STRING )')
KEYWORD_RE = re.compile(r'^(Axioms?|Conjectures?|Parameters?|Hypothesis|Hypotheses) ')
# Rocq proof-structure sentences that end without a period: bullets (-, +, * repeated),
# braces, and a goal selector in front of an opening brace.
STRUCT_RE = re.compile(r'^(?:(?:-+|\++|\*+|\{|\}|(?:[0-9]+|\[[A-Za-z_][A-Za-z0-9_\']*\]|all|!)\s*:\s*\{)\s*)+')


def split_commands(text, eof_rejects=None):
    """Yield (start_line, raw_command) exactly as the awk loop L60-90 builds `command`.

    End of file follows the awk ENDFILE block (L92-97): an unclosed comment or string, or a non-blank
    unfinished command, is not handed to declaration(); it is recorded in `eof_rejects` as the awk's
    reject message (the awk then exits 1 at L99, so the gate fails).
    """
    command, command_line = "", 1
    depth = 0
    comment_string = False
    in_string = False
    for lineno, line in enumerate(text.split("\n")[:-1] if text.endswith("\n") else text.split("\n"), 1):
        source = line + "\n"
        pos = 0
        while pos < len(source):
            ch = source[pos]
            pair = source[pos:pos + 2]
            if depth:
                if comment_string:
                    if pair == '""':
                        pos += 1
                    elif ch == '"':
                        comment_string = False
                elif ch == '"':
                    comment_string = True
                elif pair == "(*":
                    depth += 1
                    pos += 1
                elif pair == "*)":
                    depth -= 1
                    pos += 1
                pos += 1
                continue
            if in_string:
                if pair == '""':
                    pos += 1
                elif ch == '"':
                    in_string = False
                pos += 1
                continue
            if pair == "(*":
                depth += 1
                command += " "
                pos += 2
                continue
            if ch == '"':
                in_string = True
                command += " STRING "
                pos += 1
                continue
            if not re.search(r'\S', command) and not ch.isspace():
                command_line = lineno
            nxt = source[pos + 1:pos + 2]
            if ch == "." and (nxt.isspace() or source[pos + 1:pos + 3] == "(*"):
                yield command_line, command
                command = ""
            else:
                command += ch
            pos += 1
    if eof_rejects is not None:
        if comment_string:
            eof_rejects.append((command_line, "unclosed string in comment"))
        if depth:
            eof_rejects.append((command_line, "unclosed comment"))
        if in_string:
            eof_rejects.append((command_line, "unclosed string"))
        if re.search(r'\S', command):
            eof_rejects.append((command_line, "unfinished Rocq command"))


def normalise(command):
    """awk declaration() L26-44: collapse whitespace, strip attributes/locality/control prefixes."""
    text = re.sub(r'\s+', ' ', command).strip()
    while PREFIX_RE.match(text):
        if text.startswith("#["):
            d, i = 1, 2
            while i < len(text) and d:
                if text[i] == "[":
                    d += 1
                if text[i] == "]":
                    d -= 1
                i += 1
            if d:
                return None
            text = text[i:].lstrip(" ")
        elif text.startswith("Timeout "):
            text = re.sub(r'^Timeout [0-9]+ +', '', text)
        elif text.startswith("Redirect "):
            text = re.sub(r'^Redirect STRING +', '', text)
        else:
            text = re.sub(r'^[A-Za-z]+ +', '', text)
    return text


def imports_internal(text):
    """awk imports_internal_module L8-23."""
    prefix = ""
    m = re.match(r'^From ([^ ]+) Require ', text)
    if m:
        prefix = text.split(" ")[1] + "."
        text = re.sub(r'^From [^ ]+ Require ', '', text)
    elif re.match(r'^(Require|Import|Export) ', text):
        text = re.sub(r'^[A-Za-z]+ ', '', text)
    else:
        return False
    text = re.sub(r'^(Import|Export) ', '', text)
    return any(re.match(r'^Shrincs[.]internal([.]|$)', prefix + mod) for mod in text.split(" "))


def verdict(command, forbid_internal=False):
    text = normalise(command)
    if text is None:
        return "reject(attr)"
    out = []
    if forbid_internal and imports_internal(text):
        out.append("reject(internal import)")
    if KEYWORD_RE.match(text):
        out.append("reject(assumption)")
    return ",".join(out) or "pass"


def self_test():
    cases = [
        ("Axiom H : False.\n", False),
        ("} Axiom H : False.\n", False),
        ("}\nAxiom H : False.\n", False),
        ("{ exact I. } Axiom H : False.\n", False),
        ("- Axiom H : False.\n", False),
        ("2: { Axiom H : False.\n", False),
        ("} #[local] Parameter p : nat.\n", False),
        ("Require Import Shrincs.internal.foo.\n", True),
        ("} Require Import Shrincs.internal.foo.\n", True),
        ("From Shrincs Require Import internal.foo.\n", True),
        ("} From Shrincs Require Import internal.foo.\n", True),
        ("+ Import Shrincs.internal.foo.\n", True),
        ("Proof. { exact I. } Axiom H : False. Qed.\n", False),
        ("}\n", False),
        ("} Axiom H : False\n", False),
    ]
    print("== self-test (own model of the awk; the awk itself is not run)")
    for src, fi in cases:
        eof = []
        for line, cmd in split_commands(src, eof):
            chunk = re.sub(r'\s+', ' ', cmd).strip()
            print(f"  forbid_internal={int(fi)} input={src!r:48} chunk={chunk!r:42} -> {verdict(cmd, fi)}")
        for line, msg in eof:
            print(f"  forbid_internal={int(fi)} input={src!r:48} at end of file -> reject({msg})")


def scan(root):
    files = sorted(os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs if f.endswith(".v"))
    print(f"\n== scan of {len(files)} .v files under {root}")
    total = struct_led = 0
    heads = {}
    hits = []
    eof_all = []
    # Which gate reads each file (check.sh runs from proof/): gate 2 reads every .v outside audit/ (L46),
    # gate 6 reads the top-level .v files except theorem.v (L163-170). audit/ holds the two audit queries.
    groups = {}

    def group_of(rel):
        if rel.startswith("audit" + os.sep):
            return "audit queries (outside gates 1, 2 and 6)"
        if os.sep not in rel and rel != "theorem.v":
            return "top-level public files (gates 2 and 6)"
        if rel == "theorem.v":
            return "theorem.v (gate 2; excluded from gate 6)"
        return "other theory files (gate 2 only)"

    for path in files:
        rel = os.path.relpath(path, root)
        g = groups.setdefault(group_of(rel), {"files": 0, "chunks": 0, "marker_led": 0, "by_file": {}})
        g["files"] += 1
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        eof = []
        for line, cmd in split_commands(text, eof):
            total += 1
            g["chunks"] += 1
            text_n = normalise(cmd) or ""
            m = STRUCT_RE.match(text_n)
            if not m:
                continue
            struct_led += 1
            g["marker_led"] += 1
            g["by_file"][rel] = g["by_file"].get(rel, 0) + 1
            rest = text_n[m.end():]
            word = (rest.split(" ")[0] if rest else "<empty>")
            heads[word] = heads.get(word, 0) + 1
            # Vernacular commands (capitalised words that are not tactics) that follow a brace/bullet.
            if KEYWORD_RE.match(rest) or imports_internal(rest) or re.match(
                    r'^(From|Require|Import|Export|Variable|Variables|Context|Hypothesis|Definition|Fixpoint|Lemma|Theorem|'
                    r'Instance|Declare|Symbol|Module|Section|End|Load|Set|Unset|Local|Global|#\[|Axiom|Parameter|Conjecture|Elpi)\b', rest):
                hits.append((rel, line, re.sub(r'\s+', ' ', cmd).strip()[:120]))
        eof_all.extend((rel, line, msg) for line, msg in eof)
    print(f"  audit chunks: {total}; chunks whose head (after awk prefix stripping) is a bullet/brace/selector-brace: {struct_led}")
    print("  by gate coverage:")
    for name in sorted(groups):
        g = groups[name]
        led = ", ".join(f"{k} {v}" for k, v in sorted(g["by_file"].items())) if name != "other theory files (gate 2 only)" else ""
        print(f"    {name}: files {g['files']}, chunks {g['chunks']}, marker-led {g['marker_led']}" + (f" ({led})" if led else ""))
    print(f"  end-of-file rejections (awk ENDFILE L92-97): {len(eof_all)}")
    for e in eof_all:
        print("   ", e)
    print("  first word after the bullet/brace prefix (top 25):")
    for w, n in sorted(heads.items(), key=lambda kv: -kv[1])[:25]:
        print(f"    {n:6d}  {w}")
    print(f"  bullet/brace-led chunks whose remainder starts with a vernacular keyword: {len(hits)}")
    for h in hits:
        print("   ", h)


if __name__ == "__main__":
    self_test()
    for root in sys.argv[1:]:
        scan(root)
