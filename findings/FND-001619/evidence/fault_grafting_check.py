#!/usr/bin/env python3
"""Reproducible verification of single-fault bypass paths against R1's
double-computation countermeasure (SHRINCS.md L3357-3365) on the stateless
SLH-DSA hypertree, plus exact R1 WOTS-TW 2-signature grafting work table.

Runs cleanly with Python 3 stdlib only (no upstream code imported or executed).
"""

import hashlib
import math
import random
import struct

# ---- Part A: Scaled-height model of SHRINCS R1 slh_dsa_sign / hypertree_sign / slh_dsa_verify ----
# Uses exact SHRINCS R1 5-layer hypertree structure, ADRS layout, WOTS-TW (35 chains, w=16),
# and SHA-256 tweakable hashes; only tree heights (XMSS h'=2, FORS a=2, k=4) are scaled down
# so all 3 fault experiments complete in < 0.2 seconds.

D_LAYERS = 5
XMSS_H = 2
FORS_A = 2
FORS_K = 4
W = 16
WOTS_LEN1 = 32
WOTS_LEN2 = 3
WOTS_LEN = 35

SL_WOTS_TW_HASH = 0
SL_WOTS_TW_PK = 1
SL_XMSS_TREE = 2
SL_FORS_TREE = 3
SL_FORS_ROOTS = 4
SL_WOTS_TW_PRF = 5
SL_FORS_PRF = 6

def pack_adrs(h, idx, ty, w1=0, w2=0, w3=0):
    return struct.pack(">BQBIII", h, idx, ty, w1, w2, w3)

def th(pk_seed, adrs, m):
    return hashlib.sha256(pk_seed + b"\x00" * 48 + adrs + m).digest()[:16]

def wots_indexes(msg16):
    digits = []
    for b in msg16:
        digits.append(b >> 4)
        digits.append(b & 0xF)
    csum = WOTS_LEN1 * (W - 1) - sum(digits)
    c_digits = [(csum >> (4 * i)) & 0xF for i in range(WOTS_LEN2 - 1, -1, -1)]
    return digits + c_digits

def chain_iter(node, start, stop, pk_seed, layer, tree, kp, chain):
    for step in range(start, stop):
        node = th(pk_seed, pack_adrs(layer, tree, SL_WOTS_TW_HASH, kp, chain, step), node)
    return node

def wots_pk(sk_seed, pk_seed, layer, tree, kp):
    tips = []
    for i in range(WOTS_LEN):
        sk = th(pk_seed, pack_adrs(layer, tree, SL_WOTS_TW_PRF, kp, i, 0), sk_seed)
        tips.append(chain_iter(sk, 0, W - 1, pk_seed, layer, tree, kp, i))
    return th(pk_seed, pack_adrs(layer, tree, SL_WOTS_TW_PK, kp, 0, 0), b"".join(tips))

def wots_sign(msg16, sk_seed, pk_seed, layer, tree, kp, truncate_chain=None):
    idxs = wots_indexes(msg16)
    sig = []
    for i, stop in enumerate(idxs):
        if truncate_chain is not None and i == truncate_chain and stop > 0:
            stop -= 1  # single loop-truncation fault inside wots_tw_sign
        sk = th(pk_seed, pack_adrs(layer, tree, SL_WOTS_TW_PRF, kp, i, 0), sk_seed)
        sig.append(chain_iter(sk, 0, stop, pk_seed, layer, tree, kp, i))
    return b"".join(sig)

def wots_pk_from_sig(sig, msg16, pk_seed, layer, tree, kp):
    idxs = wots_indexes(msg16)
    tips = []
    for i, start in enumerate(idxs):
        node = sig[i * 16 : (i + 1) * 16]
        tips.append(chain_iter(node, start, W - 1, pk_seed, layer, tree, kp, i))
    return th(pk_seed, pack_adrs(layer, tree, SL_WOTS_TW_PK, kp, 0, 0), b"".join(tips))

def xmss_node(sk_seed, pk_seed, layer, tree, height, idx):
    if height == 0:
        return wots_pk(sk_seed, pk_seed, layer, tree, idx)
    l = xmss_node(sk_seed, pk_seed, layer, tree, height - 1, idx << 1)
    r = xmss_node(sk_seed, pk_seed, layer, tree, height - 1, (idx << 1) + 1)
    return th(pk_seed, pack_adrs(layer, tree, SL_XMSS_TREE, 0, height, idx), l + r)

def xmss_sign(msg16, sk_seed, pk_seed, layer, tree, kp, truncate_chain=None):
    wsig = wots_sign(msg16, sk_seed, pk_seed, layer, tree, kp, truncate_chain=truncate_chain)
    auth = [xmss_node(sk_seed, pk_seed, layer, tree, h, (kp >> h) ^ 1) for h in range(XMSS_H)]
    return wsig + b"".join(auth)

def xmss_pk_from_sig(kp, sig, msg16, pk_seed, layer, tree):
    wsig = sig[: WOTS_LEN * 16]
    auth = sig[WOTS_LEN * 16 :]
    node = wots_pk_from_sig(wsig, msg16, pk_seed, layer, tree, kp)
    for k in range(XMSS_H):
        sib = auth[k * 16 : (k + 1) * 16]
        adrs = pack_adrs(layer, tree, SL_XMSS_TREE, 0, k + 1, kp >> (k + 1))
        node = th(pk_seed, adrs, sib + node if ((kp >> k) & 1) else node + sib)
    return node

def fors_node(sk_seed, pk_seed, tree, kp, height, idx):
    if height == 0:
        sk = th(pk_seed, pack_adrs(0, tree, SL_FORS_PRF, kp, 0, idx), sk_seed)
        return th(pk_seed, pack_adrs(0, tree, SL_FORS_TREE, kp, 0, idx), sk)
    l = fors_node(sk_seed, pk_seed, tree, kp, height - 1, idx << 1)
    r = fors_node(sk_seed, pk_seed, tree, kp, height - 1, (idx << 1) + 1)
    return th(pk_seed, pack_adrs(0, tree, SL_FORS_TREE, kp, height, idx), l + r)

def fors_sign(idxs, sk_seed, pk_seed, tree, kp, fault_fors=False):
    parts = []
    for i, leaf in enumerate(idxs):
        tidx = i * (1 << FORS_A) + leaf
        pre = th(pk_seed, pack_adrs(0, tree, SL_FORS_PRF, kp, 0, tidx), sk_seed)
        if fault_fors and i == 0:
            # Single transient bit flip in FORS leaf preimage during fors_sign
            pre = bytes([pre[0] ^ 1]) + pre[1:]
        auth = [fors_node(sk_seed, pk_seed, tree, kp, h, (tidx >> h) ^ 1) for h in range(FORS_A)]
        parts.append(pre + b"".join(auth))
    return b"".join(parts)

def fors_pk_from_sig(sig, idxs, pk_seed, tree, kp):
    roots = []
    stride = 16 * (FORS_A + 1)
    for i, leaf in enumerate(idxs):
        chunk = sig[i * stride : (i + 1) * stride]
        tidx = i * (1 << FORS_A) + leaf
        node = th(pk_seed, pack_adrs(0, tree, SL_FORS_TREE, kp, 0, tidx), chunk[:16])
        for h in range(FORS_A):
            sib = chunk[16 * (h + 1) : 16 * (h + 2)]
            adrs = pack_adrs(0, tree, SL_FORS_TREE, kp, h + 1, tidx >> (h + 1))
            node = th(pk_seed, adrs, sib + node if ((tidx >> h) & 1) else node + sib)
        roots.append(node)
    return th(pk_seed, pack_adrs(0, tree, SL_FORS_ROOTS, kp, 0, 0), b"".join(roots))

def sign_with_r1_countermeasure(sk_seed, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx,
                                fault_mode="none", decoupled_root=False):
    """Implements SHRINCS.md L3362 literally: double-compute & compare every intermediate
    XMSS root (layers 0..3) against an independent xmss_node() recomputation, without
    checking fors_pubkey or running full slh_dsa_verify before release."""
    fsig = fors_sign(fors_idxs, sk_seed, pk_seed, tree_idx, leaf_idx,
                     fault_fors=(fault_mode == "fors"))
    msg = fors_pk_from_sig(fsig, fors_idxs, pk_seed, tree_idx, leaf_idx)

    ht_sigs = []
    signed_msgs = []
    t, l = tree_idx, leaf_idx
    all_root_checks_passed = True

    for j in range(D_LAYERS):
        # Path 2: single post-check bit flip in `msg` after layer 3 root check passed
        if fault_mode == "post_check_handoff_L3_to_L4" and j == 4:
            msg = bytes([msg[0] ^ 1]) + msg[1:]
        trunc = None
        if fault_mode == "wots_chain_trunc_L4" and j == 4:
            # Find first nonzero digit in wots_indexes(msg)
            trunc = next(i for i, v in enumerate(wots_indexes(msg)) if v > 0)

        signed_msgs.append((j, t, l, msg))
        lsig = xmss_sign(msg, sk_seed, pk_seed, j, t, l, truncate_chain=trunc)
        if decoupled_root:
            # bdk-dev stateless.rs style: root computed from leaves directly, not from lsig
            root1 = xmss_node(sk_seed, pk_seed, j, t, XMSS_H, 0)
        else:
            # impl/shrincs.py L1159 style: root recovered from lsig using the SAME `msg`
            root1 = xmss_pk_from_sig(l, lsig, msg, pk_seed, j, t)

        # R1 L3362 countermeasure: check intermediate XMSS roots (j in 0..3) against independent recomputation
        if j < D_LAYERS - 1:
            root2 = xmss_node(sk_seed, pk_seed, j, t, XMSS_H, 0)
            if root1 != root2:
                all_root_checks_passed = False
        else:
            # Even checking root1 == sl_root at layer 4:
            top_root_matches = (root1 == sl_root)

        msg = root1
        l = t % (1 << XMSS_H)
        t >>= XMSS_H
        ht_sigs.append(lsig)

    return fsig, ht_sigs, signed_msgs, all_root_checks_passed, top_root_matches

def verify_full(fsig, ht_sigs, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx):
    msg = fors_pk_from_sig(fsig, fors_idxs, pk_seed, tree_idx, leaf_idx)
    t, l = tree_idx, leaf_idx
    for j in range(D_LAYERS):
        msg = xmss_pk_from_sig(l, ht_sigs[j], msg, pk_seed, j, t)
        l = t % (1 << XMSS_H)
        t >>= XMSS_H
    return msg == sl_root

def run_fault_experiments():
    sk_seed = bytes(range(16))
    pk_seed = bytes(range(16, 32))
    sl_root = xmss_node(sk_seed, pk_seed, D_LAYERS - 1, 0, XMSS_H, 0)
    fors_idxs = [1, 2, 0, 3]
    tree_idx, leaf_idx = 5, 2

    # Honest baseline
    fs_h, ht_h, msgs_h, chk_h, top_h = sign_with_r1_countermeasure(
        sk_seed, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx, "none"
    )
    assert chk_h and top_h and verify_full(fs_h, ht_h, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx)
    print("Baseline honest sign: intermediate_checks=PASS, top_root=PASS, full_verify=True")

    # Path 1: single fault in fors_sign
    fs_1, ht_1, msgs_1, chk_1, top_1 = sign_with_r1_countermeasure(
        sk_seed, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx, "fors"
    )
    ver_1 = verify_full(fs_1, ht_1, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx)
    assert chk_1 and top_1 and ver_1
    assert msgs_1[0][3] != msgs_h[0][3]  # Layer-0 WOTS-TW signed two DIFFERENT fors_pubkey values!
    print(f"Path 1 (fors_sign fault): intermediate_checks={chk_1}, top_root={top_1}, full_verify={ver_1}, "
          f"layer0_wots_reuse={msgs_1[0][3] != msgs_h[0][3]}")

    # Path 2: single post-check fault on `message` handoff L3 -> L4 (impl/shrincs.py L1158-1159 dataflow)
    fs_2, ht_2, msgs_2, chk_2, top_2 = sign_with_r1_countermeasure(
        sk_seed, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx, "post_check_handoff_L3_to_L4"
    )
    ver_2 = verify_full(fs_2, ht_2, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx)
    assert chk_2 and top_2 and (not ver_2)
    assert msgs_2[4][3] != msgs_h[4][3]  # Layer-4 top WOTS-TW signed two DIFFERENT R_3 values!
    print(f"Path 2 (post-check handoff L3->L4): intermediate_checks={chk_2}, top_root={top_2}, full_verify={ver_2}, "
          f"layer4_wots_reuse={msgs_2[4][3] != msgs_h[4][3]}")

    # Path 3: single chain-truncation fault inside wots_tw_sign at L4 with decoupled root (bdk-dev style)
    fs_3, ht_3, msgs_3, chk_3, top_3 = sign_with_r1_countermeasure(
        sk_seed, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx, "wots_chain_trunc_L4", decoupled_root=True
    )
    ver_3 = verify_full(fs_3, ht_3, pk_seed, sl_root, fors_idxs, tree_idx, leaf_idx)
    assert chk_3 and top_3 and (not ver_3)
    assert ht_3[4] != ht_h[4]  # Layer-4 WOTS-TW signature leaks an earlier chain preimage!
    print(f"Path 3 (decoupled wots_tw_sign chain fault L4): intermediate_checks={chk_3}, top_root={top_3}, "
          f"full_verify={ver_3}, leaked_earlier_chain={ht_3[4] != ht_h[4]}")

# ---- Part B: Exact R1 WOTS-TW 2-signature grafting work (32 msg + 3 checksum chains) ----
def count_wots_tw_dominating(m):
    """Exact number of 16-byte messages M* in {0..15}^32 whose 35-digit WOTS-TW
    vector (msg_digits || checksum_digits) dominates m = (m_0..m_34)."""
    # DP over sum S of the 32 message digits (0..480)
    dp = [0] * (WOTS_LEN1 * (W - 1) + 1)
    dp[0] = 1
    for i in range(WOTS_LEN1):
        mi = m[i]
        nxt = [0] * len(dp)
        # Prefix sum over d in [mi..15]
        for s, cnt in enumerate(dp):
            if cnt:
                for d in range(mi, W):
                    nxt[s + d] += cnt
        dp = nxt
    total = 0
    for s, cnt in enumerate(dp):
        if cnt:
            csum = WOTS_LEN1 * (W - 1) - s
            c0 = (csum >> 8) & 0xF
            c1 = (csum >> 4) & 0xF
            c2 = csum & 0xF
            if c0 >= m[32] and c1 >= m[33] and c2 >= m[34]:
                total += cnt
    return total

def run_wots_tw_grafting_work():
    rng = random.Random(20261213)
    trials = 5000
    logW = []
    sum_N = 0
    for _ in range(trials):
        d1 = wots_indexes(rng.randbytes(16))
        d2 = wots_indexes(rng.randbytes(16))
        m = [min(a, b) for a, b in zip(d1, d2)]
        N = count_wots_tw_dominating(m)
        sum_N += N
        logW.append(128.0 - math.log2(N))
    logW.sort()
    med = 0.5 * (logW[trials // 2 - 1] + logW[trials // 2])
    mean = sum(logW) / trials
    p10, p90 = logW[int(0.10 * trials)], logW[int(0.90 * trials)]
    inv_mean = 128.0 - math.log2(sum_N / trials)
    print(f"\nR1 WOTS-TW (32+3 chains) 2-signature grafting work (5,000 random pairs):")
    print(f"  Med log2(W_graft) = {med:.2f}, Mean log2(W_graft) = {mean:.2f}, "
          f"P10..P90 = {p10:.2f}..{p90:.2f}, log2(2^128/E[N]) = {inv_mean:.2f}")
    print("\nTotal universal forgery work by compromised WOTS-TW layer (R1: d=5, h'=9):")
    for layer in range(5):
        addr_bits = 9 * (5 - layer)
        print(f"  Layer {layer} WOTS-TW compromised: graft ~2^{med:.1f} + hit subtree 2^{addr_bits} H_msg_sl "
              f"(~2^{max(med, addr_bits + 1):.1f} SHA-256 compressions)")

if __name__ == "__main__":
    run_fault_experiments()
    run_wots_tw_grafting_work()
