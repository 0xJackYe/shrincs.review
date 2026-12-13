#!/usr/bin/env python3
"""Odds of a WOTS+C forgery from two openings of one leaf (stdlib only, no network).

Parameters as in SHRINCS-MPC shrincs/src/params.rs at the pinned commit:
32 chains, 4 bits per chain (W = 16, positions 0..15), constant sum 240.

A WOTS+C signature reveals, on chain i, the chain value at position idx[i];
the verifier hashes it forward to W-1. Whoever knows the values of one leaf at
two index vectors a and b can therefore sign any index vector c with constant
sum 240 and c[i] >= min(a[i], b[i]) for every i.

For a counter output uniform over 16^32 nibble vectors this script computes,
exactly with integer counting:
  p_sum   probability that the vector has sum 240,
  p_dom   probability that a sum-240 vector dominates m = min(a, b),
for random pairs (a, b) of sum-240 vectors drawn by rejection sampling.
It also reports how often max(a) == max(b), which matters for the
uncached (cache=0) signing path.
"""
import math
import random
import statistics
import sys

CHAINS, W, SUM = 32, 16, 240


def count(lower):
    """Number of vectors c with lower[i] <= c[i] <= W-1 and sum(c) == SUM."""
    ways = {0: 1}
    for lo in lower:
        nxt = {}
        for s, n in ways.items():
            for v in range(lo, W):
                t = s + v
                if t <= SUM:
                    nxt[t] = nxt.get(t, 0) + n
        ways = nxt
    return ways.get(SUM, 0)


def draw(rng):
    while True:
        v = [rng.getrandbits(4) for _ in range(CHAINS)]
        if sum(v) == SUM:
            return v


def run(seed, pairs, total):
    rng = random.Random(seed)
    logs, same_max = [], 0
    for _ in range(pairs):
        a, b = draw(rng), draw(rng)
        m = [min(x, y) for x, y in zip(a, b)]
        logs.append(math.log2(count(m) / total))
        same_max += max(a) == max(b)
    return logs, same_max


def main():
    pairs = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    seeds = [int(s) for s in sys.argv[2:]] or [7, 1]
    total = count([0] * CHAINS)
    p_sum = total / W ** CHAINS
    print(f"sum-240 vectors: {total}  p_sum = 2^{math.log2(p_sum):.2f}")
    for seed in seeds:
        logs, same_max = run(seed, pairs, total)
        med = statistics.median(logs)
        print(f"seed {seed}, {pairs} pairs: p_dom median 2^{med:.2f}, "
              f"min 2^{min(logs):.2f}, max 2^{max(logs):.2f}; "
              f"counter calls per forgery at median 2^{-(med + math.log2(p_sum)):.2f}; "
              f"max(a)==max(b) in {same_max}/{pairs}")


if __name__ == "__main__":
    main()
