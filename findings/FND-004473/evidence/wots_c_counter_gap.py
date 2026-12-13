#!/usr/bin/env python3
"""Clean-room verification of the WOTS+C 16-bit grinding-counter coverage gap
in PIN-R1-bip-vectors (vectors/signatures_valid.csv at SHRINCS/shrincs-bip 4a01ad55).

Stdlib only; written from the R1 SHRINCS specification equations.
"""

import csv
import hashlib
import io
from binascii import unhexlify
from math import comb

KEYGEN_FP = "bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a"
SIGS_FP = "d63891b6bbc7076b8e7b2b7e8c8e6a8ed346d45f1b2f77c2d37f49a9e21c364a"


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def hmac_sha256(key: bytes, msg: bytes) -> bytes:
    padded = key + bytes(64 - len(key))
    ipad = bytes(b ^ 0x36 for b in padded)
    opad = bytes(b ^ 0x5C for b in padded)
    return sha256(opad + sha256(ipad + msg))


def ceildiv(a: int, b: int) -> int:
    return (a + b - 1) // b


def base_2b(x: bytes, b: int, out_len: int) -> list[int]:
    out = []
    j = 0
    bits = 0
    acc = 0
    for _ in range(out_len):
        while bits < b:
            acc = (acc << 8) + (x[j] if j < len(x) else 0)
            j += 1
            bits += 8
        bits -= b
        out.append(acc >> bits)
        acc %= 1 << bits
    return out


def pack_adrs(h: int, idx: int, typ: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return (
        h.to_bytes(1, "big")
        + idx.to_bytes(8, "big")
        + typ.to_bytes(1, "big")
        + w1.to_bytes(4, "big")
        + w2.to_bytes(4, "big")
        + w3.to_bytes(4, "big")
    )


def th(pk_seed: bytes, adrs: bytes, body: bytes) -> bytes:
    return sha256(pk_seed + bytes(48) + adrs + body)[:16]


def h_grind_spec(pk_seed: bytes, nh: int, ni: int, digest: bytes, ctr: int, mode: str = "spec") -> bytes:
    a10 = nh.to_bytes(1, "big") + ni.to_bytes(8, "big") + bytes([22])
    if mode == "1byte_hgrind":
        ctr_bytes = bytes(1) + bytes([ctr & 0xFF])
    elif mode == "little_endian":
        ctr_bytes = ctr.to_bytes(2, "little")
    else:
        ctr_bytes = ctr.to_bytes(2, "big")
    return sha256(pk_seed + bytes(48) + a10 + digest + bytes(8) + ctr_bytes)[:16]


def wots_tw_indexes(msg: bytes) -> list[int]:
    m = base_2b(msg, 4, 32)
    csum = 480 - sum(m)
    return m + [(csum >> (4 * (2 - i))) & 0xF for i in range(3)]


def wots_tw_chain(node: bytes, start: int, stop: int, pk_seed: bytes, layer: int, tree: int, kp: int, chain: int) -> bytes:
    for j in range(start, stop):
        node = th(pk_seed, pack_adrs(layer, tree, 0, kp, chain, j), node)
    return node


def wots_tw_pk(sk_seed: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    tips = []
    for i in range(35):
        sk = th(pk_seed, pack_adrs(layer, tree, 5, kp, i, 0), sk_seed)
        tips.append(wots_tw_chain(sk, 0, 15, pk_seed, layer, tree, kp, i))
    return th(pk_seed, pack_adrs(layer, tree, 1, kp, 0, 0), b"".join(tips))


def wots_tw_sign(msg: bytes, sk_seed: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    idxs = wots_tw_indexes(msg)
    out = []
    for i in range(35):
        sk = th(pk_seed, pack_adrs(layer, tree, 5, kp, i, 0), sk_seed)
        out.append(wots_tw_chain(sk, 0, idxs[i], pk_seed, layer, tree, kp, i))
    return b"".join(out)


def wots_tw_pk_from_sig(sig: bytes, msg: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    idxs = wots_tw_indexes(msg)
    tips = [
        wots_tw_chain(sig[i * 16 : (i + 1) * 16], idxs[i], 15, pk_seed, layer, tree, kp, i)
        for i in range(35)
    ]
    return th(pk_seed, pack_adrs(layer, tree, 1, kp, 0, 0), b"".join(tips))


def xmss_node(sk_seed: bytes, idx: int, h: int, pk_seed: bytes, layer: int, tree: int) -> bytes:
    if h == 0:
        return wots_tw_pk(sk_seed, pk_seed, layer, tree, idx)
    l = xmss_node(sk_seed, idx << 1, h - 1, pk_seed, layer, tree)
    r = xmss_node(sk_seed, (idx << 1) + 1, h - 1, pk_seed, layer, tree)
    return th(pk_seed, pack_adrs(layer, tree, 2, 0, h, idx), l + r)


def xmss_sign(msg: bytes, sk_seed: bytes, kp: int, pk_seed: bytes, layer: int, tree: int) -> bytes:
    sig = wots_tw_sign(msg, sk_seed, pk_seed, layer, tree, kp)
    auth = [xmss_node(sk_seed, (kp >> j) ^ 1, j, pk_seed, layer, tree) for j in range(9)]
    return sig + b"".join(auth)


def xmss_pk_from_sig(kp: int, sig: bytes, msg: bytes, pk_seed: bytes, layer: int, tree: int) -> bytes:
    node = wots_tw_pk_from_sig(sig[:560], msg, pk_seed, layer, tree, kp)
    auth = sig[560:]
    for k in range(9):
        sib = auth[k * 16 : (k + 1) * 16]
        adrs = pack_adrs(layer, tree, 2, 0, k + 1, kp >> (k + 1))
        node = th(pk_seed, adrs, (sib + node) if ((kp >> k) & 1) else (node + sib))
    return node


def wots_c_chain(node: bytes, start: int, stop: int, pk_seed: bytes, nh: int, ni: int, chain: int) -> bytes:
    for j in range(start, stop):
        node = th(pk_seed, pack_adrs(nh, ni, 16, 0, chain, j), node)
    return node


def wots_c_pk(sk_seed: bytes, pk_seed: bytes, nh: int, ni: int, shape: int, depth: int) -> bytes:
    w1 = (shape << 24) + (depth << 16)
    tips = []
    for i in range(32):
        sk = th(pk_seed, pack_adrs(nh, ni, 21, w1, i, 0), sk_seed)
        tips.append(wots_c_chain(sk, 0, 15, pk_seed, nh, ni, i))
    return th(pk_seed, pack_adrs(nh, ni, 17, 0, 0, 0), b"".join(tips))


def fxmss_node(sk_seed: bytes, ni: int, nh: int, pk_seed: bytes, shape: int, depth: int) -> bytes:
    nd = 255 - nh
    if nd == depth or (shape == 0 and ni == 1):
        return wots_c_pk(sk_seed, pk_seed, nh, ni, shape, depth)
    l = fxmss_node(sk_seed, ni << 1, nh - 1, pk_seed, shape, depth)
    r = fxmss_node(sk_seed, (ni << 1) + 1, nh - 1, pk_seed, shape, depth)
    return th(pk_seed, pack_adrs(nh, ni, 18, 0, 0, 0), l + r)


def fors_node(sk_seed: bytes, ni: int, nh: int, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    if nh == 0:
        pre = th(pk_seed, pack_adrs(layer, tree, 6, kp, 0, ni), sk_seed)
        return th(pk_seed, pack_adrs(layer, tree, 3, kp, 0, ni), pre)
    l = fors_node(sk_seed, ni << 1, nh - 1, pk_seed, layer, tree, kp)
    r = fors_node(sk_seed, (ni << 1) + 1, nh - 1, pk_seed, layer, tree, kp)
    return th(pk_seed, pack_adrs(layer, tree, 3, kp, nh, ni), l + r)


def shrincs_keygen(seed: bytes, struct: bytes) -> tuple[bytes, bytes]:
    shape, depth = struct[0], struct[1]
    sk_seed, sk_prf, pk_seed = seed[:16], seed[16:32], seed[32:48]
    sl_root = xmss_node(sk_seed, 0, 9, pk_seed, 4, 0)
    sf_root = fxmss_node(sk_seed, 0, 255, pk_seed, shape, depth)
    return sk_seed + sk_prf + pk_seed + sl_root + struct + sf_root, pk_seed + sl_root + sf_root


def shrincs_sign(
    msg: bytes,
    ctx: bytes,
    seckey: bytes,
    ctr: int | None,
    opt_rand: bytes | None = None,
    signer_mode: str = "spec",
) -> bytes | None:
    sk_seed, sk_prf, pk_seed = seckey[0:16], seckey[16:32], seckey[32:48]
    sl_root, struct, sf_root = seckey[48:64], seckey[64:66], seckey[66:82]
    shape, depth = struct[0], struct[1]
    leaf_pos = None
    if ctr is not None:
        if shape == 0:
            if ctr == depth:
                leaf_pos = (0, 255 - depth)
            elif ctr < depth:
                leaf_pos = (1, 254 - ctr)
        elif shape == 1:
            if depth >= 64 or ctr < (1 << depth):
                leaf_pos = (ctr, 255 - depth)

    if leaf_pos is None:
        cmsg = bytes([0, len(ctx)]) + ctx + sf_root + msg
        orand = pk_seed if opt_rand is None else opt_rand
        r_val = hmac_sha256(sk_prf, orand + cmsg)[:16]
        dig = sha256(r_val + pk_seed + sha256(r_val + pk_seed + sl_root + cmsg) + bytes(4))
        fd = dig[:17]
        ti = int.from_bytes(dig[17:22], "big") % (1 << 36)
        li = int.from_bytes(dig[22:24], "big") % (1 << 9)
        idx_set = base_2b(fd, 13, 10)
        fsig = []
        froots = []
        for i in range(10):
            tidx = i * (1 << 13) + idx_set[i]
            pre = th(pk_seed, pack_adrs(0, ti, 6, li, 0, tidx), sk_seed)
            auth = [fors_node(sk_seed, (tidx >> j) ^ 1, j, pk_seed, 0, ti, li) for j in range(13)]
            fsig.append(pre + b"".join(auth))
            node = th(pk_seed, pack_adrs(0, ti, 3, li, 0, tidx), pre)
            for j in range(13):
                sib = auth[j]
                adrs = pack_adrs(0, ti, 3, li, j + 1, tidx >> (j + 1))
                node = th(pk_seed, adrs, (sib + node) if ((tidx >> j) & 1) else (node + sib))
            froots.append(node)
        cur_m = th(pk_seed, pack_adrs(0, ti, 4, li, 0, 0), b"".join(froots))
        cur_ti, cur_li = ti, li
        ht = []
        for j in range(5):
            ls = xmss_sign(cur_m, sk_seed, cur_li, pk_seed, j, cur_ti)
            cur_m = xmss_pk_from_sig(cur_li, ls, cur_m, pk_seed, j, cur_ti)
            cur_li = cur_ti % (1 << 9)
            cur_ti >>= 9
            ht.append(ls)
        return bytes([255]) + r_val + b"".join(fsig) + b"".join(ht)

    li, lh = leaf_pos
    bmsg = bytes([0, len(ctx)]) + ctx + sl_root + msg
    leaf = lh.to_bytes(1, "big") + li.to_bytes(8, "big")
    r_val = hmac_sha256(sk_prf + bytes([0xFF]) * 48, pk_seed + leaf + bmsg)[:16]
    md = sha256(r_val + pk_seed + sha256(r_val + pk_seed + sf_root + leaf + bmsg) + leaf)

    limit = 256 if signer_mode == "u8_loop" else (1 << 16)
    hmode = "1byte_hgrind" if signer_mode == "1byte_hgrind" else (
        "little_endian" if signer_mode == "little_endian" else "spec"
    )
    grind_ctr = None
    idxs = None
    for c in range(limit):
        ix = base_2b(h_grind_spec(pk_seed, lh, li, md, c, mode=hmode), 4, 32)
        if sum(ix) == 240:
            grind_ctr, idxs = c, ix
            break
    if grind_ctr is None or idxs is None:
        return None

    w1 = (shape << 24) + (depth << 16)
    wots = []
    for i in range(32):
        sk = th(pk_seed, pack_adrs(lh, li, 21, w1, i, 0), sk_seed)
        wots.append(wots_c_chain(sk, 0, idxs[i], pk_seed, lh, li, i))
    ld = 255 - lh
    auth = [fxmss_node(sk_seed, (li >> lvl) ^ 1, lh + lvl, pk_seed, shape, depth) for lvl in range(ld)]
    li_bytes = li.to_bytes(ceildiv(min(ld, 64), 8), "big")
    if signer_mode == "little_endian":
        ctr_wire = grind_ctr.to_bytes(2, "little")
    else:
        ctr_wire = grind_ctr.to_bytes(2, "big")
    return lh.to_bytes(1, "big") + r_val + li_bytes + ctr_wire + b"".join(wots) + b"".join(auth)


def shrincs_verify(msg: bytes, sig: bytes, ctx: bytes, pubkey: bytes, verifier_mode: str = "spec") -> bool:
    if len(ctx) > 255 or len(pubkey) != 48 or len(sig) == 0:
        return False
    pk_seed, sl_root, sf_root = pubkey[0:16], pubkey[16:32], pubkey[32:48]
    ind = sig[0]
    if ind == 255:
        if len(sig) != 5777:
            return False
        s = sig[1:]
        r_val = s[:16]
        fsig = s[16 : 16 + 2240]
        htsig = s[16 + 2240 :]
        cmsg = bytes([0, len(ctx)]) + ctx + sf_root + msg
        dig = sha256(r_val + pk_seed + sha256(r_val + pk_seed + sl_root + cmsg) + bytes(4))
        ti = int.from_bytes(dig[17:22], "big") % (1 << 36)
        li = int.from_bytes(dig[22:24], "big") % (1 << 9)
        idx_set = base_2b(dig[:17], 13, 10)
        froots = []
        for i in range(10):
            off = i * 16 * 14
            pre = fsig[off : off + 16]
            tidx = i * (1 << 13) + idx_set[i]
            node = th(pk_seed, pack_adrs(0, ti, 3, li, 0, tidx), pre)
            for j in range(13):
                sib = fsig[off + 16 * (j + 1) : off + 16 * (j + 2)]
                adrs = pack_adrs(0, ti, 3, li, j + 1, tidx >> (j + 1))
                node = th(pk_seed, adrs, (sib + node) if ((tidx >> j) & 1) else (node + sib))
            froots.append(node)
        cur_m = th(pk_seed, pack_adrs(0, ti, 4, li, 0, 0), b"".join(froots))
        cur_ti, cur_li = ti, li
        for j in range(5):
            ls = htsig[j * 704 : (j + 1) * 704]
            cur_m = xmss_pk_from_sig(cur_li, ls, cur_m, pk_seed, j, cur_ti)
            cur_li = cur_ti % (1 << 9)
            cur_ti >>= 9
        return cur_m == sl_root

    if not (548 <= len(sig) <= 4619):
        return False
    r_val = sig[1:17]
    lh = ind
    ld = 255 - lh
    li_len = ceildiv(min(ld, 64), 8)
    li = int.from_bytes(sig[17 : 17 + li_len], "big")
    if ld < 64 and li >= (1 << ld):
        return False
    fx = sig[17 + li_len :]
    if len(fx) != 2 + 512 + ld * 16:
        return False
    bmsg = bytes([0, len(ctx)]) + ctx + sl_root + msg
    leaf = lh.to_bytes(1, "big") + li.to_bytes(8, "big")
    md = sha256(r_val + pk_seed + sha256(r_val + pk_seed + sf_root + leaf + bmsg) + leaf)

    b0, b1 = fx[0], fx[1]
    hmode = "spec"
    if verifier_mode == "spec":
        ctr = (b0 << 8) | b1
    elif verifier_mode == "low_byte_only":
        ctr = b1
    elif verifier_mode == "sum_bytes":
        ctr = b0 + b1
    elif verifier_mode == "xor_bytes":
        ctr = b0 ^ b1
    elif verifier_mode == "wrong_shift4":
        ctr = (b0 << 4) | b1
    elif verifier_mode == "1byte_hgrind":
        ctr = (b0 << 8) | b1
        hmode = "1byte_hgrind"
    elif verifier_mode == "little_endian":
        ctr = (b0 << 8) | b1
        hmode = "little_endian"
    else:
        raise ValueError(verifier_mode)

    ix = base_2b(h_grind_spec(pk_seed, lh, li, md, ctr, mode=hmode), 4, 32)
    if sum(ix) != 240:
        return False
    tips = [
        wots_c_chain(fx[2 + i * 16 : 2 + (i + 1) * 16], ix[i], 15, pk_seed, lh, li, i)
        for i in range(32)
    ]
    node = th(pk_seed, pack_adrs(lh, li, 17, 0, 0, 0), b"".join(tips))
    auth = fx[514:]
    for lvl in range(ld):
        anc = li >> lvl
        parent = pack_adrs(lh + lvl + 1, anc >> 1, 18, 0, 0, 0)
        sib = auth[lvl * 16 : (lvl + 1) * 16]
        node = th(pk_seed, parent, (node + sib) if (anc % 2 == 0) else (sib + node))
    return node == sf_root


def num_messages_sum(w: int, l1: int, p: int) -> int:
    maxsum = l1 * (w - 1)
    if 2 * p > maxsum:
        p = maxsum - p
    return sum((-1) ** k * comb(l1, k) * comb(p + l1 - w * k - 1, l1 - 1) for k in range(p // w + 1))


def main() -> None:
    # 1. Reproduce keygen.csv fingerprint
    kg_inputs = [
        (b"bxmss-5", 1, 5),
        (b"bxmss-8", 1, 8),
        (b"uxmss-5", 0, 5),
        (b"uxmss-6", 0, 6),
        (b"uxmss-8", 0, 8),
        (b"uxmss-255", 0, 255),
    ]
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["seed", "structure", "seckey", "pubkey"])
    for label, shape, depth in kg_inputs:
        derived = (sha256(label + b"1") + sha256(label + b"2"))[:48]
        struct = bytes([shape, depth])
        sk, pk = shrincs_keygen(derived, struct)
        w.writerow([derived.hex(), struct.hex(), sk.hex(), pk.hex()])
    kg_fp = sha256(buf.getvalue().encode("utf-8")).hex()
    assert kg_fp == KEYGEN_FP, kg_fp
    print(f"keygen.csv SHA-256: {kg_fp} (matches PIN-R1-bip-vectors)")

    # 2. Reproduce signatures_valid.csv fingerprint and inspect counters
    sk_u6 = unhexlify(
        "9808b8a20a3985fe718939c9346d8965"
        "d46620508f040f53774de8070795a061"
        "759a6b5e090187b5ec68cd47e03b7339"
        "b001fdf281e15e0cdf8f43c54ebc8a96"
        "0006"
        "08aaad9493ab2c607c3c3addfa746b6b"
    )
    sk_b5 = unhexlify(
        "659f1db58b8e2d879fc3915ba778c93b"
        "62262cbc144bf4707d0705780ba2e2e8"
        "fd88bc133af444b91aa77bcd01bd27dd"
        "a8750154f486a3e00a563d51d96729ad"
        "0105"
        "d5dab9e1d2e67006791e40f0a8e5f1a9"
    )
    sk_u255 = unhexlify(
        "da5224d25101b32ec768fe5d206ec439"
        "c1fd6eedad5b4f07ead77a8a36b1158b"
        "18c9d2e2458f0582e6c6b00c8730d32e"
        "4f1e1570c8dba6513f40863fb1182bd0"
        "00ff"
        "3f9abe47a311611b9c19528571e21f23"
    )
    sig_inputs = [
        ("Row 1 (uxmss-6, ctr=0)", b"hello", b"", sk_u6, 0, None),
        ("Row 2 (uxmss-6, ctr=2)", b"hello", b"", sk_u6, 2, None),
        ("Row 3 (bxmss-5, ctr=22)", b"hello", b"", sk_b5, 22, None),
        ("Row 4 (stateless)", b"hello", b"", sk_u6, None, None),
        ("Row 5 (uxmss-255, ctr=64)", b"hello", b"", sk_u255, 64, None),
        ("Row 6 (uxmss-255, ctr=254)", b"hello", b"", sk_u255, 254, None),
    ]

    def build_csv(signer_mode: str = "spec") -> tuple[str | None, list[tuple[bytes, bytes, bytes, bytes]]]:
        sbuf = io.StringIO()
        sw = csv.writer(sbuf)
        sw.writerow(["seckey", "pubkey", "message", "ctx", "opt_rand", "state_ctr", "signature"])
        sigs = []
        for _, m, c, sk, ctr, orand in sig_inputs:
            sig = shrincs_sign(m, c, sk, ctr, orand, signer_mode=signer_mode)
            if sig is None:
                return None, []
            pk = sk[32:64] + sk[66:82]
            sw.writerow([sk.hex(), pk.hex(), m.hex(), c.hex(), "", "" if ctr is None else ctr, sig.hex()])
            sigs.append((m, c, pk, sig))
        return sha256(sbuf.getvalue().encode("utf-8")).hex(), sigs

    spec_fp, spec_sigs = build_csv("spec")
    assert spec_fp == SIGS_FP, spec_fp
    print(f"signatures_valid.csv SHA-256: {spec_fp} (matches PIN-R1-bip-vectors)")

    print("\n--- Published stateful WOTS+C grinding counters ---")
    for (label, _, _, _, ctr, _), (_, _, _, sig) in zip(sig_inputs, spec_sigs):
        if ctr is None:
            print(f"  {label}: stateless (no WOTS+C grinding counter)")
            continue
        ld = 255 - sig[0]
        li_len = ceildiv(min(ld, 64), 8)
        raw_ctr = sig[17 + li_len : 19 + li_len]
        val = int.from_bytes(raw_ctr, "big")
        print(f"  {label}: leaf_depth={ld}, wire=0x{raw_ctr.hex()}, value={val}, high_byte=0x{raw_ctr[0]:02x}")

    # 3. Exact combinatorics
    n_valid = num_messages_sum(16, 32, 240)
    p = n_valid / (1 << 128)
    p_ge256 = (1.0 - p) ** 256
    print("\n--- Exact WOTS+C grinding distribution ---")
    print(f"  n_valid = {n_valid}")
    print(f"  p = n_valid / 2^128 = {p:.10f} (mean trials = {1/p:.6f})")
    print(f"  Pr[counter >= 256] = (1 - p)^256 = {p_ge256:.8f} ({p_ge256 * 100:.4f}%, 1 in {1/p_ge256:.2f})")
    print(f"  Pr[all 5 rows < 256] = {(1.0 - p_ge256) ** 5:.6f} ({(1.0 - p_ge256) ** 5 * 100:.2f}%)")

    # 4. Concrete witness with counter >= 256 under official bxmss-5 key (keygen.csv row 1)
    pk_b5 = sk_b5[32:64] + sk_b5[66:82]
    wit_msg = b"msg-60"
    wit_sig = shrincs_sign(wit_msg, b"", sk_b5, 0, None, signer_mode="spec")
    assert wit_sig is not None and shrincs_verify(wit_msg, wit_sig, b"", pk_b5, "spec")
    wit_ctr = wit_sig[18:20]
    print(
        f"\n--- Concrete R1 witness (bxmss-5, state_ctr=0, msg={wit_msg!r}) ---\n"
        f"  wire_counter=0x{wit_ctr.hex()} ({int.from_bytes(wit_ctr, 'big')}), "
        f"sig_len={len(wit_sig)}, R={wit_sig[1:17].hex()}, spec_verify=True"
    )

    # 5. Malleated Row 1 signature (flip counter high byte 0x00 -> 0x01, i.e. 0x001e -> 0x011e)
    r1_msg, r1_ctx, r1_pk, r1_sig = spec_sigs[0]
    r1_mal = bytearray(r1_sig)
    assert r1_mal[18:20] == bytes([0x00, 0x1E])
    r1_mal[18] = 0x01
    r1_mal_b = bytes(r1_mal)
    assert not shrincs_verify(r1_msg, r1_mal_b, r1_ctx, r1_pk, "spec")

    # 6. Signer mutants
    print("\n--- Signer mutant matrix ---")
    for name, smode in [
        ("M1_signer_u8_loop (range(256))", "u8_loop"),
        ("M6_signer_1byte_hgrind", "1byte_hgrind"),
        ("C1_signer_little_endian (control)", "little_endian"),
    ]:
        mfp, _ = build_csv(smode)
        wsig = shrincs_sign(wit_msg, b"", sk_b5, 0, None, signer_mode=smode)
        wsig_spec_ok = wsig is not None and shrincs_verify(wit_msg, wsig, b"", pk_b5, "spec")
        print(
            f"  {name}: matches_official_fp={mfp == SIGS_FP}, "
            f"signs_witness={wsig is not None}, witness_passes_spec_verify={wsig_spec_ok}"
        )

    # 7. Verifier mutants
    print("\n--- Verifier mutant matrix ---")
    for name, vmode in [
        ("M2_verifier_low_byte_only", "low_byte_only"),
        ("M3_verifier_sum_bytes", "sum_bytes"),
        ("M4_verifier_xor_bytes", "xor_bytes"),
        ("M5_verifier_wrong_shift4", "wrong_shift4"),
        ("M6_verifier_1byte_hgrind", "1byte_hgrind"),
        ("C1_verifier_little_endian (control)", "little_endian"),
    ]:
        all_official = all(shrincs_verify(m, s, c, pk, vmode) for m, c, pk, s in spec_sigs)
        wit_ok = shrincs_verify(wit_msg, wit_sig, b"", pk_b5, vmode)
        mal_ok = shrincs_verify(r1_msg, r1_mal_b, r1_ctx, r1_pk, vmode)
        print(
            f"  {name}: passes_all_6_official={all_official}, "
            f"accepts_valid_ctr258={wit_ok}, accepts_malleated_row1_0x011e={mal_ok}"
        )


if __name__ == "__main__":
    main()
