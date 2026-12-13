#!/usr/bin/env python3
"""Clean-room verification of the Brent-Kung prefix-adder down-sweep bug in
pGerhart/SHRINCS-MPC (commit 431a01456b2376fb9bb0082ba7da2b19af1822e0),
ff4/src/circuit/builder.rs lines 198-228.

Tests the exact up-sweep / down-sweep index recurrence against modular addition
modulo 2^n, contrasting the implemented `span // 4` start (line 215) with the
corrected `span // 2` start. Also verifies zero extra prefix-combine gates at
every power-of-two width n = 2^m (m >= 1).
"""


def brent_kung_mod_add(x: int, y: int, n: int, init_div: int) -> tuple[int, int]:
    """Return (sum_mod_2n, combine_count) for the prefix recurrence."""
    g = [((x >> i) & 1) & ((y >> i) & 1) for i in range(n)]
    p = [((x >> i) & 1) ^ ((y >> i) & 1) for i in range(n)]
    sum_p = list(p)
    combines = 0

    span = 1
    while 2 * span - 1 < n:
        i = 2 * span - 1
        while i < n:
            lo = i - span
            g[i] ^= p[i] & g[lo]
            p[i] &= p[lo]
            combines += 1
            i += 2 * span
        span *= 2

    span //= init_div
    while span >= 1:
        i = 3 * span - 1
        while i < n:
            lo = i - span
            g[i] ^= p[i] & g[lo]
            p[i] &= p[lo]
            combines += 1
            i += 2 * span
        span //= 2

    bits = [sum_p[0]] + [sum_p[i] ^ g[i - 1] for i in range(1, n)]
    return sum(b << i for i, b in enumerate(bits)), combines


def main() -> None:
    print("=== Exhaustive check for n = 1..=10 ===")
    for n in range(1, 11):
        mod = 1 << n
        wrong_buggy = 0
        wrong_fixed = 0
        for x in range(mod):
            for y in range(mod):
                exp = (x + y) % mod
                if brent_kung_mod_add(x, y, n, 4)[0] != exp:
                    wrong_buggy += 1
                if brent_kung_mod_add(x, y, n, 2)[0] != exp:
                    wrong_fixed += 1
        assert wrong_fixed == 0, f"fixed version failed at n={n}"
        print(
            f"n={n:2d}: total={mod * mod:7d}  "
            f"wrong(span/4)={wrong_buggy:4d}  wrong(span/2)={wrong_fixed}"
        )

    print("\n=== Exact failing-width characterization for n = 1..=64 ===")
    failing_widths = []
    for n in range(1, 65):
        mod = 1 << n
        vectors = [
            ((1 << (n - 1)) - 1, 1),
            (mod - 1, 1),
        ] + [((1 << b) - 1, 1) for b in range(1, n)]
        buggy_fails = any(
            brent_kung_mod_add(x, y, n, 4)[0] != (x + y) % mod for x, y in vectors
        )
        fixed_fails = any(
            brent_kung_mod_add(x, y, n, 2)[0] != (x + y) % mod for x, y in vectors
        )
        assert not fixed_fails, f"fixed version failed at n={n}"

        # Closed-form condition: final up-sweep span S = 2^k >= 4 with 3*(S/2) < n
        s = 1
        while 2 * s - 1 < n:
            s *= 2
        predicted = (s >= 4) and (3 * (s // 2) < n)
        assert buggy_fails == predicted, f"mismatch at n={n}"
        if buggy_fails:
            failing_widths.append(n)

    print(f"Failing widths in 1..=64 ({len(failing_widths)}): {failing_widths}")

    print("\n=== Gate-count delta at power-of-two widths (span/4 vs span/2) ===")
    for m in range(1, 7):
        n = 1 << m
        _, c4 = brent_kung_mod_add(0, 0, n, 4)
        _, c2 = brent_kung_mod_add(0, 0, n, 2)
        assert c4 == c2
        print(f"n={n:2d}: combines(span/4)={c4:3d}, combines(span/2)={c2:3d} (delta=0)")


if __name__ == "__main__":
    main()
