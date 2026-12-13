#!/usr/bin/env python3
"""Clean-room verification of the Family B XOF bit-range overlap between
pors_msg_to_indices and parse_idx in shrincs-c (345b0a64), ledger_shrincs (197c36ef),
and shrincs-specification (85e77944).

Standard library only; no upstream or contributor code is compiled or executed.
"""

import hashlib
import math
import struct

N = 16
PORS_XOF = 0x0A


def extract_bits(buf: bytes, start_bit: int, count: int) -> int:
    res = 0
    for i in range(count):
        bit_idx = start_bit + i
        bit = (buf[bit_idx >> 3] >> (7 - (bit_idx & 7))) & 1
        res = (res << 1) | bit
    return res


def profile_consts(b: int, k: int, t: int, margin: int, hsl: int, d: int):
    c = 256 // b
    xof_offset_bits = ((((1 << b) * k + t - 1) // t + margin) * b + 16)
    xof_block_idx = (xof_offset_bits + 32 + 255) >> 8
    h_prime = hsl // d
    return c, xof_offset_bits, xof_block_idx, h_prime


def pors_msg_to_indices(digest32: bytes, pk_seed: bytes, b: int, k: int, t: int, c: int, xof_block_idx: int):
    adrs = bytearray(32)
    adrs[16:20] = struct.pack(">I", PORS_XOF)
    base = hashlib.sha256(pk_seed + b"\x00" * 48 + bytes(adrs) + digest32)

    xof_out = bytearray()
    indices = []
    used_sources = []  # (blk, i, bit_start, bit_end, candidate)
    blk = 0
    while True:
        h = base.copy()
        h.update(struct.pack(">I", blk))
        block = h.digest()
        if blk < xof_block_idx:
            xof_out.extend(block)
        for i in range(c):
            if len(indices) == k:
                break
            cand = extract_bits(block, i * b, b)
            bit_start = blk * 256 + i * b
            bit_end = bit_start + b - 1
            if cand < t and cand not in indices:
                indices.append(cand)
                used_sources.append((blk, i, bit_start, bit_end, cand))
        if blk >= xof_block_idx and len(indices) == k:
            return sorted(indices), bytes(xof_out), used_sources
        blk += 1


def parse_idx(xof_out: bytes, xof_offset_bits: int, hsl: int, d: int, h_prime: int):
    idx_full = extract_bits(xof_out, xof_offset_bits, hsl)
    idx = idx_full
    tree_idx, leaf_idx = [], []
    mask = (1 << h_prime) - 1
    for _ in range(d):
        leaf_idx.append(idx & mask)
        idx >>= h_prime
        tree_idx.append(idx)
    return idx_full, tree_idx, leaf_idx


def binom_cdf(n: int, k_max: int, p: float) -> float:
    return sum(math.comb(n, j) * (p ** j) * ((1.0 - p) ** (n - j)) for j in range(k_max + 1))


def main() -> None:
    pk_seed = bytes(range(0x21, 0x31))

    # 1. Exact bit-range analysis for SHRINCS-B / SHRINCS-L
    c_b, off_b, bidx_b, hp_b = profile_consts(24, 6, 9245141, 7, 24, 2)
    assert (c_b, off_b, bidx_b, hp_b) == (10, 448, 2, 12)
    cand18_start = 256 + 8 * 24
    cand18_end = cand18_start + 24 - 1
    ht_b_end = off_b + 24 - 1
    assert (cand18_start, cand18_end) == (448, 471) == (off_b, ht_b_end)
    p_b = 9245141 / (1 << 24)
    p_read_b = binom_cdf(18, 5, p_b)
    p_acc_b = p_read_b * p_b
    print("[PASS] SHRINCS-B / SHRINCS-L exact bit-range identity:")
    print(f"       blk=1, i=8 (19th candidate) = bits {cand18_start}..{cand18_end}")
    print(f"       parse_idx(xof, 448, 24)     = bits {off_b}..{ht_b_end}")
    print(f"       P(candidate #18 read)       = {p_read_b:.6f} (1 in {1/p_read_b:.2f})")
    print(f"       P(candidate #18 accepted)   = {p_acc_b:.6f} (1 in {1/p_acc_b:.2f})")

    # 2. Exact bit-range analysis for SHRINCS-B32
    c_32, off_32, bidx_32, hp_32 = profile_consts(17, 11, 109571, 10, 32, 4)
    assert (c_32, off_32, bidx_32, hp_32) == (15, 424, 2, 8)
    print("[PASS] SHRINCS-B32 unaligned 3-candidate overlap:")
    print(f"       parse_idx(xof, 424, 32)     = bits {off_32}..{off_32 + 31}")
    for i in (9, 10, 11):
        s = 256 + i * 17
        e = s + 16
        ov_s, ov_e = max(s, off_32), min(e, off_32 + 31)
        assert ov_s <= ov_e
        print(f"       blk=1, i={i:2d} (cand #{15+i})     = bits {s}..{e} (overlap: {ov_e - ov_s + 1} bits, {ov_s}..{ov_e})")

    # 3. Find first concrete digests in SHRINCS-B/L where candidate #18 is accepted and equals ht_idx
    first_hit = None
    hits_accept = 0
    trials = 50000
    for ctr in range(trials):
        digest32 = hashlib.sha256(b"famb-xof-overlap-" + struct.pack(">I", ctr)).digest()
        indices, xof_out, used = pors_msg_to_indices(digest32, pk_seed, 24, 6, 9245141, c_b, bidx_b)
        ht_idx, tree_idx, leaf_idx = parse_idx(xof_out, off_b, 24, 2, hp_b)
        for blk, i, bs, be, cand in used:
            if blk == 1 and i == 8:
                assert (bs, be) == (448, 471)
                assert cand == ht_idx
                assert ht_idx in indices
                hits_accept += 1
                if first_hit is None:
                    first_hit = (ctr, digest32.hex(), ht_idx, tree_idx, leaf_idx, indices)

    assert first_hit is not None
    ctr, d_hex, ht_idx, tree_idx, leaf_idx, indices = first_hit
    print(f"[PASS] Empirical rate over {trials} digests: {hits_accept}/{trials} = {hits_accept/trials:.4%} (expected {p_acc_b:.4%})")
    print(f"[PASS] Concrete SHRINCS-B/L collision (ctr={ctr}):")
    print(f"       digest32  = {d_hex}")
    print(f"       ht_idx    = {ht_idx} (tree_idx={tree_idx}, leaf_idx={leaf_idx})")
    print(f"       PORS idx  = {indices}  (ht_idx in indices: {ht_idx in indices})")


if __name__ == "__main__":
    main()
