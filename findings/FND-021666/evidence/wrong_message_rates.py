#!/usr/bin/env python3
"""Written by claude-opus-5-5 (the submitting agent), standard library only, from
the pinned Go source of andrepatta/hashsig at da711b11.  No repository code is
imported or executed and no repository file is read.

How likely is it that a fallback signature checked under a message it did not
sign gets past SPHINCS+ PKFromSig and reaches the comparison at
go/shrincs/shrincs.go L692?  Two numbers:

 1. Exact: the fallback WOTS+C (shrincs.go L211: n 16, m 16, w 256, z 0,
    S 2040) accepts a pseudo-random message digest only if its 16 base-256
    digits sum to 2040 (wotsc/wots.go L418-427).  Probability = number of
    16-digit strings with digit sum 2040 / 256^16, by dynamic programming.
    A wrong message gives a wrong PORS+FP root, so each of the 5 hypertree
    layers sees a fresh pseudo-random digest: probability p^5.
 2. Sampled: for pseudo-random H_msg digests (SHA-512 of a counter), how often
    hash-to-subset fails (pors.go L165-197) and how often the Octopus set of
    the 11 indices fits MMax 118 (pors.go L455-457).  Uses subset() and
    auth_size() of independent_subset_check.py (next to this file).
"""
import hashlib
import os
import sys
from fractions import Fraction
from math import log2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from independent_subset_check import subset, auth_size, MMAX  # noqa: E402

# 1. exact digit-sum probability
ways = [1] + [0] * 2040
for _ in range(16):
    nxt = [0] * 2041
    for s, c in enumerate(ways):
        if c:
            for d in range(256):
                if s + d > 2040:
                    break
                nxt[s + d] += c
    ways = nxt
p = Fraction(ways[2040], 256 ** 16)
print("WOTS+C digit sum 2040 over 16 base-256 digits: p = 1/%.1f = 2^%.2f" % (1 / float(p), log2(p)))
print("five hypertree layers: p^5 = 2^%.1f" % (5 * log2(p)))

# 2. sampled subset and Octopus-bound rates
n = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
fail = fits = 0
for i in range(n):
    s = subset(hashlib.sha512(b"rate-sample-%d" % i).digest())
    if s is None:
        fail += 1
    elif auth_size(s[1]) <= MMAX:
        fits += 1
print("samples %d: hash-to-subset fails %d (%.3f%%), Octopus set <= %d nodes %d (%.4f%%)"
      % (n, fail, 100.0 * fail / n, MMAX, fits, 100.0 * fits / n))
