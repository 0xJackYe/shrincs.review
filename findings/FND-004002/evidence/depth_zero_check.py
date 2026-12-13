#!/usr/bin/env python3
"""Clean-room stdlib-only check of depth-zero FXMSS structures in Rigidity/rue-shrincs vs R1 SHRINCS.

Written from scratch from SHRINCS.md (PIN-R1-bip, 4a01ad55) and static reading of
Rigidity/rue-shrincs (PIN-R1-impl-rue, fd732341). Executes no upstream code.
"""

from __future__ import annotations

import hashlib
import hmac

FXMSS_HEIGHT = 255
WOTS_C_CHAIN_COUNT = 32
WOTS_TW_CHAIN_COUNT1 = 32
WOTS_TW_CHAIN_COUNT2 = 3
WOTS_TW_CHAIN_COUNT = 35
WOTS_TW_CHECKSUM_MAX = 480
SPHX_LAYER_COUNT = 5
SPHX_XMSS_HEIGHT = 9
SPHX_FORS_HEIGHT = 13
SPHX_FORS_COUNT = 10
CHAIN_MAX = 15

SL_WOTS_TW_HASH = 0
SL_WOTS_TW_PK = 1
SL_XMSS_TREE = 2
SL_FORS_TREE = 3
SL_FORS_ROOTS = 4
SL_WOTS_TW_PRF = 5
SL_FORS_PRF = 6
SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_WOTS_C_PRF = 21


def adrs(height: int, index: int, ty: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return (
        height.to_bytes(1, "big")
        + index.to_bytes(8, "big")
        + ty.to_bytes(1, "big")
        + w1.to_bytes(4, "big")
        + w2.to_bytes(4, "big")
        + w3.to_bytes(4, "big")
    )


def thash(pk_seed: bytes, a: bytes, data: bytes) -> bytes:
    return hashlib.sha256(pk_seed + bytes(48) + a + data).digest()[:16]


def base_2b(x: bytes, b: int, out_len: int) -> list[int]:
    out = []
    j = 0
    acc = 0
    bits = 0
    for _ in range(out_len):
        while bits < b:
            acc = (acc << 8) | x[j]
            j += 1
            bits += 8
        bits -= b
        out.append(acc >> bits)
        acc &= (1 << bits) - 1
    return out


def wots_c_pk(pk_seed: bytes, sk_seed: bytes, height: int, index: int, shape: int, depth: int) -> bytes:
    w1 = (shape << 24) | (depth << 16)
    tips = []
    for ci in range(WOTS_C_CHAIN_COUNT):
        node = thash(pk_seed, adrs(height, index, SF_WOTS_C_PRF, w1, ci, 0), sk_seed)
        for step in range(CHAIN_MAX):
            node = thash(pk_seed, adrs(height, index, SF_WOTS_C_HASH, 0, ci, step), node)
        tips.append(node)
    return thash(pk_seed, adrs(height, index, SF_WOTS_C_PK), b"".join(tips))


def wots_tw_indexes(msg16: bytes) -> list[int]:
    d1 = base_2b(msg16, 4, WOTS_TW_CHAIN_COUNT1)
    cs = WOTS_TW_CHECKSUM_MAX - sum(d1)
    return d1 + base_2b((cs << 4).to_bytes(2, "big"), 4, WOTS_TW_CHAIN_COUNT2)


def wots_tw_pk(pk_seed: bytes, sk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    tips = []
    for ci in range(WOTS_TW_CHAIN_COUNT):
        node = thash(pk_seed, adrs(layer, tree, SL_WOTS_TW_PRF, kp, ci, 0), sk_seed)
        for step in range(CHAIN_MAX):
            node = thash(pk_seed, adrs(layer, tree, SL_WOTS_TW_HASH, kp, ci, step), node)
        tips.append(node)
    return thash(pk_seed, adrs(layer, tree, SL_WOTS_TW_PK, kp), b"".join(tips))


def wots_tw_sign(pk_seed: bytes, sk_seed: bytes, msg16: bytes, layer: int, tree: int, kp: int) -> bytes:
    out = []
    for ci, d in enumerate(wots_tw_indexes(msg16)):
        node = thash(pk_seed, adrs(layer, tree, SL_WOTS_TW_PRF, kp, ci, 0), sk_seed)
        for step in range(d):
            node = thash(pk_seed, adrs(layer, tree, SL_WOTS_TW_HASH, kp, ci, step), node)
        out.append(node)
    return b"".join(out)


def build_xmss_levels(pk_seed: bytes, sk_seed: bytes, layer: int, tree: int) -> list[list[bytes]]:
    levels = [[wots_tw_pk(pk_seed, sk_seed, layer, tree, kp) for kp in range(1 << SPHX_XMSS_HEIGHT)]]
    for h in range(1, SPHX_XMSS_HEIGHT + 1):
        prev = levels[-1]
        levels.append([
            thash(pk_seed, adrs(layer, tree, SL_XMSS_TREE, 0, h, j), prev[2 * j] + prev[2 * j + 1])
            for j in range(len(prev) // 2)
        ])
    return levels


def slh_dsa_sign(pk_seed: bytes, sk_seed: bytes, sk_prf: bytes, sl_root: bytes, bound_msg: bytes) -> bytes:
    r = hmac.new(sk_prf, pk_seed + bound_msg, hashlib.sha256).digest()[:16]
    inner = hashlib.sha256(r + pk_seed + sl_root + bound_msg).digest()
    digest = hashlib.sha256(r + pk_seed + inner + bytes(4)).digest()
    fors_digest = digest[:17]
    tree = int.from_bytes(digest[17:22], "big") % (1 << 36)
    leaf = int.from_bytes(digest[22:24], "big") % (1 << 9)
    fors_indices = base_2b(fors_digest, SPHX_FORS_HEIGHT, SPHX_FORS_COUNT)
    out = [r]
    roots = []
    for i, idx in enumerate(fors_indices):
        base = i << SPHX_FORS_HEIGHT
        preimages = [thash(pk_seed, adrs(0, tree, SL_FORS_PRF, leaf, 0, base + l), sk_seed) for l in range(1 << SPHX_FORS_HEIGHT)]
        levels = [[thash(pk_seed, adrs(0, tree, SL_FORS_TREE, leaf, 0, base + l), preimages[l]) for l in range(1 << SPHX_FORS_HEIGHT)]]
        for h in range(1, SPHX_FORS_HEIGHT + 1):
            prev = levels[-1]
            gbase = i << (SPHX_FORS_HEIGHT - h)
            levels.append([
                thash(pk_seed, adrs(0, tree, SL_FORS_TREE, leaf, h, gbase + j), prev[2 * j] + prev[2 * j + 1])
                for j in range(len(prev) // 2)
            ])
        out.append(preimages[idx])
        for j in range(SPHX_FORS_HEIGHT):
            out.append(levels[j][(idx >> j) ^ 1])
        roots.append(levels[SPHX_FORS_HEIGHT][0])
    cur = thash(pk_seed, adrs(0, tree, SL_FORS_ROOTS, leaf), b"".join(roots))
    for layer in range(SPHX_LAYER_COUNT):
        levels = build_xmss_levels(pk_seed, sk_seed, layer, tree)
        out.append(wots_tw_sign(pk_seed, sk_seed, cur, layer, tree, leaf))
        for j in range(SPHX_XMSS_HEIGHT):
            out.append(levels[j][(leaf >> j) ^ 1])
        cur = levels[SPHX_XMSS_HEIGHT][0]
        leaf = tree & 511
        tree >>= 9
    return b"".join(out)


def verify_stateless_r1(pk: bytes, msg: bytes, ctx: bytes, sig: bytes) -> bool:
    if len(pk) != 48 or len(ctx) > 255 or len(sig) != 5777 or sig[0] != 255:
        return False
    pk_seed, sl_root, sf_root = pk[:16], pk[16:32], pk[32:48]
    r = sig[1:17]
    bound = bytes([0, len(ctx)]) + ctx + sf_root + msg
    inner = hashlib.sha256(r + pk_seed + sl_root + bound).digest()
    digest = hashlib.sha256(r + pk_seed + inner + bytes(4)).digest()
    fors_digest = digest[:17]
    tree = int.from_bytes(digest[17:22], "big") % (1 << 36)
    leaf = int.from_bytes(digest[22:24], "big") % (1 << 9)
    fors_indices = base_2b(fors_digest, SPHX_FORS_HEIGHT, SPHX_FORS_COUNT)
    roots = []
    off = 17
    for i, idx in enumerate(fors_indices):
        preimage = sig[off : off + 16]
        auth = sig[off + 16 : off + 224]
        off += 224
        g = (i << SPHX_FORS_HEIGHT) + idx
        node = thash(pk_seed, adrs(0, tree, SL_FORS_TREE, leaf, 0, g), preimage)
        for k in range(SPHX_FORS_HEIGHT):
            sib = auth[k * 16 : (k + 1) * 16]
            parent = g >> (k + 1)
            pair = (sib + node) if ((g >> k) & 1) else (node + sib)
            node = thash(pk_seed, adrs(0, tree, SL_FORS_TREE, leaf, k + 1, parent), pair)
        roots.append(node)
    cur = thash(pk_seed, adrs(0, tree, SL_FORS_ROOTS, leaf), b"".join(roots))
    for layer in range(SPHX_LAYER_COUNT):
        wots = sig[off : off + 560]
        auth = sig[off + 560 : off + 704]
        off += 704
        digits = wots_tw_indexes(cur)
        tips = []
        for ci, d in enumerate(digits):
            node = wots[ci * 16 : (ci + 1) * 16]
            for step in range(d, CHAIN_MAX):
                node = thash(pk_seed, adrs(layer, tree, SL_WOTS_TW_HASH, leaf, ci, step), node)
            tips.append(node)
        node = thash(pk_seed, adrs(layer, tree, SL_WOTS_TW_PK, leaf), b"".join(tips))
        for k in range(SPHX_XMSS_HEIGHT):
            sib = auth[k * 16 : (k + 1) * 16]
            parent = leaf >> (k + 1)
            pair = (sib + node) if ((leaf >> k) & 1) else (node + sib)
            node = thash(pk_seed, adrs(layer, tree, SL_XMSS_TREE, 0, k + 1, parent), pair)
        cur = node
        leaf = tree & 511
        tree >>= 9
    return cur == sl_root


def r1_validate_structure(sf_structure: bytes) -> str:
    shape, depth = sf_structure[0], sf_structure[1]
    if shape not in (0, 1) or depth == 0 or (shape == 1 and depth > 64):
        return "Err(InvalidFxmssStructure)"
    return "Ok"


def main() -> None:
    seed = bytes(range(48))
    sk_seed, sk_prf, pk_seed = seed[:16], seed[16:32], seed[32:48]
    msg = hashlib.sha256(b"rue-depth-zero-check").digest()
    sl_root = build_xmss_levels(pk_seed, sk_seed, SPHX_LAYER_COUNT - 1, 0)[SPHX_XMSS_HEIGHT][0]

    print(f"seed = {seed.hex()}")
    print(f"msg  = {msg.hex()} (32 bytes, empty ctx)")
    print(f"sl_root = {sl_root.hex()}\n")

    for shape_name, shape in (("Unbalanced (0000)", 0), ("Balanced (0100)", 1)):
        sf_structure = bytes([shape, 0])
        sf_root = wots_c_pk(pk_seed, sk_seed, FXMSS_HEIGHT, 0, shape, 0)
        sk = sk_seed + sk_prf + pk_seed + sl_root + sf_structure + sf_root
        pk = pk_seed + sl_root + sf_root
        assert len(sk) == 82 and len(pk) == 48
        bound = b"\x00\x00" + sf_root + msg
        sig = bytes([FXMSS_HEIGHT]) + slh_dsa_sign(pk_seed, sk_seed, sk_prf, sl_root, bound)
        assert len(sig) == 5777
        r1_keygen = r1_validate_structure(sf_structure)
        r1_sign_ctr0 = r1_validate_structure(sf_structure)
        r1_sign_none = r1_validate_structure(sf_structure)
        r1_ver = verify_stateless_r1(pk, msg, b"", sig)
        assert r1_ver is True
        print(f"=== {shape_name} ===")
        print(f"  rue-shrincs TreeConfig::new / keygen : Ok (capacity=0, sf_root={sf_root.hex()})")
        print(f"  rue-shrincs pk (48B)                 : {pk.hex()}")
        print(f"  rue-shrincs sign(Some(0)) / sign(None) / sign_stateless : Ok (len={len(sig)}, indicator=0x{sig[0]:02x}, sha256={hashlib.sha256(sig).hexdigest()[:32]}...)")
        print(f"  R1 shrincs_keygen                    : {r1_keygen}")
        print(f"  R1 shrincs_sign(state_ctr=0)         : {r1_sign_ctr0}")
        print(f"  R1 shrincs_sign(state_ctr=None)      : {r1_sign_none}")
        print(f"  R1 shrincs_verify                    : {r1_ver}\n")


if __name__ == "__main__":
    main()
