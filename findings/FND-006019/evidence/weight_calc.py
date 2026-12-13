#!/usr/bin/env python3
"""Exact witness-weight and memory-traffic accounting for HashCover quadratic stack ops."""

W_BLOCK_TX = 3_999_000  # 1-in/1-out tx inside a 4,000,000 WU block (leaving 1,000 WU for header + coinbase)
W_STD_TX = 400_000      # MAX_STANDARD_TX_WEIGHT
S_STD_HC = 5_778        # MAX_STANDARD_CHECKSHRINCS_STACK_ITEM_SIZE
BASE_TX = 378 + 3       # 94B non-witness (376 WU) + 2B marker/flag + 3B P2MR 0xc0 depth-0 witness overhead


def cs_len(n: int) -> int:
    if n < 253:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def main() -> None:
    # 1-item tail: OP_DROP OP_0 OP_IF OP_CHECKSHRINCS OP_ENDIF OP_1 (6 bytes)
    w1 = W_BLOCK_TX - BASE_TX - (5 + 5 + 6)
    s1 = w1 // 2
    n1 = (w1 - s1) & ~1
    tx_wu_1 = BASE_TX + cs_len(s1) + s1 + cs_len(n1 + 6) + (n1 + 6)
    bytes_alt = n1 * s1
    bytes_ifdup_tot = 2 * n1 * s1
    m_roll = (w1 - s1) // 2
    bytes_roll = m_roll * 2 * s1

    # 6-item tail for OP_2ROT: 3x OP_2DROP + OP_0 OP_IF OP_CHECKSHRINCS OP_ENDIF OP_1 (11 bytes)
    w4 = W_BLOCK_TX - BASE_TX - (6 * 5 + 5 + 11)
    s6 = (w4 // 2) // 6
    n4 = w4 - 6 * s6
    tx_wu_4 = BASE_TX + 6 * (cs_len(s6) + s6) + cs_len(n4 + 11) + (n4 + 11)
    bytes_2rot = n4 * 4 * s6

    # Baselines
    tap_alt = (W_BLOCK_TX - BASE_TX - (3 + 520) - 5 - 6) * 520
    tap_2rot = (W_BLOCK_TX - BASE_TX - 6 * (3 + 520) - 5 - 11) * 4 * 520
    p2mr_0xc2_ifdup = (W_BLOCK_TX - BASE_TX - (3 + 6000) - 5 - 6) * 2 * 6000
    p2mr_0xc2_2rot = (W_BLOCK_TX - BASE_TX - 6 * (3 + 6000) - 5 - 11) * 4 * 6000

    # Standard mempool tx (400,000 WU, invalid tail OP_0 -> zero fee)
    n_std_2rot = W_STD_TX - BASE_TX - 6 * (cs_len(S_STD_HC) + S_STD_HC) - 5 - 11
    bytes_std_2rot = n_std_2rot * 4 * S_STD_HC
    n_std_ifdup = W_STD_TX - BASE_TX - (cs_len(S_STD_HC) + S_STD_HC) - 5 - 6
    bytes_std_ifdup = n_std_ifdup * 2 * S_STD_HC
    n_tap80_2rot = W_STD_TX - BASE_TX - 6 * (1 + 80) - 5 - 11
    bytes_tap80_2rot = n_tap80_2rot * 4 * 80
    n_tap80_ifdup = W_STD_TX - BASE_TX - (1 + 80) - 5 - 6
    bytes_tap80_ifdup = n_tap80_ifdup * 2 * 80

    print(f"BLOCK OP_TOALTSTACK/FROMALTSTACK: tx_wu={tx_wu_1}, S={s1:,} B, N={n1:,}, copy={bytes_alt/1e12:.4f} TB ({bytes_alt/tap_alt:.1f}x tapscript 520B)")
    print(f"BLOCK OP_IFDUP (all-zero)       : tx_wu={tx_wu_1}, S={s1:,} B, N={n1:,}, copy+scan={bytes_ifdup_tot/1e12:.4f} TB ({bytes_ifdup_tot/(2*tap_alt):.1f}x tapscript 520B)")
    print(f"BLOCK OP_0 OP_ROLL              : tx_wu={tx_wu_1}, S={s1:,} B, pairs={m_roll:,}, copy={bytes_roll/1e12:.4f} TB")
    print(f"BLOCK OP_2ROT (6 items)         : tx_wu={tx_wu_4}, 6x{s6:,} B, N={n4:,}, copy={bytes_2rot/1e12:.4f} TB ({bytes_2rot/tap_2rot:.1f}x tapscript 520B)")
    print(f"BASELINES (block): tapscript_alt={tap_alt/1e9:.3f} GB, tapscript_2rot={tap_2rot/1e9:.3f} GB, p2mr_0xc2_ifdup={p2mr_0xc2_ifdup/1e9:.3f} GB, p2mr_0xc2_2rot={p2mr_0xc2_2rot/1e9:.3f} GB")
    print(f"STD MEMPOOL (400k WU, 5778 B): OP_2ROT={bytes_std_2rot/1e9:.3f} GB ({bytes_std_2rot/bytes_tap80_2rot:.1f}x 80B={bytes_tap80_2rot/1e9:.3f} GB), OP_IFDUP={bytes_std_ifdup/1e9:.3f} GB ({bytes_std_ifdup/bytes_tap80_ifdup:.1f}x 80B={bytes_tap80_ifdup/1e9:.3f} GB)")


if __name__ == "__main__":
    main()
