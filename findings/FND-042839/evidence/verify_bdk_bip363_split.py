#!/usr/bin/env python3
"""Clean-room wire-format & structure verifier:
shrincsnet/bdk-dev (crates/shrincs/src/lib.rs at PIN-R4-net-wallet 88a2202a87 and 6c7e049a34)
vs BIP-363 (SHRINCS/bips@8a7141a37562, merged 2026-12-15).
"""

FXMSS_HEIGHT = 255
N = 16
WOTS_C_SIGNATURE_SIZE = 2 + 32 * 16  # 514

def leaf_index_size(depth: int, index_bits: int) -> int:
    bits = depth if depth < index_bits else index_bits
    return (bits + 7) // 8

def stateful_sig_len(depth: int, index_bits: int) -> int:
    return 1 + N + leaf_index_size(depth, index_bits) + WOTS_C_SIGNATURE_SIZE + depth * N

bdk_max = stateful_sig_len(FXMSS_HEIGHT, 64)
bip_max = stateful_sig_len(FXMSS_HEIGHT, 32)
assert bdk_max == 4619, bdk_max
assert bip_max == 4615, bip_max

agree = []
disagree = []
for depth in range(1, FXMSS_HEIGHT + 1):
    indicator = FXMSS_HEIGHT - depth
    bdk_len = stateful_sig_len(depth, 64)
    bip_len = stateful_sig_len(depth, 32)
    bdk_idx = leaf_index_size(depth, 64)
    bip_idx = leaf_index_size(depth, 32)
    if bdk_len == bip_len:
        agree.append(depth)
    else:
        disagree.append((depth, indicator, bdk_idx, bip_idx, bdk_len, bip_len, bdk_len - bip_len))

# Balanced tree depths accepted by bdk-dev (BXMSS_MAX_DEPTH=64) vs BIP-363 (BXMSS_MAX_DEPTH=32)
illegal_balanced_depths = list(range(33, 65))

print(f"STATEFUL_SIGNATURE_SIZE_MAX: bdk_shrincs={bdk_max}B vs BIP-363={bip_max}B (delta=+{bdk_max - bip_max}B)")
print(f"Agreeing leaf depths (1..32): {len(agree)} depths")
print(f"Disagreeing leaf depths (33..255): {len(disagree)} depths (1..4 byte index width mismatch)")
print(f"Balanced depths accepted by bdk Structure::balanced but rejected by BIP-363: {illegal_balanced_depths[0]}..{illegal_balanced_depths[-1]} ({len(illegal_balanced_depths)} depths)")
print("\nSample depth splits (indicator = 255 - depth):")
for row in [d for d in disagree if d[0] in (33, 40, 41, 48, 49, 56, 57, 64, 128, 254, 255)]:
    depth, ind, bi, pi, bl, pl, delta = row
    print(f"  depth={depth:3d} indicator={ind:3d}: bdk_idx={bi}B ({bl}B) vs bip363_idx={pi}B ({pl}B) [delta=+{delta}B -> mutual rejection]")
