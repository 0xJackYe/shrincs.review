"""Count fresh BXMSS leaf values. No keys or hash functions are used."""

import sys
from functools import cache


def leading_bit(value):
    return 1 << (value.bit_length() - 1)


def fixed(n):
    """Cost for 1 through n-1 with the path of 0 kept throughout."""
    top = leading_bit(n)
    return (top * top - 1) // 3 + (n - top) * top


def ranked(n):
    """Yield (saving per replacement, first index, spacing, count)."""
    groups = []
    width = 2
    while width < n:
        step = 2 * width
        full, tail = divmod(n, step)
        if full:
            gain = width * (width - 1) - fixed(width)
            groups.append((gain, width, step, full))
        if tail > width + 1:
            length = tail - width
            gain = width * (length - 1) - fixed(length)
            groups.append((gain, full * step + width, step, 1))
        width *= 2
    return sorted(groups, reverse=True)


def minimum(n, limit):
    """Return work and the selected indices as a short list of ranges."""
    if not 1 <= n <= 2**64 or limit < 0:
        raise ValueError("use 1 <= n <= 2**64 and limit >= 0")
    work = fixed(n)
    selected = []
    for gain, first, step, count in ranked(n):
        if not limit:
            break
        take = min(limit, count)
        selected.append(range(first, first + step * take, step))
        work -= take * gain
        limit -= take
    return work, selected


def rebuild(depth, old):
    """Cost from actual sibling positions. Memoize counts, never node values."""
    saved = {(i, (old >> i) ^ 1) for i in range(depth)}

    @cache
    def visit(i, index):
        if (i, index) in saved:
            return 0, 0
        if not i:
            return 1, 0
        a, b = visit(i - 1, 2 * index)
        c, d = visit(i - 1, 2 * index + 1)
        return a + c, b + d + 1

    row = [0] * (1 << depth)
    for y in range(old + 1, len(row)):
        nodes = [visit(i, (y >> i) ^ 1) for i in range(depth)]
        leaves, parents = map(sum, zip(*nodes))
        assert leaves == leading_bit(old ^ y) == parents + 1
        row[y] = row[y - 1] + leaves
    visit.cache_clear()
    return row


def verify_prefixes(depth):
    size = 1 << depth
    # row[x][y] covers x+1 through y with no change after saving x.
    row = [rebuild(depth, x) for x in range(size)]
    best = row[0]
    cases = 0
    for budget in range(size):
        if budget:
            # Try every last save t. Using t = 0 leaves path zero in place.
            prev = best
            best = [min(prev[t] + row[t][y] for t in range(y + 1))
                    for y in range(size)]
        for y in range(budget, size):
            work, groups = minimum(y + 1, budget)
            plan = sorted(t for group in groups for t in group)
            assert len(plan) <= budget and len(plan) == len(set(plan))
            assert all(0 < t < y for t in plan)
            actual = sum(row[x][z] for x, z in zip([0] + plan, plan + [y]))
            assert work == actual == best[y], (depth, y, budget, plan)
            cases += 1
    return cases


def periodic(depth, h):
    n, width = 1 << depth, 1 << h
    blocks = n // width
    across = (depth - h) * (n // 2)
    inside = (width * width - 1) // 3
    aligned = blocks * inside + across
    early = inside + width * across
    late = aligned + across - (blocks - 1)
    assert aligned == minimum(n, blocks - 1)[0]
    return early, aligned, late


def simulate(depth, h, offset):
    n, width = 1 << depth, 1 << h
    old = work = 0
    saves = range(width + offset, n + offset, width)
    for y in range(1, n):
        work += leading_bit(y ^ old)
        if y in saves:
            old = y
    return work


def check():
    if not __debug__:
        raise SystemExit("Run without -O to enable the checks.")
    print("prefix and budget cases", sum(verify_prefixes(d) for d in range(1, 9)))
    for d in range(1, 65):
        n = 1 << d
        assert minimum(n, 0)[0] == (n * n - 1) // 3
        assert minimum(n, n // 2 - 1)[0] == d * n // 2
        for h in range(1, d):
            totals = periodic(d, h)
            if d <= 12 or (d, h) == (20, 7):
                assert totals == tuple(simulate(d, h, i) for i in (-1, 0, 1))
    print("depth 20, spacing 128 (early, aligned, late)", periodic(20, 7))
    for n in (19, 20):
        work, groups = minimum(n, 1)
        print(n, "leaves, one save at", groups[0][0], "work", work)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        check()
    else:
        n, budget = map(int, sys.argv[1:])
        work, groups = minimum(n, budget)
        print("fresh leaves", work, "parent hashes", work - (n - 1))
        for group in groups:
            print("save at", group.start, "step", group.step, "count", len(group))
