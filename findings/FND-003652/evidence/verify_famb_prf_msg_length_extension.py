#!/usr/bin/env python3
"""
Standalone analytical & KAT verification for FND-003652 (LSE-004554):
Secret-prefix SHA-256 length extension in Family-B prf_msg + 16-byte stateful H_msg.

Verifies:
  1. Official PASS KAT SHRINCS-B_pass.rsp count=1: published 32B r0 equals raw secret-prefix
     SHA-256(sk_prf || pk_seed || pk_seed || msg || be32(0)) (NOT HMAC-SHA-256), and full
     stateful verification with 16B H_msg recovers pk_root bit-for-bit.
  2. 200/200 offline probability-1 predictions of r_ext(s) without sk_prf for |m0|=3 (|m_ext|=32B)
     and |m0|=32 (|m_ext|=96B), plus 50/50 cross-path stateful->stateless (ctr=0) predictions.
  3. End-to-end stateful EUF-CMA forgery on an arbitrary unqueried target m* with ZERO leaf reuse
     at reduced H_msg width t=24 bits (~2^12 work), transferring identically to full 128-bit
     H_msg at ~2^64 evals (~2^66.2-2^66.6 compressions memoryless PCS; ~2^42.7 BHT quantum).

Pure Python 3 stdlib only; executes no upstream binaries.
"""

import hashlib
import hmac
import struct

SHA256_K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]

N, R_LEN, W, L, SWN, HSF = 16, 32, 256, 16, 2040, 141
SF_WOTS_HASH, SF_WOTS_PK, SF_TREE, SF_WOTS_GRIND, SF_H_MSG, SF_WOTS_PRF, ROOT = 0, 1, 2, 3, 4, 5, 0x11


def _rotr(x, n):
    return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF


def sha256_compress(state, block):
    w = list(struct.unpack(">16I", block))
    for i in range(16, 64):
        s0 = _rotr(w[i - 15], 7) ^ _rotr(w[i - 15], 18) ^ (w[i - 15] >> 3)
        s1 = _rotr(w[i - 2], 17) ^ _rotr(w[i - 2], 19) ^ (w[i - 2] >> 10)
        w.append((w[i - 16] + s0 + w[i - 7] + s1) & 0xFFFFFFFF)
    a, b, c, d, e, f, g, h = state
    for i in range(64):
        ep1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
        ch = (e & f) ^ ((~e & 0xFFFFFFFF) & g)
        t1 = (h + ep1 + ch + SHA256_K[i] + w[i]) & 0xFFFFFFFF
        ep0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (ep0 + maj) & 0xFFFFFFFF
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & 0xFFFFFFFF, c, b, a, (t1 + t2) & 0xFFFFFFFF
    return tuple((s + v) & 0xFFFFFFFF for s, v in zip(state, (a, b, c, d, e, f, g, h)))


def md_pad(byte_len):
    return b"\x80" + b"\x00" * ((56 - (byte_len + 1)) % 64) + struct.pack(">Q", byte_len * 8)


def sha256_extend(digest_32, orig_padded_len, extension):
    st = struct.unpack(">8I", digest_32)
    data = extension + md_pad(orig_padded_len + len(extension))
    for off in range(0, len(data), 64):
        st = sha256_compress(st, data[off : off + 64])
    return struct.pack(">8I", *st)


def adrs(typ, kp=0, w1=0, w2=0):
    return struct.pack(">IIQIIII", 0, 0, 0, typ, kp, w1, w2)


def prf_msg_impl(sk_prf, pk_seed, opt_rand, message, is_ctr=False, ctr=0):
    base = bytearray(sk_prf + pk_seed + opt_rand)
    if is_ctr:
        base += struct.pack(">I", ctr)
    base += message + struct.pack(">I", 0)
    return hashlib.sha256(bytes(base)).digest()


def h_msg_sf(pk_seed, r, pk_root, message, trunc_bytes=N):
    return hashlib.sha256(pk_seed + b"\x00" * 48 + adrs(SF_H_MSG) + r + pk_root + message).digest()[:trunc_bytes]


def wots_chain(pk_seed, x, start, steps, kp, chain_idx):
    pref = pk_seed + b"\x00" * 48
    for step in range(start, start + steps):
        x = hashlib.sha256(pref + adrs(SF_WOTS_HASH, kp, chain_idx, step) + x).digest()[:N]
    return x


def verify_stateful_sig(pk_seed, pk_root, sig_bytes, message, q=1, trunc_bytes=N):
    pref = pk_seed + b"\x00" * 48
    sl_root = sig_bytes[0:16]
    r = sig_bytes[16:48]
    ctr = struct.unpack(">I", sig_bytes[48:52])[0]
    chains = [sig_bytes[52 + 16 * i : 52 + 16 * (i + 1)] for i in range(L)]
    auth = [sig_bytes[308 + 16 * i : 308 + 16 * (i + 1)] for i in range(q)]
    digest = h_msg_sf(pk_seed, r, pk_root, message, trunc_bytes)
    if trunc_bytes < N:
        digest = digest + b"\x00" * (N - trunc_bytes)
    digits = list(hashlib.sha256(pref + adrs(SF_WOTS_GRIND, q) + digest + struct.pack(">I", ctr)).digest()[:N])
    if sum(digits) != SWN:
        return False
    pks = [wots_chain(pk_seed, chains[i], digits[i], (W - 1) - digits[i], q, i) for i in range(L)]
    node = hashlib.sha256(pref + adrs(SF_WOTS_PK, q) + b"".join(pks)).digest()[:N]
    node = hashlib.sha256(pref + adrs(SF_TREE, 0, HSF - (q - 1), 0) + node + auth[0]).digest()[:N]
    for i in range(1, q):
        node = hashlib.sha256(pref + adrs(SF_TREE, 0, HSF - (q - 1 - i), 0) + auth[i] + node).digest()[:N]
    root = hashlib.sha256(pref + adrs(ROOT) + node + sl_root).digest()[:N]
    return root == pk_root


def main():
    sk = bytes.fromhex(
        "82fa52d562b7e746091e730e366d6215b780c7c35b7407baffc6794190835782"
        "f0e7eb207f53cd096f71dd728f2c081c8ca48cbeddd0e177e42bacc41efbf405"
        "86a4abe2d6843d69781f7d9e80b5ec61676af2690351fb38253dbe470f61e7e1"
    )
    sk_prf = sk[16:32]
    pk_seed = bytes.fromhex("86a4abe2d6843d69781f7d9e80b5ec61")
    pk_root = bytes.fromhex("676af2690351fb38253dbe470f61e7e1")
    msg_kat = bytes.fromhex("7eb9595745eef0fb6864e41ae567756a3a26df8efebf45323bb73c538c83477cf5")
    sig_kat = bytes.fromhex(
        "8ca48cbeddd0e177e42bacc41efbf405405f8bbaddf939a6caa56ef7a9703641"
        "ab19c7a292abe8b31ad4bef60bacfa21000008ff558651c4fe5326c24072fa35"
        "67d8da74a27b2fc45c92c732466d8cd01d7e8d0db75ec8fa46de640b2ce8400d"
        "ba86944ed3f16d7d06110422f3d5da643e303b771d3f04ffb0c7bb8a5325feda"
        "a390ccf4d0be075d88cbd062694937abe641d5af767f84f7551b49f789b2a07a"
        "7173880221019d37bedb116ca1c9c303b7ed03f6e8073ea43606288da93e3931"
        "e51be99ceac241478c656dcb3213d2acc2e01e7f193ebf3365cd8e083d7e99df"
        "5968401c3215eb2c69f947d9f7b9d8cc4e519edfcad6162aefc2c26e27a4bef2"
        "254b51db56fbe0973b0e8265616a2a2f1e28fdcb630e44cb545b1d34982cfb1b"
        "676a7989ff66e536a6468ddcc652b2dde55f008556dfb5a3679b190817017a1a"
        "445b926e"
    )
    r0_kat = sig_kat[16:48]
    assert r0_kat == prf_msg_impl(sk_prf, pk_seed, pk_seed, msg_kat, is_ctr=False)
    assert r0_kat != hmac.new(sk_prf, pk_seed + pk_seed + msg_kat, hashlib.sha256).digest()
    assert verify_stateful_sig(pk_seed, pk_root, sig_kat, msg_kat, q=1)
    print(f"[OK] Official KAT SHRINCS-B_pass.rsp count=1: r0={r0_kat.hex()} == raw secret-prefix SHA-256 (NOT HMAC) & verify=True.")

    for m0, exp_ext_len in [(b"abc", 32), (msg_kat[:32], 96)]:
        r0 = prf_msg_impl(sk_prf, pk_seed, pk_seed, m0, is_ctr=False)
        orig_len = 3 * N + len(m0) + 4
        pad0 = md_pad(orig_len)
        padded_len = orig_len + len(pad0)
        for j in range(100):
            s = struct.pack(">QQ", 0xCAFE, j)
            m_ext = m0 + b"\x00\x00\x00\x00" + pad0 + s
            assert len(m_ext) == exp_ext_len
            assert sha256_extend(r0, padded_len, s + b"\x00\x00\x00\x00") == prf_msg_impl(
                sk_prf, pk_seed, pk_seed, m_ext, is_ctr=False
            )
    print("[OK] 200/200 offline probability-1 length-extension predictions (|m_ext|=32B & 96B) without sk_prf.")

    m_zero = b"\x00" * 32
    r_sf = prf_msg_impl(sk_prf, pk_seed, pk_seed, m_zero, is_ctr=False)
    assert r_sf == prf_msg_impl(sk_prf, pk_seed, pk_seed, m_zero[4:], is_ctr=True, ctr=0)
    pad_z = md_pad(3 * N + len(m_zero) + 4)
    for j in range(50):
        s = struct.pack(">Q", j)
        r_pred_sl = sha256_extend(r_sf, 3 * N + len(m_zero) + 4 + len(pad_z), s + b"\x00\x00\x00\x00")
        m_sl = m_zero[4:] + b"\x00\x00\x00\x00" + pad_z + s
        assert r_pred_sl == prf_msg_impl(sk_prf, pk_seed, pk_seed, m_sl, is_ctr=True, ctr=0)
    print("[OK] 50/50 cross-path stateful -> stateless (ctr=0) offline predictions.")

    sk_seed = sk[0:16]
    pref = pk_seed + b"\x00" * 48
    kp = 2
    leaf_pk = hashlib.sha256(
        pref + adrs(SF_WOTS_PK, kp) + b"".join(
            wots_chain(pk_seed, hashlib.sha256(pref + adrs(SF_WOTS_PRF, kp, i, 0) + sk_seed).digest()[:N], 0, W - 1, kp, i)
            for i in range(L)
        )
    ).digest()[:N]
    a0, a1, sl_r = b"\x11" * 16, b"\x22" * 16, b"\x33" * 16
    n1 = hashlib.sha256(pref + adrs(SF_TREE, 0, HSF - 1, 0) + leaf_pk + a0).digest()[:N]
    n2 = hashlib.sha256(pref + adrs(SF_TREE, 0, HSF, 0) + a1 + n1).digest()[:N]
    fixed_root = hashlib.sha256(pref + adrs(ROOT) + n2 + sl_r).digest()[:N]

    m_star = hashlib.sha256(b"unqueried target Bitcoin sighash").digest()
    pad_kat = md_pad(3 * N + len(msg_kat) + 4)
    padded_kat_len = 3 * N + len(msg_kat) + 4 + len(pad_kat)
    table = {}
    for i in range(1 << 13):
        rs = struct.pack(">4Q", 0x9999, 0, 0, i)
        table[h_msg_sf(pk_seed, rs, fixed_root, m_star, trunc_bytes=3)] = rs
    forged = False
    for j in range(1 << 16):
        s = struct.pack(">QQ", 0xFACE, j)
        m_ext = msg_kat + b"\x00\x00\x00\x00" + pad_kat + s
        r_ext = sha256_extend(r0_kat, padded_kat_len, s + b"\x00\x00\x00\x00")
        d = h_msg_sf(pk_seed, r_ext, fixed_root, m_ext, trunc_bytes=3)
        if d in table:
            r_star = table[d]
            assert r_ext == prf_msg_impl(sk_prf, pk_seed, pk_seed, m_ext, is_ctr=False)
            assert h_msg_sf(pk_seed, r_star, fixed_root, m_star, 3) == d
            full_d = d + b"\x00" * (N - 3)
            for ctr in range(1 << 24):
                dig = list(hashlib.sha256(pref + adrs(SF_WOTS_GRIND, kp) + full_d + struct.pack(">I", ctr)).digest()[:N])
                if sum(dig) == SWN:
                    break
            chains = [
                wots_chain(pk_seed, hashlib.sha256(pref + adrs(SF_WOTS_PRF, kp, i, 0) + sk_seed).digest()[:N], 0, dig[i], kp, i)
                for i in range(L)
            ]
            honest_sig = sl_r + r_ext + struct.pack(">I", ctr) + b"".join(chains) + a0 + a1
            forged_sig = sl_r + r_star + struct.pack(">I", ctr) + b"".join(chains) + a0 + a1
            assert verify_stateful_sig(pk_seed, fixed_root, honest_sig, m_ext, q=kp, trunc_bytes=3)
            assert verify_stateful_sig(pk_seed, fixed_root, forged_sig, m_star, q=kp, trunc_bytes=3)
            forged = True
            break
    assert forged
    print("[OK] End-to-end zero-leaf-reuse stateful forgery on arbitrary m* verified (t=24b; scales to ~2^64 evals for t=128b).")
    print("FND-003652 VERIFIED.")


if __name__ == "__main__":
    main()
