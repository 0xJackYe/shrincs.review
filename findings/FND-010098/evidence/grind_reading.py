"""Own model (archived FORS+C, SHRINCS-B/L: k=6, a=22, hsl=24, h'=12, 20-byte digest).
Compares reading A (algorithms: indices[k-1]==0, bits 110..131) with reading B
(9-fors.tex L24 prose: 'digest[last a bits] == 0' on the 20-byte H_msg_fors output, bits 138..159)."""
import math, random
K, A, HSL, HP, DBITS = 6, 22, 24, 12, 160
def bits(x, off, ln): return (x >> (DBITS - off - ln)) & ((1 << ln) - 1)
A_RANGE = set(range((K-1)*A, K*A))          # indices[k-1]
B_RANGE = set(range(DBITS - A, DBITS))      # last a bits of 20-byte digest
HT_RANGE = set(range(K*A, K*A + HSL))
print("reading A zero bits:", min(A_RANGE), "..", max(A_RANGE))
print("reading B zero bits:", min(B_RANGE), "..", max(B_RANGE))
print("overlap A/B:", len(A_RANGE & B_RANGE), "bits -> a B-ground digest passes A w.p. 2^-%d" % len(A_RANGE - B_RANGE))
print("B bits inside hypertree field:", len(B_RANGE & HT_RANGE), "of", HSL, "; B bits beyond k*a+hsl:", len(B_RANGE - HT_RANGE - A_RANGE))
# enumerate: sample digests satisfying B, collect hypertree (tree0, leaf0)
rng = random.Random(1); inst = set(); leafs = set(); passA = 0; T = 200000
for _ in range(T):
    d = rng.getrandbits(DBITS) & ~((1 << A) - 1)          # force last a bits zero (reading B)
    ht = bits(d, K*A, HSL); leaf0, tree0 = ht & 0xFFF, ht >> HP
    inst.add((tree0, leaf0)); leafs.add(leaf0)
    passA += bits(d, (K-1)*A, A) == 0
print("reading B: distinct (tree0,leaf0) FORS instances seen in %d samples: %d; distinct leaf0: %s" % (T, len(inst), sorted(leafs)))
print("reading B samples also passing reading A:", passA)
# rough forgery estimate, Q = 2^20 signatures (archived 4-params.tex L30), 5 revealed trees
Q = 2**20
for name, ninst in (("A (2^24 instances)", 2**24), ("B (2^6 instances)", 2**6)):
    lam = Q / ninst
    # P(one fresh index in one tree hits a revealed leaf | r uses) = 1-(1-2^-a)^r ; average over Poisson(lam)
    p = 0.0
    for r in range(0, int(lam*4 + 50)):
        pr = math.exp(-lam + r*math.log(lam) - math.lgamma(r+1)) if lam > 0 else (1.0 if r == 0 else 0.0)
        p += pr * (1 - (1 - 2**-A)**r) ** (K-1)
    p *= 2**-A                                       # grinding condition on the forged digest
    print("reading %s: per-query success ~ 2^%.1f" % (name, math.log2(p)))
