#!/usr/bin/env python3
"""Clean-room reproduction of 4 verifier/sandbox defects in SimsGautam/camus-shrincs-kit (PIN-R1-rel-camus).

Covers:
1. Lean 4 raw string literal (r#"..."#) blindspot in strip_lean (both shrincs-native and shrincs-hybrid preflight.py):
   - False-negative token-gate bypass hiding HARD_BANNED/CODE_BANNED/@[init] declarations via r#" " /- "# ... r#" -/ " "#.
   - False-positive POLICY_VIOLATION rejection on valid Lean 4 raw string literals containing inner quotes and banned words.
2. Omitted 'private' import modifier in parse_header (both shrincs-native and shrincs-hybrid preflight.py):
   - Leading `module` + `private import ...` (and `import private ...`) terminates header parsing early, bypassing
     trusted-challenge import bans, cross-seam import DAG enforcement, and intra-seam topological build ordering.
3. Missing buffer-end RAM ceiling and pairwise disjointness check in shrincs-native validate_claim (preflight.py),
   causing unhandled Fault('input outside memory') crashes in rv64_ref.py / verify_native.py (--rv64-roundtrip).
4. Head-only LOG_CAP = 1 MiB (1 << 20) stdout truncation in lean_sandbox.py discarding comparator's trailing
   'Your solution is okay!' verdict line in verify_native.py / verify_hybrid.py (false ORACLE_REJECT on >=1 MiB logs).
"""
from __future__ import annotations

import re

MEMORY_BYTES = 1 << 24
MAX_PROGRAM_BYTES = 1 << 20
RESERVED_LAYOUT_END = MEMORY_BYTES - MAX_PROGRAM_BYTES
MAX_SIGNATURE_BYTES = 1 << 14
VERIFICATION_CYCLES_PER_BYTE = 200
LOG_CAP = 1 << 20

INT_RE = re.compile(r"[0-9]{1,9}")
IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_'!?]*(?:\.[A-Za-z_][A-Za-z0-9_'!?]*)*")
TOKEN_RE = re.compile(r"#?[A-Za-z_][A-Za-z0-9_!?]*")

HARD_BANNED = (
    "sorry", "admit", "native_decide", "bv_decide", "axiom", "prelude", "extern",
    "initialize", "builtin_initialize", "ofReduceBool", "ofReduceNat", "skipKernelTC",
    "#eval", "#eval!", "run_cmd", "run_elab", "run_meta", "#exit", "decide!",
)
CODE_BANNED = (
    "unsafe", "implemented_by", "elab", "elab_rules", "macro", "macro_rules", "syntax",
    "declare_syntax_cat", "notation", "infix", "infixl", "infixr", "simproc", "dsimproc",
    "csimp",
)

_TOP_SPECIAL = re.compile(r"/-|--|\"|«|(?<![A-Za-z0-9_'!?.])'")
_IN_COMMENT = re.compile(r"/-|-/")
_STRING = re.compile(r'"(?:[^"\\]|\\.)*(?:"|\Z)', re.S)
_CHAR = re.compile(r"'(?:\\(?:x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|.)|[^\\'\n])'", re.S)


class PreflightError(Exception):
    pass


class Fault(Exception):
    pass


def strip_lean_camus(text: str) -> str:
    """Exact regex state machine from campaigns/shrincs-{native,hybrid}/verifier/preflight.py."""
    out = []
    i, n, depth = 0, len(text), 0
    while i < n:
        if depth:
            m = _IN_COMMENT.search(text, i)
            if m is None:
                out.append("\n" * text.count("\n", i))
                break
            out.append("\n" * text.count("\n", i, m.start()))
            depth += 1 if m.group() == "/-" else -1
            i = m.end()
            continue
        m = _TOP_SPECIAL.search(text, i)
        if m is None:
            out.append(text[i:])
            break
        out.append(text[i:m.start()])
        i = m.start()
        tok = m.group()
        if tok == "/-":
            depth = 1
            i += 2
            out.append(" ")
        elif tok == "--":
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif tok == '"':
            sm = _STRING.match(text, i)
            i = sm.end()
            out.append('""')
        elif tok == "«":
            j = text.find("»", i)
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
    return "".join(out)


def scan_tokens_camus(stripped: str, slot: str, rel: str) -> list[str]:
    errors = []
    banned = set(HARD_BANNED) | (set() if slot == "scheme" else set(CODE_BANNED))
    seen = set()
    for m in TOKEN_RE.finditer(stripped):
        t = m.group(0)
        if t in banned and t not in seen:
            seen.add(t)
            errors.append(f"{rel}: banned token {t!r}")
    if re.search(r"@\[\s*(?:[^\]]*,\s*)?init\b", stripped):
        errors.append(f"{rel}: [init] attribute")
    return errors


def parse_header_camus(stripped: str) -> tuple[list[str], bool, bool, int]:
    """Exact header parser from campaigns/shrincs-{native,hybrid}/verifier/preflight.py."""
    tokens = list(re.finditer(r"\S+", stripped))
    imports, module_kw, prelude = [], False, False
    end = 0
    pending = None
    for i, m in enumerate(tokens):
        t = m.group(0)
        nxt = tokens[i + 1].group(0) if i + 1 < len(tokens) else ""
        if pending == "import":
            if t in ("all", "runtime") or t in ("public", "meta"):
                raise PreflightError(f"unsupported import modifier {t!r}")
            if not IDENT_RE.fullmatch(t):
                raise PreflightError(f"malformed import {t!r}")
            imports.append(t)
            pending = None
            end = m.end()
            continue
        if t == "import":
            pending = "import"
        elif t == "module" and not imports and not module_kw:
            module_kw = True
            end = m.end()
        elif t == "prelude" and not imports:
            prelude = True
            end = m.end()
        elif t in ("public", "meta") and nxt in ("import", "meta"):
            raise PreflightError(f"module-system import modifier {t!r}")
        else:
            break
    if pending:
        raise PreflightError("dangling import")
    return imports, module_kw, prelude, end


def canonical_int_native(value, name: str, lo: int = 0, hi: int = 999_999_999) -> int:
    if isinstance(value, bool):
        raise PreflightError(f"{name}: booleans are not integers")
    text = str(value) if isinstance(value, int) else value
    if not isinstance(text, str) or not INT_RE.fullmatch(text) or text != str(int(text)):
        raise PreflightError(f"{name}: not canonical")
    n = int(text)
    if not lo <= n <= hi:
        raise PreflightError(f"{name}: outside [{lo}, {hi}]")
    return n


def validate_claim_native(raw: dict) -> dict:
    """Exact claim validation from campaigns/shrincs-native/verifier/preflight.py L86-112."""
    lkeys = {"message", "secretKey", "publicKey", "signature"}
    c = {
        "S": canonical_int_native(raw["S"], "S", 1, MAX_SIGNATURE_BYTES),
        "C": canonical_int_native(raw["C"], "C", 1),
        "A": canonical_int_native(raw["A"], "A", 1, 3 * MAX_PROGRAM_BYTES),
        "keygenBytes": canonical_int_native(raw["keygenBytes"], "keygenBytes", 1, MAX_PROGRAM_BYTES - 1),
        "signBytes": canonical_int_native(raw["signBytes"], "signBytes", 1, MAX_PROGRAM_BYTES - 1),
        "verifyBytes": canonical_int_native(raw["verifyBytes"], "verifyBytes", 1, MAX_PROGRAM_BYTES - 1),
        "layout": {k: canonical_int_native(raw["layout"][k], f"layout.{k}", 0, MEMORY_BYTES) for k in sorted(lkeys)},
    }
    if c["C"] > VERIFICATION_CYCLES_PER_BYTE * c["S"]:
        raise PreflightError("C exceeds 200 * S")
    if c["A"] != c["keygenBytes"] + c["signBytes"] + c["verifyBytes"]:
        raise PreflightError("A mismatch")
    for k, v in c["layout"].items():
        if v % 8:
            raise PreflightError(f"layout.{k} must be 8-byte aligned")
    return c


def rv64_write_words(mem: bytearray, base: int, data: bytes) -> None:
    """Exact write_words check from campaigns/shrincs-native/verifier/rv64_ref.py L241-246."""
    padded = bytes(data) + b"\0" * ((-len(data)) % 8)
    if base + len(padded) > MEMORY_BYTES:
        raise Fault("input outside memory")
    mem[base:base + len(padded)] = padded


def simulate_sandbox_capture(stream_chunks: list[bytes]) -> tuple[str, bool]:
    """Exact LOG_CAP capture logic from lean_sandbox.py L256-298."""
    chunks: list[bytes] = []
    kept = 0
    truncated = False
    for chunk in stream_chunks:
        if kept < LOG_CAP:
            chunks.append(chunk[:LOG_CAP - kept])
            kept += min(len(chunk), LOG_CAP - kept)
        else:
            truncated = True
    return b"".join(chunks).decode("utf-8", "replace"), truncated


def test_defect_1_raw_string_blindspot() -> None:
    # 1a. False-negative bypass: valid Lean 4 raw string r#" " /- "# opens fake comment depth=1,
    # hiding #eval, run_cmd, unsafe, implemented_by, axiom, sorry, and @[init] from scan_tokens!
    bypass_mod = (
        'import Candidate.Scheme\n'
        'def _open : String := r#" " /- "#\n'
        '#eval IO.println "elaboration-time execution"\n'
        '@[init] def badInit : IO Unit := pure ()\n'
        'axiom forgedCert : False\n'
        'unsafe def badUnsafe : Nat := 0\n'
        'theorem fake : True := by sorry\n'
        'def _close : String := r#" -/ " "#\n'
    )
    stripped = strip_lean_camus(bypass_mod)
    errs = scan_tokens_camus(stripped, "verify", "Candidate/Verify.lean")
    assert errs == [], f"Expected 0 errors due to raw-string bypass, got {errs}"

    # 1b. False-positive rejection: valid Lean 4 raw string containing inner quotes around 'sorry'
    benign_mod = (
        'import Candidate.Scheme\n'
        'def note : String := r#"quoted " sorry " inside valid raw string"#\n'
    )
    benign_errs = scan_tokens_camus(strip_lean_camus(benign_mod), "verify", "Candidate/Verify.lean")
    assert benign_errs == ["Candidate/Verify.lean: banned token 'sorry'"], benign_errs


def test_defect_2_private_import_bypass() -> None:
    # 2a. Leading `module` (only a warning in preflight) + `private import` bypasses Challenge & cross-seam bans
    src_challenge = (
        "module\n"
        "private import ShrincsGolf.Challenge\n"
        "private import ShrincsHybrid.Challenge\n"
        "private import Candidate.Sign\n"
        "private import Candidate.Verify.ZHelper\n"
        "def x : Nat := 1\n"
    )
    imports, module_kw, prelude, _ = parse_header_camus(strip_lean_camus(src_challenge))
    assert module_kw is True and prelude is False
    assert imports == [], f"Expected empty imports from private import bypass, got {imports}"

    # 2b. `import private ShrincsGolf.Challenge`: 'private' is recorded as the module name, and
    # 'ShrincsGolf.Challenge' hits `else: break`, hiding both Challenge and subsequent imports!
    src_imp_priv_mod = (
        "import private ShrincsGolf.Challenge\n"
        "import Candidate.Sign\n"
        "def x : Nat := 1\n"
    )
    imports3, _, _, _ = parse_header_camus(strip_lean_camus(src_imp_priv_mod))
    assert imports3 == ["private"], f"Expected ['private'] dropping ShrincsGolf.Challenge, got {imports3}"


def test_defect_3_native_layout_bounds_and_fault_crash() -> None:
    # 3a. Out-of-RAM buffer end (message at MEMORY_BYTES = 16777216) and aliased 0-offset buffers pass validate_claim
    bad_claim = {
        "S": 738,
        "C": 90000,
        "A": 24,
        "keygenBytes": 8,
        "signBytes": 8,
        "verifyBytes": 8,
        "layout": {
            "message": MEMORY_BYTES,  # 16777216: 0 bytes left in 16 MiB RAM!
            "secretKey": 0,
            "publicKey": 0,           # overlaps secretKey & signature!
            "signature": 0,
        },
    }
    parsed = validate_claim_native(bad_claim)
    assert parsed["layout"]["message"] == MEMORY_BYTES
    assert parsed["layout"]["secretKey"] == parsed["layout"]["publicKey"] == parsed["layout"]["signature"] == 0

    # 3b. Passing that preflight-approved claim into rv64_ref.screen / honest raises unhandled Fault
    mem = bytearray(MEMORY_BYTES)
    crashed_with_fault = False
    try:
        rv64_write_words(mem, parsed["layout"]["message"], b"\xaa" * 32)
    except Fault as exc:
        crashed_with_fault = (str(exc) == "input outside memory")
    assert crashed_with_fault, "Expected unhandled Fault('input outside memory') in rv64_ref.write_words"


def test_defect_4_log_cap_comparator_false_reject() -> None:
    # Simulate a valid full-rung comparator run (returncode == 0) emitting 1 MiB + 128 B of build diagnostics
    # before comparator's final verdict line 'Your solution is okay!\n'.
    diag_line = b"info: Candidate/Scheme/Part.lean:building clean-room theorem...\n"  # 64 bytes
    stream = [diag_line * ((LOG_CAP // len(diag_line)) + 2), b"Your solution is okay!\n"]
    total_bytes = sum(len(c) for c in stream)
    assert total_bytes > LOG_CAP

    out, truncated = simulate_sandbox_capture(stream)
    returncode = 0
    ok = (returncode == 0 and "Your solution is okay!" in out)
    assert len(out.encode("utf-8")) == LOG_CAP
    assert truncated is True
    assert ok is False, "Expected run_comparator verdict check to false-reject valid >=1 MiB output"


def main() -> None:
    test_defect_1_raw_string_blindspot()
    test_defect_2_private_import_bypass()
    test_defect_3_native_layout_bounds_and_fault_crash()
    test_defect_4_log_cap_comparator_false_reject()
    print("PASS: All 4 SimsGautam/camus-shrincs-kit preflight/rv64_ref/lean_sandbox defects reproduced.")


if __name__ == "__main__":
    main()
