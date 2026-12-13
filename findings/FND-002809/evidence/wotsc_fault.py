"""Forgery probability per fresh trial after WOTS+C fault scenarios (R1 parameters).

Revealed chain floor m (chain i known from m_i upward). Forgery iff y >= m, sum(y)=240,
y uniform in [0,15]^32. Uses count_ge from wotsc_reuse.py.

Scenarios (x = correct constant-sum vector of the honest signature):
  S1  sum-check skipped, faulty signature only: m = x' with x' uniform digits, sum != 240
  S2  S1 followed by a correct re-signature at the same leaf: m = min(x, x')
  S3  one bit of one digit flipped after the sum check (signer signs x with digit changed),
      plus the correct re-signature: m = min(x, x_flipped)
  S4  one chain's iteration loop stopped d steps early (d uniform 1..x_i), plus correct
      re-signature: m = x - d e_i
"""
import math
import sys

import numpy as np

sys.path.insert(0, sys.argv.pop(1))
import wotsc_reuse as w  # noqa: E402

rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
n = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
L, W, S = 32, 16, 240


def lg(m):
    c = w.count_ge(np.asarray(m))
    return 128 - math.log2(c) if c else math.inf


def report(name, logs):
    logs = np.array(logs)
    fin = logs[np.isfinite(logs)]
    q = np.percentile(fin, [5, 25, 50, 75, 95])
    print(f"{name}: n={len(logs)} forgeable={len(fin)/len(logs):.3f}")
    print("   log2(1/p) p5/p25/p50/p75/p95: " + " ".join(f"{v:.2f}" for v in q))
    print(f"   share <= 2^40 classical: {np.mean(logs <= 40):.4f}   <= 2^64: {np.mean(logs <= 64):.4f}")


xs = w.sample_constant_sum(n)
xp = rng.integers(0, W, size=(4 * n, L))
xp = xp[xp.sum(1) != S][:n]

report("S1 sum-skip, faulty sig only", [lg(v) for v in xp])
report("S2 sum-skip + same-leaf retry", [lg(np.minimum(a, b)) for a, b in zip(xs, xp)])

s3 = []
for x in xs:
    i, b = rng.integers(0, L), rng.integers(0, 4)
    f = x.copy(); f[i] ^= (1 << b)
    s3.append(lg(np.minimum(x, f)))
report("S3 digit bit-flip + retry", s3)

s4 = []
for x in xs:
    nz = np.flatnonzero(x)
    i = rng.choice(nz); d = rng.integers(1, x[i] + 1)
    m = x.copy(); m[i] -= d
    s4.append(lg(m))
report("S4 chain loop short by d + retry", s4)

# Worst cases for S3/S4 over the digit choice, exact: deficit d in one chain.
for d in (1, 4, 8, 15):
    vals = []
    for x in xs[:300]:
        idx = np.flatnonzero(x >= d)
        if len(idx):
            m = x.copy(); m[rng.choice(idx)] -= d
            vals.append(lg(m))
    print(f"deficit {d} in one chain: median log2(1/p) = {np.median(vals):.2f}  min = {np.min(vals):.2f}")
