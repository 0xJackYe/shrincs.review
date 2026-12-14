"""Bounds and witnesses for all 256 leaf uses. Run python3 -I check.py [gap]."""

import sys
from collections import Counter


N = 256


def extra(d):
    return min(7, max(0, (d - 1) // 8))


def score(d, rate):
    return d - rate * extra(d)


def bounds(limit, cost, choose, mark=False):
    """Extremize an additive cost at each subtree size and absolute depth.

    With mark=True return a second row requiring a leaf at the depth limit.
    The marked child can be put on the left, so try every ordered split.
    """
    row = [None, cost(limit)]
    marked = row
    for d in range(limit - 1, -1, -1):
        m = len(row) - 1
        # There must also be at least one leaf outside for each ancestor.
        sizes = range(2, min(2 * m, N - d) + 1)
        if mark:
            new = [None, None]
            for n in sizes:
                splits = range(max(1, n - m), min(m, n - 1) + 1)
                new.append(choose((marked[i] + row[n - i] for i in splits
                                   if marked[i] is not None), default=None))
            marked = new
        row = [None, cost(d)] + [
            choose(row[i] + row[n - i] for i in range(max(1, n - m), n // 2 + 1))
            for n in sizes
        ]
    return row, marked if mark else None


def chain(h):
    # A single branch ending at h has one leaf per depth and a second at h.
    return list(range(1, h + 1)) + [h]


def certify():
    ceiling = bounds(255, extra, max)[0][N]
    floor12 = bounds(255, lambda d: score(d, 12), min)[0][N]
    floor17 = bounds(255, lambda d: score(d, 17), min)[0][N]
    assert (ceiling, floor12, floor17) == (1574, -5861, -13721)

    # Assume the index difference is at least 704. The tree with fewer
    # index bytes then has at most 870 extra bytes and depth at most 155.
    assert sum(map(extra, chain(156))) == 875 > ceiling - 704
    assert all(2 * extra(d + 1) - extra(d) >= 7 for d in range(56, 255))

    # After moving deep off-branch splits onto the longest branch, replace
    # a marked depth-56 leaf by the rest of that branch.
    def value(d):
        return score(d, 12)

    short, marked = bounds(56, value, max, mark=True)
    top = {56: short[N]}
    for h in range(57, 156):
        tail = [d for d in chain(h) if d > 56]
        top[h] = marked[N - (h - 56)] - value(56) + sum(map(value, tail))
    assert (short[N], max(top[h] for h in top if h < 155), top[155]) == (2048, 2579, 2642)
    assert 2579 - floor12 < 704 * 12
    least = sum(map(extra, chain(155)))
    assert least == 868 and ceiling - least == 706
    assert top[155] - 5 * least - floor17 == 12023


def short_splits(count):
    """Map each depth-sum increase to counts of extra splits at depths 1..7."""
    found = {}

    def visit(d, previous, left, total, counts):
        cap = min(left, 2 * previous + 1)
        for k in range(cap + 1):
            increase = total + (d + 2) * k
            if d == 7:
                if k == left:
                    found[increase] = counts + [k]
            else:
                visit(d + 1, k, left - k, increase, counts + [k])

    visit(1, 0, count, 0, [])
    return found


def first_tree(gap):
    depths = list(range(1, 48)) + [49] * 3 + [51] + [57] * 179 + [58] * 26
    if gap > 21:
        depths.remove(40)
        depths.extend([41, 41])
        depths.remove(58)
        depths.remove(58)
        depths.append(57)
    return Counter(depths)


def second_tree(wanted, gap, options):
    counts = Counter(chain(155))
    count = 100
    increase = wanted - sum(chain(155))
    if gap >= 39:
        counts[15] -= 1
        counts[16] += 2
        increase -= 17
        count -= 1
    splits = options[count][increase]
    for d, k in enumerate(splits, 1):
        counts[d] -= k
        counts[d + 1] += 2 * k
    return counts, splits


def replay(counts):
    """Build full positions independently, splitting the lowest indices first."""
    assert min(counts) >= 1 and max(counts) <= 255 and min(counts.values()) >= 0
    width = 2
    leaves = []
    for d in range(1, max(counts) + 1):
        internal = width - counts[d]
        assert 0 <= internal <= width <= 2**min(32, d)
        leaves.extend((d, i) for i in range(internal, width))
        width = 2 * internal
    assert width == 0 and len(set(leaves)) == len(leaves) == N
    lengths = [1 + 16 + (min(d, 64) + 7) // 8 + 2 + 32 * 16 + 16 * d for d, _ in leaves]
    s = sum(d for d, _ in leaves)
    e = sum(extra(d) for d, _ in leaves)
    assert sum(lengths) == N * 532 + 16 * s + e
    return s, e, sum(lengths)


def main(show):
    certify()
    options = {n: short_splits(n) for n in (99, 100)}
    print("gap   S_A   E_A  bytes_A    S_B  E_B  bytes_B    A-B")
    for gap in range(45):
        a = first_tree(gap)
        sa, ea, ba = replay(a)
        b, splits = second_tree(sa + gap, gap, options)
        sb, eb, bb = replay(b)
        bound = min(706, (12023 - gap) // 17)
        assert sb - sa == gap and ea - eb == bound
        assert ba - bb == bound - 16 * gap
        if gap == show or (show is None and gap in (0, 21, 22, 38, 39, 43, 44)):
            print(f"{gap:3} {sa:5} {ea:5} {ba:8}  {sb:5} {eb:4} {bb:8} {ba - bb:6}")
        if gap == show:
            print("B extra splits at depths 1..7:", splits)
            print("B extra split at depth 15:", int(gap >= 39))
            for name, row in (("A", a), ("B", b)):
                counts = [row[d] for d in range(1, max(row) + 1)]
                print(name, "leaf counts starting at depth 1:", *counts)
    assert 16 * 45 > 706


if __name__ == "__main__":
    args = sys.argv[1:]
    if not __debug__ or len(args) > 1 or (args and args[0] not in map(str, range(45))):
        sys.exit("Run python3 -I check.py [gap from 0 to 44] without -O")
    main(int(args[0]) if args else None)
