#!/usr/bin/env python3
"""Clean-room verification of strip_lean() Lean 4 raw-string / char-escape desynchronization
in SimsGautam/camus-shrincs-kit preflight.py (shrincs-hybrid and shrincs-native).

Pure Python 3 stdlib only; no upstream code is imported or executed (protocol F2).
"""
from __future__ import annotations

import re

# Exact regexes and scanner logic from:
#   campaigns/shrincs-hybrid/verifier/preflight.py L72-78, L251-302, L397-408
#   campaigns/shrincs-native/verifier/preflight.py L51-58, L136-188, L283-294
HARD_BANNED = (
    'sorry', 'admit', 'native_decide', 'bv_decide', 'axiom', 'prelude', 'extern',
    'initialize', 'builtin_initialize', 'ofReduceBool', 'ofReduceNat', 'skipKernelTC',
    '#eval', '#eval!', 'run_cmd', 'run_elab', 'run_meta', '#exit', 'decide!',
)
CODE_BANNED = (
    'unsafe', 'implemented_by', 'elab', 'elab_rules', 'macro', 'macro_rules', 'syntax',
    'declare_syntax_cat', 'notation', 'infix', 'infixl', 'infixr', 'simproc', 'dsimproc',
    'csimp',
)
CODE_EXTENSION_SLOTS = ('scheme',)
TOKEN_RE = re.compile(r'#?[A-Za-z_][A-Za-z0-9_!?]*')

_TOP_SPECIAL = re.compile(r"/-|--|\"|«|(?<![A-Za-z0-9_'!?.])'")
_IN_COMMENT = re.compile(r'/-|-/')
_STRING = re.compile(r'"(?:[^"\\]|\\.)*(?:"|\Z)', re.S)
_CHAR = re.compile(r"'(?:\\(?:x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|.)|[^\\'\n])'", re.S)


def strip_lean(text: str) -> str:
    """Clean-room model of preflight.py strip_lean()."""
    out = []
    i, n, depth = 0, len(text), 0
    while i < n:
        if depth:
            m = _IN_COMMENT.search(text, i)
            if m is None:
                out.append('\n' * text.count('\n', i))
                break
            out.append('\n' * text.count('\n', i, m.start()))
            depth += 1 if m.group() == '/-' else -1
            i = m.end()
            continue
        m = _TOP_SPECIAL.search(text, i)
        if m is None:
            out.append(text[i:])
            break
        out.append(text[i:m.start()])
        i = m.start()
        tok = m.group()
        if tok == '/-':
            depth = 1
            i += 2
            out.append(' ')
        elif tok == '--':
            j = text.find('\n', i)
            i = n if j < 0 else j
        elif tok == '"':
            sm = _STRING.match(text, i)
            assert sm is not None
            i = sm.end()
            out.append('""')
        elif tok == '«':
            j = text.find('»', i)
            j = n - 1 if j < 0 else j
            out.append(text[i:j + 1])
            i = j + 1
        else:
            cm = _CHAR.match(text, i)
            if cm:
                out.append("' '")
                i = cm.end()
            else:
                out.append("'")
                i += 1
    return ''.join(out)


def scan_tokens(stripped: str, slot: str, rel: str) -> list[str]:
    """Clean-room model of preflight.py scan_tokens()."""
    errors = []
    banned = set(HARD_BANNED) | (set() if slot in CODE_EXTENSION_SLOTS else set(CODE_BANNED))
    seen = set()
    for m in TOKEN_RE.finditer(stripped):
        t = m.group(0)
        if t in banned and t not in seen:
            seen.add(t)
            errors.append(f'{rel}: banned token {t!r}')
    if re.search(r'@\[\s*(?:[^\]]*,\s*)?init\b', stripped):
        errors.append(f'{rel}: [init] attribute')
    return errors


def main() -> None:
    # Case 1: Lean 4 raw string literal with 1 inner double-quote (odd total quotes).
    # Valid Lean 4 syntax: r#"a"b"# is a single String literal "a\"b".
    # strip_lean matches opening " to inner ", then matches closing " to EOF (\Z),
    # swallowing every subsequent declaration (axiom, sorry, @[init], #eval, unsafe, etc.).
    case1 = (
        'import Candidate.Scheme\n'
        'def s : String := r#"a"b"#\n'
        'axiom evil : False\n'
        '@[init] def hook : IO Unit := pure ()\n'
        'theorem t : False := by sorry\n'
    )
    s1 = strip_lean(case1)
    e1 = scan_tokens(s1, 'verify', 'Candidate/Verify.lean')
    assert e1 == [], f'Expected bypass, got {e1}'
    print('Case 1 (raw string r#"a"b"# odd-quote bypass): VERIFIED')
    print(f'  stripped={s1!r}')
    print(f'  scan_tokens errors={e1}')

    # Case 2: Lean 4 raw string literal with trailing backslash before closing quote.
    # Valid Lean 4 syntax: r#"\"# is a single 1-byte String literal containing backslash.
    # _STRING treats \" as an escaped quote, so it never sees the closing quote and
    # swallows the entire rest of the file to EOF.
    case2 = (
        'import Candidate.Scheme\n'
        'def s : String := r#"\\"#\n'
        'unsafe def bypass : Unit := ()\n'
        '#eval IO.println "pwn"\n'
    )
    s2 = strip_lean(case2)
    e2 = scan_tokens(s2, 'verify', 'Candidate/Verify.lean')
    assert e2 == [], f'Expected bypass, got {e2}'
    print('Case 2 (raw string r#"\\"# trailing-backslash bypass): VERIFIED')
    print(f'  stripped={s2!r}')
    print(f'  scan_tokens errors={e2}')

    # Case 3: Lean 4 raw string literal with 2 inner quotes wrapping a harmless word
    # that happens to be a banned token (false positive!).
    # Valid Lean 4 syntax: r#"note "sorry" here"# is a pure String literal.
    # strip_lean matches opening " to first inner ", leaves sorry UNSTRIPPED, then
    # matches second inner " to closing ".
    case3 = (
        'import Candidate.Scheme\n'
        'def doc : String := r#"note "sorry" here"#\n'
    )
    s3 = strip_lean(case3)
    e3 = scan_tokens(s3, 'verify', 'Candidate/Verify.lean')
    assert e3 == ["Candidate/Verify.lean: banned token 'sorry'"], f'Expected false positive, got {e3}'
    print('Case 3 (raw string r#"note "sorry" here"# false positive): VERIFIED')
    print(f'  stripped={s3!r}')
    print(f'  scan_tokens errors={e3}')

    # Case 4: Lean 4 raw string containing unclosed block-comment delimiter r#"a"/-"#
    # or even simpler: r#"a" /- "b"# -> opening " matches first inner ", /- opens
    # block comment depth=1, closing " is inside comment, rest of file swallowed!
    case4 = (
        'import Candidate.Scheme\n'
        'def s : String := r#"x"/-"y"#\n'
        'axiom hidden_in_comment : False\n'
    )
    s4 = strip_lean(case4)
    e4 = scan_tokens(s4, 'verify', 'Candidate/Verify.lean')
    assert e4 == [], f'Expected bypass, got {e4}'
    print('Case 4 (raw string r#"x"/-"y"# fake block-comment bypass): VERIFIED')
    print(f'  stripped={s4!r}')
    print(f'  scan_tokens errors={e4}')

    # Case 5: Negative control — ordinary string literal without raw-string syntax.
    # Banned tokens after a normal string are properly caught.
    case5 = (
        'import Candidate.Scheme\n'
        'def s : String := "a\\"b"\n'
        'axiom caught : False\n'
    )
    s5 = strip_lean(case5)
    e5 = scan_tokens(s5, 'verify', 'Candidate/Verify.lean')
    assert e5 == ["Candidate/Verify.lean: banned token 'axiom'"], f'Expected catch, got {e5}'
    print('Case 5 (negative control normal string): VERIFIED')
    print(f'  scan_tokens errors={e5}')


if __name__ == '__main__':
    main()
