#!/usr/bin/env python3
"""Clean-room verification of the SHRINCS-L vs SHRINCS-B hardcoded key mismatch
in DmitriiKJ/ledger_shrincs (commit 197c36ef63aa069c190b3345f74308d382dd31cd).

Standard library only; no upstream or contributor code is compiled or executed.
"""

import hashlib
import struct
import sys

N = 16
R_LEN = 32

SF_WOTS_HASH = 0x00
SF_WOTS_PK = 0x01
SF_TREE = 0x02
SF_WOTS_GRIND = 0x03
SF_H_MSG = 0x04
SF_WOTS_PRF = 0x05
SL_WOTS_HASH = 0x0B
SL_WOTS_PK = 0x0C
SL_TREE = 0x0D
SL_WOTS_PRF = 0x10
ROOT = 0x11

# Seed and hardcoded key fields from src/handlers/sign_tx.rs L85-102
SK_SEED = bytes(range(0x01, 0x11))
SK_PRF = bytes(range(0x11, 0x21))
PK_SEED = bytes(range(0x21, 0x31))

HC_SF = bytes.fromhex("ed71a018cb49a0a4dae57d6231fca142")
HC_SL = bytes.fromhex("d8a6677166ec5e9de976226d74c3719e")
HC_ROOT = bytes.fromhex("d2333f89f186d223fd97e0b5c02ab214")

# Full SHRINCS-B stateless root (layer 1 XMSS, H'=12, W=256, L=16) for SK_SEED/PK_SEED;
# recomputed directly if --full-sl-b is passed.
PRECOMPUTED_PK_SL_B = bytes.fromhex("5fd7365366998b52ab3c04052e3cb0d8")


def set_layer(adrs: bytearray, v: int) -> None:
    adrs[0:4] = struct.pack(">I", v)


def set_tree(adrs: bytearray, a1: int, a2: int) -> None:
    adrs[4:8] = struct.pack(">I", a1)
    adrs[8:16] = struct.pack(">Q", a2)


def set_type_clear(adrs: bytearray, t: int) -> None:
    adrs[16:20] = struct.pack(">I", t)
    adrs[20:32] = b"\x00" * 12


def set_kp(adrs: bytearray, v: int) -> None:
    adrs[20:24] = struct.pack(">I", v)


def set_chain(adrs: bytearray, v: int) -> None:
    adrs[24:28] = struct.pack(">I", v)


def set_hash(adrs: bytearray, v: int) -> None:
    adrs[28:32] = struct.pack(">I", v)


def set_th(adrs: bytearray, v: int) -> None:
    adrs[24:28] = struct.pack(">I", v)


def set_ti(adrs: bytearray, v: int) -> None:
    adrs[28:32] = struct.pack(">I", v)


def make_base_ctx(pk_seed: bytes):
    return hashlib.sha256(pk_seed + b"\x00" * 48)


def tw_hash(base_ctx, adrs: bytearray, data: bytes) -> bytes:
    h = base_ctx.copy()
    h.update(adrs)
    h.update(data)
    return h.digest()[:N]


def prf_msg_sf(sk_prf: bytes, pk_seed: bytes, opt_rand: bytes, msg: bytes) -> bytes:
    # Matches shrincs/hash.c L26-54 with is_ctr=0, mask_len=32
    h = hashlib.sha256()
    h.update(sk_prf)
    h.update(pk_seed)
    h.update(opt_rand)
    h.update(msg)
    h.update(struct.pack(">I", 0))
    return h.digest()


def wots_chain(base_ctx, adrs: bytearray, x: bytes, start: int, steps: int) -> bytes:
    cur = x
    for i in range(start, start + steps):
        set_hash(adrs, i)
        cur = tw_hash(base_ctx, adrs, cur)
    return cur


def wots_pk_gen(base_ctx, sk_seed: bytes, adrs: bytearray, kp: int, sf: bool, w: int, l: int) -> bytes:
    wh, wp, wprf = (
        (SF_WOTS_HASH, SF_WOTS_PK, SF_WOTS_PRF)
        if sf
        else (SL_WOTS_HASH, SL_WOTS_PK, SL_WOTS_PRF)
    )
    parts = []
    for i in range(l):
        set_type_clear(adrs, wprf)
        set_kp(adrs, kp)
        set_chain(adrs, i)
        sk_i = tw_hash(base_ctx, adrs, sk_seed)
        set_type_clear(adrs, wh)
        set_kp(adrs, kp)
        set_chain(adrs, i)
        parts.append(wots_chain(base_ctx, adrs, sk_i, 0, w - 1))
    set_type_clear(adrs, wp)
    set_kp(adrs, kp)
    return tw_hash(base_ctx, adrs, b"".join(parts))


def uxmss_treehash(base_ctx, sk_seed: bytes, start_level: int, w: int, l: int, hsf: int) -> bytes:
    adrs = bytearray(32)
    curr = wots_pk_gen(base_ctx, sk_seed, adrs, hsf + 1, True, w, l)
    for level in range(hsf - 1, start_level - 1, -1):
        left = wots_pk_gen(base_ctx, sk_seed, adrs, level + 1, True, w, l)
        set_type_clear(adrs, SF_TREE)
        set_th(adrs, hsf - level)
        set_ti(adrs, 0)
        curr = tw_hash(base_ctx, adrs, left + curr)
    return curr


def xmss_root(base_ctx, sk_seed: bytes, d: int, h_prime: int, w: int, l: int) -> bytes:
    adrs = bytearray(32)
    set_layer(adrs, d - 1)
    set_tree(adrs, 0, 0)
    nodes = [wots_pk_gen(base_ctx, sk_seed, adrs, kp, False, w, l) for kp in range(1 << h_prime)]
    for h in range(1, h_prime + 1):
        nxt = []
        for idx in range(0, len(nodes), 2):
            set_type_clear(adrs, SL_TREE)
            set_th(adrs, h)
            set_ti(adrs, idx >> 1)
            nxt.append(tw_hash(base_ctx, adrs, nodes[idx] + nodes[idx + 1]))
        nodes = nxt
    return nodes[0]


def root_hash(base_ctx, pk_sf: bytes, pk_sl: bytes) -> bytes:
    adrs = bytearray(32)
    set_type_clear(adrs, ROOT)
    return tw_hash(base_ctx, adrs, pk_sf + pk_sl)


def sign_stateful_b_q1(base_ctx, msg: bytes, sk_seed: bytes, sk_prf: bytes, pk_seed: bytes, sk_sl: bytes, pk_root: bytes) -> bytes:
    """Exact model of shrincs_sign_stateful (shrincs/shrincs.c L97-129) at q=1 under SHRINCS_B."""
    q = 1
    adrs = bytearray(32)
    r = prf_msg_sf(sk_prf, pk_seed, pk_seed, msg)

    set_type_clear(adrs, SF_H_MSG)
    digest = tw_hash(base_ctx, adrs, r + pk_root + msg)

    set_type_clear(adrs, SF_WOTS_GRIND)
    set_kp(adrs, q)
    g_base = base_ctx.copy()
    g_base.update(adrs)
    g_base.update(digest)
    ctr = None
    digits = None
    for c in range(1 << 32):
        h = g_base.copy()
        h.update(struct.pack(">I", c))
        res = h.digest()[:N]
        if sum(res) == 2040:
            ctr = c
            digits = list(res)
            break
    assert ctr is not None and digits is not None

    chains = []
    for i in range(16):
        set_type_clear(adrs, SF_WOTS_PRF)
        set_kp(adrs, q)
        set_chain(adrs, i)
        sk_i = tw_hash(base_ctx, adrs, sk_seed)
        set_type_clear(adrs, SF_WOTS_HASH)
        set_kp(adrs, q)
        set_chain(adrs, i)
        chains.append(wots_chain(base_ctx, adrs, sk_i, 0, digits[i]))

    # uxmss_auth_path for q=1 under SHRINCS_B (HSF=141): single node uxmss_treehash(start_level=1)
    auth = uxmss_treehash(base_ctx, sk_seed, 1, 256, 16, 141)
    sig = sk_sl + r + struct.pack(">I", ctr) + b"".join(chains) + auth
    assert len(sig) == 324
    return sig


def verify_stateful_b(base_ctx, msg: bytes, sig: bytes, pk_root: bytes) -> tuple[bool, str]:
    """Exact model of shrincs_verify_stateful (shrincs/shrincs.c L182-236) under SHRINCS_B."""
    if len(sig) != 324:
        return False, f"unexpected len {len(sig)}"
    sl = sig[:16]
    r = sig[16:48]
    ctr = struct.unpack(">I", sig[48:52])[0]
    chains = [sig[52 + 16 * i : 52 + 16 * (i + 1)] for i in range(16)]
    auth = sig[308:324]

    q = 1
    adrs = bytearray(32)
    set_type_clear(adrs, SF_H_MSG)
    digest = tw_hash(base_ctx, adrs, r + pk_root + msg)

    set_type_clear(adrs, SF_WOTS_GRIND)
    set_kp(adrs, q)
    res = tw_hash(base_ctx, adrs, digest + struct.pack(">I", ctr))
    if sum(res) != 2040:
        return False, f"wots_digest invalid (sum={sum(res)} != 2040)"

    pks = []
    for i in range(16):
        set_type_clear(adrs, SF_WOTS_HASH)
        set_kp(adrs, q)
        set_chain(adrs, i)
        pks.append(wots_chain(base_ctx, adrs, chains[i], res[i], 255 - res[i]))
    set_type_clear(adrs, SF_WOTS_PK)
    set_kp(adrs, q)
    wots_pk = tw_hash(base_ctx, adrs, b"".join(pks))

    set_type_clear(adrs, SF_TREE)
    set_th(adrs, 141)
    set_ti(adrs, 0)
    sf = tw_hash(base_ctx, adrs, wots_pk + auth)

    computed_root = root_hash(base_ctx, sf, sl)
    if computed_root == pk_root:
        return True, f"valid (root={computed_root.hex()})"
    return False, f"root mismatch: computed={computed_root.hex()} != pk.root={pk_root.hex()}"


def main() -> None:
    base_ctx = make_base_ctx(PK_SEED)

    # 1. Prove hardcoded key fields match SHRINCS_L (W=4, L=64, HSF=189, H'=12)
    pk_sf_l = uxmss_treehash(base_ctx, SK_SEED, 0, 4, 64, 189)
    pk_sl_l = xmss_root(base_ctx, SK_SEED, 2, 12, 4, 64)
    pk_root_l = root_hash(base_ctx, pk_sf_l, pk_sl_l)
    assert pk_sf_l == HC_SF, f"{pk_sf_l.hex()} != {HC_SF.hex()}"
    assert pk_sl_l == HC_SL, f"{pk_sl_l.hex()} != {HC_SL.hex()}"
    assert pk_root_l == HC_ROOT, f"{pk_root_l.hex()} != {HC_ROOT.hex()}"
    print("[PASS] Hardcoded sf/sl/pk.root match SHRINCS_L (W=4, L=64, HSF=189):")
    print(f"       pk_sf_L   = {pk_sf_l.hex()}")
    print(f"       pk_sl_L   = {pk_sl_l.hex()}")
    print(f"       pk_root_L = {pk_root_l.hex()}")

    # 2. Compute true SHRINCS_B roots (W=256, L=16, HSF=141, H'=12)
    pk_sf_b = uxmss_treehash(base_ctx, SK_SEED, 0, 256, 16, 141)
    pk_sl_b = xmss_root(base_ctx, SK_SEED, 2, 12, 256, 16) if "--full-sl-b" in sys.argv else PRECOMPUTED_PK_SL_B
    pk_root_b = root_hash(base_ctx, pk_sf_b, pk_sl_b)
    pk_root_hybrid = root_hash(base_ctx, pk_sf_b, HC_SL)
    assert pk_sf_b != HC_SF
    assert pk_root_b != HC_ROOT
    assert pk_root_hybrid != HC_ROOT
    print("[PASS] True SHRINCS_B roots differ completely from hardcoded values:")
    print(f"       pk_sf_B        = {pk_sf_b.hex()}")
    print(f"       pk_sl_B        = {pk_sl_b.hex()}")
    print(f"       pk_root_B      = {pk_root_b.hex()}")
    print(f"       pk_root_hybrid = {pk_root_hybrid.hex()}  (H(ROOT, pk_sf_B, pk_sl_L))")

    # 3. Simulate ledger_shrincs SIGN APDU on test_shrincs.py round 0 message (32 zero bytes)
    msg = b"\x00" * 32
    ledger_sig = sign_stateful_b_q1(base_ctx, msg, SK_SEED, SK_PRF, PK_SEED, HC_SL, HC_ROOT)
    print(f"[INFO] Simulated ledger_shrincs SIGN output: {len(ledger_sig)} bytes, ctr={struct.unpack('>I', ledger_sig[48:52])[0]}")

    # 4. Verify ledger_sig under all candidate public keys -> ALL FAIL
    for label, cand_root in [
        ("pk_root_L (hardcoded in sign_tx.rs)", HC_ROOT),
        ("pk_root_B (true SHRINCS_B root)", pk_root_b),
        ("pk_root_hybrid (H(ROOT, pk_sf_B, pk_sl_L))", pk_root_hybrid),
    ]:
        ok, detail = verify_stateful_b(base_ctx, msg, ledger_sig, cand_root)
        assert not ok, f"Expected failure under {label}"
        print(f"[PASS] SHRINCS_B verify under {label}: REJECT ({detail})")

    # 5. Control: signing with consistent SHRINCS_B key fields succeeds
    fixed_sig = sign_stateful_b_q1(base_ctx, msg, SK_SEED, SK_PRF, PK_SEED, pk_sl_b, pk_root_b)
    ok, detail = verify_stateful_b(base_ctx, msg, fixed_sig, pk_root_b)
    assert ok, f"Control failed: {detail}"
    print(f"[PASS] Control (SHRINCS_B key fields): ACCEPT ({detail})")


if __name__ == "__main__":
    main()
