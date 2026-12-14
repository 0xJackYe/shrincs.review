#!/usr/bin/env python3
"""Clean-room verification of the uncaught Fault crash in camus-shrincs-kit rv64_ref.py.

Models the exact logic of:
  - campaigns/shrincs-native/verifier/preflight.py: validate_claim (L86-112)
  - campaigns/shrincs-native/verifier/rv64_ref.py: Machine.write_words (L241-246),
    run_program (L417-422), honest (L425-446), screen (L452-480)
  - campaigns/shrincs-native/verifier/verify_native.py: verify (L608-615, L726-732)

No upstream repository code is imported or executed (protocol F2).
"""
from __future__ import annotations

MEMORY_BYTES = 1 << 24  # 16,777,216 (16 MiB)
MAX_SIGNATURE_BYTES = 1 << 14  # 16,384
MAX_PROGRAM_BYTES = 1 << 20  # 1,048,576


class Fault(Exception):
    pass


def validate_claim_layout(layout: dict[str, int], sig_size: int) -> None:
    """Mirrors preflight.py validate_claim (L96-112)."""
    assert 1 <= sig_size <= MAX_SIGNATURE_BYTES
    for k, v in layout.items():
        assert 0 <= v <= MEMORY_BYTES, f"{k}={v} out of [0, MEMORY_BYTES]"
        assert v % 8 == 0, f"{k}={v} not 8-byte aligned"


def write_words(mem: bytearray, base: int, data: bytes) -> None:
    """Mirrors rv64_ref.py Machine.write_words (L241-246)."""
    padded = bytes(data) + b"\0" * ((-len(data)) % 8)
    if base + len(padded) > MEMORY_BYTES:
        raise Fault("input outside memory")
    mem[base : base + len(padded)] = padded


def verify_exception_filter(fn) -> str:
    """Mirrors verify_native.py verify() exception handlers (L726-732).

    verify() catches only VerifyFailure and (OSError, ValueError, KeyError, SandboxError).
    Fault inherits directly from Exception, so it escapes uncaught.
    """
    try:
        fn()
        return "returned_normally"
    except (OSError, ValueError, KeyError) as exc:
        return f"caught_structured_json:{type(exc).__name__}"
    except Fault as exc:
        return f"UNCAUGHT_CRASH:{type(exc).__name__}:{exc}"


def main() -> None:
    # Case 1: layout.secretKey = MEMORY_BYTES (16,777,216), valid under preflight.py L103 & L109-111.
    layout_at_top = {
        "message": 0,
        "secretKey": MEMORY_BYTES,
        "publicKey": 64,
        "signature": 128,
    }
    validate_claim_layout(layout_at_top, sig_size=64)
    mem = bytearray(MEMORY_BYTES)
    res1 = verify_exception_filter(lambda: write_words(mem, layout_at_top["secretKey"], b"\x00" * 32))
    assert res1 == "UNCAUGHT_CRASH:Fault:input outside memory", res1
    print(f"[PASS] Case 1 (secretKey = MEMORY_BYTES = {MEMORY_BYTES}): {res1}")

    # Case 2: layout.secretKey = MEMORY_BYTES - 24 (16,777,192), strictly below MEMORY_BYTES,
    # 8-byte aligned, yet secretKey + 32 = MEMORY_BYTES + 8 > MEMORY_BYTES.
    layout_partial_oob = {
        "message": 0,
        "secretKey": MEMORY_BYTES - 24,
        "publicKey": 64,
        "signature": 128,
    }
    validate_claim_layout(layout_partial_oob, sig_size=64)
    res2 = verify_exception_filter(lambda: write_words(mem, layout_partial_oob["secretKey"], b"\x00" * 32))
    assert res2 == "UNCAUGHT_CRASH:Fault:input outside memory", res2
    print(f"[PASS] Case 2 (secretKey = MEMORY_BYTES - 24 = {MEMORY_BYTES - 24}): {res2}")

    # Case 3: Negative control — layout.secretKey = MEMORY_BYTES - 32 (16,777,184), fits within RAM.
    layout_valid = {
        "message": 0,
        "secretKey": MEMORY_BYTES - 32,
        "publicKey": 64,
        "signature": 128,
    }
    validate_claim_layout(layout_valid, sig_size=64)
    res3 = verify_exception_filter(lambda: write_words(mem, layout_valid["secretKey"], b"\x00" * 32))
    assert res3 == "returned_normally", res3
    print(f"[PASS] Case 3 (negative control, secretKey = MEMORY_BYTES - 32 = {MEMORY_BYTES - 32}): {res3}")

    # Case 4: Verify that Fault is not a subclass of any exception caught by verify_native.py L729.
    assert not issubclass(Fault, (OSError, ValueError, KeyError))
    print("[PASS] Case 4: Fault is not a subclass of (OSError, ValueError, KeyError)")


if __name__ == "__main__":
    main()
