#!/usr/bin/env python3
"""Family-B PORS+FP: the Octopus early stop makes the certified PORS key depend
on the message, and what two certified keys at one hypertree leaf give a forger.

Standard library only; written from the family-B spec (85e7794): 9-pors.tex
pors_digest_to_indices, pors_octopus (L105-138) and the parameter table.
Nothing from the pinned repositories is executed. The KAT files are read as data.
The digest is the full 32-byte value the implementations use (FND-001676);
indices are sorted, as the implementations sort them.
Usage: python3 -I pors_early_stop.py SHRINCS-B_pass.rsp SHRINCS-L_pass.rsp
"""
import hashlib, math, random, sys
from collections import Counter

N, T, B, K, M_MAX = 16, 9245141, 24, 6, 91        # PORS+FP, shared by B and L
SL_H_MSG, PORS_XOF = 0x0F, 0x0A
C = 256 // B
S_SPLIT = T - (1 << (B - 1))                       # s in pors_octopus step 2


def adrs(typ):
    return bytes(16) + typ.to_bytes(4, "big") + bytes(12)


def indices(seed, digest):
    base = seed + bytes(48) + adrs(PORS_XOF) + digest
    out, blk = [], 0
    while len(out) < K:
        v = int.from_bytes(hashlib.sha256(base + blk.to_bytes(4, "big")).digest(), "big")
        for i in range(C):
            if len(out) == K:
                break
            c = (v >> (256 - (i + 1) * B)) & ((1 << B) - 1)
            if c < T and c not in out:
                out.append(c)
        blk += 1
    return sorted(out)


def octopus(idx):
    """pors_octopus as written. Returns (|A|, level at which the loop stops).
    The tree's root is at level B = 24: level 1 holds 2^23 nodes."""
    I = [(0, i) for i in idx if i < 2 * S_SPLIT]
    P = [(1, i - S_SPLIT) for i in idx if i >= 2 * S_SPLIT]
    A = 0
    for lvl in range(B):
        nxt, i = [], 0
        while i < len(I):
            v = I[i][1]
            if i + 1 < len(I) and I[i + 1][1] == v ^ 1:
                i += 2
            else:
                A += 1
                i += 1
            nxt.append((lvl + 1, v >> 1))
        I = nxt + P
        P = []
        if len(I) == 1 and I[0][1] == 0:            # step 7f
            return A, I[0][0]
    return A, None


def kats(path):
    rec, out = {}, []
    for line in open(path):
        if "=" in line and not line.startswith("#"):
            k, v = [x.strip() for x in line.split("=", 1)]
            rec[k] = v
            if k == "result":
                out.append(rec)
                rec = {}
    return out


def left_leaves(level):
    """Leaves under node (level, 0): the subtree whose root the loop returns."""
    level1 = 1 << (level - 1)                      # level-1 nodes under it
    paired = min(level1, S_SPLIT)                  # level-1 nodes that have two leaves
    return 2 * paired + (level1 - paired)


def count_vectors(caps, total):
    """Number of integer vectors u with 0 <= u_i <= caps[i] and sum u = total."""
    if total < 0:
        return 0
    ways = [1] + [0] * total
    for cap in caps:
        nxt = [0] * (total + 1)
        run = 0
        for s in range(total + 1):
            run += ways[s]
            if s - cap - 1 >= 0:
                run -= ways[s - cap - 1]
            nxt[s] = run
        ways = nxt
    return ways[total]


def sample_constant_sum(w, l, target, rng):
    """Uniform vector of l digits in [0, w-1] with the given sum: the
    distribution of WOTS+C digits that pass the constant-sum check."""
    suffix = [[0] * (target + 1) for _ in range(l + 1)]
    suffix[l][0] = 1
    for i in range(l - 1, -1, -1):
        for s in range(target + 1):
            suffix[i][s] = sum(suffix[i + 1][s - d] for d in range(min(w - 1, s) + 1))
    out, rem = [], target
    for i in range(l):
        r = rng.randrange(suffix[i][rem])
        for d in range(min(w - 1, rem) + 1):
            c = suffix[i + 1][rem - d]
            if r < c:
                out.append(d)
                rem -= d
                break
            r -= c
    return out


def main(paths):
    print(f"tree: t = {T}, root at level {B}; s = {S_SPLIT}")
    for lvl in (23, 22, 21):
        n = left_leaves(lvl)
        print(f"  node ({lvl}, 0) covers leaves 0..{n - 1} ({n / T:.4f} of t);"
              f" all six indices there with probability {(n / T) ** K:.5f} before grinding")

    for path in paths:
        for k in kats(path):
            if "stateless" not in k.get("label", ""):
                continue
            pk, sig, msg = bytes.fromhex(k["pk"]), bytes.fromhex(k["sig"]), bytes.fromhex(k["msg"])
            seed, root = pk[:16], pk[16:]
            d = hashlib.sha256(seed + bytes(48) + adrs(SL_H_MSG) + sig[N:N + 32] + root + msg).digest()
            idx = indices(seed, d)
            a, lvl = octopus(idx)
            print(f"KAT {k['label']} (result {k['result']}): indices {idx}; |A| = {a};"
                  f" loop stops at node ({lvl}, 0); certified key is {'the root' if lvl == B else 'NOT the root'}")

    rng = random.Random(11)
    seed = bytes(range(16))
    n = 2000000
    stops, sizes = Counter(), Counter()
    for _ in range(n):
        a, lvl = octopus(indices(seed, rng.randbytes(32)))
        for thr in (100, 105, 110, 10**9):
            if a <= thr:
                sizes[thr] += 1
                stops[(thr, lvl)] += 1
    print(f"Monte Carlo, {n} random digests (pre-grinding): stop level shares")
    for thr in (10**9, 110, 105, 100):
        tot = sizes[thr]
        shares = {l: stops[(thr, l)] / tot for l in range(1, B + 1) if stops[(thr, l)]}
        below = 1 - shares.get(B, 0)
        differ = 1 - sum(v * v for v in shares.values())
        label = "all" if thr == 10**9 else f"|A| <= {thr}"
        print(f"  {label} (n = {tot}): below the root {below:.3f}; levels"
              f" {dict(sorted(((l, round(v, 3)) for l, v in shares.items()), reverse=True))};"
              f" two such signatures certify different keys with probability {differ:.3f}")

    print("leaf collisions among q stateless signatures over 2^24 bottom leaves: q(q-1)/2^25 pairs")
    for e in (12, 13, 16, 20):
        q = 1 << e
        print(f"  q = 2^{e}: {q * (q - 1) / 2 ** 25:.2f} expected colliding pairs")

    print("forgery step: probability that a fresh constant-sum digit vector dominates the minimum of"
          " two independent ones (exact count per pair; 300 pairs)")
    for name, w, l, target in (("SHRINCS-B", 256, 16, 2040), ("SHRINCS-L", 4, 64, 140)):
        total = count_vectors([w - 1] * l, target)
        logs = []
        for _ in range(300):
            d1 = sample_constant_sum(w, l, target, rng)
            d2 = sample_constant_sum(w, l, target, rng)
            m = [min(x, y) for x, y in zip(d1, d2)]
            good = count_vectors([w - 1 - mi for mi in m], target - sum(m))
            logs.append(math.log2(good / total))
        logs.sort()
        print(f"  {name} (w = {w}, l = {l}, S_wn = {target}): log2 P median {logs[150]:.1f},"
              f" 10th percentile {logs[30]:.1f}, 90th percentile {logs[270]:.1f}")


if __name__ == "__main__":
    main(sys.argv[1:])
