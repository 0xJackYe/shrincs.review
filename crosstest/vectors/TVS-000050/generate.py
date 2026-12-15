#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Clean-room MIT shrincs-vector/1 generator for TVS-000050 (TASK-038028).

Implements the normative R4 WOTS+C / H_grind / stateful FXMSS equations directly
from the SHRINCS.md specification using only Python's standard library, with zero
upstream code or vector rows copied. Deterministically mines and constructs 36
differential test vectors spanning:
  - Group A: Exact counter boundaries (0, 255, 256, 256-LE-swap, 65535 valid &
             65535 bad-sum 239/241, plus 4-byte-main counter=0 reverse split).
  - Group B: Non-minimal counter pairs (c1 < c2: counter-swap & valid-chains),
             dual-valid 4-byte/8-byte collision at identical counter, exact
             off-by-one bad-sum 239/241 at chains 0 and 31, and single-bit
             chain mutations at chains 0 and 31.
  - Group C: Tree-shape (UXMSS=0 vs BXMSS=1), tree_depth (0, 1, 64, 255),
             node_height (0, 191, 254, 255), and high/asymmetric leaf_index
             (0, 1, 2^32-1, 2^32, 0x0123456789abcdef, 2^64-1) ADRS sweep.
  - Group D: End-to-end stateful shrincs_verify vectors (public Verify API)
             covering counter 0, counter 256, non-minimal c2 valid & swap,
             bad-sum 239 at depth 255, and extra-chain length rejection
             (hypothetical chains 32..35).
"""
from __future__ import annotations

import hashlib
import json
import math
import struct
import sys
from pathlib import Path

N = 16
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CHAIN_MAX = 15
WOTS_C_CONSTANT_SUM = 240
FXMSS_HEIGHT = 255
FXMSS_INDEX_BITS = 64

SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_PRF = 21
SF_WOTS_C_GRIND = 22

# Precomputed nibble-sum table for a single byte (0..255) for fast mining.
_BYTE_NIBBLE_SUM = bytes((b >> 4) + (b & 0x0F) for b in range(256))


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def det_bytes(label: str, length: int) -> bytes:
    """Domain-separated deterministic bytes derived solely from a TVS-000050 label."""
    out = bytearray()
    ctr = 0
    while len(out) < length:
        out.extend(sha256(f"TVS-000050|{label}|{ctr}".encode("ascii")))
        ctr += 1
    return bytes(out[:length])


def pack_adrs(
    height: int,
    index: int,
    adrs_type: int,
    word1: int = 0,
    word2: int = 0,
    word3: int = 0,
) -> bytes:
    return struct.pack(">BQBIII", height, index, adrs_type, word1, word2, word3)


def thash(pk_seed: bytes, adrs22: bytes, msg: bytes) -> bytes:
    return sha256(pk_seed + (b"\x00" * 48) + adrs22 + msg)[:N]


def h_grind(
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    digest32: bytes,
    counter: int,
    pad_bytes: int = 8,
) -> bytes:
    adrs10 = struct.pack(">BQB", node_height, node_index, SF_WOTS_C_GRIND)
    preimage = (
        pk_seed
        + (b"\x00" * 48)
        + adrs10
        + digest32
        + (b"\x00" * pad_bytes)
        + struct.pack(">H", counter)
    )
    return sha256(preimage)[:N]


def to_nibbles(x16: bytes) -> list[int]:
    out: list[int] = []
    for b in x16:
        out.append(b >> 4)
        out.append(b & 0x0F)
    return out


def nibble_sum(x16: bytes) -> int:
    s = 0
    for b in x16:
        s += _BYTE_NIBBLE_SUM[b]
    return s


def wots_c_map_digest(
    pk_seed: bytes,
    digest32: bytes,
    node_height: int,
    node_index: int,
    counter: int,
    pad_bytes: int = 8,
) -> list[int] | None:
    h = h_grind(pk_seed, node_height, node_index, digest32, counter, pad_bytes)
    if nibble_sum(h) != WOTS_C_CONSTANT_SUM:
        return None
    return to_nibbles(h)


def wots_c_grind(
    pk_seed: bytes,
    digest32: bytes,
    node_height: int,
    node_index: int,
    pad_bytes: int = 8,
) -> tuple[int, list[int]] | None:
    base = hashlib.sha256(
        pk_seed
        + (b"\x00" * 48)
        + struct.pack(">BQB", node_height, node_index, SF_WOTS_C_GRIND)
        + digest32
        + (b"\x00" * pad_bytes)
    )
    for c in range(65536):
        st = base.copy()
        st.update(struct.pack(">H", c))
        d = st.digest()[:N]
        if nibble_sum(d) == WOTS_C_CONSTANT_SUM:
            return c, to_nibbles(d)
    return None


def wots_c_prf(
    pk_seed: bytes,
    sk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_shape: int,
    tree_depth: int,
    chain_index: int,
) -> bytes:
    word1 = (tree_shape << 24) | (tree_depth << 16)
    adrs = pack_adrs(node_height, node_index, SF_WOTS_C_PRF, word1, chain_index, 0)
    return thash(pk_seed, adrs, sk_seed)


def wots_c_chain_iter(
    node: bytes,
    start: int,
    stop: int,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    chain_index: int,
) -> bytes:
    cur = node
    for j in range(start, stop):
        adrs = pack_adrs(node_height, node_index, SF_WOTS_C_HASH, 0, chain_index, j)
        cur = thash(pk_seed, adrs, cur)
    return cur


def wots_c_pubkey_gen(
    sk_seed: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_shape: int,
    tree_depth: int,
) -> bytes:
    tips = bytearray()
    for i in range(WOTS_C_CHAIN_COUNT):
        sk = wots_c_prf(pk_seed, sk_seed, node_height, node_index, tree_shape, tree_depth, i)
        tips.extend(
            wots_c_chain_iter(sk, 0, WOTS_C_CHAIN_MAX, pk_seed, node_height, node_index, i)
        )
    return thash(pk_seed, pack_adrs(node_height, node_index, SF_WOTS_C_PK), bytes(tips))


def wots_c_sign_with_counter(
    sk_seed: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_shape: int,
    tree_depth: int,
    counter: int,
    indexes: list[int],
) -> bytes:
    chains = bytearray(struct.pack(">H", counter))
    for i in range(WOTS_C_CHAIN_COUNT):
        sk = wots_c_prf(pk_seed, sk_seed, node_height, node_index, tree_shape, tree_depth, i)
        chains.extend(
            wots_c_chain_iter(sk, 0, indexes[i], pk_seed, node_height, node_index, i)
        )
    return bytes(chains)


def wots_c_sign(
    digest32: bytes,
    sk_seed: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    tree_shape: int,
    tree_depth: int,
    pad_bytes: int = 8,
) -> tuple[int, bytes]:
    res = wots_c_grind(pk_seed, digest32, node_height, node_index, pad_bytes)
    assert res is not None
    c, idxs = res
    return c, wots_c_sign_with_counter(
        sk_seed, pk_seed, node_height, node_index, tree_shape, tree_depth, c, idxs
    )


def wots_c_pubkey_from_sig(
    sig: bytes,
    digest32: bytes,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    pad_bytes: int = 8,
) -> bytes | None:
    counter = struct.unpack(">H", sig[:2])[0]
    idxs = wots_c_map_digest(pk_seed, digest32, node_height, node_index, counter, pad_bytes)
    if idxs is None:
        return None
    tips = bytearray()
    for i in range(WOTS_C_CHAIN_COUNT):
        chunk = sig[2 + i * N : 2 + (i + 1) * N]
        tips.extend(
            wots_c_chain_iter(chunk, idxs[i], WOTS_C_CHAIN_MAX, pk_seed, node_height, node_index, i)
        )
    return thash(pk_seed, pack_adrs(node_height, node_index, SF_WOTS_C_PK), bytes(tips))


def h_msg_sf(
    R: bytes,
    pk_seed: bytes,
    sf_root: bytes,
    leaf_height: int,
    leaf_index: int,
    ctx: bytes,
    sl_root: bytes,
    message: bytes,
) -> bytes:
    leaf = struct.pack(">BQ", leaf_height, leaf_index)
    inner = sha256(
        R + pk_seed + sf_root + leaf + b"\x00" + bytes([len(ctx)]) + ctx + sl_root + message
    )
    return sha256(R + pk_seed + inner + leaf)


def fxmss_climb(
    pk_seed: bytes,
    leaf_pk: bytes,
    leaf_height: int,
    leaf_index: int,
    auth_nodes: list[bytes],
) -> bytes:
    node = leaf_pk
    for level, sib in enumerate(auth_nodes):
        anc = leaf_index >> level
        parent_adrs = pack_adrs(leaf_height + level + 1, anc >> 1, SF_FXMSS_TREE)
        pair = (sib + node) if (anc & 1) else (node + sib)
        node = thash(pk_seed, parent_adrs, pair)
    return node


def encode_stateful_sig(
    leaf_height: int, R: bytes, leaf_index: int, wots_sig: bytes, auth_nodes: list[bytes]
) -> bytes:
    leaf_depth = FXMSS_HEIGHT - leaf_height
    idx_size = (min(leaf_depth, FXMSS_INDEX_BITS) + 7) // 8
    return (
        bytes([leaf_height])
        + R
        + leaf_index.to_bytes(idx_size, "big")
        + wots_sig
        + b"".join(auth_nodes)
    )


def mine_digest_for_min_counter(
    tag: str,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    target_min_counter: int,
    pad_bytes: int = 8,
) -> bytes:
    """Deterministically mine a 32-byte digest whose minimal valid counter == target_min_counter."""
    prefix = (
        pk_seed
        + (b"\x00" * 48)
        + struct.pack(">BQB", node_height, node_index, SF_WOTS_C_GRIND)
    )
    pad = b"\x00" * pad_bytes
    seeded = hashlib.sha256(prefix)
    nonce = 0
    while True:
        digest = sha256(f"TVS-000050|mine|{tag}|{nonce}".encode("ascii"))
        nonce += 1
        base = seeded.copy()
        base.update(digest)
        base.update(pad)
        # First fast-check target_min_counter itself (rejects ~98.5% in 1 hash!)
        st = base.copy()
        st.update(struct.pack(">H", target_min_counter))
        if nibble_sum(st.digest()[:N]) != WOTS_C_CONSTANT_SUM:
            continue
        # Now confirm no smaller counter < target_min_counter hits 240.
        smaller_hit = False
        for c in range(target_min_counter):
            st2 = base.copy()
            st2.update(struct.pack(">H", c))
            if nibble_sum(st2.digest()[:N]) == WOTS_C_CONSTANT_SUM:
                smaller_hit = True
                break
        if not smaller_hit:
            return digest


def mine_digest_for_counter_sum(
    tag: str,
    pk_seed: bytes,
    node_height: int,
    node_index: int,
    counter: int,
    target_sum: int,
    pad_bytes: int = 8,
    nibble_cond: tuple[int, int] | None = None,
) -> bytes:
    """Mine a 32-byte digest whose H_grind at `counter` has exact `target_sum` (and optional nibble constraint)."""
    prefix = (
        pk_seed
        + (b"\x00" * 48)
        + struct.pack(">BQB", node_height, node_index, SF_WOTS_C_GRIND)
    )
    tail = (b"\x00" * pad_bytes) + struct.pack(">H", counter)
    seeded = hashlib.sha256(prefix)
    nonce = 0
    while True:
        digest = sha256(f"TVS-000050|sum|{tag}|{nonce}".encode("ascii"))
        nonce += 1
        st = seeded.copy()
        st.update(digest)
        st.update(tail)
        h = st.digest()[:N]
        if nibble_sum(h) != target_sum:
            continue
        if nibble_cond is not None:
            idx, val = nibble_cond
            nib = (h[idx // 2] >> 4) if (idx % 2 == 0) else (h[idx // 2] & 0x0F)
            if nib != val:
                continue
        return digest


def mine_dual_valid_4b_8b(
    tag: str, pk_seed: bytes, node_height: int, node_index: int, counter: int = 0
) -> bytes:
    """Mine a 32-byte digest where the SAME `counter` hits sum=240 under BOTH 4-byte and 8-byte H_grind."""
    prefix = (
        pk_seed
        + (b"\x00" * 48)
        + struct.pack(">BQB", node_height, node_index, SF_WOTS_C_GRIND)
    )
    seeded = hashlib.sha256(prefix)
    tail8 = (b"\x00" * 8) + struct.pack(">H", counter)
    tail4 = (b"\x00" * 4) + struct.pack(">H", counter)
    nonce = 0
    while True:
        digest = sha256(f"TVS-000050|dual|{tag}|{nonce}".encode("ascii"))
        nonce += 1
        st8 = seeded.copy()
        st8.update(digest)
        st8.update(tail8)
        h8 = st8.digest()[:N]
        if nibble_sum(h8) != WOTS_C_CONSTANT_SUM:
            continue
        st4 = seeded.copy()
        st4.update(digest)
        st4.update(tail4)
        h4 = st4.digest()[:N]
        if nibble_sum(h4) == WOTS_C_CONSTANT_SUM and h8 != h4:
            return digest


def find_two_valid_counters(
    pk_seed: bytes, digest32: bytes, node_height: int, node_index: int, pad_bytes: int = 8
) -> tuple[tuple[int, list[int]], tuple[int, list[int]]]:
    found: list[tuple[int, list[int]]] = []
    for c in range(65536):
        idxs = wots_c_map_digest(pk_seed, digest32, node_height, node_index, c, pad_bytes)
        if idxs is not None:
            found.append((c, idxs))
            if len(found) == 2:
                return found[0], found[1]
    raise RuntimeError("did not find 2 valid counters")


def exact_sum240_probability() -> dict[str, object]:
    """Exact discrete distribution of sum of 32 uniform base-16 digits via polynomial convolution."""
    dp = [0] * (WOTS_C_CHAIN_COUNT * WOTS_C_CHAIN_MAX + 1)
    dp[0] = 1
    for _ in range(WOTS_C_CHAIN_COUNT):
        nxt = [0] * len(dp)
        for s, cnt in enumerate(dp):
            if cnt:
                for d in range(16):
                    nxt[s + d] += cnt
        dp = nxt
    num = dp[WOTS_C_CONSTANT_SUM]
    den = 16**WOTS_C_CHAIN_COUNT
    p = num / den
    # log10((1 - p)^65535 * p) and log10((1 - p)^65536)
    log10_min65535 = 65535 * math.log10(1.0 - p) + math.log10(p)
    log10_exhaust = 65536 * math.log10(1.0 - p)
    return {
        "numerator": str(num),
        "denominator": f"16^32 = {den}",
        "p_sum_240": round(p, 12),
        "expected_trials_per_hit": round(1.0 / p, 6),
        "log10_prob_minimal_counter_65535": round(log10_min65535, 3),
        "log10_prob_grind_exhaustion": round(log10_exhaust, 3),
    }


def make_wots_roundtrip_row(
    vec_id: str,
    category: str,
    reason: str,
    sk_seed: bytes,
    pk_seed: bytes,
    digest32: bytes,
    node_height: int,
    node_index: int,
    tree_shape: int,
    tree_depth: int,
) -> dict[str, object]:
    pk = wots_c_pubkey_gen(sk_seed, pk_seed, node_height, node_index, tree_shape, tree_depth)
    c8, sig8 = wots_c_sign(
        digest32, sk_seed, pk_seed, node_height, node_index, tree_shape, tree_depth, pad_bytes=8
    )
    rec8 = wots_c_pubkey_from_sig(sig8, digest32, pk_seed, node_height, node_index, pad_bytes=8)
    assert rec8 == pk

    c4, sig4 = wots_c_sign(
        digest32, sk_seed, pk_seed, node_height, node_index, tree_shape, tree_depth, pad_bytes=4
    )
    rec4_on_sig8 = wots_c_pubkey_from_sig(
        sig8, digest32, pk_seed, node_height, node_index, pad_bytes=4
    )
    h8 = h_grind(pk_seed, node_height, node_index, digest32, c8, pad_bytes=8)
    h4_at_c8 = h_grind(pk_seed, node_height, node_index, digest32, c8, pad_bytes=4)
    return {
        "format": "shrincs-vector/1",
        "id": f"TVS-000050/{vec_id}",
        "category": category,
        "op": "wots_c_roundtrip",
        "input": {
            "sk_seed": sk_seed.hex(),
            "pk_seed": pk_seed.hex(),
            "message_digest": digest32.hex(),
            "node_height": node_height,
            "node_index": node_index,
            "tree_balanced": bool(tree_shape),
            "tree_shape": tree_shape,
            "tree_depth": tree_depth,
        },
        "expected": {
            "wots_pk": pk.hex(),
            "counter_8byte": c8,
            "h_grind_8byte": h8.hex(),
            "digit_sum_8byte": nibble_sum(h8),
            "signature_8byte": sig8.hex(),
            "recover_8byte_ok": True,
            "recovered_pk_8byte": pk.hex(),
            "legacy_4byte_counter": c4,
            "legacy_4byte_signature": sig4.hex(),
            "legacy_4byte_h_grind_at_c8": h4_at_c8.hex(),
            "legacy_4byte_sum_at_c8": nibble_sum(h4_at_c8),
            "legacy_4byte_recover_sig8_ok": rec4_on_sig8 is not None,
            "legacy_4byte_recovered_pk_on_sig8": rec4_on_sig8.hex() if rec4_on_sig8 else None,
        },
        "reason": reason,
    }


def make_wots_recover_row(
    vec_id: str,
    category: str,
    reason: str,
    pk_seed: bytes,
    digest32: bytes,
    sig: bytes,
    node_height: int,
    node_index: int,
    expected_true_pk: bytes,
    sk_seed: bytes | None = None,
    tree_shape: int | None = None,
    tree_depth: int | None = None,
) -> dict[str, object]:
    ctr = struct.unpack(">H", sig[:2])[0]
    h8 = h_grind(pk_seed, node_height, node_index, digest32, ctr, pad_bytes=8)
    rec8 = wots_c_pubkey_from_sig(sig, digest32, pk_seed, node_height, node_index, pad_bytes=8)
    h4 = h_grind(pk_seed, node_height, node_index, digest32, ctr, pad_bytes=4)
    rec4 = wots_c_pubkey_from_sig(sig, digest32, pk_seed, node_height, node_index, pad_bytes=4)
    inp: dict[str, object] = {
        "pk_seed": pk_seed.hex(),
        "message_digest": digest32.hex(),
        "signature": sig.hex(),
        "counter": ctr,
        "node_height": node_height,
        "node_index": node_index,
    }
    if sk_seed is not None:
        inp["sk_seed"] = sk_seed.hex()
    if tree_shape is not None:
        inp["tree_balanced"] = bool(tree_shape)
        inp["tree_shape"] = tree_shape
    if tree_depth is not None:
        inp["tree_depth"] = tree_depth
    return {
        "format": "shrincs-vector/1",
        "id": f"TVS-000050/{vec_id}",
        "category": category,
        "op": "wots_c_pubkey_from_sig",
        "input": inp,
        "expected": {
            "true_wots_pk": expected_true_pk.hex(),
            "h_grind_8byte": h8.hex(),
            "digit_sum_8byte": nibble_sum(h8),
            "recover_8byte_ok": rec8 is not None,
            "recovered_pk_8byte": rec8.hex() if rec8 else None,
            "matches_true_pk_8byte": (rec8 == expected_true_pk),
            "legacy_4byte_h_grind": h4.hex(),
            "legacy_4byte_sum": nibble_sum(h4),
            "legacy_4byte_recover_ok": rec4 is not None,
            "legacy_4byte_recovered_pk": rec4.hex() if rec4 else None,
            "legacy_4byte_matches_true_pk": (rec4 == expected_true_pk),
        },
        "reason": reason,
    }


def build_vectors() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []

    # ------------------------------------------------------------------
    # Group A: Exact Counter Boundary Hits (0, 255, 256, 65535, 4B-main)
    # ------------------------------------------------------------------
    for label, target_ctr, nh, ni, shape, depth in [
        ("counter-min-0", 0, 254, 0, 0, 1),
        ("counter-min-255", 255, 254, 1, 1, 1),
        ("counter-min-256", 256, 191, 0x0123456789ABCDEF, 0, 64),
    ]:
        sk = det_bytes(f"{label}-sk", 16)
        pk = det_bytes(f"{label}-pk", 16)
        dig = mine_digest_for_min_counter(label, pk, nh, ni, target_ctr, pad_bytes=8)
        row = make_wots_roundtrip_row(
            label,
            "counter-boundary",
            f"Mined deterministic input whose minimal 8-byte H_grind counter is exact {target_ctr} (0x{target_ctr:04x}).",
            sk,
            pk,
            dig,
            nh,
            ni,
            shape,
            depth,
        )
        assert row["expected"]["counter_8byte"] == target_ctr
        rows.append(row)

    # A4: Little-endian counter swap of counter-min-256 (0x0100 -> 0x0001)
    r256 = rows[-1]
    sig256 = bytes.fromhex(r256["expected"]["signature_8byte"])
    sig256_le = bytes([sig256[1], sig256[0]]) + sig256[2:]
    assert struct.unpack(">H", sig256_le[:2])[0] == 1
    rows.append(
        make_wots_recover_row(
            "counter-min-256-le-swap",
            "counter-boundary",
            "Byte-swapped counter 0x0100 -> 0x0001 on counter-min-256; since 256 is minimal, counter 1 cannot sum to 240 under 8-byte H_grind, rejecting little-endian counter parsing.",
            bytes.fromhex(r256["input"]["pk_seed"]),
            bytes.fromhex(r256["input"]["message_digest"]),
            sig256_le,
            r256["input"]["node_height"],
            r256["input"]["node_index"],
            bytes.fromhex(r256["expected"]["wots_pk"]),
        )
    )

    # A5: counter = 65535 (0xffff) valid WOTS+C signature (max legal uint16 counter)
    sk_max = det_bytes("counter-65535-valid-sk", 16)
    pk_max = det_bytes("counter-65535-valid-pk", 16)
    nh_max, ni_max, shape_max, depth_max = 191, (1 << 32), 1, 64
    dig_max = mine_digest_for_counter_sum(
        "counter-65535-valid", pk_max, nh_max, ni_max, 65535, 240, pad_bytes=8
    )
    idxs_65535 = wots_c_map_digest(pk_max, dig_max, nh_max, ni_max, 65535, pad_bytes=8)
    assert idxs_65535 is not None
    true_pk_max = wots_c_pubkey_gen(sk_max, pk_max, nh_max, ni_max, shape_max, depth_max)
    sig_65535 = wots_c_sign_with_counter(
        sk_max, pk_max, nh_max, ni_max, shape_max, depth_max, 65535, idxs_65535
    )
    rows.append(
        make_wots_recover_row(
            "counter-max-65535-valid",
            "counter-boundary",
            "Maximum legal uint16 counter 65535 (0xffff) yielding exact 8-byte H_grind sum 240 with valid chains; tests 0xffff boundary without overflow or sign-extension across all 4 lanes.",
            pk_max,
            dig_max,
            sig_65535,
            nh_max,
            ni_max,
            true_pk_max,
            sk_seed=sk_max,
            tree_shape=shape_max,
            tree_depth=depth_max,
        )
    )

    # A6 & A7: counter = 65535 (0xffff) off-by-one bad sums (239 and 241)
    for bad_sum in (239, 241):
        pk_b = det_bytes(f"counter-65535-sum{bad_sum}-pk", 16)
        sk_b = det_bytes(f"counter-65535-sum{bad_sum}-sk", 16)
        nh_b, ni_b = 0, (1 << 64) - 1
        dig_b = mine_digest_for_counter_sum(
            f"counter-65535-sum{bad_sum}", pk_b, nh_b, ni_b, 65535, bad_sum, pad_bytes=8
        )
        true_pk_b = wots_c_pubkey_gen(sk_b, pk_b, nh_b, ni_b, 0, 255)
        fake_sig = struct.pack(">H", 65535) + det_bytes(f"counter-65535-sum{bad_sum}-chains", 512)
        row = make_wots_recover_row(
            f"counter-max-65535-badsum-{bad_sum}",
            "counter-boundary",
            f"Negative boundary at counter 65535 (0xffff): 8-byte H_grind digit sum is exact {bad_sum} (off by 1 from 240); all 8-byte lanes must reject.",
            pk_b,
            dig_b,
            fake_sig,
            nh_b,
            ni_b,
            true_pk_b,
        )
        assert row["expected"]["digit_sum_8byte"] == bad_sum
        assert row["expected"]["recover_8byte_ok"] is False
        rows.append(row)

    # A8: Reverse 4-byte-main split: minimal counter = 0 under 4-byte H_grind, rejected by 8-byte lanes
    sk_4b = det_bytes("main4b-min0-sk", 16)
    pk_4b = det_bytes("main4b-min0-pk", 16)
    nh_4b, ni_4b, shape_4b, depth_4b = 254, 0, 0, 1
    nonce_4b = 0
    while True:
        dig_4b = mine_digest_for_min_counter(
            f"main4b-min0-{nonce_4b}", pk_4b, nh_4b, ni_4b, 0, pad_bytes=4
        )
        if wots_c_map_digest(pk_4b, dig_4b, nh_4b, ni_4b, 0, pad_bytes=8) is None:
            break
        nonce_4b += 1
    true_pk_4b = wots_c_pubkey_gen(sk_4b, pk_4b, nh_4b, ni_4b, shape_4b, depth_4b)
    c4_0, sig_4b = wots_c_sign(dig_4b, sk_4b, pk_4b, nh_4b, ni_4b, shape_4b, depth_4b, pad_bytes=4)
    assert c4_0 == 0
    row_4b = make_wots_recover_row(
        "counter-main4b-min-0-rejected-by-8b",
        "counter-boundary",
        "Reverse 4-byte vs 8-byte split: signed by legacy 4-byte H_grind (libshrincs main) at counter 0; libshrincs main accepts and recovers true pk, whereas all three 8-byte lanes reject.",
        pk_4b,
        dig_4b,
        sig_4b,
        nh_4b,
        ni_4b,
        true_pk_4b,
        sk_seed=sk_4b,
        tree_shape=shape_4b,
        tree_depth=depth_4b,
    )
    assert row_4b["expected"]["recover_8byte_ok"] is False
    assert row_4b["expected"]["legacy_4byte_matches_true_pk"] is True
    rows.append(row_4b)

    # ------------------------------------------------------------------
    # Group B: Non-minimal counters, dual-valid 4B/8B, bad-sum 239/241,
    #          chain-0 & chain-31 boundary mutations
    # ------------------------------------------------------------------
    sk_nm = det_bytes("nonminimal-sk", 16)
    pk_nm = det_bytes("nonminimal-pk", 16)
    nh_nm, ni_nm, shape_nm, depth_nm = 191, 0x00000000FFFFFFFF, 1, 64
    dig_nm = det_bytes("nonminimal-digest", 32)
    (c1, idxs1), (c2, idxs2) = find_two_valid_counters(pk_nm, dig_nm, nh_nm, ni_nm, pad_bytes=8)
    assert c1 < c2 and idxs1 != idxs2
    true_pk_nm = wots_c_pubkey_gen(sk_nm, pk_nm, nh_nm, ni_nm, shape_nm, depth_nm)
    sig_c1 = wots_c_sign_with_counter(sk_nm, pk_nm, nh_nm, ni_nm, shape_nm, depth_nm, c1, idxs1)
    sig_c2_swap = struct.pack(">H", c2) + sig_c1[2:]
    sig_c2_valid = wots_c_sign_with_counter(
        sk_nm, pk_nm, nh_nm, ni_nm, shape_nm, depth_nm, c2, idxs2
    )

    rows.append(
        make_wots_roundtrip_row(
            "nonminimal-c1-base",
            "non-minimal-counter",
            f"Base vector with two valid 8-byte H_grind counters c1={c1} < c2={c2}; sign emits minimal c1={c1} and recovers true pk.",
            sk_nm,
            pk_nm,
            dig_nm,
            nh_nm,
            ni_nm,
            shape_nm,
            depth_nm,
        )
    )
    r_swap = make_wots_recover_row(
        "nonminimal-c2-counter-swap",
        "non-minimal-counter",
        f"Counter-only swap on nonminimal-c1-base (c1={c1} -> non-minimal valid c2={c2}, c1 chains unchanged): all 8-byte lanes accept the sum-240 counter and recover an identical WRONG pk != true_pk.",
        pk_nm,
        dig_nm,
        sig_c2_swap,
        nh_nm,
        ni_nm,
        true_pk_nm,
    )
    assert r_swap["expected"]["recover_8byte_ok"] is True
    assert r_swap["expected"]["matches_true_pk_8byte"] is False
    rows.append(r_swap)

    r_c2val = make_wots_recover_row(
        "nonminimal-c2-valid-chains",
        "non-minimal-counter",
        f"Re-signed with non-minimal valid counter c2={c2} (> c1={c1}) and c2's true chains: proves NO lane enforces counter minimality during verification — all 8-byte lanes recover exact true_pk.",
        pk_nm,
        dig_nm,
        sig_c2_valid,
        nh_nm,
        ni_nm,
        true_pk_nm,
    )
    assert r_c2val["expected"]["recover_8byte_ok"] is True
    assert r_c2val["expected"]["matches_true_pk_8byte"] is True
    rows.append(r_c2val)

    # B4: Dual-valid collision: same counter c=0 hits sum=240 under BOTH 4-byte and 8-byte H_grind!
    sk_dv = det_bytes("dual-valid-sk", 16)
    pk_dv = det_bytes("dual-valid-pk", 16)
    nh_dv, ni_dv, shape_dv, depth_dv = 191, 42, 0, 64
    dig_dv = mine_dual_valid_4b_8b("c0", pk_dv, nh_dv, ni_dv, counter=0)
    true_pk_dv = wots_c_pubkey_gen(sk_dv, pk_dv, nh_dv, ni_dv, shape_dv, depth_dv)
    idxs_dv8 = wots_c_map_digest(pk_dv, dig_dv, nh_dv, ni_dv, 0, pad_bytes=8)
    assert idxs_dv8 is not None
    sig_dv8 = wots_c_sign_with_counter(sk_dv, pk_dv, nh_dv, ni_dv, shape_dv, depth_dv, 0, idxs_dv8)
    r_dv = make_wots_recover_row(
        "dual-valid-4b-8b-same-counter-0",
        "dual-valid-hgrind",
        "Mined dual-valid collision where counter=0 yields digit sum 240 under BOTH 8-byte and 4-byte H_grind with distinct nibble vectors: 8-byte lanes recover true_pk, while libshrincs main returns SHRINCS_OK with a silently corrupted pk != true_pk.",
        pk_dv,
        dig_dv,
        sig_dv8,
        nh_dv,
        ni_dv,
        true_pk_dv,
        sk_seed=sk_dv,
        tree_shape=shape_dv,
        tree_depth=depth_dv,
    )
    assert r_dv["expected"]["matches_true_pk_8byte"] is True
    assert r_dv["expected"]["legacy_4byte_recover_ok"] is True
    assert r_dv["expected"]["legacy_4byte_matches_true_pk"] is False
    rows.append(r_dv)

    # B5..B8: Exact off-by-one bad sums 239 and 241 isolating chain 0 and chain 31
    for vid, bsum, chain_idx, nib_val, desc in [
        (
            "badsum-239-chain0-zero",
            239,
            0,
            0,
            "Negative V-neg: exact H_grind digit sum 239 (off-by-one below 240) with chain 0 nibble=0; all 8-byte lanes must reject.",
        ),
        (
            "badsum-241-chain0-max",
            241,
            0,
            15,
            "Negative V-neg: exact H_grind digit sum 241 (off-by-one above 240) with chain 0 nibble=15; all 8-byte lanes must reject.",
        ),
        (
            "badsum-239-chain31-zero",
            239,
            31,
            0,
            "Negative V-neg: exact H_grind digit sum 239 with last chain (chain 31) nibble=0; catches off-by-one loops omitting chain 31.",
        ),
        (
            "badsum-241-chain31-max",
            241,
            31,
            15,
            "Negative V-neg: exact H_grind digit sum 241 with last chain (chain 31) nibble=15; catches off-by-one loops omitting chain 31.",
        ),
    ]:
        pk_s = det_bytes(f"{vid}-pk", 16)
        sk_s = det_bytes(f"{vid}-sk", 16)
        nh_s, ni_s = 191, 7
        dig_s = mine_digest_for_counter_sum(
            vid, pk_s, nh_s, ni_s, 0, bsum, pad_bytes=8, nibble_cond=(chain_idx, nib_val)
        )
        true_pk_s = wots_c_pubkey_gen(sk_s, pk_s, nh_s, ni_s, 0, 64)
        fake_sig = struct.pack(">H", 0) + det_bytes(f"{vid}-chains", 512)
        row_s = make_wots_recover_row(vid, "bad-sum", desc, pk_s, dig_s, fake_sig, nh_s, ni_s, true_pk_s)
        assert row_s["expected"]["digit_sum_8byte"] == bsum
        assert row_s["expected"]["recover_8byte_ok"] is False
        rows.append(row_s)

    # B9 & B10: Single-bit flip in chain 0 (byte 2) and chain 31 (byte 513)
    for vid, byte_offset, desc in [
        (
            "chain0-bitflip-recovers-wrong-pk",
            2,
            "Valid sum-240 signature with 1-bit flip in chain 0 (signature byte 2): all 8-byte lanes accept sum gate and recover bit-identical wrong pk != true_pk.",
        ),
        (
            "chain31-bitflip-recovers-wrong-pk",
            513,
            "Valid sum-240 signature with 1-bit flip in final chain 31 (signature byte 513): all 8-byte lanes accept sum gate and recover bit-identical wrong pk != true_pk.",
        ),
    ]:
        mut = bytearray(sig_c1)
        mut[byte_offset] ^= 0x01
        r_m = make_wots_recover_row(
            vid, "chain-mutation", desc, pk_nm, dig_nm, bytes(mut), nh_nm, ni_nm, true_pk_nm
        )
        assert r_m["expected"]["recover_8byte_ok"] is True
        assert r_m["expected"]["matches_true_pk_8byte"] is False
        rows.append(r_m)

    # ------------------------------------------------------------------
    # Group C: Tree-shape, tree_depth & high leaf_index ADRS matrix (12)
    # ------------------------------------------------------------------
    shared_sk_d0 = det_bytes("coord-d0-shared-sk", 16)
    shared_pk_d0 = det_bytes("coord-d0-shared-pk", 16)
    shared_dig_d0 = det_bytes("coord-d0-shared-dig", 32)
    coord_specs = [
        ("coord-uxmss-d0-h255-i0", 0, 0, 255, 0, True),
        ("coord-bxmss-d0-h255-i0", 1, 0, 255, 0, True),
        ("coord-uxmss-d1-h254-i0", 0, 1, 254, 0, False),
        ("coord-bxmss-d1-h254-i1", 1, 1, 254, 1, False),
        ("coord-uxmss-d64-h191-i_u32max", 0, 64, 191, (1 << 32) - 1, False),
        ("coord-bxmss-d64-h191-i_u32max_plus1", 1, 64, 191, 1 << 32, False),
        ("coord-uxmss-d64-h191-i_asym", 0, 64, 191, 0x0123456789ABCDEF, False),
        ("coord-bxmss-d64-h191-i_u64max", 1, 64, 191, (1 << 64) - 1, False),
        ("coord-uxmss-d255-h0-i0", 0, 255, 0, 0, False),
        ("coord-bxmss-d255-h0-i_u32max", 1, 255, 0, (1 << 32) - 1, False),
        ("coord-uxmss-d255-h0-i_u32max_plus1", 0, 255, 0, 1 << 32, False),
        ("coord-bxmss-d255-h0-i_u64max", 1, 255, 0, (1 << 64) - 1, False),
    ]
    d0_pks: list[str] = []
    for vid, shape, depth, nh, ni, use_shared in coord_specs:
        if use_shared:
            sk, pk, dig = shared_sk_d0, shared_pk_d0, shared_dig_d0
            extra = " (paired with opposite tree_balanced on identical seeds to isolate WotsCPrf word1 bit 24)"
        else:
            sk = det_bytes(f"{vid}-sk", 16)
            pk = det_bytes(f"{vid}-pk", 16)
            dig = det_bytes(f"{vid}-dig", 32)
            extra = ""
        row_c = make_wots_roundtrip_row(
            vid,
            "tree-coord",
            f"ADRS coordinate sweep: tree_balanced={bool(shape)} (shape={shape}), tree_depth={depth}, node_height={nh}, node_index={ni} (0x{ni:016x}){extra}.",
            sk,
            pk,
            dig,
            nh,
            ni,
            shape,
            depth,
        )
        if use_shared:
            d0_pks.append(row_c["expected"]["wots_pk"])
        rows.append(row_c)
    assert len(d0_pks) == 2 and d0_pks[0] != d0_pks[1], "tree_balanced MUST affect WotsCPrf!"

    # ------------------------------------------------------------------
    # Group D: End-to-end stateful shrincs::Verify (public Verify API)
    # ------------------------------------------------------------------
    def build_e2e_case(
        vid: str,
        leaf_depth: int,
        leaf_index: int,
        tree_shape: int,
        ctx: bytes,
        mode: str,
        reason: str,
    ) -> dict[str, object]:
        leaf_height = FXMSS_HEIGHT - leaf_depth
        sk = det_bytes(f"{vid}-sk", 16)
        pk_seed = det_bytes(f"{vid}-pk_seed", 16)
        sl_root = det_bytes(f"{vid}-sl_root", 16)
        R = det_bytes(f"{vid}-R", 16)
        auth_nodes = [det_bytes(f"{vid}-auth-{lvl}", 16) for lvl in range(leaf_depth)]
        leaf_pk = wots_c_pubkey_gen(sk, pk_seed, leaf_height, leaf_index, tree_shape, leaf_depth)
        sf_root = fxmss_climb(pk_seed, leaf_pk, leaf_height, leaf_index, auth_nodes)
        pubkey48 = pk_seed + sl_root + sf_root

        if mode in ("min_counter_0", "min_counter_256"):
            target_c = 0 if mode == "min_counter_0" else 256
            nonce = 0
            while True:
                msg = sha256(f"TVS-000050|e2e|{vid}|{nonce}".encode("ascii"))
                nonce += 1
                dig = h_msg_sf(R, pk_seed, sf_root, leaf_height, leaf_index, ctx, sl_root, msg)
                # Fast check target_c first
                if wots_c_map_digest(pk_seed, dig, leaf_height, leaf_index, target_c, 8) is None:
                    continue
                res = wots_c_grind(pk_seed, dig, leaf_height, leaf_index, 8)
                assert res is not None
                if res[0] == target_c:
                    c_use, idxs_use = res
                    break
            wots_sig = wots_c_sign_with_counter(
                sk, pk_seed, leaf_height, leaf_index, tree_shape, leaf_depth, c_use, idxs_use
            )
            full_sig = encode_stateful_sig(leaf_height, R, leaf_index, wots_sig, auth_nodes)
            exp_valid = True
        elif mode in ("nonminimal_c2_valid", "nonminimal_c2_swap"):
            msg = det_bytes("e2e-nonminimal-msg", 32)
            dig = h_msg_sf(R, pk_seed, sf_root, leaf_height, leaf_index, ctx, sl_root, msg)
            (c1, idxs1), (c2, idxs2) = find_two_valid_counters(
                pk_seed, dig, leaf_height, leaf_index, 8
            )
            c_use = c2
            if mode == "nonminimal_c2_valid":
                wots_sig = wots_c_sign_with_counter(
                    sk, pk_seed, leaf_height, leaf_index, tree_shape, leaf_depth, c2, idxs2
                )
                exp_valid = True
            else:
                sig1 = wots_c_sign_with_counter(
                    sk, pk_seed, leaf_height, leaf_index, tree_shape, leaf_depth, c1, idxs1
                )
                wots_sig = struct.pack(">H", c2) + sig1[2:]
                exp_valid = False
            full_sig = encode_stateful_sig(leaf_height, R, leaf_index, wots_sig, auth_nodes)
        elif mode == "badsum_239":
            nonce = 0
            while True:
                msg = sha256(f"TVS-000050|e2e|{vid}|{nonce}".encode("ascii"))
                nonce += 1
                dig = h_msg_sf(R, pk_seed, sf_root, leaf_height, leaf_index, ctx, sl_root, msg)
                h0 = h_grind(pk_seed, leaf_height, leaf_index, dig, 0, 8)
                if nibble_sum(h0) == 239:
                    break
            c_use = 0
            wots_sig = struct.pack(">H", 0) + det_bytes(f"{vid}-fake-chains", 512)
            full_sig = encode_stateful_sig(leaf_height, R, leaf_index, wots_sig, auth_nodes)
            exp_valid = False
        elif mode == "extra_chains_32_35":
            msg = det_bytes(f"{vid}-msg", 32)
            dig = h_msg_sf(R, pk_seed, sf_root, leaf_height, leaf_index, ctx, sl_root, msg)
            c_use, wots_sig = wots_c_sign(
                dig, sk, pk_seed, leaf_height, leaf_index, tree_shape, leaf_depth, 8
            )
            # Append 4 extra chains (64 bytes, simulating hypothetical chains 32..35)
            full_sig = encode_stateful_sig(
                leaf_height, R, leaf_index, wots_sig + det_bytes(f"{vid}-extra64", 64), auth_nodes
            )
            exp_valid = False
        else:
            raise ValueError(mode)

        return {
            "format": "shrincs-vector/1",
            "id": f"TVS-000050/{vid}",
            "category": "stateful-verify",
            "op": "shrincs_verify_stateful",
            "input": {
                "message": msg.hex(),
                "ctx": ctx.hex(),
                "pubkey": pubkey48.hex(),
                "signature": full_sig.hex(),
                "leaf_height": leaf_height,
                "leaf_depth": leaf_depth,
                "leaf_index": leaf_index,
                "counter": c_use,
                "h_msg_sf_digest": dig.hex(),
            },
            "expected": {
                "valid": exp_valid,
            },
            "reason": reason,
        }

    rows.append(
        build_e2e_case(
            "verify-e2e-counter0-d1",
            leaf_depth=1,
            leaf_index=1,
            tree_shape=0,
            ctx=b"",
            mode="min_counter_0",
            reason="End-to-end stateful shrincs_verify at depth=1, leaf_index=1 whose H_msg_sf digest has minimal counter 0 (0x0000); must verify true.",
        )
    )
    rows.append(
        build_e2e_case(
            "verify-e2e-counter256-d64-u32p1",
            leaf_depth=64,
            leaf_index=(1 << 32),
            tree_shape=1,
            ctx=b"TVS-000050-c256",
            mode="min_counter_256",
            reason="End-to-end stateful shrincs_verify at depth=64, leaf_index=2^32 whose H_msg_sf digest has minimal counter 256 (0x0100); must verify true.",
        )
    )
    rows.append(
        build_e2e_case(
            "verify-e2e-nonminimal-c2-valid-d64",
            leaf_depth=64,
            leaf_index=(1 << 64) - 1,
            tree_shape=0,
            ctx=b"TVS-000050-nm",
            mode="nonminimal_c2_valid",
            reason="End-to-end stateful shrincs_verify at depth=64, leaf_index=2^64-1 signed with non-minimal valid counter c2 > c1 and matching chains; verifies true because Verify enforces sum==240, not minimality.",
        )
    )
    rows.append(
        build_e2e_case(
            "verify-e2e-nonminimal-c2-swap-d64",
            leaf_depth=64,
            leaf_index=(1 << 64) - 1,
            tree_shape=0,
            ctx=b"TVS-000050-nm",
            mode="nonminimal_c2_swap",
            reason="End-to-end stateful shrincs_verify with c1 chains but counter overwritten to non-minimal valid c2: wots_c_pubkey_from_sig recovers a wrong leaf pk and Verify returns false.",
        )
    )
    rows.append(
        build_e2e_case(
            "verify-e2e-badsum239-d255",
            leaf_depth=255,
            leaf_index=(1 << 32) - 1,
            tree_shape=0,
            ctx=b"",
            mode="badsum_239",
            reason="End-to-end stateful shrincs_verify at maximum depth=255 (leaf_height=0), leaf_index=2^32-1 with exact H_grind digit sum 239; must return false.",
        )
    )
    rows.append(
        build_e2e_case(
            "verify-e2e-extra-chains-32-35-d1",
            leaf_depth=1,
            leaf_index=0,
            tree_shape=0,
            ctx=b"",
            mode="extra_chains_32_35",
            reason="Negative length boundary: valid depth=1 stateful signature with 64 extra bytes (hypothetical WOTS+C chains 32..35; WOTS+C has only 32 chains 0..31); Verify rejects on exact length check.",
        )
    )

    return rows


def main() -> None:
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "vectors.jsonl"
    rows = build_vectors()
    with out_path.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    prob = exact_sum240_probability()
    print(f"Generated {len(rows)} vectors -> {out_path}")
    print("Exact sum-240 distribution:", json.dumps(prob))


if __name__ == "__main__":
    main()
