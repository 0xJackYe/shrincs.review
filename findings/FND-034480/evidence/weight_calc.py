#!/usr/bin/env python3
"""Exact witness-weight and scan-volume arithmetic for PIN-R4-csm (leaf version 0xc2)
vs BIP 342 tapscript (leaf version 0xc0) under ideal Option 2 (unbounded hash cache)
and Option 3 (O(1) copy-on-write stack pointers with pointer-equality fast path).

Clean-room defensive calculation; no transaction bytes or exploit payloads are broadcast.
"""


def compact_size(n: int) -> int:
    if n < 253:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


# Unified 1-in, 1-out SegWit v1/v2 transaction base:
# Non-witness: nVersion(4) + vin_cnt(1) + outpoint(36) + scriptSig_len(1) + nSequence(4)
#            + vout_cnt(1) + value(8) + spk_len(1) + spk(34) + nLockTime(4) = 94 B = 376 WU
# SegWit marker + flag: 2 WU -> 378 WU fixed base.
BASE_WU = 378
# Depth-0 P2TR control block: 1-byte CompactSize + 33-byte control block = 34 WU
# (A depth-0 P2MR control block is 2 WU, leaving 32 more WU for script bytes.)
CTRL_WU = 34


def solve_script_len(rem_wu: int) -> int:
    slen = rem_wu - compact_size(rem_wu)
    while slen + compact_size(slen) > rem_wu:
        slen -= 1
    while (slen + 1) + compact_size(slen + 1) <= rem_wu:
        slen += 1
    return slen


def calc_ifdup(budget_wu: int, elem_size: int) -> dict:
    # Witness stack: [ [0x00]*elem_size ], script, control_block (3 items)
    fixed = BASE_WU + compact_size(3) + (compact_size(elem_size) + elem_size) + CTRL_WU
    slen = solve_script_len(budget_wu - fixed)
    # Script: N * OP_IFDUP + OP_DROP + OP_1 (or OP_0 for invalid-tail)
    n_ops = slen - 2
    total_wu = fixed + compact_size(slen) + slen
    assert total_wu <= budget_wu
    scanned = n_ops * elem_size
    return {
        "n_ops": n_ops,
        "script_len": slen,
        "total_wu": total_wu,
        "bytes_scanned": scanned,
        "bytes_per_wu": scanned / total_wu,
    }


def calc_eq3(budget_wu: int, elem_size: int) -> dict:
    # Witness stack: [ A, B, C ] (3 distinct equal allocations), script, control_block (5 items)
    fixed = BASE_WU + compact_size(5) + 3 * (compact_size(elem_size) + elem_size) + CTRL_WU
    slen_max = solve_script_len(budget_wu - fixed)
    # Script: R * (OP_3DUP OP_3DUP OP_EQUALVERIFY OP_EQUALVERIFY OP_EQUALVERIFY) + OP_2DROP OP_DROP OP_1
    rounds = (slen_max - 3) // 5
    slen = rounds * 5 + 3
    total_wu = fixed + compact_size(slen) + slen
    assert total_wu <= budget_wu
    cmps = rounds * 3
    bytes_cmp = cmps * elem_size
    return {
        "rounds": rounds,
        "cmps": cmps,
        "script_len": slen,
        "total_wu": total_wu,
        "bytes_compared": bytes_cmp,
        "bytes_read": 2 * bytes_cmp,
        "bytes_read_per_wu": (2 * bytes_cmp) / total_wu,
    }


def main() -> None:
    for label, budget in [
        ("400,000 WU standard tx", 400_000),
        ("3,999,000 WU single-tx block", 3_999_000),
    ]:
        print(f"=== {label} ===")
        i520 = calc_ifdup(budget, 520)
        i6k = calc_ifdup(budget, 6000)
        print(
            f"OP_IFDUP 520B:  N={i520['n_ops']:,} slen={i520['script_len']:,} "
            f"wu={i520['total_wu']:,} scanned={i520['bytes_scanned']/1e9:.4f} GB "
            f"({i520['bytes_per_wu']:.2f} B/WU)"
        )
        print(
            f"OP_IFDUP 6000B: N={i6k['n_ops']:,} slen={i6k['script_len']:,} "
            f"wu={i6k['total_wu']:,} scanned={i6k['bytes_scanned']/1e9:.4f} GB "
            f"({i6k['bytes_per_wu']:.2f} B/WU) ratio={i6k['bytes_scanned']/i520['bytes_scanned']:.2f}x"
        )

        e520 = calc_eq3(budget, 520)
        e6k = calc_eq3(budget, 6000)
        print(
            f"OP_3DUPx2+EQVx3 520B:  R={e520['rounds']:,} cmps={e520['cmps']:,} "
            f"slen={e520['script_len']:,} wu={e520['total_wu']:,} "
            f"cmp={e520['bytes_compared']/1e9:.4f} GB read={e520['bytes_read']/1e9:.4f} GB "
            f"({e520['bytes_read_per_wu']:.2f} B_read/WU)"
        )
        print(
            f"OP_3DUPx2+EQVx3 6000B: R={e6k['rounds']:,} cmps={e6k['cmps']:,} "
            f"slen={e6k['script_len']:,} wu={e6k['total_wu']:,} "
            f"cmp={e6k['bytes_compared']/1e9:.4f} GB read={e6k['bytes_read']/1e9:.4f} GB "
            f"({e6k['bytes_read_per_wu']:.2f} B_read/WU) ratio={e6k['bytes_compared']/e520['bytes_compared']:.2f}x"
        )


if __name__ == "__main__":
    main()
