#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Stdlib-only check for FND-032517. Runs no libshrincs code.
#
# 1. Re-implements H_grind, base_2b and the grinding loop as libshrincs
#    src/wots.c and proof/spec.v define them (4 zero bytes before the
#    counter), and checks them against the H_grind and grinding cases of the
#    pinned test/spec/vectors/wots_c.kat (path given as argv[1]).
# 2. For random leaf positions and seeds, compares the digits that grinding
#    sees for an all-zero digest, an all-0xff digest and a random digest.
#
# usage: python3 -I digest_extremes.py path/to/wots_c.kat [samples]
import hashlib
import os
import random
import sys

CHAINS, BITS, TARGET = 32, 4, 240


def adrs_prefix(height, index, typ):
    return bytes([height]) + index.to_bytes(8, "big") + bytes([typ])  # ADRS[0..10)


def h_grind(pk_seed, height, index, digest, counter):
    pre = pk_seed + bytes(48) + adrs_prefix(height, index, 22) + digest + bytes(4) + counter.to_bytes(2, "big")
    assert len(pre) == 112
    return hashlib.sha256(pre).digest()[:16]


def base_2b(x):
    out = []
    for b in x:
        out += [b >> 4, b & 15]
    return out


def grind(pk_seed, height, index, digest):
    for c in range(2**16):
        idx = base_2b(h_grind(pk_seed, height, index, digest, c))
        if sum(idx) == TARGET:
            return c, idx
    return None


def read_kat(path):
    cases, cur = [], {}
    for line in open(path, encoding="ascii"):
        line = line.rstrip("\r\n")
        if not line or line.startswith("#"):
            if cur:
                cases.append(cur)
                cur = {}
            continue
        k, v = line.split(" = ", 1)
        cur[k] = v
    if cur:
        cases.append(cur)
    return cases


def check_kat(path):
    n_h = n_g = 0
    for c in read_kat(path):
        f = c["function"]
        if f == "H_grind":
            got = h_grind(bytes.fromhex(c["pk_seed"]), int(c["height"]), int(c["index"]),
                          bytes.fromhex(c["digest"]), int(c["counter"]))
            assert got.hex() == c["output"], c
            n_h += 1
        elif f == "wots_c_grind_to_constant_sum":
            ctr, idx = grind(bytes.fromhex(c["pk_seed"]), int(c["node_height"]),
                             int(c["node_index"]), bytes.fromhex(c["message_digest"]))
            exp_ctr, exp_idx = c["output"].split(" : ")
            assert ctr == int(exp_ctr) and idx == [int(t) for t in exp_idx.split()], c
            n_g += 1
    print(f"KAT: {n_h} H_grind and {n_g} grinding cases reproduced")


def stats(xs):
    m = sum(xs) / len(xs)
    sd = (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5
    return m, sd


def main():
    check_kat(sys.argv[1])
    samples = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    rng = random.Random(20261215)
    digests = {
        "all-zero": lambda: bytes(32),
        "all-0xff": lambda: b"\xff" * 32,
        "random": lambda: rng.randbytes(32),
    }
    print("digest digits fed to grinding: none (the digest is only H_grind input)")
    print(f"{'digest':9} {'sum@ctr0 mean/sd':>18} {'ctr mean':>9} {'zeros':>6} {'15s':>6} {'min':>4} {'max':>4}")
    for name, make in digests.items():
        sums0, ctrs, zeros, fifteens, mins, maxs = [], [], [], [], [], []
        r2 = random.Random(1)  # same seeds/positions for every digest kind
        for _ in range(samples):
            pk_seed = r2.randbytes(16)
            height, index = r2.randrange(256), r2.getrandbits(64)
            d = make()
            sums0.append(sum(base_2b(h_grind(pk_seed, height, index, d, 0))))
            ctr, idx = grind(pk_seed, height, index, d)
            ctrs.append(ctr)
            zeros.append(idx.count(0))
            fifteens.append(idx.count(15))
            mins.append(min(idx))
            maxs.append(max(idx))
        m0, s0 = stats(sums0)
        print(f"{name:9} {m0:9.1f}/{s0:7.1f} {stats(ctrs)[0]:9.1f} {stats(zeros)[0]:6.2f} "
              f"{stats(fifteens)[0]:6.2f} {stats(mins)[0]:4.2f} {stats(maxs)[0]:5.2f}")
    print("nibble sum of the 64 nibbles of the all-zero digest itself:", sum(base_2b(bytes(32))),
          "| of the all-0xff digest:", sum(base_2b(b'\xff' * 32)))


if __name__ == "__main__":
    main()
