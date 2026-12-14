"""
Clean-room secp256k1 algebraic and SHA-256 verification of the three security
failures in SHRINCS.md lines 242-264 plain-concatenation hybrid construction
versus black-box sequential binding (`pk_1 || m || sig_1`):
  1) Post-quantum third-party wtxid malleation on BIP340 + SHRINCS spends;
  2) Classical O(1) partner-key substitution (DSKS / subkey grafting);
  3) Classical O(1) collapse of BUFF S-CEO and S-DEO on ECDSA + SHRINCS.

Pure Python big-integer field/group arithmetic and hashlib only; no upstream
code is executed.
"""

import hashlib
import struct

# secp256k1 parameters
P_FIELD = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N_ORDER = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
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
    if x1 == x2 and (y1 + y2) % P_FIELD == 0:
        return None
    if p1 == p2:
        lam = (3 * x1 * x1) * pow(2 * y1, P_FIELD - 2, P_FIELD) % P_FIELD
    else:
        lam = (y2 - y1) * pow(x2 - x1, P_FIELD - 2, P_FIELD) % P_FIELD
    x3 = (lam * lam - x1 - x2) % P_FIELD
    y3 = (lam * (x1 - x3) - y1) % P_FIELD
    return (x3, y3)


def scalar_mul(k: int, pt):
    res = None
    addend = pt
    k %= N_ORDER
    while k > 0:
        if k & 1:
            res = point_add(res, addend)
        addend = point_add(addend, addend)
        k >>= 1
    return res


def lift_x(x: int):
    y_sq = (pow(x, 3, P_FIELD) + 7) % P_FIELD
    y = pow(y_sq, (P_FIELD + 1) // 4, P_FIELD)
    assert (y * y) % P_FIELD == y_sq
    return (x, y if (y & 1) == 0 else P_FIELD - y)


def tagged_hash(tag: str, msg: bytes) -> bytes:
    th = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(th + th + msg).digest()


def bip340_pubkey(seckey: int) -> bytes:
    pt = scalar_mul(seckey, G)
    return pt[0].to_bytes(32, "big")


def bip340_sign_with_nonce(seckey: int, msg32: bytes, k_raw: int) -> bytes:
    pt = scalar_mul(seckey, G)
    d = seckey if (pt[1] & 1) == 0 else (N_ORDER - seckey)
    r_pt = scalar_mul(k_raw, G)
    k = k_raw if (r_pt[1] & 1) == 0 else (N_ORDER - k_raw)
    r_bytes = r_pt[0].to_bytes(32, "big")
    pk_bytes = pt[0].to_bytes(32, "big")
    e = int.from_bytes(tagged_hash("BIP0340/challenge", r_bytes + pk_bytes + msg32), "big") % N_ORDER
    s = (k + e * d) % N_ORDER
    return r_bytes + s.to_bytes(32, "big")


def bip340_verify(pk_bytes: bytes, msg32: bytes, sig64: bytes) -> bool:
    if len(pk_bytes) != 32 or len(sig64) != 64:
        return False
    p_pt = lift_x(int.from_bytes(pk_bytes, "big"))
    r = int.from_bytes(sig64[:32], "big")
    s = int.from_bytes(sig64[32:], "big")
    if r >= P_FIELD or s >= N_ORDER:
        return False
    e = int.from_bytes(tagged_hash("BIP0340/challenge", sig64[:32] + pk_bytes + msg32), "big") % N_ORDER
    r_pt = point_add(scalar_mul(s, G), scalar_mul(N_ORDER - e, p_pt))
    return r_pt is not None and (r_pt[1] & 1) == 0 and r_pt[0] == r


def ecdsa_sign(seckey: int, msg32: bytes, k_nonce: int):
    r_pt = scalar_mul(k_nonce, G)
    r = r_pt[0] % N_ORDER
    z = int.from_bytes(hashlib.sha256(msg32).digest(), "big") % N_ORDER
    s = (pow(k_nonce, N_ORDER - 2, N_ORDER) * (z + r * seckey)) % N_ORDER
    return (r, s)


def ecdsa_verify(pub_pt, msg32: bytes, sig_rs) -> bool:
    r, s = sig_rs
    if not (1 <= r < N_ORDER and 1 <= s < N_ORDER) or pub_pt is None:
        return False
    z = int.from_bytes(hashlib.sha256(msg32).digest(), "big") % N_ORDER
    w = pow(s, N_ORDER - 2, N_ORDER)
    u1 = (z * w) % N_ORDER
    u2 = (r * w) % N_ORDER
    pt = point_add(scalar_mul(u1, G), scalar_mul(u2, pub_pt))
    return pt is not None and (pt[0] % N_ORDER) == r


def mock_shrincs_tag(sk48: bytes, pk48: bytes, msg: bytes, ctx: bytes = b"") -> bytes:
    """Idealized unforgeable key-binding MAC modeling standalone SHRINCS (H_msg binds pk48 and M')."""
    m_prime = bytes([0, len(ctx)]) + ctx + msg
    return hashlib.sha256(b"SHRINCS-IDEAL" + sk48 + pk48 + m_prime).digest()


def dsha256(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def main():
    msg32 = hashlib.sha256(b"taproot-sighash-spend-1").digest()
    d_alice = 0x112233445566778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF01
    pk1_alice = bip340_pubkey(d_alice)
    sk2_alice = hashlib.sha384(b"alice-shrincs-sk").digest()
    pk2_alice = hashlib.sha384(b"alice-shrincs-pk").digest()

    # Plain concatenation (SHRINCS.md L244-246, L262-263) vs black-box sequential binding
    sig1_orig = bip340_sign_with_nonce(d_alice, msg32, 0x42424242)
    sig2_concat = mock_shrincs_tag(sk2_alice, pk2_alice, msg32)
    sig2_chained = mock_shrincs_tag(sk2_alice, pk2_alice, pk1_alice + msg32 + sig1_orig)

    # 1. Post-quantum third-party wtxid malleation (attacker solves d_alice via Shor, lacks sk2_alice)
    sig1_mall = bip340_sign_with_nonce(d_alice, msg32, 0x99999999)
    assert sig1_mall != sig1_orig and bip340_verify(pk1_alice, msg32, sig1_mall)
    non_wit = b"\x02\x00\x00\x00" + b"\xaa" * 60
    txid_orig = dsha256(non_wit)
    wtxid_orig = dsha256(non_wit + sig1_orig + sig2_concat)
    wtxid_mall = dsha256(non_wit + sig1_mall + sig2_concat)
    assert txid_orig == dsha256(non_wit) and wtxid_orig != wtxid_mall
    # Plain concatenation accepts malleated witness; black-box chaining rejects it
    assert bip340_verify(pk1_alice, msg32, sig1_mall) and (
        sig2_concat == mock_shrincs_tag(sk2_alice, pk2_alice, msg32)
    )
    assert sig2_chained != mock_shrincs_tag(sk2_alice, pk2_alice, pk1_alice + msg32 + sig1_mall)
    print(f"1. PQ wtxid malleability: txid fixed, wtxid {wtxid_orig.hex()[:16]} -> {wtxid_mall.hex()[:16]} (concat ACCEPT, chained REJECT)")

    # 2. Classical O(1) rogue-partner-key grafting (neither scheme broken!)
    d_mallory = 0x777777778888888899999999AAAAAAAABBBBBBBBCCCCCCCCDDDDDDDDEEEEEEEE
    pk1_mallory = bip340_pubkey(d_mallory)
    assert pk1_mallory != pk1_alice
    sig1_mallory = bip340_sign_with_nonce(d_mallory, msg32, 0x13579BDF)
    assert bip340_verify(pk1_mallory, msg32, sig1_mallory)
    # Under composite PK_M = (pk1_mallory, pk2_alice), (sig1_mallory, sig2_concat) verifies!
    assert sig2_concat == mock_shrincs_tag(sk2_alice, pk2_alice, msg32)
    assert sig2_chained != mock_shrincs_tag(sk2_alice, pk2_alice, pk1_mallory + msg32 + sig1_mallory)
    print("2. Classical partner-key grafting PK_M=(pk1_mallory, pk2_alice): concat ACCEPT, chained REJECT")

    # 3. Classical O(1) BUFF S-CEO and S-DEO collapse on ECDSA + SHRINCS (SHRINCS.md L263)
    pub_ecdsa_alice = scalar_mul(d_alice, G)
    sig_ecdsa = ecdsa_sign(d_alice, msg32, 0x5555666677778888)
    assert ecdsa_verify(pub_ecdsa_alice, msg32, sig_ecdsa)
    r_val, s_val = sig_ecdsa
    z_val = int.from_bytes(hashlib.sha256(msg32).digest(), "big") % N_ORDER
    r_even = lift_x(r_val)
    r_odd = (r_even[0], P_FIELD - r_even[1])
    r_inv = pow(r_val, N_ORDER - 2, N_ORDER)
    neg_z_g = scalar_mul(N_ORDER - z_val, G)
    cand_a = scalar_mul(r_inv, point_add(scalar_mul(s_val, r_even), neg_z_g))
    cand_b = scalar_mul(r_inv, point_add(scalar_mul(s_val, r_odd), neg_z_g))
    pub_ecdsa_rogue = cand_b if cand_a == pub_ecdsa_alice else cand_a
    assert pub_ecdsa_rogue != pub_ecdsa_alice
    assert ecdsa_verify(pub_ecdsa_rogue, msg32, sig_ecdsa)
    # S-DEO on distinct message msg32_other != msg32 with unmodified signature bytes
    msg32_other = hashlib.sha256(b"distinct-message-s-deo").digest()
    z_other = int.from_bytes(hashlib.sha256(msg32_other).digest(), "big") % N_ORDER
    pub_ecdsa_sdeo = scalar_mul(r_inv, point_add(scalar_mul(s_val, r_even), scalar_mul(N_ORDER - z_other, G)))
    assert ecdsa_verify(pub_ecdsa_sdeo, msg32_other, sig_ecdsa)
    print("3. Classical O(1) ECDSA+SHRINCS BUFF S-CEO (same msg & sig, distinct PK') & ECDSA S-DEO: PASS")


if __name__ == "__main__":
    main()
