"""Forgery success probability for WOTS+C after k signatures on one leaf.

Parameters (SHRINCS.md R1): 32 chains, 4-bit digits (w=16), constant sum 240.
A forger who saw k honest signatures knows every chain from position
m_i = min_j x^(j)_i upward. A fresh digest y (uniform in [0,15]^32) gives a
forgery iff sum(y) == 240 and y_i >= m_i for all i.

p(m) = #{y : y >= m, sum y = 240} / 16^32, counted exactly with a DP.
"""
import math
import sys

import numpy as np

L, W, S = 32, 16, 240
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 20261213)


def sample_constant_sum(n):
    out = []
    while sum(len(o) for o in out) < n:
        x = rng.integers(0, W, size=(200_000, L), dtype=np.int16)
        out.append(x[x.sum(axis=1) == S])
    return np.concatenate(out)[:n]


def count_ge(m):
    """Number of y in [0,15]^32 with y >= m and sum(y) == S (exact int)."""
    target = S - int(m.sum())
    if target < 0:
        return 0
    poly = [1]
    for mi in m:
        width = W - int(mi)  # z in [0, 15 - mi]
        new = [0] * (len(poly) + width - 1)
        for a, c in enumerate(poly):
            if c:
                for b in range(width):
                    new[a + b] += c
        poly = new[: target + 1]
    return poly[target] if target < len(poly) else 0


def log2_total_constant_sum():
    return math.log2(count_ge(np.zeros(L, dtype=int)))


def run(k, n):
    xs = sample_constant_sum(n * k).reshape(n, k, L)
    m = xs.min(axis=1)
    logs = np.array([128 - math.log2(count_ge(mi)) for mi in m])  # log2(1/p)
    return logs, m.sum(axis=1)


if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
    print(f"log2 #constant-sum vectors = {log2_total_constant_sum():.3f} "
          f"(Pr[sum=240] = 2^{log2_total_constant_sum() - 128:.3f})")
    for k in (1, 2, 3, 4):
        logs, msum = run(k, n)
        q = np.percentile(logs, [5, 25, 50, 75, 95])
        # Grover with known solution fraction p: ~ (pi/4) * p^-1/2 iterations.
        g = 0.5 * q + math.log2(math.pi / 4)
        print(f"k={k} n={n} sum(min) median={np.median(msum):.0f}")
        print("  classical log2(1/p)  p5/p25/p50/p75/p95: " + " ".join(f"{v:.2f}" for v in q))
        print("  Grover log2(iters)   p5/p25/p50/p75/p95: " + " ".join(f"{v:.2f}" for v in g))
        print(f"  share with p >= 2^-16 (counter-only Grover): {np.mean(logs <= 16):.4f}")
