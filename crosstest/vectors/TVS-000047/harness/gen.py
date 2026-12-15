#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Generate TVS-000047: P-521 Schnorr (BIP 340 over P-521) edge-case vectors.

Independent reference written from the scheme description in PIN-R4-net-node
src/crypto/p521.h (x-only 66-byte keys, 132-byte r||s signatures, challenge
e = int(SHA512(SHA512(tag)||SHA512(tag)||r||P||m)) with tag "P521Schnorr/challenge").
It imports no lane under test. Usage: gen.py OUT.jsonl
"""
import hashlib
import json
import sys

P = 2**521 - 1
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
G = (0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66,
     0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650)
L = 66
TVS = "TVS-000047"


def b66(v):
    return v.to_bytes(L, "big")


def challenge(r, px, m):
    t = hashlib.sha512(b"P521Schnorr/challenge").digest()
    return int.from_bytes(hashlib.sha512(t + t + r + px + m).digest(), "big")


def add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0]:
        if (a[1] + b[1]) % P == 0:
            return None
        lam = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, P) % P
    else:
        lam = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (lam * lam - a[0] - b[0]) % P
    return (x, (lam * (a[0] - x) - a[1]) % P)


def mul(k, a):
    r = None
    for i in reversed(range(k.bit_length())):
        r = add(r, r)
        if (k >> i) & 1:
            r = add(r, a)
    return r


def lift(xb):
    if len(xb) != L:
        return None
    x = int.from_bytes(xb, "big")
    if x >= P:
        return None
    c = (x**3 - 3 * x + B) % P
    y = pow(c, (P + 1) // 4, P)
    if y * y % P != c:
        return None
    return (x, y if y % 2 == 0 else P - y)


def verify(px, sig, m):
    pt = lift(px)
    if pt is None or len(sig) != 2 * L:
        return False
    r, s = int.from_bytes(sig[:L], "big"), int.from_bytes(sig[L:], "big")
    if r >= P or s >= N:
        return False
    e = challenge(sig[:L], px, m)
    R = add(mul(s, G), mul((N - e) % N, pt))
    return R is not None and R[1] % 2 == 0 and R[0] == r


def keypair(d):
    pt = mul(d, G)
    return (d if pt[1] % 2 == 0 else N - d), b66(pt[0])


def sign_with_nonce(d, k, m):
    """Sign with an explicit nonce k (test vectors only)."""
    d, px = keypair(d)
    R = mul(k, G)
    k = k if R[1] % 2 == 0 else N - k
    r = b66(R[0])
    return px, r + b66((k + challenge(r, px, m) * d) % N), d


def ladder_events(s, e, lam):
    """Model of the node's VerifySchnorr loop (one pass over 521 bits, addends G, -P, G-P)
    on scalars mod N, with P = lam*G. Returns [(bit, 'double'|'cancel')] for AddAffine calls
    whose accumulator equals the addend or its negative."""
    gmp = (1 - lam) % N
    acc, out = None, []
    for i in range(520, -1, -1):
        if acc is not None:
            acc = 2 * acc % N
        sb, eb = (s >> i) & 1, (e >> i) & 1
        a = None
        if sb and eb:
            a = gmp if gmp else None
        elif sb:
            a = 1
        elif eb:
            a = (-lam) % N
        if a is None:
            continue
        if acc is None:
            acc = a
        elif acc == a:
            out.append((i, "double"))
            acc = 2 * a % N
        elif acc == (-a) % N:
            out.append((i, "cancel"))
            acc = None
        else:
            acc = (acc + a) % N
    return out


def small_y_x(y):
    """An x with x^3 - 3x + b = y^2 (mod P), found by gcd(f, x^P - x); None if no root."""
    c0 = (B - y * y) % P
    f = [c0, P - 3, 0, 1]  # monic cubic, low degree first

    def pmod(a):
        a = a[:]
        while len(a) > 3:
            lead = a.pop()
            for j in range(3):
                a[len(a) - 3 + j] = (a[len(a) - 3 + j] - lead * f[j]) % P
        return a + [0] * (3 - len(a))

    def pmul(a, b):
        r = [0] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, z in enumerate(b):
                r[i + j] = (r[i + j] + x * z) % P
        return pmod(r)

    def ppow(base, n):
        r = [1, 0, 0]
        while n:
            if n & 1:
                r = pmul(r, base)
            base = pmul(base, base)
            n >>= 1
        return r

    def trim(a):
        a = a[:]
        while a and a[-1] == 0:
            a.pop()
        return a

    def gcd(a, b):
        a, b = trim(a), trim(b)
        while b:
            inv = pow(b[-1], -1, P)
            while len(a) >= len(b):
                q = a[-1] * inv % P
                sh = len(a) - len(b)
                for j, z in enumerate(b):
                    a[sh + j] = (a[sh + j] - q * z) % P
                a = trim(a)
                if not a:
                    break
            a, b = b, a
        return a

    h = ppow([0, 1, 0], P)
    h[1] = (h[1] - 1) % P
    g = gcd(f[:], h)
    shift = 1
    while len(g) > 2:  # split with gcd(g, (x+shift)^((P-1)/2) - 1)
        t = ppow([shift, 1, 0], (P - 1) // 2)
        t[0] = (t[0] - 1) % P
        g2 = gcd(g[:], t)
        if 1 < len(g2) < len(g):
            g = g2
        shift += 1
    if len(g) != 2:
        return None
    return (-g[0] * pow(g[1], -1, P)) % P


def flip(b, pos, bit=0):
    x = bytearray(b)
    x[pos] ^= 1 << bit
    return bytes(x)


class Out:
    def __init__(self):
        self.rows = []

    def put(self, vid, cls, px, sig, m, reason, extra=None):
        row = {
            "format": "shrincs-vector/1",
            "id": f"{TVS}/{vid}",
            "op": "p521_verify_schnorr",
            "class": cls,
            "input": {"pubkey": px.hex(), "sig": sig.hex(), "msg": m.hex()},
            "expected": {"pubkey_valid": lift(px) is not None, "valid": verify(px, sig, m)},
            "reason": reason,
        }
        if extra:
            row["notes"] = extra
        self.rows.append(row)


def positive_with_mutations(o, tag, cls, d, k, m, reason, extra=None):
    px, sig, deff = sign_with_nonce(d, k, m)
    assert verify(px, sig, m), tag
    o.put(f"{tag}-valid", cls, px, sig, m, reason, extra)
    o.put(f"{tag}-s-bit0", cls, px, flip(sig, 131), m, "Positive with bit 0 of s flipped.")
    o.put(f"{tag}-r-bit0", cls, px, flip(sig, 65), m, "Positive with bit 0 of r flipped (changes the challenge).")
    o.put(f"{tag}-msg-ext", cls, px, sig, m + b"\x00", "Positive with one byte appended to the message.")
    return px, sig, deff


def search_events(d, want, tries=20000000):
    """Fix the nonce, vary a 4-byte message counter until the loop model shows `want`
    events strictly inside the loop (bit > 0)."""
    deff, px = keypair(d)
    lam = deff
    k = int.from_bytes(hashlib.sha512(b"TVS-000047 nonce " + bytes([d])).digest(), "big") % N
    R = mul(k, G)
    keff = k if R[1] % 2 == 0 else N - k
    r = b66(R[0])
    for c in range(tries):
        m = c.to_bytes(4, "big")
        e = challenge(r, px, m)
        s = (keff + e * deff) % N
        if s.bit_length() > 516:  # events need s and e of similar length (cheap prefilter)
            continue
        ev = [x for x in ladder_events(s, e, lam) if x[0] > 0]
        if want <= {t for _, t in ev}:
            return k, m, ev
    raise SystemExit(f"no {want} event for d={d}")


def main(path):
    o = Out()
    # Class 1: sk = 1, P = G (G has even y), so G - P is infinity.
    assert G[1] % 2 == 0
    positive_with_mutations(o, "c1-sk1", "1-sk1", 1, 0x1234567, b"TVS-000047 sk=1",
                            "sk = 1: P = G, the node's G - P precomputation is the point at infinity and both-bits-set steps add nothing.")
    # Class 2: x = 0 is on the curve (b is a square); no discrete log is known, so only key validity and rejections.
    pt0 = lift(b66(0))
    assert pt0 is not None
    z = b66(0)
    o.put("c2-x0-pubkey-zero-sig", "2-x0", z, bytes(2 * L), b"", "Valid curve point x = 0 as the key; all-zero signature (r = 0, s = 0) must be rejected.",
          {"y_even": hex(pt0[1])})
    o.put("c2-x0-pubkey-r-gx", "2-x0", z, b66(G[0]) + b66(1), b"m", "x = 0 key, r = x(G), s = 1: in range, equation fails.")
    pxv, sigv, _ = sign_with_nonce(7, 99991, b"x0 r")
    o.put("c2-r-zero", "2-x0", pxv, z + sigv[L:], b"x0 r", "Valid key and s, r replaced by 0 (x = 0 is a curve x but the equation fails).")
    # Class 3: x = p (66 bytes 01ff..ff) in the key and in r.
    pb = b66(P)
    o.put("c3-pubkey-p", "3-x-eq-p", pb, sigv, b"x0 r", "Key bytes equal p = 2^521 - 1 (non-canonical encoding of x = 0): reject.")
    o.put("c3-pubkey-p-zero-sig", "3-x-eq-p", pb, bytes(2 * L), b"", "Key bytes equal p, all-zero signature.")
    o.put("c3-r-p", "3-x-eq-p", pxv, pb + sigv[L:], b"x0 r", "r bytes equal p: reject.")
    o.put("c3-pubkey-p-minus-1", "3-x-eq-p", b66(P - 1), sigv, b"x0 r", "Key p - 1 (largest canonical x); validity decided by the curve.")
    # Class 4: top 7 bits of byte 0 set, in pubkey, r and s.
    for hb in (0x02, 0x80, 0xfe):
        o.put(f"c4-pubkey-hi{hb:02x}", "4-high-bits", bytes([hb]) + pxv[1:], sigv, b"x0 r", f"Key byte 0 = {hb:#04x}: value above 2^521, reject.")
        o.put(f"c4-r-hi{hb:02x}", "4-high-bits", pxv, bytes([hb]) + sigv[1:], b"x0 r", f"r byte 0 = {hb:#04x}: reject.")
        o.put(f"c4-s-hi{hb:02x}", "4-high-bits", pxv, sigv[:L] + bytes([hb]) + sigv[L + 1:], b"x0 r", f"s byte 0 = {hb:#04x}: s above n, reject.")
    xr = int.from_bytes(sigv[:L], "big")
    o.put("c4-r-plus-p", "4-high-bits", pxv, b66(xr + P) if xr + P < 2**528 else sigv, b"x0 r", "r replaced by r + p (same field value, top byte 0x02): reject.")
    # Class 5: s boundaries.
    o.put("c5-s-eq-n", "5-s-bounds", pxv, sigv[:L] + b66(N), b"x0 r", "s = n: reject by range.")
    sv = int.from_bytes(sigv[L:], "big")
    if sv + N < 2**528:
        o.put("c5-s-plus-n", "5-s-bounds", pxv, sigv[:L] + b66(sv + N), b"x0 r", "s + n of a valid signature (same scalar mod n): reject by range.")
    o.put("c5-s-zero", "5-s-bounds", pxv, sigv[:L] + b66(0), b"x0 r", "s = 0: passes the range check, equation fails.")
    o.put("c5-s-n-minus-1", "5-s-bounds", pxv, sigv[:L] + b66(N - 1), b"x0 r", "s = n - 1: passes the range check, equation fails.")
    o.put("c5-valid-base", "5-s-bounds", pxv, sigv, b"x0 r", "The valid signature the class 2-5 mutations start from.")
    # Class 6: AddAffine equal-point doubling and opposite-point cancellation inside the loop, sk = 4.
    dc = next(d for d in range(2, 64) if keypair(d)[0] == d)  # P = +d*G, so early accumulators can be -addend
    for want, tag, dd in (({"double"}, "c6-double", 4), ({"cancel"}, "c6-cancel", dc)):
        k, m, ev = search_events(dd, want)
        positive_with_mutations(o, tag, "6-addaffine", dd, k, m,
                                f"sk = {dd}; the node's loop model reaches AddAffine's {'equal-point (doubling)' if 'double' in want else 'opposite-point (infinity)'} branch mid-loop.",
                                {"loop_events": [[b, t] for b, t in ev], "nonce": hex(k)})
    # Class 7: s*G - e*P = O (set s = e*d for an arbitrary r).
    deff, px7 = keypair(5)
    for i, r in enumerate((sigv[:L], b66(G[0]))):
        m = b"R is infinity %d" % i
        e = challenge(r, px7, m)
        o.put(f"c7-r-infinity-{i}", "7-r-infinity", px7, r + b66(e * deff % N), m, "s = e*d, so s*G - e*P is the point at infinity: reject.")
    # Class 8: small y keys (FND-001080). No discrete log is known: key validity and rejection only.
    for y in (4, 5, 7, 10):
        x = small_y_x(y)
        if x is None:
            continue
        assert (x**3 - 3 * x + B - y * y) % P == 0
        pk = b66(x)
        ly = lift(pk)[1]
        o.put(f"c8-small-y-{y}", "8-small-y", pk, sigv, b"x0 r", f"Key whose curve point has y = {y}; the even-y lift is y = {ly if ly < 2**64 else 'p - %d' % (P - ly)}.",
              {"curve_y": y, "even_y_lift": hex(ly)})
        o.put(f"c8-small-y-{y}-zero-sig", "8-small-y", pk, bytes(2 * L), b"", f"y = {y} key, all-zero signature.")
    # Extra: random positives with flip-p / flip-r style negatives (parity checks on generic points).
    for i in range(12):
        seed = hashlib.sha512(b"TVS-000047 key %d" % i).digest()
        d = int.from_bytes(seed, "big") % (N - 1) + 1
        k = int.from_bytes(hashlib.sha512(b"TVS-000047 k %d" % i).digest(), "big") % (N - 1) + 1
        m = hashlib.sha256(b"msg %d" % i).digest()
        px, sig, deff = sign_with_nonce(d, k, m)
        o.put(f"x-rand-{i:02d}-valid", "x-random", px, sig, m, "Random key and nonce, valid.")
        # flip_p: sign with the negated key, so the equation uses -P.
        R = mul(k, G)
        keff = k if R[1] % 2 == 0 else N - k
        r = sig[:L]
        o.put(f"x-rand-{i:02d}-flip-p", "x-random", px, r + b66((keff + challenge(r, px, m) * (N - deff)) % N), m, "Signed with the negated key: reject.")
        # flip_r: odd-y nonce point.
        kb = N - keff
        o.put(f"x-rand-{i:02d}-flip-r", "x-random", px, r + b66((kb + challenge(r, px, m) * deff) % N), m, "Nonce point with odd y: reject.")
    with open(path, "w") as f:
        for row in o.rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    print(len(o.rows), "vectors", sum(r["expected"]["valid"] for r in o.rows), "valid")


if __name__ == "__main__":
    main(sys.argv[1])
