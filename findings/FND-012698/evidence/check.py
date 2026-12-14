"""Count leaf computations in a balanced binary tree. No cryptographic inputs.
Python 3.10+ standard library, run with assertions enabled.
"""
from array import array
from collections import Counter
from itertools import combinations


def bound(n, m):
    if m >= n:
        return 0
    if m in (0, 1, n - 1):
        return n - m
    return n >> (m.bit_length() - 1)


def exterior(n, a, b):
    """Union of actual sibling positions wholly outside [a,b), heap root 1."""
    out = set()
    for x in range(a, b):
        v, width = n + x, 1
        while v > 1:
            sibling = v ^ 1
            first = sibling * width - n
            if first >= b or first + width <= a:
                out.add(sibling)
            width *= 2
            v //= 2
    return out


def check_intervals(n):
    for a in range(n):
        for b in range(a + 1, n + 1):
            outer = exterior(n, a, b)
            assert len(outer) == a.bit_count() + (n - b).bit_count()
            for c in range(a + 1, b):
                left = exterior(n, a, c)
                right = exterior(n, c, b)
                added = n.bit_length() + 1 - (c & -c).bit_length()
                assert len(left) + len(right) == len(outer) + added
                # A shared outside node's sibling has leaves on both sides.
                common = set()
                for v in outer:
                    width = n >> (v.bit_length() - 1)
                    start = (v ^ 1) * width - n
                    if start < c < start + width:
                        common.add(v)
                assert left & right == common


def enumerate_caches(n):
    """Visit every cache, then descend from the requested sibling positions."""
    requests = [exterior(n, 0, c) | exterior(n, c, n) for c in range(1, n)]
    counts = Counter()
    for m in range(2 * n - 1):
        for chosen in combinations(range(2, 2 * n), m):
            saved = set(chosen)

            def cost(v):
                if v in saved:
                    return 0
                if v >= n:
                    return 1
                return cost(2 * v) + cost(2 * v + 1)

            peak = max(sum(cost(v) for v in roots) for roots in requests)
            counts[m, peak] += 1
    return counts


def histogram(n):
    """Count placements by (slots, cost of whole subtree, peak for an inner cut)."""
    table = Counter({(0, 1, 0): 1, (1, 0, 0): 1})
    width = 1
    while width < n:
        width *= 2
        updated = Counter()
        for (i, a, x), left in table.items():
            for (j, b, y), right in table.items():
                # Cut between children, within the left, or within the right.
                peak = max(a + b, x + b, a + y)
                ways = left * right
                updated[i + j, a + b, peak] += ways
                if width != n:  # no slot for the public root
                    updated[i + j + 1, 0, peak] += ways
        table = updated
    counts = Counter()
    for (m, _, peak), ways in table.items():
        counts[m, peak] += ways
    return counts


def check_small(n):
    check_intervals(n)
    counts = histogram(n)
    if n <= 8:
        assert counts == enumerate_caches(n)
    assert sum(counts.values()) == 1 << (2 * n - 2)
    for m in range(2 * n - 1):
        peaks = sorted(w for slots, w in counts if slots == m)
        assert peaks[0] == bound(n, m)
        if m >= 2 and m & (m - 1) == 0 and n >= 4 * m:
            assert counts[m, peaks[0]] == 1
            assert peaks[1] == 3 * n // (2 * m)
    print(n, "leaves,", sum(counts.values()), "placements")


def check_full():
    # Build all prefixes incrementally. A finished block of 1,024 leaves
    # can be read from storage. This replaces its entire build cost.
    n, size = 1 << 20, 1 << 10
    leaf_cost = 32 * 16 + (22 + 512 + 9 + 63) // 64
    assert leaf_cost == 521
    leaves, work = array("I", [0]), array("I", [0])
    for end in range(1, n):
        fresh = leaves[-1] + 1
        total = work[-1] + leaf_cost
        width = 2
        while end % width == 0:
            total += 1
            if width == size:
                fresh -= size
                total -= size * leaf_cost + size - 1
            width *= 2
        leaves.append(fresh)
        work.append(total)

    # Reversing left and right gives the costs of all suffixes.
    high = aligned = ties = 0
    for c in range(1, n):
        out = c.bit_count() + (n - c).bit_count()
        w = work[c] + work[n - c]
        f = leaves[c] + leaves[n - c]
        if c % size:
            assert f == size
            assert w == f * leaf_cost + f + n // size - 1 - out
            high = max(high, w)
        else:
            assert f == 0 and w == n // size - out
            aligned = max(aligned, w)
        assert (w == 535_539) == (c % size == size // 2)
        ties += w == 535_539
    assert (aligned, high, ties) == (1022, 535_539, 1024)
    print(n - 1, "cuts. Peak aligned, unaligned, number at maximum:", aligned, high, ties)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks are active.")
    for depth in range(1, 6):
        check_small(1 << depth)
    check_full()
