#!/usr/bin/env python3
"""Verify the exact maximum leaf count of an FXMSS tree under index < 2**k.

Standalone check (Python stdlib only; executes no upstream or contributor code).
Models the SHRINCS R1 custom-shape rules at PIN-R1-bip (SHRINCS.md L2283-2298):
  - root r = (H, 0) with H = FXMSS_HEIGHT = 255
  - internal node (h, i) has children (h-1, 2*i) and (h-1, 2*i + 1)
  - every node (h, i) in L U I satisfies 0 <= h <= H and 0 <= i < 2**k
"""
import math


def max_leaves_dp(height: int, index_bits: int) -> int:
    """Exact maximum |L| by dynamic programming over reachable (depth, index) pairs."""
    limit = 1 << index_bits
    memo: dict[tuple[int, int], int] = {}

    def solve(depth: int, index: int) -> int:
        if depth == height or (2 * index + 1) >= limit:
            return 1
        key = (depth, index)
        if key not in memo:
            memo[key] = solve(depth + 1, 2 * index) + solve(depth + 1, 2 * index + 1)
        return memo[key]

    return solve(0, 0)


def closed_form(height: int, index_bits: int) -> int:
    """Exact closed form: (height + 2 - index_bits) * 2**(index_bits - 1)."""
    return (height + 2 - index_bits) * (1 << (index_bits - 1))


def main() -> None:
    # 1. Exhaustive DP check for all 1 <= k <= H <= 14 (105 pairs).
    for h in range(1, 15):
        for k in range(1, h + 1):
            dp_val = max_leaves_dp(h, k)
            cf_val = closed_form(h, k)
            assert dp_val == cf_val, f"mismatch at H={h}, k={k}: {dp_val} != {cf_val}"
    print("DP verification passed for all 1 <= k <= H <= 14 (105 pairs).")

    # 2. Evaluate H = 255 at k = 32 (SHRINCS.md L2284) and k = 64 (SHRINCS.md L2311).
    h_r1 = 255
    cap_32 = closed_form(h_r1, 32)
    cap_64 = closed_form(h_r1, 64)
    assert cap_32 == 225 * (1 << 31) == 483_183_820_800
    assert cap_64 == 193 * (1 << 63)
    print(f"H=255, k=32 (L2284): max |L| = 225 * 2^31 = {cap_32:,} (2^{math.log2(cap_32):.6f})")
    print(f"Gap to L2293 (2^64): 2^64 / max |L| = {(1 << 64) / cap_32:,.2f}")
    print(f"H=255, k=64 (L2311): max |L| = 193 * 2^63 = {cap_64:,} ({cap_64 / (1 << 64):.1f} * 2^64)")

    # 3. Count R1-accepted (shape, depth) pairs and BXMSS depths exceeding 2**32 leaves.
    accepted = sum(
        1
        for shape in range(256)
        for depth in range(256)
        if shape in (0, 1) and depth != 0 and not (shape == 1 and depth > 64)
    )
    bxmss_over_32 = [d for d in range(1, 65) if (1 << d) > (1 << 32)]
    assert accepted == 319
    assert bxmss_over_32 == list(range(33, 65))
    print(f"R1 accepted (shape, depth) pairs: {accepted} / 65536 (reserved rejected: {254 * 256})")
    print(f"BXMSS depths passing leaf_index >= 2^32 to fxmss_sign: {bxmss_over_32[0]}..{bxmss_over_32[-1]} ({len(bxmss_over_32)} depths)")


if __name__ == "__main__":
    main()
