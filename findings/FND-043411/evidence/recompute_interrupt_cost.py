#!/usr/bin/env python3
"""Recompute the cost of forging from one interrupted WOTS+C signing snapshot.

Model of GRV-023890: 32 chains, digits 0..15, valid digit vectors sum to 240.
A snapshot leaks chain i at position j (j = 0 is the raw PRF value) while the
released signature has digit a[i] there. A forger can use a different valid
vector d != a if d[k] >= a[k] for the 31 other chains (chains are only moved up
from the released values) and d[i] >= j. Cost is log2(ln2 / p) with
p = count / 16**32, the formula the record uses. Standard library only."""
import math, random

N_CH, MAXD, TOTAL = 32, 15, 240

def count(a, i, j):
    # number of d != a with d[k] >= a[k] (k != i), d[i] >= j, sum(d) == TOTAL
    floors = list(a)
    floors[i] = j
    w = {0: 1}
    for f in floors:
        nw = {}
        for s, c in w.items():
            for d in range(f, MAXD + 1):
                if s + d <= TOTAL:
                    nw[s + d] = nw.get(s + d, 0) + c
        w = nw
    return w.get(TOTAL, 0) - 1

def bits(n):
    return math.log2(math.log(2) / (n / 16 ** 32))

a = [8] * 8 + [7] * 23 + [15]
assert sum(a) == TOTAL
n = count(a, 31, 0)
print("vector", a)
print("count", n, "bits %.4f" % bits(n))
print("below the record's 88.8:", bits(n) < 88.8)

# coarse local search for a lower cost over valid vectors (not a proof of a minimum)
random.seed(1)
best = (bits(n), a[:], 31)
for start in range(40):
    cur = a[:]
    for _ in range(30):
        cur[random.randrange(32)] = random.randrange(0, 16)
        diff = TOTAL - sum(cur)
        while diff:
            k = random.randrange(32)
            step = 1 if diff > 0 else -1
            if 0 <= cur[k] + step <= MAXD:
                cur[k] += step
                diff -= step
        break
    i = max(range(32), key=lambda k: cur[k])
    for _ in range(150):
        nxt = cur[:]
        p, q = random.randrange(32), random.randrange(32)
        if p != q and nxt[p] < MAXD and nxt[q] > 0:
            nxt[p] += 1; nxt[q] -= 1
        else:
            continue
        i2 = max(range(32), key=lambda k: nxt[k])
        if bits(count(nxt, i2, 0)) < bits(count(cur, i, 0)):
            cur, i = nxt, i2
    b = bits(count(cur, i, 0))
    if b < best[0]:
        best = (b, cur[:], i)
print("best found by coarse search: %.4f bits, chain %d raw, vector %s" % (best[0], best[2], best[1]))
