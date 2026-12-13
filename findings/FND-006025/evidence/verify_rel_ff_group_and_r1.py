#!/usr/bin/env python3
"""Clean-room stdlib-only reproduction for FND-006025.

Reproduces three defects in FF-GardenFn/shrincs-plus-research at commit
5d977118e6d6629b46dfd205d32a4c7fc0fc35d0:

1. Third-party subset-stripping malleability in `proposal/shared-certificate/group.py`:
   `select()` (lines 40-44) commits `(depth, count, ids, msgs)` into the signer's
   private HMAC-SHA256 `frame`, yet neither `encode()`/`expand()` (lines 65-109) nor
   the underlying stateless SHRINCS signatures bind `count` or the peer `ids` list.
   Given any valid `count = 5` group packet (matching `vectors/d1-g5.group.bin`,
   26,092 bytes), an unprivileged third party with zero secret keys can strip any
   proper subset of inputs to forge all C(5,2) + C(5,3) + C(5,4) = 25 valid smaller
   group packets (`count' in {2, 3, 4}`), every one of which passes `expand()` and
   full stateless member signature verification.

2. Unhandled `ValueError` DoS in `group.expand()` when `len(ctx) > 255`:
   `stateless.verify()` (line 181) and `mixed.verify()` (line 459) return `(False, 0)`
   when `len(ctx) > 255`, whereas `group.expand()` (line 104) calls `bound(pub, msg, ctx)`
   (`bytes((0, len(ctx))) + ...`, `stateless.py` line 40) before `verify_members()`,
   raising an unhandled `ValueError: bytes must be in range(0, 256)`.

3. Forbidden depth-zero (`0x0000`) FXMSS companion root & R1 cross-check breakage:
   `stateless.py` (lines 105-112) and `mixed.py` (lines 396-398) hardcode an
   unbalanced depth-zero (`sf_structure = 0x0000`) companion leaf at `(height=255,
   index=0)`, which R1 `SHRINCS.md` (lines 2245, 2274, 2313-2316) and `impl/shrincs.py`
   reject with `Err(InvalidFxmssStructure())`, breaking `reference_check.py` (line 41)
   and `adapter.py` (lines 105-106), while `refvectors.py` (lines 27, 35-36) hardcodes
   removed pre-R1 paths `gen_test_vectors.py` and `test_vectors/*.fp`.
"""
from __future__ import annotations

import hashlib
import hmac
import itertools
import struct

HEADER = struct.Struct(">BH")
INDEX = struct.Struct(">I")
TAG = b"\xff"

# Full SHRINCS stateless wire constants (for exact packet-size verification)
FULL_N, FULL_H, FULL_D, FULL_A, FULL_K = 16, 9, 5, 13, 10
FULL_CERT = 35 * FULL_N + FULL_H * FULL_N          # 704 bytes
FULL_SIZE = 1 + FULL_N + FULL_K * (1 + FULL_A) * FULL_N + FULL_D * FULL_CERT  # 5,777 bytes

# Fast miniature instantiation of the exact shared-certificate codec & stateless tree
# (N=16, H=2, D=2, A=2, K=3 -> top prefix width = H*depth = 2 bits, 4-trial average grind)
N, H, D, A, K = 16, 2, 2, 2, 3
WOTS = 35 * N
CERT = WOTS + H * N
SIZE = 1 + N + K * (1 + A) * N + D * CERT
MASK = (1 << H) - 1
TREE_BITS = H * (D - 1)


def tweak_fn(pk_seed: bytes, adrs: bytes, data: bytes) -> bytes:
    return hashlib.sha256(pk_seed + bytes(48) + adrs + data).digest()[:N]


def adrs_pack(layer: int, tree: int, typ: int, kp: int, w1: int, w2: int) -> bytes:
    return struct.pack(">BQBIII", layer, tree, typ, kp, w1, w2)


def bound_fn(pub: bytes, msg: bytes, ctx: bytes) -> bytes:
    return bytes((0, len(ctx))) + ctx + pub[32:] + msg


def digest_fn(pub: bytes, r16: bytes, payload: bytes) -> bytes:
    lead = r16 + pub[:N]
    inner = lead + pub[N:2 * N] + payload
    outer = lead + hashlib.sha256(inner).digest() + bytes(4)
    return hashlib.sha256(outer).digest()


def indices_mini(dig: bytes) -> tuple[list[int], int, int]:
    forest = int.from_bytes(dig[:4], "big")
    marks = [(forest >> (A * j)) & ((1 << A) - 1) for j in reversed(range(K))]
    tree = dig[4] & ((1 << TREE_BITS) - 1)
    leaf = dig[5] & MASK
    return marks, tree, leaf


def top_mini(dig: bytes, depth: int) -> int:
    return (dig[4] & ((1 << TREE_BITS) - 1)) >> (TREE_BITS - H * depth)


def word_wots_tw(node16: bytes) -> list[int]:
    digits = [d for b in node16 for d in (b >> 4, b & 0xF)]
    csum = 32 * 15 - sum(digits)
    return digits + [csum >> 8, (csum >> 4) & 0xF, csum & 0xF]


def chain_tw(pk_seed: bytes, base18: bytes, val: bytes, start: int, end: int) -> bytes:
    cur = val
    for s in range(start, end):
        cur = tweak_fn(pk_seed, base18 + struct.pack(">I", s), cur)
    return cur


def climb_tree(pk_seed: bytes, frame, offset: int, row: list[bytes], chosen: int | None) -> tuple[bytes, bytes]:
    proof = []
    height = 0
    while len(row) > 1:
        if chosen is not None:
            proof.append(row[chosen ^ 1])
            chosen //= 2
        height += 1
        offset //= 2
        row = [
            tweak_fn(pk_seed, frame(height, offset + j // 2), row[j] + row[j + 1])
            for j in range(0, len(row), 2)
        ]
    return b"".join(proof), row[0]


class MiniStatelessSigner:
    def __init__(self, seeds48: bytes) -> None:
        self.sk = seeds48[:N]
        self.prf_key = seeds48[N:2 * N]
        self.pk_seed = seeds48[2 * N:3 * N]
        _, sl_root = self.xmss(D - 1, 0, None, None)
        tips = []
        for j in range(32):
            sec = tweak_fn(self.pk_seed, adrs_pack(255, 0, 21, 0, j, 0), self.sk)
            tips.append(chain_tw(self.pk_seed, adrs_pack(255, 0, 16, 0, j, 0)[:-4], sec, 0, 15))
        sf_companion_depth0 = tweak_fn(self.pk_seed, adrs_pack(255, 0, 17, 0, 0, 0), b"".join(tips))
        self.pub = self.pk_seed + sl_root + sf_companion_depth0

    def trial(self, opt_rand: bytes, payload: bytes) -> tuple[bytes, bytes]:
        r16 = hmac.new(self.prf_key, opt_rand + payload, hashlib.sha256).digest()[:N]
        return r16, digest_fn(self.pub, r16, payload)

    def xmss(self, layer: int, tree: int, chosen: int | None, node: bytes | None) -> tuple[bytes, bytes]:
        cuts = word_wots_tw(node) if (chosen is not None and node is not None) else None
        opening, row = [], []
        for leaf in range(1 << H):
            tips = []
            for j in range(35):
                sec = tweak_fn(self.pk_seed, adrs_pack(layer, tree, 5, leaf, j, 0), self.sk)
                base18 = adrs_pack(layer, tree, 0, leaf, j, 0)[:-4]
                start = cuts[j] if (leaf == chosen and cuts is not None) else 0
                val = chain_tw(self.pk_seed, base18, sec, 0, start)
                if leaf == chosen:
                    opening.append(val)
                tips.append(chain_tw(self.pk_seed, base18, val, start, 15))
            row.append(tweak_fn(self.pk_seed, adrs_pack(layer, tree, 1, leaf, 0, 0), b"".join(tips)))
        path, root = climb_tree(
            self.pk_seed, lambda h, p: adrs_pack(layer, tree, 2, 0, h, p), 0, row, chosen
        )
        return b"".join(opening) + path, root

    def finish(self, candidate: tuple[bytes, bytes]) -> bytes:
        r16, dig = candidate
        marks, tree, leaf = indices_mini(dig)
        records, roots = [], []
        for grp, mark in enumerate(marks):
            off = grp << A
            row = []
            for i in range(1 << A):
                j = off + i
                sec = tweak_fn(self.pk_seed, adrs_pack(0, tree, 6, leaf, 0, j), self.sk)
                if i == mark:
                    records.append(sec)
                row.append(tweak_fn(self.pk_seed, adrs_pack(0, tree, 3, leaf, 0, j), sec))
            path, root = climb_tree(
                self.pk_seed, lambda h, p: adrs_pack(0, tree, 3, leaf, h, p), off, row, mark
            )
            records.append(path)
            roots.append(root)
        node = tweak_fn(self.pk_seed, adrs_pack(0, tree, 4, leaf, 0, 0), b"".join(roots))
        parts = [TAG, r16, b"".join(records)]
        for layer in range(D):
            cert, node = self.xmss(layer, tree, leaf, node)
            parts.append(cert)
            tree, leaf = tree >> H, tree & MASK
        return b"".join(parts)


def verify_mini(pub: bytes, msg: bytes, sig: bytes, ctx: bytes = b"") -> tuple[bool, int]:
    if len(pub) != 48 or len(ctx) > 255 or len(sig) != SIZE or sig[:1] != TAG:
        return False, 0
    pk_seed = pub[:N]
    marks, tree, leaf = indices_mini(digest_fn(pub, sig[1:17], bound_fn(pub, msg, ctx)))
    cur_off = 17

    def take() -> bytes:
        nonlocal cur_off
        cur_off += N
        return sig[cur_off - N:cur_off]

    roots = []
    for k_idx, mark in enumerate(marks):
        pos = (k_idx << A) + mark
        cur = tweak_fn(pk_seed, adrs_pack(0, tree, 3, leaf, 0, pos), take())
        for h in range(1, A + 1):
            sib = take()
            pair = (sib + cur) if (pos & 1) else (cur + sib)
            cur = tweak_fn(pk_seed, adrs_pack(0, tree, 3, leaf, h, pos >> 1), pair)
            pos >>= 1
        roots.append(cur)
    cur = tweak_fn(pk_seed, adrs_pack(0, tree, 4, leaf, 0, 0), b"".join(roots))
    for layer in range(D):
        tips = []
        for j, adv in enumerate(word_wots_tw(cur)):
            base18 = adrs_pack(layer, tree, 0, leaf, j, 0)[:-4]
            tips.append(chain_tw(pk_seed, base18, take(), adv, 15))
        cur = tweak_fn(pk_seed, adrs_pack(layer, tree, 1, leaf, 0, 0), b"".join(tips))
        pos = leaf
        for h in range(1, H + 1):
            sib = take()
            pair = (sib + cur) if (pos & 1) else (cur + sib)
            cur = tweak_fn(pk_seed, adrs_pack(layer, tree, 2, 0, h, pos >> 1), pair)
            pos >>= 1
        leaf, tree = tree & MASK, tree >> H
    assert cur_off == len(sig)
    return hmac.compare_digest(cur, pub[N:2 * N]), 1


def group_header(depth: int, count: int) -> bytes:
    if not (1 <= depth <= 3 and 2 <= count <= 1000):
        raise ValueError("depth or count out of range")
    return HEADER.pack(0xD0 + depth, count)


def group_encode(depth: int, indexed: list[tuple[int, bytes]]) -> bytes:
    head = group_header(depth, len(indexed))
    width = CERT * depth
    common = indexed[0][1][-width:]
    if any(len(s) != SIZE or s[:1] != TAG or s[-width:] != common for _, s in indexed):
        raise ValueError("not matching stateless signatures")
    return (
        head
        + b"".join(INDEX.pack(i) for i, _ in indexed)
        + b"".join(s[:-width] for _, s in indexed)
        + common
    )


def group_expand(packet: bytes, authorized: dict[int, tuple[bytes, bytes, bytes]]) -> list[tuple[int, bytes]]:
    if len(packet) < HEADER.size:
        raise ValueError("short header")
    tag, count = HEADER.unpack_from(packet)
    depth = tag - 0xD0
    group_header(depth, count)
    cut = SIZE - CERT * depth
    start = HEADER.size + INDEX.size * count
    if len(packet) != start + count * cut + SIZE - cut:
        raise ValueError("noncanonical length")
    ids = [INDEX.unpack_from(packet, HEADER.size + INDEX.size * j)[0] for j in range(count)]
    if any(a >= b for a, b in zip(ids, ids[1:])):
        raise ValueError("input indices must strictly increase")
    if any(i not in authorized for i in ids):
        raise ValueError("unassigned input")
    pub = authorized[ids[0]][0]
    tail = packet[-(SIZE - cut):]
    target = None
    out = []
    for j, i in enumerate(ids):
        actual, msg, ctx = authorized[i]
        body = packet[start + j * cut:start + (j + 1) * cut]
        if len(pub) != 48 or actual != pub or body[:1] != TAG:
            raise ValueError("mixed key or mode")
        # Mirrors group.py line 104: calls bound_fn() with unchecked len(ctx)
        pre = top_mini(digest_fn(pub, body[1:17], bound_fn(pub, msg, ctx)), depth)
        if target is not None and pre != target:
            raise ValueError("wrong route")
        target = pre
        out.append((i, body + tail))
    return out


def strip_group_packet_third_party(packet: bytes, keep_positions: tuple[int, ...],
                                   sig_size: int, cert_size: int) -> bytes:
    """Third-party packet stripping using ONLY the public wire packet (zero secret keys)."""
    tag, count = HEADER.unpack_from(packet)
    depth = tag - 0xD0
    cut = sig_size - cert_size * depth
    start = HEADER.size + INDEX.size * count
    ids = [INDEX.unpack_from(packet, HEADER.size + INDEX.size * j)[0] for j in range(count)]
    bodies = [packet[start + j * cut:start + (j + 1) * cut] for j in range(count)]
    common_tail = packet[-(sig_size - cut):]

    new_count = len(keep_positions)
    new_head = HEADER.pack(0xD0 + depth, new_count)
    new_ids = b"".join(INDEX.pack(ids[pos]) for pos in keep_positions)
    new_bodies = b"".join(bodies[pos] for pos in keep_positions)
    return new_head + new_ids + new_bodies + common_tail


def r1_validate_fxmss_structure(sf_structure: bytes) -> str:
    """Clean-room replica of R1 SHRINCS.md lines 2245, 2274, 2313-2316 / impl/shrincs.py."""
    if len(sf_structure) != 2:
        return "Err(InvalidLength)"
    shape, param = sf_structure[0], sf_structure[1]
    if shape == 0x80:  # FXMSS_SHAPE_BALANCED
        if not (1 <= param <= 20):
            return "Err(InvalidFxmssStructure)"
        return "Ok"
    if shape == 0x00:  # FXMSS_SHAPE_UNBALANCED
        if not (1 <= param <= 255):
            return "Err(InvalidFxmssStructure)"
        return "Ok"
    return "Err(InvalidFxmssStructure)"


def main() -> None:
    # Check exact full-parameter wire size of vectors/d1-g5.group.bin (26,092 bytes)
    full_d1_g5_len = 3 + 4 * 5 + 5 * (FULL_SIZE - FULL_CERT) + FULL_CERT
    assert full_d1_g5_len == 26092
    print(f"[1a] Full d1-g5.group.bin wire formula: 3 + 20 + 5*5073 + 704 = {full_d1_g5_len} bytes")

    # Sign a 5-input group packet (matching d1-g5 inputs 1, 4, 7, 10, 13)
    signer = MiniStatelessSigner(bytes(range(48)))
    items = [(3 * j + 1, hashlib.sha256(f"d1-g5 input {j}".encode()).digest()) for j in range(5)]
    gkey = hmac.new(
        hmac.digest(bytes(range(16, 32)), b"lane D: group key v1", "sha256"),
        digestmod=hashlib.sha256,
    )
    nonce = bytes.fromhex("ac936468d919ec80e4f9793b4255c5a4")
    frame = (
        signer.pub
        + nonce
        + group_header(1, len(items))
        + b"\x00"
        + b"".join(INDEX.pack(i) + m for i, m in items)
    )
    gprf = gkey.copy()
    gprf.update(frame)
    seed = int.from_bytes(gprf.digest()[:16], "big")

    target = None
    indexed_sigs = []
    for slot, (inp_id, msg) in enumerate(items):
        payload = bound_fn(signer.pub, msg, b"")
        start = seed ^ (slot << 96)
        for attempt in range(1 << 20):
            cand = signer.trial((start ^ attempt).to_bytes(16, "big"), payload)
            pre = top_mini(cand[1], 1)
            if target is None or pre == target:
                target = pre
                indexed_sigs.append((inp_id, signer.finish(cand)))
                break

    pkt5 = group_encode(1, indexed_sigs)
    auth5 = {i: (signer.pub, m, b"") for i, m in items}
    members5 = group_expand(pkt5, auth5)
    assert all(verify_mini(auth5[i][0], auth5[i][1], s, auth5[i][2])[0] for i, s in members5)

    # Third-party subset-stripping forgery across ALL 25 proper subsets of size 2..4
    forged_ok = 0
    total_subsets = 0
    for k_sub in (2, 3, 4):
        for keep in itertools.combinations(range(5), k_sub):
            total_subsets += 1
            forged_pkt = strip_group_packet_third_party(pkt5, keep, SIZE, CERT)
            sub_auth = {items[p][0]: (signer.pub, items[p][1], b"") for p in keep}
            expanded = group_expand(forged_pkt, sub_auth)
            verdicts = [verify_mini(sub_auth[i][0], sub_auth[i][1], s, sub_auth[i][2])[0] for i, s in expanded]
            if len(expanded) == k_sub and all(verdicts):
                forged_ok += 1

    assert total_subsets == 25 and forged_ok == 25
    print(f"[1b] Third-party subset-stripping forgery: {forged_ok}/{total_subsets} proper subsets (count' in 2..4) accepted!")

    # Defect 2: len(ctx) = 256 returns clean (False, 0) in verify(), but crashes expand() with ValueError
    long_ctx = b"A" * 256
    assert verify_mini(signer.pub, items[0][1], indexed_sigs[0][1], long_ctx) == (False, 0)
    crashed_value_error = False
    try:
        bad_auth = {i: (signer.pub, m, long_ctx) for i, m in items}
        group_expand(pkt5, bad_auth)
    except ValueError as exc:
        crashed_value_error = "range(0, 256)" in str(exc)
    assert crashed_value_error
    print("[2] Overlong ctx (256 B): stateless.verify -> (False, 0), group.expand -> unhandled ValueError('bytes must be in range(0, 256)')")

    # Defect 3: Depth-zero unbalanced structure bytes([0x00, 0x00]) rejected by R1 shrincs_keygen
    r1_res_depth0 = r1_validate_fxmss_structure(bytes([0x00, 0x00]))
    r1_res_depth1 = r1_validate_fxmss_structure(bytes([0x00, 0x01]))
    assert r1_res_depth0 == "Err(InvalidFxmssStructure)" and r1_res_depth1 == "Ok"
    print(f"[3] R1 shrincs_keygen(sf_structure=0x0000) -> {r1_res_depth0} (depth-zero companion forbidden in R1)")


if __name__ == "__main__":
    main()
