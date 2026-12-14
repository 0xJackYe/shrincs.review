"""Exact checks for the possible numbers of leaves on the right.

Only integer arithmetic and abstract ordered binary trees are used here.
A profile lists leaf counts at depths 1, 2, ... measured from the root.
The two large widths are checked symbolically without materializing the trees.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product


def join(left, right):
    """Prepend 0 to each left path and 1 to each right path."""
    return tuple((d + 1, i) for d, i in left) + tuple(
        (d + 1, 2**d + i) for d, i in right
    )


def enumerate_trees():
    """All nontrivial ordered trees of depth at most five, by leaf coordinates."""
    leaf = ((0, 0),)
    pool = [leaf]
    for _ in range(4):
        pool = [leaf] + [join(a, b) for a in pool for b in pool]
    assert len(pool) == 677
    histograms = {w: defaultdict(set) for w in range(1, 6)}
    totals = Counter()
    for left, right in product(pool, repeat=2):
        counts = [0] * 5
        width = 0
        for depth, index in join(left, right):
            counts[depth-1] += 1
            width = max(width, index.bit_length())
        for w in range(width, 6):
            totals[w] += 1
            histograms[w][tuple(counts)].add(len(right))
    return histograms, totals


def right_counts(w, profile):
    """Solve the bounded sum, pruning by the total weight still available."""
    counts = (0,) + tuple(profile[:w]) + (0,)*max(0, w-len(profile))
    available = [0]*(w+2)
    for d in range(w, 0, -1):
        available[d] = available[d+1] + counts[d]*2**(w-d)

    @lru_cache(maxsize=None)
    def visit(d, remaining):
        if remaining == 0:
            return {0}
        if d > w or available[d] < remaining:
            return set()
        unit = 2**(w-d)
        least = max(0, (remaining - available[d+1] + unit-1)//unit)
        most = min(counts[d], remaining//unit)
        return {n + m for n in range(least, most+1)
                for m in visit(d+1, remaining-n*unit)}

    return visit(1, 2**(w-1))


def add_counts(a, b):
    return tuple(x + y for x, y in zip(a, b + (0,)*(len(a)-len(b))))


@lru_cache(maxsize=None)
def subtrees(w, height):
    """Profiles by child recursion. Here the first coordinate counts depth zero."""
    profiles = {(1,) + (0,)*height}
    if height:
        left = subtrees(w, height-1)
        right = subtrees(w, min(height-1, w-1))
        for a, b in product(left, right):
            profiles.add((0,) + add_counts(a, b))
    return profiles


def check_profiles(w, height):
    """Compare all right counts from subtree pairs with the weighted test."""
    actual = defaultdict(set)
    for a, b in product(subtrees(w, height-1), subtrees(w, min(height-1, w-1))):
        actual[add_counts(a, b)].add(sum(b))
    deep = largest = 0
    for profile, counts in actual.items():
        assert counts == right_counts(w, profile)
        if any(profile[w:]):
            deep += 1
            seq = sorted(counts)
            for low, high in zip(seq, seq[1:]):
                gap = high-low-1
                largest = max(largest, gap)
                if w >= 3:
                    assert gap <= 2**(w-2)-2
    return actual, deep, largest


def example(w, split, depth):
    """Three complete depth-two subtrees to level split, then one long path."""
    assert depth > w >= split >= 3
    counts = [0] * depth
    counts[1] = 1
    counts[split-1] = 3 * 2**(split-2) - 1
    counts[split:depth-1] = [1] * (depth-split-1)
    counts[-1] = 2
    internal = 1
    for n in counts:
        internal = 2*internal - n
        assert 0 <= internal <= 2**(w-1)
    assert internal == 0 and sum(counts) <= 2**64
    choices = sorted(right_counts(w, counts))
    assert choices == [1 + 2**(split-2), 2**(split-1)]
    return tuple(counts), choices


def main():
    direct, totals = enumerate_trees()
    for w in range(1, 6):
        table, deep, gap = check_profiles(w, 5)
        assert direct[w] == table
        print("width, trees, profiles, deep profiles, gap", w, totals[w],
              len(table), deep, gap)
    for w in range(3, 7):
        table, deep, gap = check_profiles(w, w+1)
        profile, sizes = example(w, w, w+1)
        assert sizes == sorted(table[profile])
        # A second extremal family has two depth-two leaves.
        alt = (0, 2) + (0,)*(w-3) + (2**(w-2), 2**(w-1))
        assert sorted(table[alt]) == [2, 1 + 2**(w-2)]
        assert gap == 2**(w-2)-2
        print("width, max depth, deep profiles, gap", w, w+1, deep, gap)
    for w in (32, 64):
        boundary = (1,) + (0,)*(w-2) + (2**(w-1),)
        a, b = sorted(right_counts(w, boundary))
        assert (a, b) == (1, 2**(w-1))
        print("at depth equal to width", w, "right counts", a, b, "gap", b-a-1)
        for split in (4, w):
            profile, sizes = example(w, split, 65)
            print("width, split, leaves, right counts, gap",
                  w, split, sum(profile), sizes, sizes[1]-sizes[0]-1)


if __name__ == "__main__":
    main()
