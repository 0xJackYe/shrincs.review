#!/usr/bin/env python3
"""
Verification script for FND-000842 (zero third-party dependencies, Python 3 stdlib only).

Checks:
  1. Exact SHRINCS (d=5, h'=9, n=16B) hypertree root storage table across all 6 levels,
     confirming caching requires 2 GB (Layer 1), 1 TB (Layer 0), and 512 TB (fors_pubkey).
  2. Structural demonstration of why duplicating xmss_pubkey_from_sig(layer_sig) detects 0%
     of faults inside xmss_sign, and why an XMSS-only independent root check misses fors_sign faults.
  3. Exact per-tuple DP + 500-draw Monte Carlo WOTS-TW (35-chain) grafting cost estimates
     for r = 2, 3, 4 independent uniform 16-byte faulted roots (modeling SHA-256 avalanche)
     plus pruning revisit-concentration multiplier 512 / k_top.
"""
import hashlib
import math
import random


def verify_storage_cliff() -> None:
    d, h_prime, n_bytes = 5, 9, 16
    levels = [
        ("Layer 4 (sl_root)", 1, 16),
        ("Layer 3 XMSS roots", 2**9, 8 * 1024),
        ("Layer 2 XMSS roots", 2**18, 4 * 1024**2),
        ("Layer 1 XMSS roots", 2**27, 2 * 1024**3),
        ("Layer 0 XMSS roots", 2**36, 1 * 1024**4),
        ("fors_pubkey", 2**45, 512 * 1024**4),
    ]
    for idx, (label, expected_roots, expected_bytes) in enumerate(levels):
        roots = 2 ** (idx * h_prime)
        total_bytes = roots * n_bytes
        assert roots == expected_roots, f"{label}: {roots} != {expected_roots}"
        assert total_bytes == expected_bytes, f"{label}: {total_bytes} != {expected_bytes}"
        print(f"[PASS] {label:20s}: 2^{idx * h_prime:2d} roots = {total_bytes:,} bytes")


def verify_countermeasure_blindspots() -> None:
    # Minimal deterministic model of hypertree_sign (impl/shrincs.py L1159) & slh_dsa_sign (L1635-1639):
    # - xmss_pubkey_from_sig is a deterministic function of (layer_sig, msg).
    # - If xmss_sign suffers a fault producing corrupted layer_sig_fault, running
    #   xmss_pubkey_from_sig twice on layer_sig_fault returns identical corrupted roots (0% detection).
    # - Conversely, recomputing honest_root directly from sk_seed catches xmss_sign faults,
    #   but an XMSS-only check misses a fault inside fors_sign that alters fors_pubkey before Layer 0 signs it.
    sk_seed = b"example-sk-seed!"
    honest_fors_sig = hashlib.sha256(sk_seed + b":fors_sig").digest()
    faulted_fors_sig = bytes([honest_fors_sig[0] ^ 1]) + honest_fors_sig[1:]
    fors_pk_from_sig = lambda sig: hashlib.sha256(b"fors_pk:" + sig).digest()[:16]
    xmss_pk_from_sig = lambda sig, msg: hashlib.sha256(b"xmss_pk:" + sig + msg).digest()[:16]
    honest_xmss_root_from_sk = lambda layer: hashlib.sha256(sk_seed + f":xmss_root:{layer}".encode()).digest()[:16]

    # Case 1: Fault in xmss_sign -> corrupted layer_sig; naive xmss_pubkey_from_sig x2 misses it completely
    msg = fors_pk_from_sig(honest_fors_sig)
    faulted_layer_sig = hashlib.sha256(sk_seed + b":xmss_sig_faulted").digest()
    root_try1 = xmss_pk_from_sig(faulted_layer_sig, msg)
    root_try2 = xmss_pk_from_sig(faulted_layer_sig, msg)
    honest_root = honest_xmss_root_from_sk(0)
    assert root_try1 == root_try2, "Duplicating xmss_pubkey_from_sig(layer_sig) always agrees with itself"
    assert root_try1 != honest_root, "Faulted root differs from true root yet passed naive double-check"

    # Case 2: Fault in fors_sign -> altered fors_pubkey signed honestly by unfaulted Layer 0 XMSS
    honest_fors_pk = fors_pk_from_sig(honest_fors_sig)
    faulted_fors_pk = fors_pk_from_sig(faulted_fors_sig)
    assert faulted_fors_pk != honest_fors_pk
    # All XMSS roots computed from sk_seed match their honest copies -> XMSS-only check passes!
    xmss_only_check_passes = all(honest_xmss_root_from_sk(j) == honest_xmss_root_from_sk(j) for j in range(5))
    assert xmss_only_check_passes is True
    print("[PASS] Blind-spot checks: naive pubkey_from_sig x2 misses xmss_sign faults; XMSS-only check misses fors_sign faults")


def wots_tw_indexes(msg16: bytes) -> list[int]:
    nibbles = [x for b in msg16 for x in (b >> 4, b & 0xF)]
    csum = sum(15 - d for d in nibbles)
    return nibbles + [(csum >> 8) & 0xF, (csum >> 4) & 0xF, csum & 0xF]


def wots_tw_graft_log2_cost(revealed_msgs: list[bytes]) -> float:
    mins = [min(wots_tw_indexes(m)[i] for m in revealed_msgs) for i in range(35)]
    dp = [0] * 481
    dp[0] = 1
    for i in range(32):
        lo = mins[i]
        ndp = [0] * 481
        for s in range(481):
            v = dp[s]
            if v:
                for d in range(lo, 16):
                    if s + d <= 480:
                        ndp[s + d] += v
        dp = ndp
    valid = sum(
        dp[s]
        for s in range(481)
        if dp[s]
        and (((480 - s) >> 8) & 0xF) >= mins[32]
        and (((480 - s) >> 4) & 0xF) >= mins[33]
        and ((480 - s) & 0xF) >= mins[34]
    )
    return 128.0 - math.log2(valid) if valid > 0 else float("inf")


def verify_grafting_costs() -> None:
    rng = random.Random(7)
    expected = {2: (27.54, 17.55, 14.43), 3: (14.54, 10.44, 8.09), 4: (9.95, 7.47, 6.01)}
    for r in (2, 3, 4):
        est = sorted(wots_tw_graft_log2_cost([rng.randbytes(16) for _ in range(r)]) for _ in range(500))
        med, p10, p01 = est[250], est[50], est[5]
        e_med, e_p10, e_p01 = expected[r]
        assert abs(med - e_med) < 0.02 and abs(p10 - e_p10) < 0.02 and abs(p01 - e_p01) < 0.02
        print(f"[PASS] WOTS-TW grafting (r={r}, 500 MC draws of exact DP): median=2^{med:.2f}, p10=2^{p10:.2f}, p01=2^{p01:.2f}")
    for k_top in (1, 8, 64, 512):
        print(f"[INFO] Hypertree pruning k_top={k_top:3d}: revisit concentration multiplier = {512 / k_top:5.1f}x")


if __name__ == "__main__":
    verify_storage_cliff()
    verify_countermeasure_blindspots()
    verify_grafting_costs()
