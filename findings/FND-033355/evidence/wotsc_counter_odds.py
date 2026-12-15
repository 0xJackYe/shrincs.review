#!/usr/bin/env python3
# Throwaway analysis script (protocol A7). Written from scratch by Claude for lease LSE-039868.
# Standard library only, no network, no input files. It imports my own model from the same
# folder (wotsc_kat_model.py) by path, and nothing else.
#
# 1. Exact chance that one H_grind output has digit sum 240, and that the first valid counter
#    is 256 or more.
# 2. Re-derive the generator's inputs for the two leaves from their labels (to check that I
#    read the derivation rule correctly) and recompute both first counters under 4 and 8 pad bytes.
# 3. Search further labels, derived by the same rule, for a leaf whose first valid counter under
#    the 8-byte layout is 256 or more.

import hashlib
import importlib.util
import math
import os
import sys
from fractions import Fraction

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("wotsc_kat_model", os.path.join(here, "wotsc_kat_model.py"))
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


def stretch(label, length):
    out = b""
    block = 0
    while len(out) < length:
        out += hashlib.sha256(label.encode() + block.to_bytes(4, "big")).digest()
        block += 1
    return out[:length]


def ways_digit_sum(digits, base, target):
    counts = [1] + [0] * target
    for _ in range(digits):
        new = [0] * (target + 1)
        for s, c in enumerate(counts):
            if c:
                for d in range(base):
                    if s + d <= target:
                        new[s + d] += c
        counts = new
    return counts[target]


def main():
    ways = ways_digit_sum(32, 16, 240)
    p = Fraction(ways, 16 ** 32)
    print("== odds ==")
    print("32 base-16 digits with sum 240: %d of 16^32" % ways)
    print("p = %.10f" % float(p))
    q = (1 - p) ** 256
    print("chance that the first valid counter is 256 or more: (1-p)^256 = %.6f" % float(q))
    print("chance that at least one of two leaves has it: %.6f" % float(1 - (1 - q) ** 2))
    print("chance that neither of two leaves has it: %.6f" % float((1 - q) ** 2))
    print("chance that all 65536 counters fail: (1-p)^65536 = 2^%.1f" % (65536 * math.log2(float(1 - p))))
    for n in (3, 10):
        print("chance of at least one counter of 256 or more among %d independent signings: %.4f" % (n, float(1 - (1 - q) ** n)))

    print("\n== the generator's two leaves, re-derived from their labels ==")
    leaves = [("low", 0, 0), ("high", 255, 2 ** 64 - 1)]
    for label, height, index in leaves:
        pk_seed = stretch("pk_seed" + label, 16)
        digest = stretch("digest" + label, 32)
        print("%s: pk_seed %s digest %s" % (label, pk_seed.hex(), digest.hex()))
        for pad in (4, 8):
            counter, _ = model.Model(pad).grind(pk_seed, digest, height, index)
            print("   pad %d: first valid counter %d (0x%04x)" % (pad, counter, counter))

    print("\n== further labels by the same rule, 8 pad bytes ==")
    found = []
    for k in range(400):
        label = "wide%d" % k
        pk_seed = stretch("pk_seed" + label, 16)
        digest = stretch("digest" + label, 32)
        for height, index in ((0, 0), (255, 2 ** 64 - 1)):
            counter, _ = model.Model(8).grind(pk_seed, digest, height, index)
            if counter >= 256:
                found.append((label, height, index, counter))
        if len(found) >= 6:
            break
    print("labels tried: wide0 .. wide%d (two positions each)" % k)
    for label, height, index, counter in found:
        print("   label %-8s height %3d index %20d: first valid counter %5d = 0x%04x" % (label, height, index, counter, counter))
    # A plain-English label too, in case a maintainer prefers a word.
    for label in ("wide", "carry", "mid", "far", "late", "byte", "two", "edge", "top", "deep"):
        pk_seed = stretch("pk_seed" + label, 16)
        digest = stretch("digest" + label, 32)
        row = []
        for height, index in ((0, 0), (255, 2 ** 64 - 1)):
            counter, _ = model.Model(8).grind(pk_seed, digest, height, index)
            row.append(counter)
        print("   word label %-6s: counters %5d at (0, 0) and %5d at (255, 2^64-1)" % (label, row[0], row[1]))


if __name__ == "__main__":
    main()
