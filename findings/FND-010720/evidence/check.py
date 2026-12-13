"""Check the leaf-count intervals with independent ordered tree enumeration."""

from collections import defaultdict
from itertools import combinations


def subsets(items):
    for size in range(1, len(items) + 1):
        yield from combinations(items, size)


def enumerate_trees(depth, width):
    # At every level, choose independently which available nodes have children.
    # Count leaves directly, including the ones left at earlier levels.
    budgets = defaultdict(set)
    trees = 0

    def visit(level, frontier, leaves):
        nonlocal trees
        eligible = [i for i in frontier if 2 * i + 1 < 2**width]
        for parents in subsets(eligible):
            stopped = leaves + len(frontier) - len(parents)
            children = [c for i in parents for c in (2 * i, 2 * i + 1)]
            if level + 1 == depth:
                budgets[parents].add(stopped + len(children))
                trees += 1
            else:
                visit(level + 1, children, stopped)

    visit(0, [0], 0)
    return budgets, trees


def lower(depth, parents):
    # Nonempty, distinct parents in increasing order.
    return depth + 1 + sum(
        (a ^ b).bit_length() for a, b in zip(parents, parents[1:])
    )


def upper(depth, width, count):
    return 1 + sum(1 << min(i, width - 1) for i in range(depth - 1)) + count


def leftmost(depth, count):
    q = 2 * count
    return q + depth - bin(q - 1).count("1")


def spread(depth, width, count):
    return 1 + sum(min(count, 1 << max(0, min(depth, width) - 1 - j))
                   for j in range(depth))


def check(depth, width):
    actual, trees = enumerate_trees(depth, width)
    cap = 1 << (min(depth, width) - 1)
    assert set(actual) == set(subsets(range(cap)))
    partial = defaultdict(set)
    totals = defaultdict(set)
    for parents, budgets in actual.items():
        p = len(parents)
        end = upper(depth, width, p)
        assert budgets == set(range(lower(depth, parents), end + 1))
        totals[p].update(budgets)
        for required in subsets(parents):
            partial[required].update(budgets)
    for parents, budgets in partial.items():
        assert budgets == set(range(lower(depth, parents),
                                    upper(depth, width, cap) + 1))
    for p, budgets in totals.items():
        assert budgets == set(range(leftmost(depth, p), upper(depth, width, p) + 1))
        costs = [min(v) for k, v in actual.items() if len(k) == p]
        bits = min(depth, width) - 1
        reverse = sorted(int(bin(i)[2:].zfill(bits)[::-1], 2) for i in range(p))
        assert max(costs) == lower(depth, reverse) == spread(depth, width, p)
    return trees, len(actual), sum(map(len, actual.values()))


def check_full_depth():
    # Build small trees at actual depth using explicit prefixes rather than XOR.
    # This includes every possible branching distance for two different parents.
    for bits in range(1, 32):
        parents = [0, 1 << (bits - 1)]
        forced = {(254 - j, x >> j) for x in parents for j in range(255)}
        frontier = {(0, 0)}
        for d, x in sorted(forced):
            frontier.remove((d, x))
            frontier.update([(d + 1, 2 * x), (d + 1, 2 * x + 1)])
        assert all(x < 2**32 for d, x in frontier)
        assert sorted(x for d, x in frontier if d == 255) == [
            0, 1, 1 << bits, (1 << bits) + 1
        ]
        assert len(frontier) == lower(255, parents) == 256 + bits


def main():
    results = [check(d, w) for w in range(1, 5)
               for d in range(1, 9 if w < 4 else 6)]
    print("depth/width cases, trees, parent sets, set/budget pairs:",
          len(results), *(sum(column) for column in zip(*results)))

    check_full_depth()
    assert lower(255, [0]) == 256
    assert lower(255, [0, 1]) == leftmost(255, 2) == 257
    assert lower(255, [0, 2**30]) == spread(255, 32, 2) == 287
    assert upper(255, 32, 2) == 481_036_337_154
    assert leftmost(255, 2**31) == 4_294_967_519
    assert upper(255, 32, 2**31) == 483_183_820_800
    # Alternative position limit only. Find the last feasible pair count.
    lo, hi = 1, 2**63
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if sum((2 * mid - 1) // 2**k + 1 for k in range(1, 256)) + 1 <= 2**64:
            lo = mid
        else:
            hi = mid - 1
    assert 2 * lo == 2**64 - 194
    assert leftmost(255, lo) == 2**64 < leftmost(255, lo + 1)
    print("depth 255 checks passed")


if __name__ == "__main__":
    main()
