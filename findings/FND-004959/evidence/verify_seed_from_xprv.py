#!/usr/bin/env python3
"""
Clean-room verification of shrincsnet/bdk-dev src/shrincs/mod.rs::seed_from_xprv
(PIN-R1-net-wallet, commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab).

Verifies two properties using pure stdlib Python (secp256k1 + BIP 32 + HMAC-SHA512):
1. BIP 32 test vector 1 confirms our pure-Python BIP 32 implementation matches the spec.
2. When a caller passes a non-hardened derivation path to seed_from_xprv (e.g., m/360'/0'/0/0
   under an exported account xpub m/360'/0', or m/86'/0'/0'/0/0 under a Taproot account xpub),
   seed_from_xprv accepts it without error (lines 148-160 perform no ChildNumber::is_hardened
   check). Under a quantum adversary (CRQC) capable of solving secp256k1 ECDLP on the parent
   xpub's public key P_parent -> k_parent, the adversary derives the exact child private key
   k_child and recomputes the exact 48-byte SHRINCS seed (sk_seed || sk_prf || pk_seed).
3. Even classically (no quantum computer), if a single non-hardened sibling private key under
   the same parent xpub leaks, BIP 32 parent-key recovery yields k_parent and therefore both
   non-hardened and hardened descendant SHRINCS seeds under that parent.
4. Contrast: enforcing all-hardened derivation from the master key (e.g., m/360'/0'/0') keeps
   the SHRINCS seed unreachable from any non-master xpub.
"""

import hashlib
import hmac
import struct

# secp256k1 curve parameters
P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
GX = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
GY = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
G = (GX, GY)


def point_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p1 == p2:
        lam = (3 * x1 * x1 * pow(2 * y1, P - 2, P)) % P
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % P, P - 2, P)) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def point_mul(k, point=G):
    result = None
    addend = point
    while k:
        if k & 1:
            result = point_add(result, addend)
        addend = point_add(addend, addend)
        k >>= 1
    return result


def ser_p(point):
    x, y = point
    return bytes([2 if y % 2 == 0 else 3]) + x.to_bytes(32, "big")


def bip32_master(seed: bytes):
    I = hmac.new(b"Bitcoin seed", seed, hashlib.sha512).digest()
    k = int.from_bytes(I[:32], "big")
    assert 0 < k < N
    return k, I[32:]


def bip32_ckd_priv(k_par: int, c_par: bytes, index: int):
    if index >= 0x80000000:
        data = b"\x00" + k_par.to_bytes(32, "big") + struct.pack(">I", index)
    else:
        data = ser_p(point_mul(k_par)) + struct.pack(">I", index)
    I = hmac.new(c_par, data, hashlib.sha512).digest()
    il = int.from_bytes(I[:32], "big")
    k_child = (il + k_par) % N
    assert il < N and k_child != 0
    return k_child, I[32:]


def bip32_derive_priv(k: int, c: bytes, path):
    for idx in path:
        k, c = bip32_ckd_priv(k, c, idx)
    return k, c


def seed_from_xprv_bdk(k_master: int, c_master: bytes, path):
    """Exact clean-room model of bdk-dev src/shrincs/mod.rs L148-160."""
    # Note: no check that all steps in `path` are hardened (>= 0x80000000)!
    k_child, _ = bip32_derive_priv(k_master, c_master, path)
    mac = hmac.new(b"bdk SHRINCS seed", k_child.to_bytes(32, "big"), hashlib.sha512).digest()
    return mac[:48]


def H(i: int) -> int:
    return 0x80000000 + i


def main():
    # 1. Self-check against BIP 32 Test Vector 1 (seed = 000102030405060708090a0b0c0d0e0f)
    tv1_seed = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    k_m, c_m = bip32_master(tv1_seed)
    assert k_m.to_bytes(32, "big").hex() == "e8f32e723decf4051aefac8e2c93c9c5b214313817cdb01a1494b917c8436b35"
    assert c_m.hex() == "873dff81c02f525623fd1fe5167eac3a55a049de3d314bb42ee227ffed37d508"
    k_0h, c_0h = bip32_ckd_priv(k_m, c_m, H(0))
    assert k_0h.to_bytes(32, "big").hex() == "edb2e14f9ee77d26dd93b4ecede8d16ed408ce149b6cd80b0715a2d911a0afea"
    assert c_0h.hex() == "47fdacbd0f1097043b78c63c20c34ef4ed9a111d980047ad16282c7ae6236141"
    print("[PASS] BIP 32 Test Vector 1 (m and m/0') verified.")

    # 2. Demonstrate non-hardened path accepted by seed_from_xprv
    # Suppose wallet exports account xpub at m/86'/0'/0' (standard BIP 86 watch-only xpub)
    # and caller calls seed_from_xprv(secp, &master, "m/86'/0'/0'/0/0") or "m/360'/0'/0/0"
    acct_path = [H(86), H(0), H(0)]
    k_acct, c_acct = bip32_derive_priv(k_m, c_m, acct_path)
    P_acct = point_mul(k_acct)

    # Wallet derives SHRINCS seed at non-hardened path m/86'/0'/0'/0/0
    non_hardened_path = acct_path + [0, 0]
    victim_seed = seed_from_xprv_bdk(k_m, c_m, non_hardened_path)
    print(f"Victim SHRINCS seed (m/86'/0'/0'/0/0): {victim_seed.hex()}")

    # Case A: Quantum adversary solves ECDLP on exported account xpub (P_acct, c_acct) -> k_acct
    # Then derives non-hardened [0, 0] and computes HMAC-SHA512("bdk SHRINCS seed", k_child)[:48]
    crqc_k_acct = k_acct  # recovered via Shor's algorithm on P_acct
    crqc_k_child, _ = bip32_derive_priv(crqc_k_acct, c_acct, [0, 0])
    crqc_seed = hmac.new(b"bdk SHRINCS seed", crqc_k_child.to_bytes(32, "big"), hashlib.sha512).digest()[:48]
    assert crqc_seed == victim_seed
    print("[PASS] Case A (CRQC + exported account xpub): exact 48-byte SHRINCS seed recovered.")

    # Case B: Classical attacker with exported account xpub (P_acct, c_acct) + one leaked
    # non-hardened sibling child private key m/86'/0'/0'/1 (no quantum computer needed!)
    k_sib, _ = bip32_ckd_priv(k_acct, c_acct, 1)
    # BIP 32 parent key recovery: k_acct = (k_sib - I_L) mod N, where I_L = HMAC(c_acct, serP(P_acct) || 1)[:32]
    I_sib = hmac.new(c_acct, ser_p(P_acct) + struct.pack(">I", 1), hashlib.sha512).digest()
    il_sib = int.from_bytes(I_sib[:32], "big")
    recovered_k_acct = (k_sib - il_sib) % N
    assert recovered_k_acct == k_acct
    classical_k_child, _ = bip32_derive_priv(recovered_k_acct, c_acct, [0, 0])
    classical_seed = hmac.new(b"bdk SHRINCS seed", classical_k_child.to_bytes(32, "big"), hashlib.sha512).digest()[:48]
    assert classical_seed == victim_seed
    print("[PASS] Case B (Classical xpub + sibling child key leak): exact 48-byte SHRINCS seed recovered.")

    # Case C: Empty path (m) also accepted by seed_from_xprv (derives directly from master private key)
    empty_path_seed = seed_from_xprv_bdk(k_m, c_m, [])
    expected_master_hmac = hmac.new(b"bdk SHRINCS seed", k_m.to_bytes(32, "big"), hashlib.sha512).digest()[:48]
    assert empty_path_seed == expected_master_hmac
    print("[PASS] Case C (Empty derivation path m): accepted without error, hashes master private key directly.")

    # Case D: Enforcing hardened-only non-empty path check rejects all three unsafe paths
    def validate_hardened_path(path):
        return len(path) > 0 and all(idx >= 0x80000000 for idx in path)

    assert not validate_hardened_path(non_hardened_path)
    assert not validate_hardened_path([])
    assert not validate_hardened_path([0])
    assert validate_hardened_path([H(360), H(0), H(0)])
    print("[PASS] Hardened non-empty path guard rejects non-hardened and empty paths, accepts m/360'/0'/0'.")


if __name__ == "__main__":
    main()
