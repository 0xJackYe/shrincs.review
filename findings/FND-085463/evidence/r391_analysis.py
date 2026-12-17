#!/usr/bin/env python3
"""TASK-921050 evidence: R_391 = (n_521 - 1) / d1.

Checks:
  1. d1 divides n_521 - 1 exactly; R_391 = (n_521 - 1)/d1 has 391 bits and
     equals the P391 value recorded by GRV-053083; the full factorization
     2^3*7*11*1283*q1*q2*P391 reproduces n_521 - 1.
  2. Primality of R_391: Miller-Rabin (first 40 primes + 24 random bases,
     fixed seed) and a strong Lucas PRP test (BPSW-style; D = 1 mod 4 with
     jacobi(D, R_391) = -1).
  3. Cheon cost thresholds: cost(d) = log2(sqrt(n/d) + sqrt(d)); the least
     additional factor f that would put cost(d1*f) below 2^192 and below
     2^160, and the cost if R_391 itself is the only remaining factor.

Standard library only. No network, no subprocess, no upstream code executed.
Provenance of the constants is in the finding (pin PIN-R4-net-node, blob
bb13073c6608fbb56b3ed24eea569e7374ad8bae, src/crypto/p521.cpp L109-112;
factors q1, q2, P391 from GRV-053083).
"""
import math
import random
from decimal import Decimal, getcontext

getcontext().prec = 80

# --- pinned constant: CURVE_N (n_521), PIN-R4-net-node L109-112 -------------
N_HEX = (
    "01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    "fffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e9138"
    "6409"
)
n = int(N_HEX, 16)

# --- recorded factors (GRV-053083) ------------------------------------------
SMALL = 2**3 * 7 * 11 * 1283               # = 790328
q1 = 1458105463                            # 31 bits, prime (record)
q2 = 1647781915921980690468599             # 81 bits, probable prime (record)
P391_REC = int(
    "5bc065010a97a162f78b610a077bb97b53886bb266481d591d2d02fd6aa2bf7392"
    "c391499b2d8f744518c799a7c35911a7", 16)

d1 = 790328 * q1 * q2                      # 131 bits (task statement)

print("== 1. identities ==")
print("790328 == 2^3*7*11*1283:", SMALL == 790328)
print("log2(n) =", f"{math.log2(n):.6f}", "| sqrt(n) ~ 2^", f"{math.log2(n) / 2:.4f}")
print("d1 bits:", d1.bit_length())
assert d1 == 1898873518475180724503002533770555108536, "d1 mismatch vs task/REV-010917"
print("(n-1) % d1 =", (n - 1) % d1)
R = (n - 1) // d1
print("R_391 bits:", R.bit_length())
print("R_391 == recorded P391:", R == P391_REC)
print("R_391 hex:", hex(R))
print("2^3*7*11*1283*q1*q2*R_391 == n-1:", SMALL * q1 * q2 * R == n - 1)
print("record factorization 2^3*7*11*1283*q1*q2*P391 == n-1:",
      SMALL * q1 * q2 * P391_REC == n - 1)

print()
print("== 2. primality of R_391 ==")

def mr_round(a, m):
    d = m - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    x = pow(a, d, m)
    if x in (1, m - 1):
        return True
    for _ in range(s - 1):
        x = x * x % m
        if x == m - 1:
            return True
    return False

FIRST40 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
           61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131,
           137, 139, 149, 151, 157, 163, 167, 173]
mr_ok = all(mr_round(a, R) for a in FIRST40)
rng = random.Random(921050)
rand_bases = [rng.randrange(2, R - 1) for _ in range(24)]
mr_rand_ok = all(mr_round(a, R) for a in rand_bases)
print("Miller-Rabin first 40 primes:", "pass" if mr_ok else "FAIL")
print("Miller-Rabin 24 random bases (seed 921050):", "pass" if mr_rand_ok else "FAIL")

def jacobi(a, m):
    a %= m
    t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if m % 8 in (3, 5):
                t = -t
        a, m = m, a
        if a % 4 == 3 and m % 4 == 3:
            t = -t
        a %= m
    return t if m == 1 else 0

def strong_lucas_prp(m, D):
    """Strong Lucas PRP test for odd m with D = 1 (mod 4), jacobi(D, m) = -1."""
    assert D % 4 == 1 and (1 - D) % 4 == 0
    P = 1
    Q = (1 - D) // 4
    assert (P * P - 4 * Q) == D
    d = m + 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    inv2 = (m + 1) // 2
    Dmod = D % m
    U, V, Qk = 1, P % m, Q % m          # U_1, V_1, Q^1
    for bit in bin(d)[3:]:
        # index k -> 2k (always)
        U, V, Qk = U * V % m, (V * V - 2 * Qk) % m, Qk * Qk % m
        if bit == "1":
            # index 2k -> 2k+1
            U_new = ((P * U + V) * inv2) % m
            V_new = ((Dmod * U + P * V) * inv2) % m
            U, V = U_new, V_new
            Qk = (Q * Qk) % m          # Q^{2k+1} = Q * Q^{2k}
    if U % m == 0 or V % m == 0:
        return True
    V2, Q2 = V, Qk
    for _ in range(s - 1):
        V2 = (V2 * V2 - 2 * Q2) % m
        Q2 = Q2 * Q2 % m
        if V2 == 0:
            return True
    return False

# D sequence 5, -7, 9, -11, 13, ... all = 1 (mod 4); first with jacobi -1
D_used = None
for k in range(2, 60):
    cand = (2 * k + 1) if k % 2 == 0 else -(2 * k + 1)
    assert cand % 4 == 1
    if jacobi(cand, R) == -1:
        D_used = cand
        break
print("Lucas D used:", D_used, "| jacobi(D, R_391) =", jacobi(D_used, R))
lucas_ok = strong_lucas_prp(R, D_used)
print("Strong Lucas (BPSW-style):", "pass" if lucas_ok else "FAIL")

# self-tests: known primes must pass; 2047 (= 23*89, a base-2 strong
# pseudoprime) must fail the Lucas test for the D values tried (BPSW sanity)
def first_D(m, limit=60):
    for k in range(2, limit):
        cand = (2 * k + 1) if k % 2 == 0 else -(2 * k + 1)
        if cand % 4 == 1 and jacobi(cand, m) == -1:
            return cand
    return None
primes_ok = all(strong_lucas_prp(p, first_D(p)) for p in
                [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 101, 1009, 104729])
neg = [strong_lucas_prp(2047, first_D(2047, 200) or 5)]
print("Lucas self-test known primes (3..104729):", "all pass" if primes_ok else "FAIL")
print("Lucas control 2047 (composite):", "correctly composite" if not any(neg) else "SUSPICIOUS")
print("VERDICT:",
      "R_391 passes MR(40 primes + 24 random bases) and strong Lucas -> probable prime"
      if (mr_ok and mr_rand_ok and lucas_ok) else "R_391 FAILED a primality test")

print()
print("== 3. Cheon cost thresholds ==")
N_d, LN2 = Decimal(n), Decimal(2).ln()

def cost_log2(d_int):
    dd = Decimal(int(d_int))
    val = (N_d / dd).sqrt() + dd.sqrt()
    return float(val.ln() / LN2)

print("cost(d1) =", f"{cost_log2(d1):.6f}")
print("cost(n-1) = cost(d1 * R_391) =", f"{cost_log2(d1 * R):.6f}")

def least_f_below(target):
    lo, hi = 1, 10**30
    while cost_log2(d1 * hi) >= target:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if cost_log2(d1 * mid) < target:
            hi = mid
        else:
            lo = mid + 1
    return lo

f192 = least_f_below(192.0)
f160 = least_f_below(160.0)
print("least f with cost(d1*f) < 2^192: f >=", f192, "~ 2^", f"{math.log2(f192):.2f}")
print("   cost(d1*f192) =", f"{cost_log2(d1 * f192):.6f}",
      "| cost(d1*(f192-1)) =", f"{cost_log2(d1 * (f192 - 1)):.6f}")
print("least f with cost(d1*f) < 2^160: f >=", f160, "~ 2^", f"{math.log2(f160):.2f}")
print("   cost(d1*f160) =", f"{cost_log2(d1 * f160):.6f}",
      "| cost(d1*(f160-1)) =", f"{cost_log2(d1 * (f160 - 1)):.6f}")
print("cost with smallest possible factor 2^31 (GRV-053083 trial-division bound):",
      f"{cost_log2(d1 * 2**31):.6f}")
print("f160 bits:", f160.bit_length(), "| f160 =", f160)
print("f160 < R_391:", f160 < R)