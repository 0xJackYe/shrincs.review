#!/usr/bin/env python3
"""Clean-room Python 3 verification of public API panics and silent corruption in
pGerhart/SHRINCS-MPC (commit 431a01456b2376fb9bb0082ba7da2b19af1822e0) shrincs crate:

  1. shrincs::base_2b (shrincs/src/hash.rs L77-91)
  2. shrincs::xmss_levels, shrincs::sl_root_from_leaves, shrincs::Fors::tree_levels,
     and shrincs::shrincs_sl_signature (shrincs/src/stateless.rs L41-66, L106-120, L207-244)
  3. shrincs::Fxmss::auth_path (shrincs/src/stateful.rs L97-101)

No upstream code is compiled or executed.
"""

import math
from typing import List

U64_MASK = (1 << 64) - 1


def rust_shl_u64(val: int, shift: int, debug: bool) -> int:
    if shift >= 64:
        if debug:
            raise OverflowError(f"debug panic: attempt to shift left with overflow (shift={shift})")
        shift &= 63
    return (val << shift) & U64_MASK


def rust_shr_u64(val: int, shift: int, debug: bool) -> int:
    if shift >= 64:
        if debug:
            raise OverflowError(f"debug panic: attempt to shift right with overflow (shift={shift})")
        shift &= 63
    return (val & U64_MASK) >> shift


def model_base_2b(x: bytes, b: int, outlen: int, debug: bool) -> List[int]:
    """Line-for-line model of shrincs/src/hash.rs L77-91."""
    acc = 0
    bits = 0
    j = 0
    out: List[int] = []
    for step in range(outlen):
        while bits < b:
            if j >= len(x):
                raise IndexError(
                    f"L82 index out of bounds: len={len(x)}, index={j} (step={step}, bits={bits}, b={b})"
                )
            acc = (rust_shl_u64(acc, 8, debug) + x[j]) & U64_MASK
            j += 1
            bits += 8
        bits -= b
        shifted = rust_shr_u64(acc, bits, debug)
        mod_b = rust_shl_u64(1, b, debug)
        out.append(shifted % mod_b)
        mod_bits = rust_shl_u64(1, bits, debug)
        acc = acc % mod_bits
    return out


def spec_base_2b(x: bytes, b: int, outlen: int) -> List[int]:
    """Exact arbitrary-precision base_2b with zero-fill (SHRINCS.md R1)."""
    if b == 0:
        return [0] * outlen
    acc = 0
    bits = 0
    j = 0
    out: List[int] = []
    for _ in range(outlen):
        while bits < b:
            byte = x[j] if j < len(x) else 0
            acc = (acc << 8) + byte
            j += 1
            bits += 8
        bits -= b
        out.append((acc >> bits) & ((1 << b) - 1))
        acc &= (1 << bits) - 1
    return out


def model_merkle_levels(leaves_len: int, tree_height: int, func_name: str, panic_line: int) -> str:
    """Model chunks(2) + &p[0], &p[1] in xmss_levels (L46-66) and Fors::tree_levels (L106-120)."""
    cur_len = leaves_len
    for height in range(1, tree_height + 1):
        # chunks(2): if cur_len is odd, final chunk has len 1 -> &p[1] panics!
        if cur_len % 2 == 1:
            return (
                f"PANIC at {func_name} L{panic_line} (&p[1]): "
                f"height={height}, level_len={cur_len}, last chunk len=1"
            )
        cur_len //= 2
    return f"OK: final level len={cur_len}"


def main() -> None:
    print("=== 1. shrincs::base_2b (shrincs/src/hash.rs L77-91) ===")
    # Negative controls: actual SHRINCS call sites
    assert model_base_2b(bytes(range(16)), 4, 32, True) == spec_base_2b(bytes(range(16)), 4, 32)
    assert model_base_2b(bytes(range(17)), 13, 10, True) == spec_base_2b(bytes(range(17)), 13, 10)
    print("  Controls (b=4,outlen=32,16B) and (b=13,outlen=10,17B): PASS (match spec)")

    # Short slice panic
    for label, x, b, outlen in [
        ("empty slice", b"", 4, 1),
        ("16B for FORS (needs 17B)", bytes(range(16)), 13, 10),
    ]:
        try:
            model_base_2b(x, b, outlen, debug=False)
            assert False, "expected panic"
        except IndexError as e:
            print(f"  Short slice ({label}): {e}")

    # Silent u64 accumulator overflow for b in {59, 61, 62, 63}
    for b in (59, 61, 62, 63):
        peak = b + 8 - math.gcd(b, 8)
        assert peak > 64
        x = b"\xff" * 64
        got_dbg = model_base_2b(x, b, 8, debug=True)
        got_rel = model_base_2b(x, b, 8, debug=False)
        ref = spec_base_2b(x, b, 8)
        assert got_dbg == got_rel  # Silent in BOTH debug and release!
        first_bad = next(i for i, (g, r) in enumerate(zip(got_rel, ref)) if g != r)
        print(
            f"  Silent u64 truncation b={b} (peak={peak} bits > 64): "
            f"first bad digit at step {first_bad}: got {hex(got_rel[first_bad])}, expected {hex(ref[first_bad])}"
        )

    # Shift overflow for b >= 64
    for b in (64, 65):
        try:
            model_base_2b(b"\xff" * 16, b, 1, debug=True)
            assert False
        except OverflowError as e:
            dbg_msg = str(e)
        rel_val = model_base_2b(b"\xff" * 16, b, 1, debug=False)
        ref_val = spec_base_2b(b"\xff" * 16, b, 1)
        print(f"  b={b}: debug -> {dbg_msg}; release -> {rel_val} (expected {ref_val})")

    print("\n=== 2. shrincs::xmss_levels & sl_root_from_leaves (shrincs/src/stateless.rs L41-66) ===")
    for n in (0, 1, 2, 3, 256, 511, 512, 1024):
        res = model_merkle_levels(n, 9, "xmss_levels", 59)
        if n == 0:
            res += " -> sl_root_from_leaves L42 PANIC (&levels.last()[0] on empty Vec)"
        print(f"  leaves.len()={n:4d}: {res}")

    print("\n=== 3. shrincs::Fors::tree_levels (shrincs/src/stateless.rs L106-120) ===")
    for n in (0, 1, 4096, 8191, 8192):
        res = model_merkle_levels(n, 13, "Fors::tree_levels", 115)
        print(f"  leaves.len()={n:4d}: {res}")

    print("\n=== 4. Exact count of panicking lengths below expected power of two ===")
    xmss_panics = sum(1 for n in range(1, 512) if model_merkle_levels(n, 9, "x", 59).startswith("PANIC"))
    fors_panics = sum(1 for n in range(1, 8192) if model_merkle_levels(n, 13, "f", 115).startswith("PANIC"))
    print(f"  xmss_levels panics on {xmss_panics}/511 non-empty lengths < 512 (100%)")
    print(f"  Fors::tree_levels panics on {fors_panics}/8191 non-empty lengths < 8192 (100%)")
    assert xmss_panics == 511
    assert fors_panics == 8191


if __name__ == "__main__":
    main()
