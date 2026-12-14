"""Exact storage counts for full binary trees. No external libraries or inputs."""
from collections import Counter
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb
from fractions import Fraction as F


# A leaf is (). The children of any other node are its two tuple entries.
def trees(depth, ordered):
    pool = [()]
    for _ in range(depth):
        pairs = product(pool, repeat=2) if ordered else combinations_with_replacement(pool, 2)
        pool = [()] + list(pairs)
    return pool[1:]


def paths(root):
    def walk(v, d, i):
        if not v:
            yield d, i
        else:
            yield from walk(v[0], d+1, 2*i)
            yield from walk(v[1], d+1, 2*i+1)
    return list(walk(root, 0, 0))


def profile(leaves):
    c = Counter(d for d, i in leaves)
    return tuple(c[j] for j in range(max(c)+1))


def widths(counts):
    levels = [1]
    for i, a in enumerate(counts[:-1]):
        levels.append(2*(levels[i]-a))
    assert levels[-1] == counts[-1]
    return levels


def left_first(counts):
    levels = widths(counts)
    def build(d, index):
        if index >= levels[d]-counts[d]:
            return ()
        return build(d+1, 2*index), build(d+1, 2*index+1)
    return build(0, 0)


def peak_formula(counts):
    levels = widths(counts)
    offsets = [sum((m+(1 << t)-1) >> t for m in levels[t+1:])
               for t in range(len(levels))]
    return [min(k*t+x for t, x in enumerate(offsets))
            for k in range(sum(counts)+1)]


def direct(leaves):
    # Represent each set of (depth, sibling index) positions by a bit mask.
    masks = []
    for d, i in leaves:
        mask = 0
        for j in range(d, 0, -1):
            mask |= 1 << ((1 << j) + (i ^ 1))
            i >>= 1
        masks.append(mask)
    hist = [Counter() for _ in range(len(leaves)+1)]

    def visit(n, k, mask):
        if n == 0:
            hist[k][mask.bit_count()] += 1
            return
        visit(n-1, k, mask)
        visit(n-1, k+1, mask | masks[n-1])

    visit(len(masks), 0, 0)
    return hist


@lru_cache(maxsize=None)
def split_counts(v):
    # Each entry is (number of subsets, sum of costs, largest cost).
    if not v:
        return [(1, 0, 0), (1, 0, 0)]
    a, b = map(split_counts, v)
    out = [(0, 0, 0)]*(len(a)+len(b)-1)
    for j, (m, total, high) in enumerate(a):
        for k, (n, other, peak) in enumerate(b):
            charge = int(j > 0) + int(k > 0)
            mass, s, p = out[j+k]
            out[j+k] = (mass+m*n, s+total*n+other*m+charge*m*n,
                        max(p, high+peak+charge))
    return out


def check_mean(tree):
    leaves = paths(tree)
    sizes = Counter()
    for d, i in leaves:
        for h in range(d, 0, -1):
            sizes[h, i] += 1
            i >>= 1
    n = len(leaves)
    groups = Counter(sizes.values())
    for k, (mass, total, _) in enumerate(split_counts(tree)):
        assert mass == comb(n, k)
        assert total == sum(c*(mass-comb(n-s, k)) for s, c in groups.items())


def unlabelled(v):
    return tuple(sorted(map(unlabelled, v)))


def small(ordered):
    examples = trees(4 if ordered else 5, ordered)
    seen = set()
    tested = 0
    for tree in examples:
        leaves = paths(tree)
        counts = profile(leaves)
        chosen = left_first(counts)
        assert profile(paths(chosen)) == counts
        assert max(i for _, i in paths(chosen)) <= max(i for _, i in leaves)
        stats = split_counts(tree)
        best = split_counts(chosen)
        # Equal pair means should recover exactly the same unordered tree.
        assert (stats[2][1] == best[2][1]) == (unlabelled(tree) == unlabelled(chosen))
        if counts not in seen:
            assert [v[2] for v in best] == peak_formula(counts)
            check_mean(chosen)
            seen.add(counts)
        if ordered:
            hist = direct(leaves)
            assert stats == [(sum(c.values()), sum(x*m for x, m in c.items()), max(c))
                             for c in hist]
            tested += 2**len(leaves)
        for (m, a, b), (n, c, d) in zip(stats, best):
            assert m == n and a >= c and b >= d
    print("ordered" if ordered else "up to swaps", len(examples), "trees",
          len(seen), "profiles")
    if ordered:
        print("subsets by direct enumeration", tested)


def examples():
    # Start at depth 2 or 8 and expand the specified positions.
    for depth, extra, k in [(2, 1, 2), (8, 4, 16)]:
        for first in (True, False):
            def build(d, i):
                if d == depth and not (i < k if first else i % k == 0):
                    return ()
                if d == depth+extra:
                    return ()
                return build(d+1, 2*i), build(d+1, 2*i+1)
            tree = build(0, 0)
            leaves = paths(tree)
            counts = profile(leaves)
            if first:
                assert tree == left_first(counts)
                assert peak_formula(counts) == [x[2] for x in split_counts(tree)]
            check_mean(tree)
            mass, total, peak = split_counts(tree)[k]
            print(len(leaves), "leaves", "consecutive" if first else "spaced",
                  "peak positions", peak, "mean bytes", round(float(F(16*total, mass)), 5))
            if depth == 2:
                print("pair frequencies", sorted(direct(leaves)[k].items()))
            else:
                assert peak == (109 if first else 158)
                low = 155855 if first else 174887
                assert low*mass < 1600*total < (low+1)*mass

    counts = (0,) + (1,)*254 + (2,)
    spine = left_first(counts)
    assert max(i for _, i in paths(spine)) == 1
    assert peak_formula(counts) == [0]+[254+k for k in range(1, 257)]
    assert peak_formula(counts) == [p for _, _, p in split_counts(spine)]
    print("depth 255, all sample sizes checked")


if __name__ == "__main__":
    small(True)
    small(False)
    examples()
