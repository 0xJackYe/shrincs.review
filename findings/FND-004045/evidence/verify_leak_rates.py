#!/usr/bin/env python3
"""
Clean-room verification for BlockstreamResearch/shrincs-cpp (7643d953):
Heap memory leaks on all four rejected-signature paths in shrincs_verify_stateful
and shrincs_verify_stateless (src/shrincs.cpp L214-231, L281-323, L366-394).

Computes for all three profiles (SHRINCS_B, SHRINCS_B32, SHRINCS_L):
  1. Exact count of stateful-range lengths [0..MAX_SF_SIZE] leaking 48 B via Path 1 (mod 16)
     and Path 2 (q_raw < 1 || q_raw > HSF).
  2. Exact leaked byte counts and empirical rejection rate on Path 3 (!pors_octopus -> 144 B leaked).
  3. Exact WOTS+C constant-sum rejection rate on Path 4 (catch block omits delete[] msg -> 16 B leaked).

Pure Python 3 stdlib only; builds and executes no upstream binaries.
"""

import random

PROFILES = {
    "SHRINCS_B":   dict(N=16, R_LEN=32, W=256, L=16, SWN=2040, HSF=141, HSL=24, D=2, T=9245141, B=24, K=6,  M_MAX=91,  margin=7),
    "SHRINCS_B32": dict(N=16, R_LEN=32, W=256, L=16, SWN=2040, HSF=210, HSL=32, D=4, T=109571,  B=17, K=11, M_MAX=111, margin=10),
    "SHRINCS_L":   dict(N=16, R_LEN=32, W=4,   L=64, SWN=140,  HSF=189, HSL=24, D=2, T=9245141, B=24, K=6,  M_MAX=91,  margin=7),
}


def pors_octopus_cpp(indices, T, B, M_MAX):
    """Exact mirror of PORS_FP::pors_octopus (src/pors_fp.cpp L76-136)."""
    s = T - (1 << (B - 1))
    I, P = [], []
    for idx in indices:
        if idx < 2 * s:
            I.append((0, idx))
        else:
            P.append((1, idx - s))
    A_len = 0
    for current_lvl in range(B):
        P_next = []
        i = 0
        while i < len(I):
            _, idx = I[i]
            sib = idx ^ 1
            if i + 1 < len(I) and I[i + 1][1] == sib:
                i += 2
            else:
                if A_len == M_MAX:
                    return False, A_len
                A_len += 1
                i += 1
            P_next.append((current_lvl + 1, idx >> 1))
        I = P_next + P
        P = []
        if len(I) == 1 and I[0][1] == 0:
            break
    return True, A_len


def wots_pass_prob(W, L, SWN):
    """Exact DP for Pr[sum_{i=0}^{L-1} d_i == SWN] with d_i ~ Uniform{0..W-1}."""
    dp = [0] * (SWN + 1)
    dp[0] = 1
    for _ in range(L):
        ndp = [0] * (SWN + 1)
        pref = [0] * (SWN + 2)
        for s in range(SWN + 1):
            pref[s + 1] = pref[s] + dp[s]
        for s in range(SWN + 1):
            lo = max(0, s - (W - 1))
            ndp[s] = pref[s + 1] - pref[lo]
        dp = ndp
    return dp[SWN] / (W ** L)


def main() -> None:
    rng = random.Random(20261213)
    trials = 100_000

    for name, p in PROFILES.items():
        N, R_LEN, W, L, SWN, HSF, HSL, D, T, B, K, M_MAX, margin = (
            p["N"], p["R_LEN"], p["W"], p["L"], p["SWN"], p["HSF"],
            p["HSL"], p["D"], p["T"], p["B"], p["K"], p["M_MAX"], p["margin"],
        )
        h_prime = HSL // D
        wots_len = R_LEN + 4 + L * N
        xmss_len = wots_len + h_prime * N
        pors_len = R_LEN + (K + M_MAX) * N
        max_sf = N + wots_len + HSF * N
        sl_size = N + pors_len + xmss_len * D
        xof_offset_bits = (((1 << B) * K + T - 1) // T + margin) * B + 16
        xof_block_idx = (xof_offset_bits + 32 + 255) >> 8

        p1, p2, valid_sf = 0, 0, 0
        for sig_len in range(0, max_sf + 1):
            auth_len = (sig_len - N - wots_len) & 0xFFFFFFFF
            if auth_len % N != 0:
                p1 += 1
            else:
                q_raw = auth_len // N
                if q_raw < 1 or q_raw > HSF:
                    p2 += 1
                else:
                    valid_sf += 1

        assert p1 + p2 + valid_sf == max_sf + 1
        assert valid_sf == HSF

        fail_oct = 0
        for _ in range(trials):
            idxs = sorted(rng.sample(range(T), K))
            ok, _ = pors_octopus_cpp(idxs, T, B, M_MAX)
            if not ok:
                fail_oct += 1

        p_wots = wots_pass_prob(W, L, SWN)
        leak_p12 = 32 + N
        leak_p3 = 32 + N + 32 + xof_block_idx * 32
        leak_p4 = N

        print(f"=== {name} ===")
        print(f"  MAX_SF_SIZE={max_sf}, SL_SIZE={sl_size}, xof_block_idx={xof_block_idx}")
        print(f"  Path 1 (auth_len%16!=0):  {p1}/{max_sf+1} lengths -> leaks {leak_p12} B (2 allocs)")
        print(f"  Path 2 (q_raw<1||>HSF):   {p2}/{max_sf+1} lengths -> leaks {leak_p12} B (2 allocs)")
        print(f"  Combined stateful leaks:  {p1+p2}/{max_sf+1} ({100.0*(p1+p2)/(max_sf+1):.2f}%)")
        print(f"  Path 3 (!pors_octopus):   {fail_oct}/{trials} ({100.0*fail_oct/trials:.4f}%) -> leaks {leak_p3} B (4 allocs)")
        print(f"  Path 4 (WOTS+C throw):    reject prob {100.0*(1.0 - p_wots):.6f}% -> leaks {leak_p4} B (1 alloc)")


if __name__ == "__main__":
    main()
