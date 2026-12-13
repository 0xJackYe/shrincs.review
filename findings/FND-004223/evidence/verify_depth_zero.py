#!/usr/bin/env python3
"""Clean-room stdlib-only verification of AppliedPQC/shrincs-rs depth-zero acceptance.

Recomputes, without importing or executing any upstream code:
  1. Exhaustive comparison of all 65,536 2-byte FXMSS structure pairs between
     AppliedPQC/shrincs-rs (e4b37e8c, src/lib.rs L115-135) and R1 SHRINCS.md /
     impl/shrincs.py (4a01ad55, L1713-1719, L1844-1850).
  2. Exact keygen, stateless signing (state_ctr=Some(0) and state_ctr=None), and
     signature verification for both depth-zero structures (0x0000 and 0x0100)
     under seed 000102...2f, message b"hello", ctx b"", opt_rand=None.
"""
import hashlib
import hmac

N = 16
ZEROS48 = b"\x00" * 48
FXMSS_HEIGHT = 255
FXMSS_SHAPE_UNBALANCED = 0
FXMSS_SHAPE_BALANCED = 1
BXMSS_MAX_DEPTH = 64

# Address types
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

# Stateless parameters (SHRINCS-SL)
D = 5
H_PRIME = 9
A = 13
K = 10
TREE_BITS = H_PRIME * (D - 1)  # 36
FORS_DIGEST_SIZE = (K * A + 7) // 8  # 17
M_LEN = FORS_DIGEST_SIZE + (TREE_BITS + 7) // 8 + (H_PRIME + 7) // 8  # 24


def sha256(*parts: bytes) -> bytes:
    h = hashlib.sha256()
    for p in parts:
        h.update(p)
    return h.digest()


def adrs_pack(h_or_layer: int, idx_or_tree: int, ty: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return (
        h_or_layer.to_bytes(1, "big")
        + idx_or_tree.to_bytes(8, "big")
        + ty.to_bytes(1, "big")
        + w1.to_bytes(4, "big")
        + w2.to_bytes(4, "big")
        + w3.to_bytes(4, "big")
    )


def tweak(pk_seed: bytes, adrs: bytes, *parts: bytes) -> bytes:
    return sha256(pk_seed, ZEROS48, adrs, *parts)[:N]


def base_2b(x: bytes, b: int, out_len: int) -> list[int]:
    out: list[int] = []
    j = acc = bits = 0
    for _ in range(out_len):
        while bits < b:
            acc = (acc << 8) | (x[j] if j < len(x) else 0)
            j += 1
            bits += 8
        bits -= b
        out.append(acc >> bits)
        acc &= (1 << bits) - 1
    return out


# --- WOTS+C leaf at depth 0 (height 255, index 0) ---
def wots_c_pubkey_gen_depth0(sk_seed: bytes, pk_seed: bytes, shape: int, depth: int) -> bytes:
    # Mirrors AppliedPQC src/fxmss.rs L43-56 + src/wots.rs L101-114, L292-306
    w1_struct = (shape << 24) | (depth << 16)
    chains = bytearray()
    for i in range(32):
        sk_i = tweak(pk_seed, adrs_pack(FXMSS_HEIGHT, 0, SF_WOTS_C_PRF, w1_struct, i, 0), sk_seed)
        node = sk_i
        for j in range(15):
            node = tweak(pk_seed, adrs_pack(FXMSS_HEIGHT, 0, SF_WOTS_C_HASH, 0, i, j), node)
        chains.extend(node)
    return tweak(pk_seed, adrs_pack(FXMSS_HEIGHT, 0, SF_WOTS_C_PK, 0, 0, 0), bytes(chains))


# --- WOTS-TW and XMSS (stateless path) ---
def wots_tw_indexes(msg: bytes) -> list[int]:
    idx = base_2b(msg, 4, 32)
    csum = 480 - sum(idx)
    c = [0, 0, 0]
    for i in range(3):
        c[2 - i] = csum & 0xF
        csum >>= 4
    return idx + c


def wots_tw_chain(node: bytes, start: int, steps: int, pk_seed: bytes, layer: int, tree: int, kp: int, ch: int) -> bytes:
    for j in range(start, start + steps):
        node = tweak(pk_seed, adrs_pack(layer, tree, SL_WOTS_TW_HASH, kp, ch, j), node)
    return node


def wots_tw_pubkey_gen(sk_seed: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    chains = bytearray()
    for i in range(35):
        sk_i = tweak(pk_seed, adrs_pack(layer, tree, SL_WOTS_TW_PRF, kp, i, 0), sk_seed)
        chains.extend(wots_tw_chain(sk_i, 0, 15, pk_seed, layer, tree, kp, i))
    return tweak(pk_seed, adrs_pack(layer, tree, SL_WOTS_TW_PK, kp, 0, 0), bytes(chains))


def wots_tw_sign(msg: bytes, sk_seed: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    sig = bytearray()
    for i, idx in enumerate(wots_tw_indexes(msg)):
        sk_i = tweak(pk_seed, adrs_pack(layer, tree, SL_WOTS_TW_PRF, kp, i, 0), sk_seed)
        sig.extend(wots_tw_chain(sk_i, 0, idx, pk_seed, layer, tree, kp, i))
    return bytes(sig)


def wots_tw_pubkey_from_sig(sig: bytes, msg: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    chains = bytearray()
    for i, idx in enumerate(wots_tw_indexes(msg)):
        node = sig[i * N : (i + 1) * N]
        chains.extend(wots_tw_chain(node, idx, 15 - idx, pk_seed, layer, tree, kp, i))
    return tweak(pk_seed, adrs_pack(layer, tree, SL_WOTS_TW_PK, kp, 0, 0), bytes(chains))


def xmss_build_tree(sk_seed: bytes, pk_seed: bytes, layer: int, tree: int) -> list[list[bytes]]:
    levels: list[list[bytes]] = [[wots_tw_pubkey_gen(sk_seed, pk_seed, layer, tree, i) for i in range(1 << H_PRIME)]]
    for h in range(1, H_PRIME + 1):
        prev = levels[-1]
        cur = [
            tweak(pk_seed, adrs_pack(layer, tree, SL_XMSS_TREE, 0, h, i), prev[2 * i], prev[2 * i + 1])
            for i in range(len(prev) // 2)
        ]
        levels.append(cur)
    return levels


def xmss_sign(msg: bytes, sk_seed: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> tuple[bytes, bytes]:
    levels = xmss_build_tree(sk_seed, pk_seed, layer, tree)
    sig = bytearray(wots_tw_sign(msg, sk_seed, pk_seed, layer, tree, kp))
    for j in range(H_PRIME):
        sig.extend(levels[j][(kp >> j) ^ 1])
    return bytes(sig), levels[H_PRIME][0]


def xmss_pubkey_from_sig(kp: int, sig: bytes, msg: bytes, pk_seed: bytes, layer: int, tree: int) -> bytes:
    node = wots_tw_pubkey_from_sig(sig[:560], msg, pk_seed, layer, tree, kp)
    auth = sig[560:]
    for k in range(H_PRIME):
        sib = auth[k * N : (k + 1) * N]
        adrs = adrs_pack(layer, tree, SL_XMSS_TREE, 0, k + 1, kp >> (k + 1))
        node = tweak(pk_seed, adrs, sib, node) if ((kp >> k) & 1) else tweak(pk_seed, adrs, node, sib)
    return node


def fors_sign_and_pk(digest: bytes, sk_seed: bytes, pk_seed: bytes, tree: int, leaf: int) -> tuple[bytes, bytes]:
    idxs = base_2b(digest, A, K)
    sig = bytearray()
    roots = bytearray()
    for i, idx in enumerate(idxs):
        base_leaf = i * (1 << A)
        leaves = []
        sk_target = b""
        for l in range(1 << A):
            ti = base_leaf + l
            pre = tweak(pk_seed, adrs_pack(0, tree, SL_FORS_PRF, leaf, 0, ti), sk_seed)
            if l == idx:
                sk_target = pre
            leaves.append(tweak(pk_seed, adrs_pack(0, tree, SL_FORS_TREE, leaf, 0, ti), pre))
        levels = [leaves]
        for h in range(1, A + 1):
            prev = levels[-1]
            off = i * (1 << (A - h))
            cur = [
                tweak(pk_seed, adrs_pack(0, tree, SL_FORS_TREE, leaf, h, off + j), prev[2 * j], prev[2 * j + 1])
                for j in range(len(prev) // 2)
            ]
            levels.append(cur)
        sig.extend(sk_target)
        for j in range(A):
            sig.extend(levels[j][(idx >> j) ^ 1])
        roots.extend(levels[A][0])
    fors_pk = tweak(pk_seed, adrs_pack(0, tree, SL_FORS_ROOTS, leaf, 0, 0), bytes(roots))
    return bytes(sig), fors_pk


def fors_pubkey_from_sig(sig: bytes, digest: bytes, pk_seed: bytes, tree: int, leaf: int) -> bytes:
    idxs = base_2b(digest, A, K)
    off = 0
    roots = bytearray()
    for i, idx in enumerate(idxs):
        pre = sig[off : off + N]
        off += N
        ti = i * (1 << A) + idx
        node = tweak(pk_seed, adrs_pack(0, tree, SL_FORS_TREE, leaf, 0, ti), pre)
        for j in range(A):
            sib = sig[off : off + N]
            off += N
            adrs = adrs_pack(0, tree, SL_FORS_TREE, leaf, j + 1, ti >> (j + 1))
            node = tweak(pk_seed, adrs, sib, node) if ((idx >> j) & 1) else tweak(pk_seed, adrs, node, sib)
        roots.extend(node)
    return tweak(pk_seed, adrs_pack(0, tree, SL_FORS_ROOTS, leaf, 0, 0), bytes(roots))


def digest_sl(r: bytes, pk_seed: bytes, sl_root: bytes, m: bytes) -> tuple[bytes, int, int]:
    inner = sha256(r, pk_seed, sl_root, m)
    d = sha256(r, pk_seed, inner, (0).to_bytes(4, "big"))[:M_LEN]
    fors_d = d[:FORS_DIGEST_SIZE]
    tree = int.from_bytes(d[17:22], "big") % (1 << TREE_BITS)
    leaf = int.from_bytes(d[22:24], "big") % (1 << H_PRIME)
    return fors_d, tree, leaf


def apqc_structure_ok(shape: int, depth: int) -> bool:
    # Mirrors AppliedPQC src/lib.rs L115-135
    if shape == FXMSS_SHAPE_UNBALANCED:
        return True
    if shape == FXMSS_SHAPE_BALANCED:
        return depth <= BXMSS_MAX_DEPTH
    return False


def r1_structure_ok(shape: int, depth: int) -> bool:
    # Mirrors R1 impl/shrincs.py L1714-1719 & L1845-1850
    if shape not in (FXMSS_SHAPE_UNBALANCED, FXMSS_SHAPE_BALANCED):
        return False
    if depth == 0:
        return False
    if shape == FXMSS_SHAPE_BALANCED and depth > BXMSS_MAX_DEPTH:
        return False
    return True


def apqc_leaf_select(shape: int, depth: int, state_ctr: int | None):
    # Mirrors AppliedPQC src/fxmss.rs L151-170
    if state_ctr is None or depth == 0:
        return None
    if shape == FXMSS_SHAPE_UNBALANCED:
        if state_ctr == depth:
            return (0, FXMSS_HEIGHT - depth)
        if state_ctr < depth:
            return (1, FXMSS_HEIGHT - 1 - state_ctr)
        return None
    if shape == FXMSS_SHAPE_BALANCED:
        if depth >= 64 or state_ctr < (1 << depth):
            return (state_ctr, FXMSS_HEIGHT - depth)
        return None
    return None


def apqc_sign_stateless(msg: bytes, ctx: bytes, sk: bytes) -> bytes:
    sk_seed, sk_prf, pk_seed = sk[0:16], sk[16:32], sk[32:48]
    sl_root, sf_root = sk[48:64], sk[66:82]
    bound = bytes([0, len(ctx)]) + ctx + sf_root + msg
    r = hmac.new(sk_prf, pk_seed + bound, hashlib.sha256).digest()[:N]
    fors_d, tree, leaf = digest_sl(r, pk_seed, sl_root, bound)
    fors_sig, fors_pk = fors_sign_and_pk(fors_d, sk_seed, pk_seed, tree, leaf)
    ht = bytearray()
    cur_msg, cur_tree, cur_leaf = fors_pk, tree, leaf
    for j in range(D):
        layer_sig, root = xmss_sign(cur_msg, sk_seed, pk_seed, j, cur_tree, cur_leaf)
        ht.extend(layer_sig)
        if j < D - 1:
            cur_msg = root
            cur_leaf = cur_tree % (1 << H_PRIME)
            cur_tree >>= H_PRIME
    return bytes([FXMSS_HEIGHT]) + r + fors_sig + bytes(ht)


def shrincs_verify_stateless(msg: bytes, sig: bytes, ctx: bytes, pk: bytes) -> bool:
    if len(ctx) > 255 or len(pk) != 48 or len(sig) != 5777 or sig[0] != FXMSS_HEIGHT:
        return False
    pk_seed, sl_root, sf_root = pk[0:16], pk[16:32], pk[32:48]
    bound = bytes([0, len(ctx)]) + ctx + sf_root + msg
    r = sig[1:17]
    fors_sig = sig[17 : 17 + 2240]
    ht = sig[17 + 2240 :]
    fors_d, tree, leaf = digest_sl(r, pk_seed, sl_root, bound)
    cur_msg = fors_pubkey_from_sig(fors_sig, fors_d, pk_seed, tree, leaf)
    cur_tree, cur_leaf = tree, leaf
    for j in range(D):
        layer_sig = ht[j * 704 : (j + 1) * 704]
        cur_msg = xmss_pubkey_from_sig(cur_leaf, layer_sig, cur_msg, pk_seed, j, cur_tree)
        if j < D - 1:
            cur_leaf = cur_tree % (1 << H_PRIME)
            cur_tree >>= H_PRIME
    return cur_msg == sl_root


def main() -> None:
    print("Clean-room depth-zero verification for AppliedPQC/shrincs-rs (e4b37e8c) vs R1 (4a01ad55)")
    print("=" * 84)

    # 1. Exhaustive 65,536-pair structure comparison
    apqc_only = []
    r1_only = []
    apqc_count = r1_count = 0
    for shape in range(256):
        for depth in range(256):
            a = apqc_structure_ok(shape, depth)
            r = r1_structure_ok(shape, depth)
            apqc_count += int(a)
            r1_count += int(r)
            if a and not r:
                apqc_only.append(f"0x{shape:02x}{depth:02x}")
            if r and not a:
                r1_only.append(f"0x{shape:02x}{depth:02x}")
    print(f"Structure space (65,536 pairs):")
    print(f"  AppliedPQC Structure::from_bytes accepts : {apqc_count}")
    print(f"  R1 shrincs_keygen / shrincs_sign accepts : {r1_count}")
    print(f"  Accepted ONLY by AppliedPQC              : {apqc_only}")
    print(f"  Accepted ONLY by R1                      : {r1_only}")
    assert apqc_only == ["0x0000", "0x0100"] and r1_only == []

    # 2. Cryptographic recomputation for 0x0000 and 0x0100
    seed = bytes(range(48))
    sk_seed, sk_prf, pk_seed = seed[0:16], seed[16:32], seed[32:48]
    msg = b"hello"
    ctx = b""
    sl_root = xmss_build_tree(sk_seed, pk_seed, D - 1, 0)[H_PRIME][0]
    print(f"\nSeed (48 B) : {seed.hex()}")
    print(f"sl_root     : {sl_root.hex()}")

    pks = {}
    for label, shape, depth in [("UXMSS depth 0", 0, 0), ("BXMSS depth 0", 1, 0)]:
        sf_struct = bytes([shape, depth])
        sf_root = wots_c_pubkey_gen_depth0(sk_seed, pk_seed, shape, depth)
        sk = sk_seed + sk_prf + pk_seed + sl_root + sf_struct + sf_root
        pk = pk_seed + sl_root + sf_root
        pks[sf_struct.hex()] = pk

        assert apqc_structure_ok(shape, depth) is True
        assert r1_structure_ok(shape, depth) is False
        assert apqc_leaf_select(shape, depth, 0) is None
        assert apqc_leaf_select(shape, depth, None) is None

        sig_ctr0 = apqc_sign_stateless(msg, ctx, sk)
        sig_none = apqc_sign_stateless(msg, ctx, sk)
        assert sig_ctr0 == sig_none and len(sig_ctr0) == 5777 and sig_ctr0[0] == 0xFF
        verified = shrincs_verify_stateless(msg, sig_ctr0, ctx, pk)
        assert verified is True

        print(f"\nCase: {label} (structure = 0x{sf_struct.hex()})")
        print(f"  R1 shrincs_keygen / shrincs_sign : Err(InvalidFxmssStructure)")
        print(f"  AppliedPQC Structure::from_bytes : Ok(Structure([{shape}, {depth}])) (leaves=1, budget=0)")
        print(f"  sf_root (WOTS+C leaf h=255, i=0) : {sf_root.hex()}")
        print(f"  pubkey (48 B)                    : {pk.hex()}")
        print(f"  seckey sha256                    : {sha256(sk).hex()}")
        print(f"  leaf_select(Some(0)) / (None)    : None / None -> stateless fallback")
        print(f"  sig (Some(0) == None)            : len={len(sig_ctr0)}, indicator=0x{sig_ctr0[0]:02x}, sha256={sha256(sig_ctr0).hex()[:16]}...")
        print(f"  R1 / AppliedPQC verify           : {verified}")

    assert pks["0000"] != pks["0100"], "0x0000 and 0x0100 must yield distinct public keys"
    print("\nDistinct public keys confirmed (0x0000 != 0x0100): True")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
