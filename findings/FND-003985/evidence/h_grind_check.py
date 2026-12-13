#!/usr/bin/env python3
"""Clean-room stdlib-only SHRINCS model comparing H_grind 4-byte vs 8-byte zero padding.

Written from scratch from SHRINCS.md (PIN-R1-bip, 4a01ad55) and Rigidity/rue-shrincs
(PIN-R1-impl-rue, fd732341). Executes no upstream code.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import sys
from pathlib import Path

WOTS_C_CHAIN_COUNT = 32
WOTS_C_CONSTANT_SUM = 240
WOTS_TW_CHAIN_COUNT1 = 32
WOTS_TW_CHAIN_COUNT2 = 3
WOTS_TW_CHAIN_COUNT = 35
WOTS_TW_CHECKSUM_MAX = 480
SPHX_LAYER_COUNT = 5
SPHX_XMSS_HEIGHT = 9
SPHX_FORS_HEIGHT = 13
SPHX_FORS_COUNT = 10
FXMSS_HEIGHT = 255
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
SF_FXMSS_TREE = 18
SF_WOTS_C_PRF = 21
SF_WOTS_C_GRIND = 22


def ceildiv(a: int, b: int) -> int:
    return (a + b - 1) // b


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


def h_grind(pk_seed: bytes, height: int, index: int, digest: bytes, counter: int, pad_len: int) -> bytes:
    a10 = adrs(height, index, SF_WOTS_C_GRIND)[:10]
    preimage = pk_seed + bytes(48) + a10 + digest + bytes(pad_len) + counter.to_bytes(2, "big")
    assert len(preimage) == 64 + 10 + 32 + pad_len + 2
    return hashlib.sha256(preimage).digest()[:16]


def h_msg_sf(r: bytes, pk_seed: bytes, sf_root: bytes, height: int, index: int, bound_msg: bytes) -> bytes:
    leaf = height.to_bytes(1, "big") + index.to_bytes(8, "big")
    inner = hashlib.sha256(r + pk_seed + sf_root + leaf + bound_msg).digest()
    return hashlib.sha256(r + pk_seed + inner + leaf).digest()


def prf_msg_sf(sk_prf: bytes, pk_seed: bytes, height: int, index: int, bound_msg: bytes) -> bytes:
    key = sk_prf + b"\xff" * 48
    leaf = height.to_bytes(1, "big") + index.to_bytes(8, "big")
    return hmac.new(key, pk_seed + leaf + bound_msg, hashlib.sha256).digest()[:16]


def h_msg_sl(r: bytes, pk_seed: bytes, sl_root: bytes, bound_msg: bytes) -> bytes:
    inner = hashlib.sha256(r + pk_seed + sl_root + bound_msg).digest()
    return hashlib.sha256(r + pk_seed + inner + bytes(4)).digest()


def wots_c_chain(pk_seed: bytes, node: bytes, start: int, steps: int, height: int, index: int, chain_idx: int) -> bytes:
    for j in range(start, start + steps):
        node = thash(pk_seed, adrs(height, index, SF_WOTS_C_HASH, 0, chain_idx, j), node)
    return node


def wots_c_sk(pk_seed: bytes, sk_seed: bytes, height: int, index: int, shape: int, depth: int, chain_idx: int) -> bytes:
    w1 = (shape << 24) | (depth << 16)
    return thash(pk_seed, adrs(height, index, SF_WOTS_C_PRF, w1, chain_idx, 0), sk_seed)


def wots_c_pk(pk_seed: bytes, sk_seed: bytes, height: int, index: int, shape: int, depth: int) -> bytes:
    tips = b"".join(
        wots_c_chain(pk_seed, wots_c_sk(pk_seed, sk_seed, height, index, shape, depth, i), 0, CHAIN_MAX, height, index, i)
        for i in range(WOTS_C_CHAIN_COUNT)
    )
    return thash(pk_seed, adrs(height, index, SF_WOTS_C_PK), tips)


def fxmss_node(pk_seed: bytes, sk_seed: bytes, index: int, height: int, shape: int, depth: int) -> bytes:
    node_depth = FXMSS_HEIGHT - height
    if shape == 1:
        is_leaf = node_depth == depth
    else:
        is_leaf = index == 1 or node_depth == depth
    if is_leaf:
        return wots_c_pk(pk_seed, sk_seed, height, index, shape, depth)
    left = fxmss_node(pk_seed, sk_seed, 2 * index, height - 1, shape, depth)
    right = fxmss_node(pk_seed, sk_seed, 2 * index + 1, height - 1, shape, depth)
    return thash(pk_seed, adrs(height, index, SF_FXMSS_TREE), left + right)


def sign_stateful(seed: bytes, shape: int, depth: int, counter: int, msg: bytes, ctx: bytes, pad_len: int) -> tuple[bytes, bytes]:
    sk_seed, sk_prf, pk_seed = seed[:16], seed[16:32], seed[32:48]
    # Use deterministic dummy sl_root (only sf_root + sl_root binding matters for stateful)
    sl_root = hashlib.sha256(b"dummy-sl-root-" + seed).digest()[:16]
    sf_root = fxmss_node(pk_seed, sk_seed, 0, FXMSS_HEIGHT, shape, depth)
    pk = pk_seed + sl_root + sf_root
    if shape == 0:
        leaf_index, leaf_height = (0, FXMSS_HEIGHT - depth) if counter == depth else (1, FXMSS_HEIGHT - 1 - counter)
    else:
        leaf_index, leaf_height = counter, FXMSS_HEIGHT - depth
    bound = bytes([0, len(ctx)]) + ctx + sl_root + msg
    r = prf_msg_sf(sk_prf, pk_seed, leaf_height, leaf_index, bound)
    digest = h_msg_sf(r, pk_seed, sf_root, leaf_height, leaf_index, bound)
    grind_ctr = None
    digits = None
    for c in range(65536):
        h = h_grind(pk_seed, leaf_height, leaf_index, digest, c, pad_len)
        d = base_2b(h, 4, WOTS_C_CHAIN_COUNT)
        if sum(d) == WOTS_C_CONSTANT_SUM:
            grind_ctr = c
            digits = d
            break
    assert grind_ctr is not None and digits is not None
    wots = grind_ctr.to_bytes(2, "big") + b"".join(
        wots_c_chain(pk_seed, wots_c_sk(pk_seed, sk_seed, leaf_height, leaf_index, shape, depth, i), 0, digits[i], leaf_height, leaf_index, i)
        for i in range(WOTS_C_CHAIN_COUNT)
    )
    leaf_depth = FXMSS_HEIGHT - leaf_height
    auth = b"".join(
        fxmss_node(pk_seed, sk_seed, (leaf_index >> j) ^ 1, leaf_height + j, shape, depth)
        for j in range(leaf_depth)
    )
    idx_size = ceildiv(min(leaf_depth, 64), 8)
    sig = bytes([leaf_height]) + r + leaf_index.to_bytes(idx_size, "big") + wots + auth
    return pk, sig


def verify_sig(pk: bytes, msg: bytes, ctx: bytes, sig: bytes, pad_len: int) -> tuple[bool, str]:
    if len(pk) != 48 or len(ctx) > 255 or not sig:
        return False, "bad-header"
    pk_seed, sl_root, sf_root = pk[:16], pk[16:32], pk[32:48]
    indicator = sig[0]
    if indicator == FXMSS_HEIGHT:
        if len(sig) != 5777:
            return False, "bad-sl-len"
        r = sig[1:17]
        bound = bytes([0, len(ctx)]) + ctx + sf_root + msg
        digest = h_msg_sl(r, pk_seed, sl_root, bound)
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
            d1 = base_2b(cur, 4, WOTS_TW_CHAIN_COUNT1)
            cs = WOTS_TW_CHECKSUM_MAX - sum(d1)
            d2 = base_2b((cs << 4).to_bytes(2, "big"), 4, WOTS_TW_CHAIN_COUNT2)
            digits = d1 + d2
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
        return (cur == sl_root), ("ACCEPT" if cur == sl_root else "sl-root-mismatch")

    leaf_height = indicator
    leaf_depth = FXMSS_HEIGHT - leaf_height
    idx_size = ceildiv(min(leaf_depth, 64), 8)
    expected_len = 1 + 16 + idx_size + 2 + 512 + 16 * leaf_depth
    if len(sig) != expected_len:
        return False, "bad-sf-len"
    r = sig[1:17]
    leaf_index = int.from_bytes(sig[17 : 17 + idx_size], "big")
    if leaf_depth < 64 and leaf_index >= (1 << leaf_depth):
        return False, "index-oob"
    off = 17 + idx_size
    ctr = int.from_bytes(sig[off : off + 2], "big")
    bound = bytes([0, len(ctx)]) + ctx + sl_root + msg
    digest = h_msg_sf(r, pk_seed, sf_root, leaf_height, leaf_index, bound)
    h = h_grind(pk_seed, leaf_height, leaf_index, digest, ctr, pad_len)
    digits = base_2b(h, 4, WOTS_C_CHAIN_COUNT)
    s = sum(digits)
    if s != WOTS_C_CONSTANT_SUM:
        return False, f"grind-sum={s}!=240"
    tips = []
    for ci, d in enumerate(digits):
        node = sig[off + 2 + ci * 16 : off + 2 + (ci + 1) * 16]
        tips.append(wots_c_chain(pk_seed, node, d, CHAIN_MAX - d, leaf_height, leaf_index, ci))
    node = thash(pk_seed, adrs(leaf_height, leaf_index, SF_WOTS_C_PK), b"".join(tips))
    auth = sig[off + 514 :]
    for k in range(leaf_depth):
        sib = auth[k * 16 : (k + 1) * 16]
        parent = leaf_index >> (k + 1)
        pair = (sib + node) if ((leaf_index >> k) & 1) else (node + sib)
        node = thash(pk_seed, adrs(leaf_height + k + 1, parent, SF_FXMSS_TREE), pair)
    if node != sf_root:
        return False, "sf-root-mismatch"
    return True, "ACCEPT"


def main() -> None:
    vec_path = Path(sys.argv[1])
    data = json.loads(vec_path.read_text())
    print("=== Part 1: Rigidity/rue-shrincs vectors/vectors.json (15 stateful + 3 stateless) ===")
    sf_ok4 = sf_rej8 = sl_ok4 = sl_ok8 = 0
    for v in data["vectors"]:
        pk = bytes.fromhex(v["public_key"])
        msg = bytes.fromhex(v["message_hash"])
        sig = bytes.fromhex(v["signature"])
        kind = "stateless" if sig[0] == 255 else f"stateful(h={sig[0]},d={255-sig[0]})"
        ok4, r4 = verify_sig(pk, msg, b"", sig, pad_len=4)
        ok8, r8 = verify_sig(pk, msg, b"", sig, pad_len=8)
        print(f"  {v['name']:<22} {kind:<20} len={len(sig):<4} | pad=4: {r4:<18} | pad=8: {r8}")
        if sig[0] == 255:
            sl_ok4 += int(ok4)
            sl_ok8 += int(ok8)
        else:
            sf_ok4 += int(ok4)
            sf_rej8 += int(not ok8)
    print(f"Summary Part 1: stateful pad=4 accept={sf_ok4}/15, pad=8 reject={sf_rej8}/15; stateless pad=4 accept={sl_ok4}/3, pad=8 accept={sl_ok8}/3")

    print("\n=== Part 2: Bidirectional signing on 32-byte messages (empty ctx) ===")
    seed = bytes(range(48))
    cases = [
        ("UXMSS d=1 ctr=0", 0, 1, 0),
        ("UXMSS d=8 ctr=7", 0, 8, 7),
        ("UXMSS d=8 ctr=8", 0, 8, 8),
        ("UXMSS d=64 ctr=63", 0, 64, 63),
        ("UXMSS d=255 ctr=255", 0, 255, 255),
        ("BXMSS d=3 ctr=0", 1, 3, 0),
        ("BXMSS d=3 ctr=7", 1, 3, 7),
    ]
    for idx, (label, shape, depth, ctr) in enumerate(cases):
        msg = hashlib.sha256(f"rue-r1-hgrind-test-{idx}".encode()).digest()
        # Signed by R1 (pad=8)
        pk8, sig8 = sign_stateful(seed, shape, depth, ctr, msg, b"", pad_len=8)
        ok8_on_8, r8_on_8 = verify_sig(pk8, msg, b"", sig8, pad_len=8)
        ok8_on_4, r8_on_4 = verify_sig(pk8, msg, b"", sig8, pad_len=4)
        # Signed by rue-shrincs (pad=4)
        pk4, sig4 = sign_stateful(seed, shape, depth, ctr, msg, b"", pad_len=4)
        assert pk4 == pk8
        ok4_on_4, r4_on_4 = verify_sig(pk4, msg, b"", sig4, pad_len=4)
        ok4_on_8, r4_on_8 = verify_sig(pk4, msg, b"", sig4, pad_len=8)
        assert ok8_on_8 and not ok8_on_4 and ok4_on_4 and not ok4_on_8
        print(f"  {label:<18} | R1 sig -> pad=8:{r8_on_8}, pad=4:{r8_on_4:<18} | Rue sig -> pad=4:{r4_on_4}, pad=8:{r4_on_8}")

    print("\n=== Part 3: Static check of compiled CLVM bytecode (build/*.rue.hex) ===")
    for name in ("verify.rue.hex", "p2_shrincs.rue.hex"):
        raw = bytes.fromhex((vec_path.parent.parent / "build" / name).read_text().strip())
        # In CLVM serialization, 4-byte atom 0x00000000 is 0x84 00 00 00 00,
        # 8-byte atom 0x0000000000000000 is 0x88 00 00 00 00 00 00 00 00.
        # In stateful H_grind: (q . 22) = 0xff 0x01 0x16, followed by digest expr, then (q . 0x00000000) = 0xff 0x01 0x84 00 00 00 00.
        has_q22 = b"\xff\x01\x16" in raw
        has_q4z = b"\xff\x01\x84\x00\x00\x00\x00" in raw
        print(f"  build/{name:<18} bytes={len(raw)} contains (q . 22): {has_q22}, contains (q . 0x00000000): {has_q4z}")


if __name__ == "__main__":
    main()
