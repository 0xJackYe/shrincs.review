#!/usr/bin/env python3
"""Model of bdk-dev crates/p521 SecretKey::sign (blob 0e7cdea5, L197-235) and a
single-fault differential key recovery against deterministic (aux = 0) signing.

Written from the algorithm text; no upstream code is imported or run.

Usage: p521_fault.py VECTORS_JSON
"""
import hashlib
import json
import sys

# NIST P-521 (FIPS 186-5 / SEC 2). main() checks n * G = O before use.
p = 2**521 - 1
n = int(
    "01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409",
    16,
)
b = int(
    "0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00",
    16,
)
Gx = int(
    "00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66",
    16,
)
Gy = int(
    "011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650",
    16,
)
G = (Gx, Gy)
E = 66  # ELEMENT_SIZE


def add(P, Q):
    if P is None:
        return Q
    if Q is None:
        return P
    if P[0] == Q[0] and (P[1] + Q[1]) % p == 0:
        return None
    if P == Q:
        lam = (3 * P[0] * P[0] - 3) * pow(2 * P[1], p - 2, p) % p
    else:
        lam = (Q[1] - P[1]) * pow(Q[0] - P[0], p - 2, p) % p
    x = (lam * lam - P[0] - Q[0]) % p
    return (x, (lam * (P[0] - x) - P[1]) % p)


def mul(k, P):
    R = None
    for bit in bin(k % n)[2:]:
        R = add(R, R)
        if bit == "1":
            R = add(R, P)
    return R


def mul_raw(k, P):
    R = None
    for bit in bin(k)[2:]:
        R = add(R, R)
        if bit == "1":
            R = add(R, P)
    return R


def be(x, size=E):
    return x.to_bytes(size, "big")


def tagged_hash(tag, *parts):
    th = hashlib.sha512(tag.encode()).digest()
    h = hashlib.sha512(th + th)
    for part in parts:
        h.update(part)
    return h.digest()


def from_512(bs):
    return int.from_bytes(bs, "big")  # always below n


def from_1024(hi, lo):
    return (from_512(hi) * 2**512 + from_512(lo)) % n


def pubkey(sk):
    P = mul(sk, G)
    return be(P[0]), P


def sign(sk, msg, aux, fault=None):
    """SecretKey::sign. `fault`, if set, flips one bit of the nonce point's X
    coordinate after it is computed: the published r is wrong, k is not."""
    pk, P = pubkey(sk)
    d = (-sk) % n if P[1] & 1 else sk
    t = tagged_hash("P521Schnorr/aux", be(d), aux)
    hi = tagged_hash("P521Schnorr/nonce", b"\x00", t, pk, msg)
    lo = tagged_hash("P521Schnorr/nonce", b"\x01", t, pk, msg)
    k = from_1024(hi, lo)
    R = mul(k, G)
    if R[1] & 1:
        k = (-k) % n
    rx = R[0]
    if fault is not None:
        rx ^= 1 << fault
    r = be(rx)
    e = from_512(tagged_hash("P521Schnorr/challenge", r, pk, msg))
    s = (k + e * d) % n
    return r + be(s)


def lift_x(xb):
    x = int.from_bytes(xb, "big")
    if x >= p:
        return None
    y2 = (pow(x, 3, p) - 3 * x + b) % p
    y = pow(y2, (p + 1) // 4, p)  # p = 3 mod 4
    if y * y % p != y2:
        return None
    return (x, y if y % 2 == 0 else p - y)


def verify(pk, sig, msg):
    P = lift_x(pk)
    if P is None or len(sig) != 2 * E:
        return False
    r, s = sig[:E], int.from_bytes(sig[E:], "big")
    if s >= n:
        return False
    e = from_512(tagged_hash("P521Schnorr/challenge", r, pk, msg))
    Rp = add(mul(s, G), mul(n - e, P))
    return Rp is not None and Rp[1] % 2 == 0 and be(Rp[0]) == r


def recover(pk, msg, good, bad):
    """Secret key candidates from two signatures of one message that share k."""
    e1 = from_512(tagged_hash("P521Schnorr/challenge", good[:E], pk, msg))
    e2 = from_512(tagged_hash("P521Schnorr/challenge", bad[:E], pk, msg))
    s1 = int.from_bytes(good[E:], "big")
    s2 = int.from_bytes(bad[E:], "big")
    d = (s1 - s2) * pow(e1 - e2, -1, n) % n
    return d if be(mul(d, G)[0]) == pk else None


def main():
    assert mul_raw(n, G) is None and pow(2, 521) - 1 == p
    vectors = json.load(open(sys.argv[1]))
    keys = {"secret key 1": 1, "secret key 2": 2, "secret key n-1": n - 1, "secret key n-2": n - 2}
    checked = 0
    for v in vectors:
        name = v["comment"].split(",")[0]
        if name in keys and v["valid"]:
            sk = keys[name]
            msg = bytes.fromhex(v["msg"])
            assert pubkey(sk)[0].hex() == v["pubkey"], v["comment"]
            got = sign(sk, msg, bytes(32))
            ok = got.hex() == v["sig"]
            print(f"KAT {v['comment']}: model signature {'matches' if ok else 'DIFFERS'}")
            assert ok
            checked += 1
    assert checked >= 1
    print(f"model matches {checked} known-answer signatures (aux = 32 zero bytes)\n")

    # The attack. One secret key, one 32-byte signature message (a P2MR sighash).
    sk = from_512(tagged_hash("demo", b"key")) % n
    pk, _ = pubkey(sk)
    d_even = sk if pubkey(sk)[1][1] % 2 == 0 else n - sk
    msg = hashlib.sha256(b"p2mr sighash of the spend").digest()
    zero = bytes(32)

    bad = sign(sk, msg, zero, fault=200)   # first attempt, one faulted bit in R.x
    good = sign(sk, msg, zero)             # the re-sign of the same message
    print("deterministic aux (sign_pqc):")
    print("  faulty signature verifies:", verify(pk, bad, msg))
    print("  re-signed signature verifies:", verify(pk, good, msg))
    d = recover(pk, msg, good, bad)
    print("  secret key recovered from the pair:", d is not None and d == d_even)

    bad = sign(sk, msg, b"\x11" * 32, fault=200)
    good = sign(sk, msg, b"\x22" * 32)
    print("fresh aux per call (sign_p521 with random aux):")
    print("  secret key recovered from the pair:", recover(pk, msg, good, bad) is not None)


if __name__ == "__main__":
    main()
