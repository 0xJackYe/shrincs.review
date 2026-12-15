#!/usr/bin/env python3
"""
Standalone analytical & KAT verification for FND-003651 (LSE-004553):
Family-B PORS+FP premature left-spine Octopus loop break (`len(I)==1 && idx==0`).

Verifies:
  1. Brute-force agreement of exact combinatorial DP against literal pors_octopus (6 trees).
  2. Exact early-break rates, WOTS+C reuse rates, and compromised-leaf counts for
     SHRINCS-B/L and SHRINCS-B32.
  3. Exact replay of official PASS KAT SHRINCS-L_pass.rsp count=0 showing h_stop=23/24,
     |A_bug|=91 <= 91 (1584B) vs |A_true|=92 > 91 (1600B -> 16B past pors_sig in literal spec).

Pure Python 3 stdlib only; executes no upstream binaries.
"""

import hashlib
import itertools
import math
import struct
from collections import Counter
from functools import lru_cache


def pors_octopus(indices, T, B, early_break=True):
    s = T - (1 << (B - 1))
    I = [(0, x) for x in indices if x < 2 * s]
    P = [(1, x - s) for x in indices if x >= 2 * s]
    A = []
    stop_h = B
    for cur_lvl in range(B):
        P_next = []
        i = 0
        while i < len(I):
            _, idx = I[i]
            sib = idx ^ 1
            if i + 1 < len(I) and I[i + 1][1] == sib:
                i += 2
            else:
                A.append((cur_lvl, sib))
                i += 1
            P_next.append((cur_lvl + 1, idx >> 1))
        I = P_next + P
        P = []
        if early_break and len(I) == 1 and I[0][1] == 0:
            stop_h = cur_lvl + 1
            break
    return A, stop_h


def exact_dp_by_h(T, B, K, M_MAX):
    s = T - (1 << (B - 1))

    @lru_cache(maxsize=None)
    def subtree_hist(n, k_max):
        if n == 1:
            return tuple([{0: 1}, {0: 1}] + [{} for _ in range(k_max - 1)])[: k_max + 1]
        if n == 2:
            return tuple([{0: 1}, {1: 2}, {0: 1}] + [{} for _ in range(k_max - 2)])[: k_max + 1]
        h = (n - 1).bit_length()
        half = 1 << (h - 1)
        left_n = min(half, n - (half >> 1))
        right_n = n - left_n
        L = subtree_hist(left_n, min(k_max, left_n))
        R = subtree_hist(right_n, min(k_max, right_n))
        out = [dict() for _ in range(k_max + 1)]
        out[0][0] = 1
        for jL in range(1, min(k_max, left_n) + 1):
            for aL, cL in L[jL].items():
                out[jL][aL + 1] = out[jL].get(aL + 1, 0) + cL
        for jR in range(1, min(k_max, right_n) + 1):
            for aR, cR in R[jR].items():
                out[jR][aR + 1] = out[jR].get(aR + 1, 0) + cR
        for jL in range(1, min(k_max, left_n) + 1):
            for jR in range(1, min(k_max - jL, right_n) + 1):
                dst = out[jL + jR]
                for aL, cL in L[jL].items():
                    for aR, cR in R[jR].items():
                        dst[aL + aR] = dst.get(aL + aR, 0) + cL * cR
        return tuple(out)

    def spine_leaves(h):
        return 1 if h == 0 else (1 << (h - 1)) + min(s, 1 << (h - 1))

    by_h_b, by_h_t = {}, {}
    total_checked = 0
    for h in range(1, B + 1):
        n_cur, n_prev = spine_leaves(h), spine_leaves(h - 1)
        n_right = n_cur - n_prev
        if n_cur < K or n_right == 0:
            continue
        L = subtree_hist(n_prev, min(K, n_prev))
        R = subtree_hist(n_right, min(K, n_right))
        cb = ct = 0
        if K <= n_right:
            for aR, cR in R[K].items():
                total_checked += cR
                ab = aR + 1
                if ab <= M_MAX:
                    cb += cR
                if ab + (B - h) <= M_MAX:
                    ct += cR
        for jL in range(1, min(K - 1, n_prev) + 1):
            jR = K - jL
            if jR > n_right:
                continue
            for aL, cL in L[jL].items():
                for aR, cR in R[jR].items():
                    c = cL * cR
                    total_checked += c
                    ab = aL + aR
                    if ab <= M_MAX:
                        cb += c
                    if ab + (B - h) <= M_MAX:
                        ct += c
        by_h_b[h] = cb
        by_h_t[h] = ct
    assert total_checked == math.comb(T, K)
    return by_h_b, by_h_t


def main():
    for T, B, K, M_MAX in [(10, 4, 3, 5), (12, 4, 3, 5), (14, 4, 3, 5), (16, 4, 3, 5), (19, 5, 4, 8), (25, 5, 4, 8)]:
        bf_b, bf_t = Counter(), Counter()
        for comb in itertools.combinations(range(T), K):
            ab, hb = pors_octopus(comb, T, B, early_break=True)
            at, ht = pors_octopus(comb, T, B, early_break=False)
            assert ht == B and len(at) == len(ab) + (B - hb)
            if len(ab) <= M_MAX:
                bf_b[hb] += 1
            if len(at) <= M_MAX:
                bf_t[hb] += 1
        dp_b, dp_t = exact_dp_by_h(T, B, K, M_MAX)
        for h in range(1, B + 1):
            assert dp_b.get(h, 0) == bf_b.get(h, 0) and dp_t.get(h, 0) == bf_t.get(h, 0)
    print("[OK] Combinatorial DP matches brute-force pors_octopus 100% across all 6 test trees.")

    for name, T, B, K, M_MAX, Q, hsl, exp_early, exp_diff in [
        ("SHRINCS-B/L", 9245141, 24, 6, 91, 1 << 20, 24, 0.558806, 0.702953),
        ("SHRINCS-B32", 109571, 17, 11, 111, 1 << 32, 32, 0.192868, 0.314520),
    ]:
        by_h_b, by_h_t = exact_dp_by_h(T, B, K, M_MAX)
        tot_b, tot_t, total = sum(by_h_b.values()), sum(by_h_t.values()), math.comb(T, K)
        probs = {h: v / tot_b for h, v in by_h_b.items() if v > 0}
        p_early = sum(p for h, p in probs.items() if h < B)
        p_diff = 1.0 - sum(p * p for p in probs.values())
        assert abs(p_early - exp_early) < 1e-5 and abs(p_diff - exp_diff) < 1e-5
        lam = Q / (1 << hsl)
        q_list = [1.0 - math.exp(-lam * p) for p in probs.values()]
        dist = [1.0]
        for q in q_list:
            nd = [0.0] * (len(dist) + 1)
            for k, v in enumerate(dist):
                nd[k] += v * (1.0 - q)
                nd[k + 1] += v * q
            dist = nd
        exp_ge2 = (1 << hsl) * sum(dist[2:])
        exp_ge3 = (1 << hsl) * sum(dist[3:])
        print(
            f"[OK] {name}: E_true={total/tot_t:,.2f}, E_bug={total/tot_b:,.2f} | "
            f"early={100*p_early:.4f}%, P(h1!=h2)={100*p_diff:.4f}% | "
            f"E[>=2]={exp_ge2:,.1f}, E[>=3]={exp_ge3:,.1f}"
        )

    # Official PASS KAT: famB-rs/tests/SHRINCS-L_pass.rsp count=0
    pk_seed = bytes.fromhex("9999d3ab4cba6ffa70ff43a3d5ea5ef8")
    pk_root = bytes.fromhex("1c48deda2597a87efbd9a55a56b03854")
    msg = bytes.fromhex("2c2ca74108b189f9f9537ba1447ba89abdcd6b38633b25b19732e213429c88d3d9")
    r_kat = bytes.fromhex("732dea20c80e54b706daf96bd157a17cfa9da962f00be3a77f584b7fcd2b1eac")
    SL_H_MSG, PORS_XOF = 0x0F, 0x0A
    adrs_sl_h_msg = struct.pack(">IIQIIII", 0, 0, 0, SL_H_MSG, 0, 0, 0)
    digest = hashlib.sha256(pk_seed + b"\x00" * 48 + adrs_sl_h_msg + r_kat + pk_root + msg).digest()

    def extract_bits(buf, start_bit, nbits):
        res = 0
        for i in range(nbits):
            bi = start_bit + i
            res = (res << 1) | ((buf[bi // 8] >> (7 - (bi % 8))) & 1)
        return res

    T, B, K, C = 9245141, 24, 6, 256 // 24
    adrs_xof = struct.pack(">IIQIIII", 0, 0, 0, PORS_XOF, 0, 0, 0)
    xof_base = pk_seed + b"\x00" * 48 + adrs_xof + digest
    indices = []
    blk = 0
    while len(indices) < K:
        block = hashlib.sha256(xof_base + struct.pack(">I", blk)).digest()
        for i in range(C):
            if len(indices) == K:
                break
            cand = extract_bits(block, i * B, B)
            if cand < T and cand not in indices:
                indices.append(cand)
        blk += 1
    indices.sort()
    assert indices == [1752653, 2628973, 2642370, 3447712, 4438537, 4438538]
    a_bug, h_bug = pors_octopus(indices, T, B, early_break=True)
    a_true, h_true = pors_octopus(indices, T, B, early_break=False)
    assert h_bug == 23 and len(a_bug) == 91
    assert h_true == 24 and len(a_true) == 92
    assert 32 + (K + len(a_bug)) * 16 == 1584
    assert 32 + (K + len(a_true)) * 16 == 1600
    print(f"[OK] Official KAT SHRINCS-L_pass.rsp count=0: indices={indices}, h_stop={h_bug}/24, |A_bug|=91 (1584B), |A_true|=92 (1600B).")
    print("FND-003651 VERIFIED.")


if __name__ == "__main__":
    main()
