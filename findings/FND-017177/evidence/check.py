"""Count active node calls for FXMSS tree shapes. No hashes, keys or dependencies."""

from collections import defaultdict
from functools import lru_cache


def capacity(depth, width):
    block = min(depth, width)
    return (1 << block) + (depth - block) * (1 << (width - 1))


def possible(depth, size, limit, width):
    """Claimed set of counts, represented by a zero bit and a positive interval."""
    assert depth + 1 <= size <= min(capacity(depth, width), 1 << 64)
    if limit >= depth:
        return False, size, size
    sides = depth - limit
    per_side = 1 << (min(limit, width) - 1)
    lo = max(limit + 1, size - sides * per_side)
    hi = min(capacity(limit, width), size - sides)
    return limit < width and size >= depth + limit + 1, lo, hi


# The next calculation does not use capacities, intervals or a chosen deepest path.
# Keep the actual index while growing all subtrees in the available levels.
def compare(width, levels, limit):
    @lru_cache(None)
    def states(index, remaining):
        out = {(0, 1, 1)}  # local depth, leaves, leaves within the limit
        if remaining and 2 * index + 1 < 1 << width:
            for a, n, x in states(2 * index, remaining - 1):
                for b, m, y in states(2 * index + 1, remaining - 1):
                    left = x if b + 1 <= limit else 0
                    right = y if a + 1 <= limit else 0
                    out.add((1 + max(a, b), n + m, left + right))
        return out

    counts = defaultdict(set)
    for depth, size, good in states(0, levels):
        if depth:
            counts[depth, size].add(good)
    states.cache_clear()
    for depth in range(1, levels + 1):
        for size in range(depth + 1, capacity(depth, width) + 1):
            zero, lo, hi = possible(depth, size, limit, width)
            expected = set(range(lo, hi + 1))
            if zero:
                expected.add(0)
            assert expected and counts.pop((depth, size)) == expected, (
                width, depth, size, limit
            )
    assert not counts


# Build explicit trees as nested pairs. A leaf has no children.
def chain(depth):
    tree = None
    for _ in range(depth):
        tree = (tree, None)
    return tree


def split(size):
    if size == 1:
        return None
    return split(size // 2), split(size - size // 2)


def trace(tree):
    """Walk every sibling subtree separately with an explicit active call count."""
    nodes = {}

    def visit(t, d, i):
        nodes[d, i] = t is None
        if t is not None:
            visit(t[0], d + 1, 2 * i)
            visit(t[1], d + 1, 2 * i + 1)

    visit(tree, 0, 0)

    def walk(d, i, active):
        if nodes[d, i]:
            return active
        return max(walk(d + 1, 2 * i, active + 1),
                   walk(d + 1, 2 * i + 1, active + 1))

    peaks = []
    for (d, i), leaf in nodes.items():
        if leaf:
            peak = 0
            while d:
                peak = max(peak, walk(d, i ^ 1, 1))
                d, i = d - 1, i // 2
            peaks.append(peak)
    return max(d for d, i in nodes), max(i for d, i in nodes), peaks


def check():
    for width in range(1, 6):
        for limit in range(1, 9):
            compare(width, 8, limit)
    print("All ordered shapes through depth 8, index widths 1..5, limits 1..8 agree")

    for size in range(2, 67):
        for depth in range(1, size):
            if size > 1 << depth:
                continue
            for limit in range(1, depth + 1):
                narrow = possible(depth, size, limit, 32)
                wide = possible(depth, size, limit, 64)
                assert (narrow != wide) == ((depth, size, limit) == (33, 66, 32))

    assert possible(33, 66, 32, 32) == (False, 33, 65)
    assert possible(33, 66, 32, 64) == (True, 33, 65)
    for count in range(33, 66):
        tree = ((chain(31), split(count - 32)), split(66 - count))
        depth, largest, peaks = trace(tree)
        assert depth == 33 and largest < 1 << 32 and len(peaks) == 66
        assert sum(p <= 32 for p in peaks) == count
    depth, largest, peaks = trace((chain(32), chain(32)))
    assert depth == 33 and largest == (1 << 32) + 1 and peaks == [33] * 66
    print("First difference at depth 33, 66 leaves, limit 32. Traced 33..65 and 0")

    assert sorted(trace(chain(255))[2]) == [1] + list(range(1, 256))
    assert trace(split(256))[2] == [8] * 256
    for width in (32, 64):
        zero, lo, hi = possible(255, 1 << 20, 13, width)
        assert zero and lo > hi
        assert possible(255, 1 << 20, 14, width) == (True, 15, 16384)
    print("UXMSS-255 and BXMSS-8 agree. At depth 255 with 2^20 leaves, 13 gives only 0")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    check()
