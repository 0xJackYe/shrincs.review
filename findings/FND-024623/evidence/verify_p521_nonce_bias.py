#!/usr/bin/env python3
"""
Clean-room verification script for FND-024623 (TASK-902736 / ASK-000450).

1. Verifies exact P-521 group order bounds and 512-bit vs 1024-bit modulo-n total-variation
   statistical distance, and optionally matches all 64 pinned test vectors in
   `src/test/data/p521_schnorr_vectors.json`.
2. Demonstrates the concrete impact of a literal BIP 340 + SHA-512 single-hash nonce port
   (`k' = int(H_512(...)) mod n`):
   - Every generated 132-byte signature passes consensus P-521 Schnorr verification
     (`VerifySchnorr` rules in `doc/p2mr-pqc.md` lines 173-179 / `src/crypto/p521.cpp`).
   - Because BIP 340 maps `0 < k' < 2^512` to `k in {k', n - k'}`, every signature satisfies
     the sign-free centered Hidden Number Problem congruence
     `s_i - e_i * d == k_signed_i (mod n)` with `|k_signed_i| < 2^512 < n / 511`.
   - Recovers the full 521-bit secret key `d` purely from 105 consensus-valid public
     `(message, signature)` pairs and the x-only public key using a self-contained
     pure-Python LLL Kannan-embedding solver (zero parity-bit guessing; ~65s on Apple Silicon,
     or pass `--quick` to skip the ~65s LLL step).
"""

from fractions import Fraction
import hashlib
import json
import os
import sys

# NIST P-521 (secp521r1) parameters (SEC 2 section 2.6.1)
P = (1 << 521) - 1
B = int(
    "0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef1"
    "09e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00",
    16,
)
GX = int(
    "00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d"
    "3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66",
    16,
)
GY = int(
    "011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e"
    "662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650",
    16,
)
N = int(
    "01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    "fffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409",
    16,
)
ELEM_LEN = 66
INF = (0, 1, 0)


def sha512_tagged(tag: str, data: bytes) -> bytes:
    th = hashlib.sha512(tag.encode("utf-8")).digest()
    return hashlib.sha512(th + th + data).digest()


def jac_double(pt):
    X1, Y1, Z1 = pt
    if Z1 == 0 or Y1 == 0:
        return INF
    Z2 = (Z1 * Z1) % P
    M = (3 * (X1 - Z2) * (X1 + Z2)) % P
    Y2 = (Y1 * Y1) % P
    S = (4 * X1 * Y2) % P
    X3 = (M * M - 2 * S) % P
    Y4 = (Y2 * Y2) % P
    Y3 = (M * (S - X3) - 8 * Y4) % P
    Z3 = (2 * Y1 * Z1) % P
    return (X3, Y3, Z3)


def jac_add_affine(pt, aff):
    if aff is None:
        return pt
    X1, Y1, Z1 = pt
    x2, y2 = aff
    if Z1 == 0:
        return (x2, y2, 1)
    Z1_2 = (Z1 * Z1) % P
    U2 = (x2 * Z1_2) % P
    S2 = (y2 * Z1_2 * Z1) % P
    H = (U2 - X1) % P
    R = (S2 - Y1) % P
    if H == 0:
        if R == 0:
            return jac_double((x2, y2, 1))
        return INF
    H2 = (H * H) % P
    H3 = (H2 * H) % P
    V = (X1 * H2) % P
    X3 = (R * R - H3 - 2 * V) % P
    Y3 = (R * (V - X3) - Y1 * H3) % P
    Z3 = (Z1 * H) % P
    return (X3, Y3, Z3)


def jac_to_affine(pt):
    X, Y, Z = pt
    if Z == 0:
        return None
    invZ = pow(Z, P - 2, P)
    invZ2 = (invZ * invZ) % P
    return ((X * invZ2) % P, (Y * invZ2 * invZ) % P)


def scalar_mul_base(k: int):
    acc = INF
    G = (GX, GY)
    for bit in bin(k)[2:]:
        acc = jac_double(acc)
        if bit == "1":
            acc = jac_add_affine(acc, G)
    return jac_to_affine(acc)


def lift_x_even_y(x_bytes: bytes):
    if len(x_bytes) != ELEM_LEN:
        return None
    x = int.from_bytes(x_bytes, "big")
    if x >= P:
        return None
    rhs = (pow(x, 3, P) - 3 * x + B) % P
    y = pow(rhs, 1 << 519, P)
    if (y * y) % P != rhs:
        return None
    if y & 1:
        y = P - y
    return (x, y)


def verify_p521_schnorr(pubkey: bytes, msg: bytes, sig: bytes) -> bool:
    """Consensus P-521 Schnorr verifier matching doc/p2mr-pqc.md L173-179 & p521.cpp L459-494."""
    if len(pubkey) != ELEM_LEN or len(sig) != 2 * ELEM_LEN:
        return False
    P_aff = lift_x_even_y(pubkey)
    if P_aff is None:
        return False
    r_bytes, s_bytes = sig[:ELEM_LEN], sig[ELEM_LEN:]
    r = int.from_bytes(r_bytes, "big")
    s = int.from_bytes(s_bytes, "big")
    if r >= P or s >= N:
        return False
    e = int.from_bytes(sha512_tagged("P521Schnorr/challenge", r_bytes + pubkey + msg), "big")
    neg_P = (P_aff[0], (P - P_aff[1]) % P)
    G_minus_P = jac_to_affine(jac_add_affine((GX, GY, 1), neg_P))
    acc = INF
    for i in range(520, -1, -1):
        acc = jac_double(acc)
        sb = (s >> i) & 1
        eb = (e >> i) & 1
        if sb and eb:
            if G_minus_P is not None:
                acc = jac_add_affine(acc, G_minus_P)
        elif sb:
            acc = jac_add_affine(acc, (GX, GY))
        elif eb:
            acc = jac_add_affine(acc, neg_P)
    R = jac_to_affine(acc)
    if R is None or (R[1] & 1):
        return False
    return R[0] == r


def sign_wide_1024(seckey: bytes, msg: bytes, aux: bytes = b"\x00" * 32) -> bytes:
    """1024-bit wide-nonce signer matching bitcoin-dev p521.py and bdk-dev crates/p521."""
    d0 = int.from_bytes(seckey, "big")
    assert 1 <= d0 < N
    P_pt = scalar_mul_base(d0)
    assert P_pt is not None
    d = (N - d0) if (P_pt[1] & 1) else d0
    pk = P_pt[0].to_bytes(ELEM_LEN, "big")
    t = sha512_tagged("P521Schnorr/aux", d.to_bytes(ELEM_LEN, "big") + aux)
    hi = sha512_tagged("P521Schnorr/nonce", b"\x00" + t + pk + msg)
    lo = sha512_tagged("P521Schnorr/nonce", b"\x01" + t + pk + msg)
    k0 = int.from_bytes(hi + lo, "big") % N
    assert k0 != 0
    R = scalar_mul_base(k0)
    assert R is not None
    k = (N - k0) if (R[1] & 1) else k0
    r_bytes = R[0].to_bytes(ELEM_LEN, "big")
    e = int.from_bytes(sha512_tagged("P521Schnorr/challenge", r_bytes + pk + msg), "big")
    s = (k + e * d) % N
    return r_bytes + s.to_bytes(ELEM_LEN, "big")


def sign_literal_bip340_512(seckey: bytes, msg: bytes, aux: bytes = b"\x00" * 32) -> bytes:
    """Literal carry-over of BIP 340 single-hash nonce derivation using SHA-512 (512 bits mod n)."""
    d0 = int.from_bytes(seckey, "big")
    assert 1 <= d0 < N
    P_pt = scalar_mul_base(d0)
    assert P_pt is not None
    d = (N - d0) if (P_pt[1] & 1) else d0
    pk = P_pt[0].to_bytes(ELEM_LEN, "big")
    t = sha512_tagged("P521Schnorr/aux", d.to_bytes(ELEM_LEN, "big") + aux)
    rand512 = sha512_tagged("P521Schnorr/nonce", t + pk + msg)
    k0 = int.from_bytes(rand512, "big") % N
    assert k0 != 0 and k0 < (1 << 512)
    R = scalar_mul_base(k0)
    assert R is not None
    k = (N - k0) if (R[1] & 1) else k0
    r_bytes = R[0].to_bytes(ELEM_LEN, "big")
    e = int.from_bytes(sha512_tagged("P521Schnorr/challenge", r_bytes + pk + msg), "big")
    s = (k + e * d) % N
    return r_bytes + s.to_bytes(ELEM_LEN, "big")


def lll_reduce(basis, delta=0.99):
    """Exact-integer LLL reduction with O(m) Lovasz local Gram-Schmidt swap updates."""
    m = len(basis)
    n = len(basis[0])
    B = [list(row) for row in basis]
    SCALE = 1 << 500

    def gs_full():
        bs = [[x / SCALE for x in row] for row in B]
        b_star = [[0.0] * n for _ in range(m)]
        mu = [[0.0] * m for _ in range(m)]
        B_norm = [0.0] * m
        for i in range(m):
            v = list(bs[i])
            for j in range(i):
                dot = sum(bs[i][c] * b_star[j][c] for c in range(n))
                mu[i][j] = dot / B_norm[j] if B_norm[j] > 1e-30 else 0.0
                lij = mu[i][j]
                for c in range(n):
                    v[c] -= lij * b_star[j][c]
            b_star[i] = v
            B_norm[i] = sum(x * x for x in v)
        return mu, B_norm

    mu, B_norm = gs_full()
    k = 1
    swaps = 0
    while k < m:
        for j in range(k - 1, -1, -1):
            if abs(mu[k][j]) > 0.5001:
                q = round(mu[k][j])
                if q != 0:
                    Bk = B[k]
                    Bj = B[j]
                    for c in range(n):
                        Bk[c] -= q * Bj[c]
                    for l in range(j):
                        mu[k][l] -= q * mu[j][l]
                    mu[k][j] -= q
        u = mu[k][k - 1]
        if B_norm[k] >= (delta - u * u) * B_norm[k - 1]:
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            swaps += 1
            if swaps % 250 == 0:
                mu, B_norm = gs_full()
            else:
                for j in range(k - 1):
                    mu[k - 1][j], mu[k][j] = mu[k][j], mu[k - 1][j]
                new_B = B_norm[k] + u * u * B_norm[k - 1]
                if new_B < 1e-30:
                    mu, B_norm = gs_full()
                else:
                    coeff = B_norm[k - 1] / new_B
                    mu[k][k - 1] = u * coeff
                    B_norm[k] = B_norm[k] * coeff
                    B_norm[k - 1] = new_B
                    for i in range(k + 1, m):
                        t = mu[i][k]
                        mu[i][k] = mu[i][k - 1] - u * t
                        mu[i][k - 1] = t + mu[k][k - 1] * mu[i][k]
            k = max(k - 1, 1)
    return B


def recover_key_hnp_kannan(pubkey: bytes, sig_samples):
    """
    Sign-free Kannan-embedding HNP recovery of the 521-bit secret key d.
    Centering d = N//2 + d' (|d'| <= N//2 < 2^520) gives
      (s_i - e_i * (N//2)) - e_i * d' == k_signed_i (mod N),  |k_signed_i| < 2^512.
    Weighting nonce columns by W = 256 balances RMS(|W * k_signed_i|) = 2^520 / sqrt(3)
    with RMS(|d'|) = 2^520 / sqrt(3) and sentinel 2^519.
    """
    m = len(sig_samples)
    half_N = N // 2
    W = 256
    SENTINEL = 1 << 519
    dim = m + 2
    basis = []
    for i in range(m):
        row = [0] * dim
        row[i] = W * N
        basis.append(row)
    e_row = [W * (e % N) for (_, e, _) in sig_samples] + [1, 0]
    s_row = [W * ((s - e * half_N) % N) for (_, e, s) in sig_samples] + [0, SENTINEL]
    basis.append(e_row)
    basis.append(s_row)

    red = lll_reduce(basis, delta=0.99)
    for row in red:
        if abs(row[-1]) == SENTINEL:
            sign = 1 if row[-1] == SENTINEL else -1
            d_prime = -sign * row[-2]
            d_cand = (half_N + d_prime) % N
            if 1 <= d_cand < N:
                pt = scalar_mul_base(d_cand)
                if pt is not None and pt[0].to_bytes(ELEM_LEN, "big") == pubkey:
                    return d_cand
    return None


def main():
    args = [a for a in sys.argv[1:] if a != "--quick"]
    quick = "--quick" in sys.argv[1:]

    assert (511 << 512) < N < (512 << 512)
    reachable_512 = 2 * ((1 << 512) - 1)
    coverage_512 = reachable_512 / (N - 1)
    tv_512 = 1.0 - coverage_512

    rem_1024 = (1 << 1024) % N
    tv_1024_exact = Fraction(rem_1024 * (N - rem_1024), N * (1 << 1024))
    assert tv_1024_exact < Fraction(1, 1 << 505)

    print(f"[1] P-521 order N bit-length          : {N.bit_length()} bits (N / 2^512 = {N / (1 << 512):.6f})")
    print(f"[2] Literal 512-bit BIP340 Z_n* cover : {coverage_512:.8%} (< 2/511 = {2/511:.8%})")
    print(f"[3] Literal 512-bit TV distance       : {tv_512:.8f} (> 509/511 = {509/511:.8f})")
    print(f"[4] 1024-bit wide-nonce TV distance   : ~2^-506.504 (< 2^-505 verified exactly)")

    vec_path = args[0] if args else None
    if vec_path and os.path.isfile(vec_path):
        with open(vec_path, "r", encoding="utf-8") as f:
            vecs = json.load(f)
        for idx, v in enumerate(vecs):
            pk = bytes.fromhex(v["pubkey"])
            msg = bytes.fromhex(v["msg"])
            sig = bytes.fromhex(v["sig"])
            expected = bool(v["valid"])
            got = verify_p521_schnorr(pk, msg, sig)
            assert got == expected, f"Vector {idx} mismatch: got {got}, expected {expected}"
            if v.get("seckey"):
                sk = bytes.fromhex(v["seckey"])
                aux = bytes.fromhex(v["aux"])
                assert sign_wide_1024(sk, msg, aux) == sig, f"Vector {idx} 1024-bit sign mismatch"
        print(f"[5] Pinned p521_schnorr_vectors.json  : {len(vecs)}/{len(vecs)} vectors matched bit-for-bit")

    seed_hash = hashlib.sha512(b"FND-024623-clean-room-p521-demo-key").digest()
    seckey_int = (int.from_bytes(seed_hash + b"\x01\x23", "big") % (N - 1)) + 1
    seckey_bytes = seckey_int.to_bytes(ELEM_LEN, "big")
    P_pt = scalar_mul_base(seckey_int)
    assert P_pt is not None
    expected_even_d = (N - seckey_int) if (P_pt[1] & 1) else seckey_int
    pubkey_bytes = P_pt[0].to_bytes(ELEM_LEN, "big")

    num_sigs = 105
    samples = []
    for i in range(num_sigs):
        m = f"P2MR-0xc4-spend-{i}".encode("utf-8")
        sig = sign_literal_bip340_512(seckey_bytes, m)
        assert verify_p521_schnorr(pubkey_bytes, m, sig), f"Signature {i} failed consensus VerifySchnorr!"
        r_b, s_b = sig[:ELEM_LEN], sig[ELEM_LEN:]
        e_val = int.from_bytes(sha512_tagged("P521Schnorr/challenge", r_b + pubkey_bytes + m), "big")
        s_val = int.from_bytes(s_b, "big")
        rem = (s_val - e_val * expected_even_d) % N
        centered = rem - N if rem > N // 2 else rem
        assert abs(centered) < (1 << 512)
        samples.append((m, e_val, s_val))

    print(f"[6] Consensus VerifySchnorr check     : {num_sigs}/{num_sigs} literal-512-bit signatures ACCEPTED")
    if not quick:
        recovered_d = recover_key_hnp_kannan(pubkey_bytes, samples)
        assert recovered_d == expected_even_d, "HNP lattice recovery failed!"
        print(f"[7] Sign-free LLL HNP key recovery    : RECOVERED exact 521-bit key d from {num_sigs} valid signatures!")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
