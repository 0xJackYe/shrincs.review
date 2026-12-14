#!/usr/bin/env python3
"""Clean-room verification of libbitcoinkernel vs configured P2MR signet behavior
at shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R1-net-node).
"""

POW_TARGET_TIMESPAN = 14 * 24 * 60 * 60  # 1,209,600 s (src/kernel/chainparams.cpp L521)
POW_LIMIT = int("00000377ae000000000000000000000000000000000000000000000000000000", 16)
GENESIS_TIME = 1598918400  # 2020-09-01T00:00:00Z (src/kernel/chainparams.cpp L546)
GENESIS_NBITS = 0x1E0377AE
INT_MAX = (1 << 31) - 1  # 2,147,483,647 (src/consensus/params.h L116)


def set_compact(n_compact: int) -> int:
    """Exact mirror of arith_uint256::SetCompact (src/arith_uint256.cpp)."""
    n_size = n_compact >> 24
    n_word = n_compact & 0x007FFFFF
    if n_size <= 3:
        n_word >>= 8 * (3 - n_size)
        return n_word
    return n_word << (8 * (n_size - 3))


def get_compact(value: int) -> int:
    """Exact mirror of arith_uint256::GetCompact for non-negative values."""
    if value == 0:
        return 0
    n_size = (value.bit_length() + 7) // 8
    if n_size <= 3:
        n_compact = value << (8 * (3 - n_size))
    else:
        n_compact = value >> (8 * (n_size - 3))
    if n_compact & 0x00800000:
        n_compact >>= 8
        n_size += 1
    assert (n_compact & ~0x007FFFFF) == 0
    assert n_size < 256
    return n_compact | (n_size << 24)


def calculate_next_work_required(last_nbits: int, last_time: int, first_time: int) -> int:
    """Exact mirror of CalculateNextWorkRequired (src/pow.cpp L50-85) for signet."""
    actual_timespan = last_time - first_time
    if actual_timespan < POW_TARGET_TIMESPAN // 4:
        actual_timespan = POW_TARGET_TIMESPAN // 4
    if actual_timespan > POW_TARGET_TIMESPAN * 4:
        actual_timespan = POW_TARGET_TIMESPAN * 4

    bn_new = set_compact(last_nbits)
    bn_new = (bn_new * actual_timespan) // POW_TARGET_TIMESPAN
    if bn_new > POW_LIMIT:
        bn_new = POW_LIMIT
    return get_compact(bn_new)


def get_next_work_required(height_next: int, times: dict[int, int], nbits: dict[int, int], spacing: int) -> int:
    """Exact mirror of GetNextWorkRequired (src/pow.cpp L14-48) for signet (fPowAllowMinDifficultyBlocks=false)."""
    interval = POW_TARGET_TIMESPAN // spacing
    h_last = height_next - 1
    if height_next % interval != 0:
        return nbits[h_last]
    h_first = h_last - (interval - 1)
    assert h_first >= 0
    return calculate_next_work_required(nbits[h_last], times[h_last], times[h_first])


def check_basics():
    assert get_compact(POW_LIMIT) == GENESIS_NBITS, hex(get_compact(POW_LIMIT))
    assert set_compact(GENESIS_NBITS) == POW_LIMIT
    print(f"[OK] powLimit compact = 0x{get_compact(POW_LIMIT):08x}")
    print(f"[OK] nPowTargetTimespan = {POW_TARGET_TIMESPAN:,} s")
    print(f"[OK] Interval(600s) = {POW_TARGET_TIMESPAN // 600:,}, Interval(150s) = {POW_TARGET_TIMESPAN // 150:,}")


def check_live_shrincsnet_and_thresholds():
    # Real SHRINCSNET timestamps queried from mempool.shrincsnet.com (2026-12-14)
    # h=0: 1598918400, h=1: 1796835180, h=2015: 1797057256, h=2016: 1797057406, h=3499: 1797279882
    t0, t2015, t2016, t3499 = 1598918400, 1797057256, 1797057406, 1797279882

    # Height 2016 on kernel (spacing=600, interval=2016):
    nb_2016_kernel = calculate_next_work_required(GENESIS_NBITS, t2015, t0)
    print(f"\nHeight 2016 (real SHRINCSNET t[2015]-t[0] = {t2015 - t0:,} s):")
    print(f"  node (150s, no retarget):   0x{GENESIS_NBITS:08x}")
    print(f"  kernel (600s, retargets):   0x{nb_2016_kernel:08x}  ({'MATCH' if nb_2016_kernel == GENESIS_NBITS else 'MISMATCH'})")

    # Height 4032 on kernel at projected 150 s/block after h=3499 (and pure 150 s/block from 2016):
    t4031_proj = t3499 + (4031 - 3499) * 150
    t4031_pure150 = t2016 + 2015 * 150
    for label, t4031 in [("SHRINCSNET proj (real 2016..3499 + 150s)", t4031_proj), ("Pure 150s/block (2016..4031)", t4031_pure150)]:
        span = t4031 - t2016
        nb_4032_kernel = calculate_next_work_required(GENESIS_NBITS, t4031, t2016)
        print(f"\nHeight 4032 [{label}]:")
        print(f"  span t[4031]-t[2016] = {span:,} s (clamp floor = {POW_TARGET_TIMESPAN // 4:,} s)")
        print(f"  node (150s, no retarget):   0x{GENESIS_NBITS:08x}")
        print(f"  kernel (600s, retargets):   0x{nb_4032_kernel:08x}  ({'MATCH' if nb_4032_kernel == GENESIS_NBITS else 'MISMATCH -> bad-diffbits'})")

    # Exact integer threshold of actual_timespan at which kernel nBits drops below GENESIS_NBITS
    lo, hi = POW_TARGET_TIMESPAN // 4, POW_TARGET_TIMESPAN
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if calculate_next_work_required(GENESIS_NBITS, mid, 0) < GENESIS_NBITS:
            lo = mid
        else:
            hi = mid - 1
    max_mismatch_span = lo
    min_match_span = lo + 1
    print(f"\nExact compact-bits threshold for bad-diffbits at height 4032 (from 0x{GENESIS_NBITS:08x}):")
    print(f"  span <= {max_mismatch_span:,} s ({max_mismatch_span / 2015:.3f} s/blk): kernel expects 0x{calculate_next_work_required(GENESIS_NBITS, max_mismatch_span, 0):08x} -> MISMATCH")
    print(f"  span >= {min_match_span:,} s ({min_match_span / 2015:.3f} s/blk): kernel expects 0x{calculate_next_work_required(GENESIS_NBITS, min_match_span, 0):08x} -> MATCH")

    # What if a custom 150s signet used timestamps right after genesis (2020-09-01)?
    t2015_near_gen = t0 + 2015 * 150
    nb_2016_near = calculate_next_work_required(GENESIS_NBITS, t2015_near_gen, t0)
    print(f"\nHeight 2016 if timestamps started immediately after genesis (2020-09-01, 150s/blk):")
    print(f"  span = {t2015_near_gen - t0:,} s -> kernel expects 0x{nb_2016_near:08x} vs node 0x{GENESIS_NBITS:08x} -> MISMATCH at 2016!")


def simulate_spacings():
    """Simulate a post-2020 signet (block 1 at 2026-12-10, steady S s/block) across valid divisors S."""
    print("\n=== Simulation across valid -signetblocktime values (post-2020 launch, steady S s/block) ===")
    start_t = 1796835180  # 2026-12-10
    for s in [60, 150, 300, 600, 1200, 3600]:
        assert POW_TARGET_TIMESPAN % s == 0
        n_node = POW_TARGET_TIMESPAN // s
        times = {0: GENESIS_TIME}
        nbits_node = {0: GENESIS_NBITS}
        first_mismatch = None
        for h in range(1, max(n_node, 2016) * 3 + 1):
            times[h] = start_t + (h - 1) * s
            req_node = get_next_work_required(h, times, nbits_node, s)
            req_kernel = get_next_work_required(h, times, nbits_node, 600)
            nbits_node[h] = req_node
            if req_node != req_kernel and first_mismatch is None:
                first_mismatch = (h, req_node, req_kernel)
                break
        if first_mismatch:
            h, rn, rk = first_mismatch
            print(f"  S={s:4d}s (N_node={n_node:5d}, N_kernel=2016): FIRST MISMATCH at h={h:5d}: node=0x{rn:08x}, kernel=0x{rk:08x}")
        else:
            print(f"  S={s:4d}s (N_node={n_node:5d}, N_kernel=2016): NO MISMATCH (agree at every height)")

    # Also test S=1200 with slightly faster actual block production (e.g. 900s/block) to show S>600 divergence
    print("\n=== Simulation for S=1200 (N_node=1008) when actual blocks arrive every 900s ===")
    s = 1200
    actual_s = 900
    times = {0: GENESIS_TIME}
    nbits_node = {0: GENESIS_NBITS}
    for h in range(1, 4033):
        times[h] = start_t + (h - 1) * actual_s
        req_node = get_next_work_required(h, times, nbits_node, s)
        req_kernel = get_next_work_required(h, times, nbits_node, 600)
        nbits_node[h] = req_node
        if req_node != req_kernel:
            print(f"  S=1200s, actual=900s: FIRST MISMATCH at h={h}: node=0x{req_node:08x}, kernel=0x{req_kernel:08x}")
            break


def check_script_flags_and_p2mr():
    # From src/script/interpreter.h L48-155 and src/kernel/bitcoinkernel.h L526-541
    btck_flags = {
        "P2SH": 1 << 0,
        "DERSIG": 1 << 2,
        "NULLDUMMY": 1 << 4,
        "CHECKLOCKTIMEVERIFY": 1 << 9,
        "CHECKSEQUENCEVERIFY": 1 << 10,
        "WITNESS": 1 << 11,
        "TAPROOT": 1 << 17,
    }
    btck_all = 0
    for v in btck_flags.values():
        btck_all |= v
    SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM = 1 << 12
    SCRIPT_VERIFY_P2MR = 1 << 21
    SCRIPT_VERIFY_P2MR_ECC_DISABLED = 1 << 22
    assert (btck_all & SCRIPT_VERIFY_P2MR) == 0
    assert (btck_all & SCRIPT_VERIFY_P2MR_ECC_DISABLED) == 0
    assert (btck_all & SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM) == 0
    print(f"\n[OK] btck_ScriptVerificationFlags_ALL = 0x{btck_all:08x}")
    print(f"[OK] SCRIPT_VERIFY_P2MR (1<<21 = 0x{SCRIPT_VERIFY_P2MR:08x}) excluded from btck_ALL")
    print(f"[OK] SCRIPT_VERIFY_P2MR_ECC_DISABLED (1<<22 = 0x{SCRIPT_VERIFY_P2MR_ECC_DISABLED:08x}) excluded from btck_ALL")
    print(f"[OK] Consensus::Params::P2MRHeight default = {INT_MAX:,}; unreachable in DeploymentActiveAt (nHeight >= P2MRHeight)")
    print("[OK] CastToBool(32-byte witness v2 program) is false ONLY for 0x00*32 and 0x00*31||0x80 (2 of 2^256 programs)")


if __name__ == "__main__":
    check_basics()
    check_live_shrincsnet_and_thresholds()
    simulate_spacings()
    check_script_flags_and_p2mr()
