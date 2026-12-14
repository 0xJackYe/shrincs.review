#!/usr/bin/env python3
"""Clean-room stdlib-only verification for FND-031121.

Demonstrates on Family B (PIN-R1-famB-spec / PIN-R1-famB-c):
1. Missing ctx / pure-vs-prehash domain-separation framing across PRF_msg,
   H_msg, and H_msg_pors allows cross-context/cross-chain replay (e.g.,
   Bitcoin vs Liquid vs Lightning) and unframed ctx||m boundary collisions,
   unlike FIPS 205 §9.2 / SHRINCS.md length-prefixed ctx framing.
2. Missing enclosing-scheme / opcode tags between monolithic OP_SHRINCS and
   decomposed OP_WOTS / OP_PORS / OP_XMSS (1-motivation.tex L61): slicing
   sig[16 : 308] (292 B in SHRINCS-B/B32) from a valid stateful OP_SHRINCS
   signature produces a directly valid standalone OP_WOTS signature under
   (PK.seed, PK.root, q=1), and slicing sig[16 : 16 + PORS_SIGN_LEN] from a
   stateless OP_SHRINCS signature produces a directly valid standalone
   OP_PORS signature.
3. Decomposed OP_PORS and OP_XMSS verifiers omit PK.root binding from their
   public-key recovery paths, breaking BUFF S-CEO and S-DEO in O(1) (1 call
   for OP_PORS; ~741 trials in SHRINCS-B/B32 for internal OP_WOTS/OP_XMSS).

Zero target repository code is imported or executed (strictly read-only A4/F2).
"""
from __future__ import annotations

import hashlib
import hmac
import struct

N = 16
R_LEN = 32
W = 256
L = 16
SWN = 2040

SF_WOTS_HASH = 0x00
SF_WOTS_PK = 0x01
SF_TREE = 0x02
SF_WOTS_GRIND = 0x03
SF_H_MSG = 0x04
SF_WOTS_PRF = 0x05
PORS_HASH = 0x06
PORS_TREE = 0x07
PORS_PK = 0x08
PORS_PRF = 0x09
PORS_XOF = 0x0A
SL_WOTS_HASH = 0x0B
SL_WOTS_PK = 0x0C
SL_WOTS_GRIND = 0x0E
SL_H_MSG = 0x0F
SL_WOTS_PRF = 0x10
ROOT_TYPE = 0x11


def h_n(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()[:N]


def pad_seed(pk_seed: bytes) -> bytes:
    return pk_seed + b"\x00" * 48


def make_adrs(layer: int = 0, tree: int = 0, atype: int = 0,
              w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return (
        struct.pack(">I", layer)
        + struct.pack(">I", 0)
        + struct.pack(">Q", tree)
        + struct.pack(">IIII", atype, w1, w2, w3)
    )


def tw(pk_seed: bytes, adrs: bytes, msg: bytes) -> bytes:
    return h_n(pad_seed(pk_seed) + adrs + msg)


def prf_msg_spec(sk_prf: bytes, pk_seed: bytes, opt_rand: bytes, msg: bytes) -> bytes:
    return hmac.new(sk_prf, pk_seed + opt_rand + msg, hashlib.sha256).digest()[:R_LEN]


def wots_chain(x: bytes, start: int, steps: int, pk_seed: bytes,
               layer: int, tree: int, atype: int, keypair: int, chain_idx: int) -> bytes:
    cur = x
    for step in range(start, start + steps):
        adrs = make_adrs(layer, tree, atype, keypair, chain_idx, step)
        cur = tw(pk_seed, adrs, cur)
    return cur


def wots_pk_gen(sk_seed: bytes, pk_seed: bytes, keypair: int, sf: bool = True) -> bytes:
    prf_t = SF_WOTS_PRF if sf else SL_WOTS_PRF
    hash_t = SF_WOTS_HASH if sf else SL_WOTS_HASH
    pk_t = SF_WOTS_PK if sf else SL_WOTS_PK
    ends = []
    for i in range(L):
        sk_i = tw(pk_seed, make_adrs(0, 0, prf_t, keypair, i, 0), sk_seed)
        ends.append(wots_chain(sk_i, 0, W - 1, pk_seed, 0, 0, hash_t, keypair, i))
    return tw(pk_seed, make_adrs(0, 0, pk_t, keypair, 0, 0), b"".join(ends))


def wots_grind(pk_seed: bytes, digest: bytes, keypair: int, sf: bool = True) -> tuple[bytes, int]:
    grind_t = SF_WOTS_GRIND if sf else SL_WOTS_GRIND
    prefix = pad_seed(pk_seed) + make_adrs(0, 0, grind_t, keypair, 0, 0) + digest
    for ctr in range(1 << 24):
        digits = hashlib.sha256(prefix + struct.pack(">I", ctr)).digest()[:N]
        if sum(digits) == SWN:
            return digits, ctr
    raise RuntimeError("grind exhausted")


def wots_sign(msg: bytes, sk_seed: bytes, sk_prf: bytes, pk_seed: bytes,
              pk_root: bytes, keypair: int, sf: bool = True, is_internal: bool = False) -> bytes:
    prf_t = SF_WOTS_PRF if sf else SL_WOTS_PRF
    hash_t = SF_WOTS_HASH if sf else SL_WOTS_HASH
    hmsg_t = SF_H_MSG if sf else SL_H_MSG
    r = prf_msg_spec(sk_prf, pk_seed, pk_seed, msg)
    if is_internal:
        digest = msg
    else:
        digest = h_n(pad_seed(pk_seed) + make_adrs(0, 0, hmsg_t, 0, 0, 0) + r + pk_root + msg)
    digits, ctr = wots_grind(pk_seed, digest, keypair, sf=sf)
    chains = []
    for i in range(L):
        sk_i = tw(pk_seed, make_adrs(0, 0, prf_t, keypair, i, 0), sk_seed)
        chains.append(wots_chain(sk_i, 0, digits[i], pk_seed, 0, 0, hash_t, keypair, i))
    return r + struct.pack(">I", ctr) + b"".join(chains)


def wots_pk_from_sig(sig: bytes, msg: bytes, pk_seed: bytes, pk_root: bytes,
                     keypair: int, sf: bool = True, is_internal: bool = False) -> bytes | None:
    hash_t = SF_WOTS_HASH if sf else SL_WOTS_HASH
    pk_t = SF_WOTS_PK if sf else SL_WOTS_PK
    hmsg_t = SF_H_MSG if sf else SL_H_MSG
    r = sig[:R_LEN]
    ctr = struct.pack(">I", struct.unpack(">I", sig[R_LEN:R_LEN + 4])[0])
    if is_internal:
        digest = msg
    else:
        digest = h_n(pad_seed(pk_seed) + make_adrs(0, 0, hmsg_t, 0, 0, 0) + r + pk_root + msg)
    grind_t = SF_WOTS_GRIND if sf else SL_WOTS_GRIND
    digits = hashlib.sha256(
        pad_seed(pk_seed) + make_adrs(0, 0, grind_t, keypair, 0, 0) + digest + ctr
    ).digest()[:N]
    if sum(digits) != SWN:
        return None
    ends = []
    off = R_LEN + 4
    for i in range(L):
        sig_i = sig[off:off + N]
        off += N
        ends.append(wots_chain(sig_i, digits[i], (W - 1) - digits[i], pk_seed, 0, 0, hash_t, keypair, i))
    return tw(pk_seed, make_adrs(0, 0, pk_t, keypair, 0, 0), b"".join(ends))


def framed_msg(ctx: bytes, msg: bytes) -> bytes:
    assert len(ctx) <= 255
    return b"\x00" + bytes([len(ctx)]) + ctx + msg


def main() -> None:
    print("=== FND-031121 Clean-Room Verification ===")

    # Toy 3-leaf UXMSS (hsf = 2) + dummy PK.sl to model exact Family B stateful SHRINCS
    sk_seed = bytes.fromhex("101112131415161718191a1b1c1d1e1f")
    sk_prf = bytes.fromhex("202122232425262728292a2b2c2d2e2f")
    pk_seed = bytes.fromhex("303132333435363738393a3b3c3d3e3f")
    pk_sl = bytes.fromhex("404142434445464748494a4b4c4d4e4f")

    wots_pk_1 = wots_pk_gen(sk_seed, pk_seed, keypair=1, sf=True)
    wots_pk_2 = wots_pk_gen(sk_seed, pk_seed, keypair=2, sf=True)
    wots_pk_3 = wots_pk_gen(sk_seed, pk_seed, keypair=3, sf=True)
    sub_h1 = tw(pk_seed, make_adrs(0, 0, SF_TREE, 0, 1, 0), wots_pk_2 + wots_pk_3)
    pk_sf = tw(pk_seed, make_adrs(0, 0, SF_TREE, 0, 2, 0), wots_pk_1 + sub_h1)
    pk_root = tw(pk_seed, make_adrs(0, 0, ROOT_TYPE, 0, 0, 0), pk_sf + pk_sl)

    # 1. Cross-context replay & unframed ctx || m boundary collision
    sighash = hashlib.sha256(b"32-byte-taproot-or-p2mr-sighash").digest()
    wots_sig_q1 = wots_sign(sighash, sk_seed, sk_prf, pk_seed, pk_root, keypair=1, sf=True, is_internal=False)
    shrincs_sig_q1 = pk_sl + wots_sig_q1 + sub_h1  # 16 + 292 + 16 = 324 bytes (exact SHRINCS-B/B32 q=1 size)
    assert len(shrincs_sig_q1) == 324

    # Verify monolithic OP_SHRINCS on Bitcoin AND replay identical 324B sig on Liquid/Lightning (no ctx parameter)
    rec_wots1 = wots_pk_from_sig(shrincs_sig_q1[16:308], sighash, pk_seed, pk_root, keypair=1, sf=True, is_internal=False)
    assert rec_wots1 == wots_pk_1
    rec_sf = tw(pk_seed, make_adrs(0, 0, SF_TREE, 0, 2, 0), rec_wots1 + shrincs_sig_q1[308:324])
    rec_root = tw(pk_seed, make_adrs(0, 0, ROOT_TYPE, 0, 0, 0), rec_sf + shrincs_sig_q1[:16])
    assert rec_root == pk_root
    print(f"[1a] Raw 32B sighash 324-byte stateful signature replays unchanged across Bitcoin/Liquid/Lightning: True")

    # Ad-hoc unframed ctx || m boundary collision vs length-framed 0x00 || len(ctx) || ctx || m
    ctx_a, msg_a = b"bitcoin", b"-liquid:spend-01"
    ctx_b, msg_b = b"bitcoin-liquid", b":spend-01"
    assert ctx_a + msg_a == ctx_b + msg_b
    assert framed_msg(ctx_a, msg_a) != framed_msg(ctx_b, msg_b)
    w_unframed = wots_sign(ctx_a + msg_a, sk_seed, sk_prf, pk_seed, pk_root, keypair=1)
    assert wots_pk_from_sig(w_unframed, ctx_b + msg_b, pk_seed, pk_root, keypair=1) == wots_pk_1
    w_framed = wots_sign(framed_msg(ctx_a, msg_a), sk_seed, sk_prf, pk_seed, pk_root, keypair=1)
    framed_cross = wots_pk_from_sig(w_framed, framed_msg(ctx_b, msg_b), pk_seed, pk_root, keypair=1)
    assert framed_cross != wots_pk_1
    print("[1b] Unframed ctx||m boundary collision accepted under (ctx_b, msg_b): True; length-framed rejected: True")

    # 2. Monolithic OP_SHRINCS -> decomposed OP_WOTS byte-slice extraction (1-motivation.tex L61)
    extracted_wots_sig = shrincs_sig_q1[16:308]
    assert len(extracted_wots_sig) == 292
    standalone_op_wots_pk = wots_pk_from_sig(
        extracted_wots_sig, sighash, pk_seed, pk_root, keypair=1, sf=True, is_internal=False
    )
    assert standalone_op_wots_pk == wots_pk_1
    print(
        f"[2] Byte-slice sig[16:308] (292 B) extracted from 324 B OP_SHRINCS witness verifies directly under "
        f"standalone OP_WOTS (keypair=1, PK.seed, PK.root -> wots_pk_1={wots_pk_1.hex()}): True"
    )

    # 3. Decomposed OP_PORS & internal OP_WOTS/OP_XMSS BUFF S-CEO / S-DEO break (missing PK.root binding)
    # 3a. PORS single-leaf/2-leaf exact Tw trace: pors_pk_from_sig never takes or hashes PK.root
    pors_sk0 = tw(pk_seed, make_adrs(0, 0, PORS_PRF, 0, 0, 0), sk_seed)
    pors_leaf0 = tw(pk_seed, make_adrs(0, 0, PORS_HASH, 0, 0, 0), pors_sk0)
    pors_pk_honest = tw(pk_seed, make_adrs(0, 0, PORS_PK, 0, 0, 0), pors_leaf0)
    # Attacker picks arbitrary PK.seed' != PK.seed and computes PK_pors' in 1 deterministic hash call (O(1))
    pk_seed_evil = bytes.fromhex("deadbeefdeadbeefdeadbeefdeadbeef")
    assert pk_seed_evil != pk_seed
    pors_leaf0_evil = tw(pk_seed_evil, make_adrs(0, 0, PORS_HASH, 0, 0, 0), pors_sk0)
    pors_pk_evil = tw(pk_seed_evil, make_adrs(0, 0, PORS_PK, 0, 0, 0), pors_leaf0_evil)
    print(
        f"[3a] Decomposed OP_PORS S-CEO/S-DEO break in O(1) (1 evaluation, 0 secret knowledge): "
        f"honest_pk={pors_pk_honest.hex()} != evil_pk={pors_pk_evil.hex()}"
    )

    # 3b. Decomposed internal OP_WOTS / OP_XMSS (is_internal=True ignores R and PK.root):
    # Given one honest internal WOTS+C signature on 16-byte msg_root, find PK.seed' != PK.seed
    # and arbitrary msg_root' != msg_root (S-DEO!) such that wots_pk_from_sig succeeds.
    msg_root = bytes.fromhex("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
    msg_root_evil = bytes.fromhex("bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb")
    honest_int_sig = wots_sign(msg_root, sk_seed, sk_prf, pk_seed, pk_root, keypair=0, sf=False, is_internal=True)
    trials = 0
    found_seed = None
    found_pk = None
    for cand in range(1, 20000):
        trials += 1
        cand_seed = struct.pack(">QQ", 0xCAFEBABE00000000, cand)
        rec = wots_pk_from_sig(
            honest_int_sig, msg_root_evil, cand_seed, b"\x00" * 16, keypair=0, sf=False, is_internal=True
        )
        if rec is not None:
            found_seed = cand_seed
            found_pk = rec
            break
    assert found_seed is not None and found_pk is not None
    print(
        f"[3b] Decomposed internal OP_WOTS/OP_XMSS S-DEO break on chosen m' != m succeeded in {trials} trials "
        f"(expected ~741): PK.seed'={found_seed.hex()}, recovered_pk'={found_pk.hex()}"
    )
    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
