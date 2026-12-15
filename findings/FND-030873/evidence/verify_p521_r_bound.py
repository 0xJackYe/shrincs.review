#!/usr/bin/env python3
"""Clean-room stdlib verification that shared P-521 vectors do not isolate r < p.

Usage:
    python3 -I verify_p521_r_bound.py <path/to/p521_schnorr_vectors.json>

Re-implements P-521 Schnorr verification (p = 2^521 - 1) in three modes:
  - strict:   rejects r >= p (matches bitcoin-dev p521.cpp and bdk-dev crates/p521)
  - mod_p:    omits r < p and compares R.x == r mod p
  - mask_521: omits r < p and compares R.x == (r & (2^521 - 1))

Verifies that all three modes match 64/64 shared vectors, then constructs two
negative vectors (r = GX + p and r = GX + 2^521, with matching s = (1 + e) mod n
for d = 1, k = 1) that isolate both mutations.
"""
import hashlib
import json
import sys

P = (1 << 521) - 1
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
GY = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
A = P - 3


def jdbl(pt):
    X1, Y1, Z1 = pt
    if Y1 == 0 or Z1 == 0:
        return (0, 1, 0)
    Z1_2 = (Z1 * Z1) % P
    Y1_2 = (Y1 * Y1) % P
    S = (4 * X1 * Y1_2) % P
    M = (3 * (X1 - Z1_2) * (X1 + Z1_2)) % P
    X3 = (M * M - 2 * S) % P
    Y3 = (M * (S - X3) - 8 * Y1_2 * Y1_2) % P
    Z3 = (2 * Y1 * Z1) % P
    return (X3, Y3, Z3)


def jadd_aff(pt, aff):
    X1, Y1, Z1 = pt
    x2, y2 = aff
    if Z1 == 0:
        return (x2, y2, 1)
    Z1_2 = (Z1 * Z1) % P
    Z1_3 = (Z1_2 * Z1) % P
    U2 = (x2 * Z1_2) % P
    S2 = (y2 * Z1_3) % P
    H = (U2 - X1) % P
    R = (S2 - Y1) % P
    if H == 0:
        return jdbl(pt) if R == 0 else (0, 1, 0)
    H2 = (H * H) % P
    H3 = (H2 * H) % P
    U1H2 = (X1 * H2) % P
    X3 = (R * R - H3 - 2 * U1H2) % P
    Y3 = (R * (U1H2 - X3) - Y1 * H3) % P
    Z3 = (H * Z1) % P
    return (X3, Y3, Z3)


def to_aff(pt):
    X, Y, Z = pt
    if Z == 0:
        return None
    zi = pow(Z, P - 2, P)
    zi2 = (zi * zi) % P
    return ((X * zi2) % P, (Y * zi2 * zi) % P)


def lift_x(x):
    if x >= P:
        return None
    y2 = (pow(x, 3, P) + A * x + B) % P
    y = pow(y2, (P + 1) // 4, P)
    if (y * y) % P != y2:
        return None
    return (x, y if y % 2 == 0 else P - y)


def mul_comb(s, e, Ppt):
    G = (GX, GY)
    negP = (Ppt[0], (P - Ppt[1]) % P)
    GminusP = to_aff(jadd_aff((GX, GY, 1), negP))
    acc = (0, 1, 0)
    for i in range(520, -1, -1):
        acc = jdbl(acc)
        sb = (s >> i) & 1
        eb = (e >> i) & 1
        if sb and eb:
            if GminusP is not None:
                acc = jadd_aff(acc, GminusP)
        elif sb:
            acc = jadd_aff(acc, G)
        elif eb:
            acc = jadd_aff(acc, negP)
    return to_aff(acc)


def challenge(r_b, pk_b, msg_b):
    tag = hashlib.sha512(b"P521Schnorr/challenge").digest()
    digest = hashlib.sha512(tag + tag + r_b + pk_b + msg_b).digest()
    return int.from_bytes(digest, "big") % N


def verify(pk_b, msg_b, sig_b, mode="strict"):
    if len(pk_b) != 66 or len(sig_b) != 132:
        return False
    Ppt = lift_x(int.from_bytes(pk_b, "big"))
    if Ppt is None:
        return False
    r_b, s_b = sig_b[:66], sig_b[66:]
    r = int.from_bytes(r_b, "big")
    s = int.from_bytes(s_b, "big")
    if s >= N:
        return False
    if mode == "strict":
        if r >= P:
            return False
        r_cmp = r
    elif mode == "mod_p":
        r_cmp = r % P
    elif mode == "mask_521":
        r_cmp = r & P
    else:
        raise ValueError(mode)
    e = challenge(r_b, pk_b, msg_b)
    R = mul_comb(s, e, Ppt)
    if R is None or R[1] % 2 != 0:
        return False
    return R[0] == r_cmp


def main():
    if len(sys.argv) == 2:
        with open(sys.argv[1], "r", encoding="utf-8") as fh:
            vecs = json.load(fh)
        for mode in ("strict", "mod_p", "mask_521"):
            matched = sum(
                verify(bytes.fromhex(v["pubkey"]), bytes.fromhex(v["msg"]), bytes.fromhex(v["sig"]), mode)
                == v["valid"]
                for v in vecs
            )
            print(f"shared_vectors[{mode}]: {matched}/{len(vecs)} matched")
            assert matched == len(vecs)

    pk_b = GX.to_bytes(66, "big")
    msg_b = bytes(32)
    for name, r_val, exp in [
        ("Vector_A_GX_plus_p", GX + P, {"strict": False, "mod_p": True, "mask_521": False}),
        ("Vector_B_GX_plus_2_521", GX + (1 << 521), {"strict": False, "mod_p": False, "mask_521": True}),
    ]:
        r_b = r_val.to_bytes(66, "big")
        e = challenge(r_b, pk_b, msg_b)
        s = (1 + e) % N
        sig_b = r_b + s.to_bytes(66, "big")
        got = {m: verify(pk_b, msg_b, sig_b, m) for m in ("strict", "mod_p", "mask_521")}
        print(f"{name}: {got}")
        print(f"  sig={sig_b.hex()}")
        assert got == exp


if __name__ == "__main__":
    main()
