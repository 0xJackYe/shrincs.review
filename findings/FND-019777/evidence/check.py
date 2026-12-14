"""Check the R1 fors_sign whole-field schedules. Run with python3 -I check.py [workers]."""

import sys
from itertools import accumulate, chain, combinations_with_replacement, product
from math import inf


TREE = [1, 2]  # revealed preimage, then the first sibling (one leaf)
for _ in range(12):
    TREE.append(2 * TREE[-1] + 1)
COST = TREE * 10
N = len(COST)
PREFIX = list(accumulate(COST, initial=0))


def load(fields):
    return sum(COST[i] for i in fields)


def runs(fields):
    return sum(i - 1 not in fields for i in fields)


def check(groups, workers, limit=N):
    assert len(groups) <= workers
    assert sorted(chain.from_iterable(groups)) == list(range(N))
    assert max(map(runs, groups)) <= limit
    return max(map(load, groups))


def consecutive(cap):
    """Cover as much of the remaining prefix as possible at each step."""
    if cap < max(COST):
        return None
    groups = [[]]
    for i, size in enumerate(COST):
        if load(groups[-1]) + size > cap:
            groups.append([])
        groups[-1].append(i)
    return groups


def prefix_optima():
    # dp[j] is the least maximum cost for the first j fields with at most p ranges.
    dp = [0] + [inf] * N
    for _ in range(20):
        dp = [0] + [min(max(dp[i], PREFIX[j] - PREFIX[i]) for i in range(j))
                    for j in range(1, N + 1)]
        yield dp[N]


def nineteen(k):
    # Local positions 0..8 form the short prefix, then A, B, C, D, E.
    def fields(tree, start, end):
        return list(range(14 * tree + start, 14 * tree + end))

    assert k in (2, 3)
    groups = []
    for t in range(10):
        first = fields(t - 2, 9, 10) if t >= 8 and k == 2 else fields(t, 0, 9)
        groups.append(first + fields(t, 13, 14))
    for t in range(4):
        groups.append(fields(t, 9, 13) + fields(t + 6, 10, 11))
    for t in (4, 5):
        extra = fields(t + 4, 0, 9) if k == 2 else fields(t + 2, 9, 10)
        groups.append(fields(t, 9, 13) + extra + fields(t + 4, 9, 10))
    for t in (6, 7):
        groups.append(fields(t, 11, 13) + fields(t + 2, 11, 12))
    groups.append(fields(8, 12, 13) + fields(9, 12, 13))
    return groups


def unrestricted(p):
    if p == 19:
        return nineteen(3)
    # A row gives the costs needed on one worker. Assign equal costs in tree order.
    if p == 13:
        rows = ([[12287, 6143, 383, 47, 23, 11]] * 10
                + [[3071] * 6 + [191] * 2 + [1, 2, 5] * 10]
                + [[3071] * 2 + [1535] * 5 + [767] * 5 + [191] * 4 + [95] * 5] * 2)
    elif p == 17:
        rows = ([TREE[:11] + [12287]] * 10 + [[6143] * 2] * 5 + [[3071] * 5] * 2)
    else:
        groups = [[] for _ in range(p)]
        for i in sorted(range(N), key=COST.__getitem__, reverse=True):
            min(groups, key=load).append(i)
        return groups
    indices = {v: iter(range(j, N, 14)) for j, v in enumerate(TREE)}
    return [[next(indices[v]) for v in row] for row in rows]


# Weights in order of increasing cost, ending with 6143. Last entry is the
# claimed maximum weight on a worker one step below the proposed time.
BOUNDS = {
    14: ((1,), 2),
    16: ((1, 3), 6),
    17: ((1, 2), 4),
    18: ((2, 5, 11), 22),
    19: ((3, 7, 15, 31), 62),
}


def lower_bound(p, time, two=False):
    if not two and p not in BOUNDS:
        assert time == max(max(COST), (sum(COST) + p - 1) // p)
        return

    weights, bound = ((1, 1, 3, 5), 11) if two else BOUNDS[p]
    sizes = TREE[-1 - len(weights):-1]
    cap = time - 1
    assert cap < 2 * TREE[-1] and cap < TREE[-1] + sizes[0]
    # The ten largest fields use ten separate workers. They hold no scored field.
    if two:
        assert p == 19
        # A range cannot touch scored fields in different trees across a 12287.
        pieces = [()] + [tuple(range(a, b)) for a in range(4) for b in range(a + 1, 5)]

        def by_ranges(count, limit):
            for parts in combinations_with_replacement(pieces, count):
                row = sum(parts, ())
                if sum(sizes[i] for i in row) <= limit:
                    yield sum(weights[i] for i in row)

        best = max(by_ranges(2, cap))
        # At time 13051 at least one of the nine has two Ds and nothing
        # else of positive weight. Even one worker with three ranges
        # leaves at most 10 + 12 + 7 * 11 units for all 100 required.
        assert 2 * sizes[-1] + sizes[0] > 13051
        assert max(by_ranges(3, 13051)) == 12
        assert 2 * weights[-1] + 12 + 7 * best < 10 * sum(weights)
    else:
        # Even unlimited copies of every scored size cannot exceed the bound.
        choices = product(*(range(cap // size + 1) for size in sizes))
        best = max(sum(x * w for x, w in zip(row, weights)) for row in choices
                   if sum(x * size for x, size in zip(row, sizes)) <= cap)
    assert best == bound and (p - 10) * best < 10 * sum(weights)


def display(label, groups):
    print(label, "(worker, cost, zero-based field indices)")
    for i, row in enumerate(groups):
        print(i, load(row), *sorted(row))


def main(show):
    assert TREE[1:] == [3 * (1 << h) - 1 for h in range(13)]
    assert N == 140 and sum(COST) == 245610 and sum(TREE[:9]) == 758
    print("workers  one-range  unrestricted")
    for p, one in enumerate(prefix_optima(), 1):
        packed = consecutive(one)
        assert check(packed, p, 1) == one
        smaller = consecutive(one - 1)
        assert smaller is None or len(smaller) > p
        free = unrestricted(p)
        optimum = check(free, p)
        lower_bound(p, optimum)
        print(f"{p:7} {one:10} {optimum:13}")
        if p == 19:
            two = nineteen(2)
            middle = check(two, p, 2)
            lower_bound(p, middle, two=True)
            assert check(free, p, 3) == optimum
            assert sum(runs(row) == 3 for row in free) == 2
            assert (one, middle, optimum) == (18430, 13054, 13051)
            print("  19 workers with two ranges each:", middle)
        if p == show:
            display("One range", packed)
            if p == 19:
                display("Two ranges", two)
            display("Unrestricted", free)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not __debug__ or len(args) > 1 or (args and args[0] not in map(str, range(1, 21))):
        sys.exit("Use python3 -I check.py [workers from 1 to 20] without -O")
    main(int(args[0]) if args else None)
