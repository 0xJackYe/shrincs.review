#!/usr/bin/env python3
"""Own model (standard library only) of what an observer can do with two or more
hypertree WOTS-C signatures made by ONE one-time key of hashsigs-rs
(QuipNetwork/hashsigs-rs at 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee) when the
key holder signed with different prf_seed values under one sk_seed.

No upstream or contributor code is executed or imported. Line references are to
the pinned source and say which step of the source each part of this model follows.

What the source does (read at the pinned commit):
  * src/sphincs_plus_c/hypertree.rs L785: randomizer = H("wots-c-randomizer" || prf_seed || message).
    The message of a hypertree one-time key is the FORS public key (layer 0) or the
    subtree root below (L577); both depend on sk_seed and pk_seed only.
  * L788-808 with src/wots_c/mod.rs L82-115: the signer takes the LOWEST counter whose
    digest H("wots-c-msg" || pk_seed || pk_hash || randomizer || counter || message)
    (hypertree.rs L242-249) has base-16 digit sum WOTS_TARGET_SUM.
  * L810-822: chain i is revealed at height d_i (walk of d_i steps from the secret).
  * L833-837: the chain secrets depend on the per-leaf sk_seed and the chain index only.
  * Verifier L286-314: checks the chain count, that the digit sum equals the target,
    then walks chain i from height d_i up to 15 (L394-410: steps = w-1-d) and compares
    the public-key hash. Randomizer (32 bytes) and counter (u32) are not bounded.

So: same prf_seed -> same randomizer -> same lowest counter -> byte-identical
one-time signature (harmless). Different prf_seed -> independent digit vectors d, d'.
Anyone can hash forward, so the observer holds chain i at height min(d_i, d'_i) and
can answer any digit vector e with e_i >= min_i for every i and sum(e) = target.
The forger grinds (randomizer, counter) for a message of its choice (a root of its
own subtree); each try is one hash call whose digits are uniform (random-oracle model).
Success probability per try = #{e in [m,15]^n : sum e = T} / 16^n.
"""
import math
import random
import itertools

W = 16  # WOTS_CHAIN_LEN, every profile (src/profiles/*.rs L38-41)


def count_bounded(lower, total, w=W):
    """Number of digit vectors e with lower[i] <= e[i] <= w-1 and sum e == total (exact DP)."""
    dp = {0: 1}
    for lo in lower:
        nd = {}
        for s, c in dp.items():
            for v in range(lo, w):
                t = s + v
                if t <= total:
                    nd[t] = nd.get(t, 0) + c
        dp = nd
    return dp.get(total, 0)


def selftest(rng):
    for _ in range(30):
        n = 4
        lower = [rng.randrange(W) for _ in range(n)]
        total = rng.randrange(0, n * (W - 1) + 1)
        brute = sum(1 for e in itertools.product(range(W), repeat=n)
                    if sum(e) == total and all(a >= b for a, b in zip(e, lower)))
        assert brute == count_bounded(lower, total), (lower, total)
    return "selftest: exact count equals brute force on 30 random 4-chain instances"


def sample_signature_digits(n, target, rng):
    """Digits of one honest one-time signature: uniform base-16 digits conditioned on sum == target
    (rejection sampling of the grind, hypertree.rs L788-808)."""
    while True:
        d = [rng.randrange(W) for _ in range(n)]
        if sum(d) == target:
            return d


def log2_cost(n, target, k, rng, samples, keep=None):
    """log2 of expected hash tries for one forgery after k signatures with independent digits.
    Each sample is one keypair: its expected tries are 16^n / (number of answerable digit sets).
    Returns min, 5%, median and 95% over keypairs; `keep` (a list) receives the raw samples."""
    out = []
    space = W ** n
    for _ in range(samples):
        sigs = [sample_signature_digits(n, target, rng) for _ in range(k)]
        lower = [min(col) for col in zip(*sigs)]
        good = count_bounded(lower, target)
        out.append(math.log2(space) - math.log2(good))
    if keep is not None:
        keep.extend(out)
    out.sort()
    q = lambda p: out[min(len(out) - 1, int(p * len(out)))]
    return out[0], q(0.05), q(0.5), q(0.95)


def log2_mean_tries(samples):
    """log2 of the mean over keypairs of the expected tries (heavy tail: larger than the median)."""
    m = max(samples)
    return m + math.log2(sum(2 ** (x - m) for x in samples) / len(samples))


def log2_inv_mean_p(samples):
    """log2 of 1 / (mean success probability per try over keypairs)."""
    m = min(samples)
    return m - math.log2(sum(2 ** (m - x) for x in samples) / len(samples))


def cheapest_of(samples, j, rng, trials=4000):
    """Median and 5%-95% of the cheapest keypair (lowest expected tries) among j keypairs."""
    mins = sorted(min(rng.choice(samples) for _ in range(j)) for _ in range(trials))
    return mins[len(mins) // 2], mins[int(0.05 * trials)], mins[int(0.95 * trials)]


def exact_shared_prob(N, a, b):
    """Exact P[at least one keypair used under both seeds]: occupancy distribution of the
    keypairs used by a signatures, then the chance that all b signatures miss them."""
    dist = [0.0] * (a + 1)
    dist[0] = 1.0
    for _ in range(a):
        nd = [0.0] * (a + 1)
        for s_, pr in enumerate(dist):
            if pr:
                nd[s_] += pr * s_ / N
                if s_ + 1 <= a:
                    nd[s_ + 1] += pr * (N - s_) / N
        dist = nd
    return 1 - sum(pr * ((N - s_) / N) ** b for s_, pr in enumerate(dist))


def shared_keys(N, a, b):
    """Expected number of the N one-time keys used at least once under each of two prf seeds
    (a and b signatures, uniform independent key choice), and P[at least one]."""
    pa = 1 - (1 - 1 / N) ** a
    pb = 1 - (1 - 1 / N) ** b
    exp = N * pa * pb
    # P[no shared key] by exact recursion is heavy; use the Poisson approximation, plus a
    # direct simulation for a check.
    return exp, 1 - math.exp(-exp)


def sim_shared(N, a, b, rng, trials=4000):
    hit = 0
    for _ in range(trials):
        A = {rng.randrange(N) for _ in range(a)}
        if any(rng.randrange(N) in A for _ in range(b)):
            hit += 1
    return hit / trials


def main():
    rng = random.Random(20261214)
    print(selftest(rng))
    for name, n, target in (("128s profiles (p128s_q18/q20, keccak and sha2)", 32, 240),
                            ("256s profiles (p256s, keccak and sha2)", 64, 480)):
        p_hit = count_bounded([0] * n, target) / W ** n
        print(f"\n{name}: {n} chains, w=16, target sum {target}")
        print(f"  P[uniform digits hit the target sum] = 1/{1 / p_hit:.1f}")
        for k in (2, 3, 4):
            raw = []
            mn, p5, med, p95 = log2_cost(n, target, k, rng, 1500, raw)
            print(f"  k={k} signatures by one one-time key (k prf_seed values): log2(expected hash tries per forgery) "
                  f"over keypairs: min {mn:5.1f}  5% {p5:5.1f}  median {med:5.1f}  95% {p95:5.1f}  (1500 samples)")
            print(f"       log2(mean over keypairs of expected tries) {log2_mean_tries(raw):5.1f}   "
                  f"log2(1 / mean success probability) {log2_inv_mean_p(raw):5.1f}")
            if k == 2:
                for j in (12,):
                    cm, c5, c95 = cheapest_of(raw, j, rng)
                    print(f"       cheapest of {j} keypairs: median {cm:5.1f}  5% {c5:5.1f}  95% {c95:5.1f}")
    print("\nOne-time keys used under both prf seeds (a signatures with one seed, b with the other)")
    for label, N, pairs in (("256s top layer, 2^8 keys, every signature uses one", 256,
                             ((1, 1), (16, 16), (64, 64))),
                            ("128s single layer, 2^18 keys", 1 << 18,
                             ((256, 256), (512, 512), (4096, 4096)))):
        print(f"  {label}")
        for a, b in pairs:
            exp, p = shared_keys(N, a, b)
            sim = sim_shared(N, a, b, rng, 2000 if N > 256 else 4000)
            ex = exact_shared_prob(N, a, b) if N <= 256 else float("nan")
            print(f"    a={a:5d} b={b:5d}: expected shared keys {exp:8.3f}  P[>=1] Poisson {p:.3f}, "
                  f"exact {ex:.3f} (simulated {sim:.3f})")
    print("\nPer forged message after the one-time key at index j is forged (own subtree grafted below it):")
    # fors_c.rs L263-270: the omitted FORS tree's index bits must be zero (FORS_TREE_HEIGHT bits);
    # fors_c.rs L502-516: tree_index/leaf_index come from the same digest; the forger needs the
    # digest to route to key j.
    print(f"  128s: leaf j has 18 bits, omitted-tree zero has 24 bits -> about 2^{18 + 24} digest tries")
    print(f"  256s: top 8 bits of tree_index select j, omitted-tree zero has 14 bits -> about 2^{8 + 14} digest tries")


if __name__ == "__main__":
    main()
