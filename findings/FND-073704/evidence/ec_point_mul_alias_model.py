# Clean-room model (no AWS-LC code) of the control flow in aws-lc
# crypto/fipsmodule/ec/ec.c ec_point_mul_no_self_test (commit 3b08e1a9, L839-858)
# on NIST P-521, comparing r != p with r == p (same object) when both scalars are set.
import random
p = 2**521 - 1
b = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
G = (0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66,
     0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650)
n = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409

def add(P, Q):
    if P is None: return Q
    if Q is None: return P
    if P[0] == Q[0] and (P[1] + Q[1]) % p == 0: return None
    if P == Q: l = (3 * P[0] * P[0] - 3) * pow(2 * P[1], -1, p) % p
    else: l = (Q[1] - P[1]) * pow(Q[0] - P[0], -1, p) % p
    x = (l * l - P[0] - Q[0]) % p
    return (x, (l * (P[0] - x) - P[1]) % p)

def mul(k, P):
    R = None
    while k:
        if k & 1: R = add(R, P)
        P = add(P, P); k >>= 1
    return R

class Point:  # stands in for EC_POINT; .raw is the stored point
    def __init__(self, raw): self.raw = raw

def ec_point_mul(r, g_scalar, pt, p_scalar):
    if g_scalar is not None:
        r.raw = mul(g_scalar % n, G)          # L839-845: writes r->raw first
    if p_scalar is not None:
        tmp = mul(p_scalar % n, pt.raw)       # L847-853: reads p->raw afterwards
        r.raw = tmp if g_scalar is None else add(r.raw, tmp)  # L854-858

random.seed(1)
for _ in range(3):
    a, c, k = (random.randrange(1, n) for _ in range(3))
    P = mul(k, G)
    expected = add(mul(a, G), mul(c, P))
    r1 = Point(None); src = Point(P); ec_point_mul(r1, a, src, c)   # r != p
    r2 = Point(P);    ec_point_mul(r2, a, r2, c)                   # r == p
    assert r1.raw == expected
    assert r2.raw == mul((a + c * a) % n, G) and r2.raw != expected
print("r != p: a*G + c*P (correct); r == p: a*G + c*(a*G), a different point")
