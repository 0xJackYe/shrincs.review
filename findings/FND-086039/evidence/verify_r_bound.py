#!/usr/bin/env python3
"""Own stdlib model of pinned P-521 Schnorr verify; no repo code executed."""
import json, hashlib, math
p = 2**521 - 1
n = int("01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
        "fa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409", 16)
b = int("0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00", 16)
Gx = int("00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66", 16)
Gy = int("011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650", 16)
assert (Gy*Gy - (pow(Gx,3,p) - 3*Gx + b)) % p == 0

def add(P, Q):
    if P is None: return Q
    if Q is None: return P
    x1,y1 = P; x2,y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0: return None
    if P == Q:
        lam = (3*x1*x1 - 3) * pow(2*y1, -1, p) % p
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (lam*lam - x1 - x2) % p
    return (x3, (lam*(x1 - x3) - y1) % p)

def mul(k, P):
    R = None
    while k:
        if k & 1: R = add(R, P)
        P = add(P, P); k >>= 1
    return R

def lift(x):
    if x >= p: return None
    rhs = (pow(x,3,p) - 3*x + b) % p
    y = pow(rhs, (p+1)//4, p)  # p = 3 mod 4
    if y*y % p != rhs: return None
    if y & 1: y = p - y
    return (x, y)

def verify(msg, sig, pub, r_bound):
    if len(pub) != 66 or len(sig) != 132: return False
    P = lift(int.from_bytes(pub,'big'))
    if P is None: return False
    r = int.from_bytes(sig[:66],'big'); s = int.from_bytes(sig[66:],'big')
    if r >= r_bound or s >= n: return False
    tag = hashlib.sha512(b"P521Schnorr/challenge").digest()
    e = int.from_bytes(hashlib.sha512(tag+tag+sig[:66]+pub+msg).digest(),'big')
    R = add(mul(s,(Gx,Gy)), mul(e,(P[0],(-P[1])%p)))
    return R is not None and R[1] % 2 == 0 and R[0] == r

import sys
vecs = json.load(open(sys.argv[1] if len(sys.argv)>1 else "p521_schnorr_vectors.json"))
print("rows", len(vecs), "valid", sum(v["valid"] for v in vecs))
for name, bound in [("correct r<p", p), ("mutant r<n", n)]:
    bad = [i for i,v in enumerate(vecs)
           if verify(bytes.fromhex(v["msg"]), bytes.fromhex(v["sig"]),
                     bytes.fromhex(v["pubkey"]), bound) != v["valid"]]
    print(name, "mismatches", bad)

valid_r = [(int.from_bytes(bytes.fromhex(v["sig"])[:66],'big'), i)
           for i,v in enumerate(vecs) if v["valid"]]
mx, mi = max(valid_r)
print("max valid r row", mi, hex(mx))
print("valid r >= n:", sum(r>=n for r,_ in valid_r), " n-max bits", (n-mx).bit_length())
print("p-n bits", (p-n).bit_length(), "log2(p-n)", round(math.log2(p-n),3),
      "log2(p/(p-n))", round(math.log2(p/(p-n)),3))
print("invalid rows r in [n,p):",
      [i for i,v in enumerate(vecs) if not v["valid"] and len(bytes.fromhex(v["sig"]))>=66
       and n <= int.from_bytes(bytes.fromhex(v["sig"])[:66],'big') < p])

# Single-bit flips of valid sigs (p521_tests.cpp loop): mutant and correct
# can differ only when flipped r' lies in [n,p). Enumerate those, check both.
diff = []
for i,v in enumerate(vecs):
    if not v["valid"]: continue
    sig = bytearray(bytes.fromhex(v["sig"]))
    for pos in range(132):
        bad = bytearray(sig); bad[pos] ^= 1 << (pos % 8)
        r2 = int.from_bytes(bad[:66],'big')
        if n <= r2 < p:
            diff.append((i,pos,
                         verify(bytes.fromhex(v["msg"]),bytes(bad),bytes.fromhex(v["pubkey"]),p),
                         verify(bytes.fromhex(v["msg"]),bytes(bad),bytes.fromhex(v["pubkey"]),n)))
print("bit flips with r' in [n,p):", diff)

# Interval is nonempty on-curve: first x >= n with even-y lift, and x=p-1
x = n
while lift(x) is None: x += 1
print("first on-curve x >= n: n+", x-n, "even y ok", lift(x)[1]%2==0)
print("x=p-1 on curve:", lift(p-1) is not None)
# Expected honest-signer trials to land R.x in interval (x approx uniform)
print("expected trials approx 2^", round(math.log2(p/(p-n)),2))
