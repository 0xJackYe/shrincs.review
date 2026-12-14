#!/usr/bin/env python3
"""Exact-arithmetic model of generate.py's qStar/qOne checks for SLH128s.

This is a clean-room transcription of the rational formulas in Certify.lean.
It does not import, execute, or modify the upstream generator or Lean files.
"""
from fractions import Fraction as F
from functools import lru_cache
from math import factorial, log2, prod

P = 256
H, K, A, LK, LR, G = 63, 14, 12, 128, 64, 60


def rup_q(x):
    return F(-((-x.numerator * 2**P) // x.denominator), 2**P)


def sq_up_q(e, x):
    for _ in range(e):
        x = rup_q(x * x)
    return x


def descf(n, g):
    return prod(range(n - g + 1, n + 1))


def choose_q(n, k):
    return F(descf(n, k), factorial(k))


@lru_cache(None)
def stirling2(n, k):
    if n == 0 and k == 0:
        return 1
    if n == 0 or k == 0:
        return 0
    return k * stirling2(n - 1, k) + stirling2(n - 1, k - 1)


def gamma_hi():
    th = F(1, 2**H)
    a = sq_up_q(LR, 1 - th)
    tail = ((2**LR * th) ** (G + 1) / factorial(G + 1)
            * (1 / (1 - 2**LR * th / (G + 2))))
    out = [F(0)] * (K + 1)
    for g in range(G + 1):
        w = a * choose_q(2**LR, g) * (th / (1 - th)) ** g
        u = 1 - (1 - F(1, 2**A)) ** g
        up = F(1)
        for j in range(K + 1):
            out[j] += w * up
            up *= u
    return [x + tail for x in out]


def ceil_dyadic(x, bits=64):
    n, d = x.numerator, x.denominator
    e = bits - (n.bit_length() - d.bit_length()) - 1
    if e >= 0:
        m = -((-n * 2**e) // d)
    else:
        m = -((-n) // (d * 2**(-e)))
    return F(m, 2**e) if e >= 0 else F(m * 2**(-e))


def pull_harm(gamma, m):
    t = 2**A
    return sum(choose_q(K, w) * factorial(m) * stirling2(w, m)
               * F(1, t) ** w * gamma[K - w]
               for w in range(m, K + 1))


def pull_sum(gamma, q):
    th = F(1, 2**H)
    r, nk = 2**LR, 2**LK
    total = F(0)
    for m in range(1, min(K, q, r) + 1):
        total += ((q + 1) * choose_q(q, m) * descf(r, m)
                  * F(1, nk) ** m * th ** m * pull_harm(gamma, m))
    return total


def main_bound(gamma, q):
    return (q + 1) * gamma[K] + pull_sum(gamma, q)


def floor_pow2(b, n=100):
    lo, hi = 1, 2 ** (b // n + 1)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid**n <= 2**b:
            lo = mid
        else:
            hi = mid
    return lo


def q_one(b):
    q = floor_pow2(b) + 1
    while (q - 1) ** 100 >= 2**b:
        q -= 1
    return q


def log2_frac(x):
    n, d = x.numerator, x.denominator
    shift = n.bit_length() - d.bit_length()
    return shift + log2(F(n, d) / F(2) ** shift)


gamma = [ceil_dyadic(x) for x in gamma_hi()]

lo, hi = 1, 2 ** (LK + 1)
while hi - lo > 1:
    mid = (lo + hi) // 2
    if pull_sum(gamma, mid) <= 1:
        lo = mid
    else:
        hi = mid
q_star = lo

current_q_one = q_one(12755)
assert q_star == 250858914120213131334775798725757551888
assert current_q_one == 249101272995733428353121985496276903120
print("current qStar:", q_star)
print("current qStar lower-bound check:", q_star**100 >= 2**12755)
print("current qOne:", current_q_one)
print("current qOne bound check:", main_bound(gamma, current_q_one) <= 1)

# A one-hundredth change to the SLH128s paper q_1 entry (127.56 -> 127.57).
b1 = 12756
bad_q_one = q_one(b1)
print("qOne after paper q_1 = 127.57:", bad_q_one)
print("its lower-bound check:", bad_q_one**100 >= 2**b1)
print("its mainBound check (ok1):", main_bound(gamma, bad_q_one) <= 1)
print("log2(mainBound) at that qOne:", log2_frac(main_bound(gamma, bad_q_one)))

# A two-hundredths change to the SLH128s paper q* entry (127.56 -> 127.58).
bq = 12757
print("qStar lower-bound check after paper q* = 127.58 (okq):",
      q_star**100 >= 2**bq)
print("log2(qStar):", log2_frac(F(q_star)))
