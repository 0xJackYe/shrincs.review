"""Check possible total leaf counts for an exact, nonempty layer. Python 3."""

from collections import defaultdict


def counts(d, chosen, w=32, height=255):
    """Minimum, optional single splits, harmless ends (capped at two),
    groups of three splits, and extra splits below all those groups.
    """
    assert 1 <= d <= height and w >= 3 and chosen
    limit = 1 << (w - 1)  # Only indices below this limit can split.
    assert 0 <= min(chosen) <= max(chosen) < min(1 << d, 2 * limit)

    def capacity(lo, hi, levels):
        # Number of possible splits at and below adjacent nodes [lo, hi).
        total = 0
        for _ in range(levels):
            if lo >= limit:
                break
            total += min(hi, limit) - lo
            lo *= 2
            hi *= 2
        return total

    unpaired = {i ^ 1 for i in chosen} - chosen
    if unpaired and (d == height or max(unpaired) >= limit):
        return None

    forced = len(unpaired)
    singles = sum(capacity(i, i + 1, height - d) - 1 for i in unpaired)
    # Such splits come in two nonempty subtrees, each with a harmless end.
    safe = 2 if singles else 0
    for level in range(d):
        needed = {i >> (d - level) for i in chosen}
        forced += len(needed)
        if level == d - 1:
            break
        size = min(1 << level, limit)
        singles += size - len(needed)
        # Earlier levels end when neither child can split. Just above
        # the groups, an end is harmless if neither child can start one.
        if level == d - 2:
            cut = limit // 4 if d < height else 0
        else:
            cut = limit // 2
        safe += max(0, size - cut) - sum(i >= cut for i in needed)

    end = min(1 << (d - 1), limit // 2) if d < height else 0
    locked = {i // 2 for i in chosen if i // 2 < end}
    groups = end - len(locked)
    below = capacity(0, end, height - d + 1)
    below -= sum(capacity(i, i + 1, height - d + 1) for i in locked)
    below -= 3 * groups
    assert below == 0 or below >= 4
    return 1 + forced, singles, min(2, safe), groups, below


def possible(stats, target):
    if stats is None:
        return False
    base, x, safe, groups, below = stats
    n = target - base - x
    if n <= 0:
        return target >= base
    if n > 3 * groups:
        return n <= 3 * groups + below
    j = (n + 2) // 3
    omit = 3 * j - n
    if omit == 0 or (below and j >= 2):
        return True
    return omit <= x and j <= groups - 2 * max(0, omit - safe)


def enumerate_layers(d, w, height):
    """Independent full-tree recursion. Keep exact sets as integer masks."""
    def walk(level, index):
        mask = 1 << index if level == d else 0
        results = {(mask, 1)}
        if level < height and 2 * index + 1 < 1 << w:
            left = walk(level + 1, 2 * index)
            right = walk(level + 1, 2 * index + 1)
            results.update((a | b, m + n) for a, m in left for b, n in right)
        return results

    by_mask = defaultdict(set)
    for mask, n in walk(0, 0):
        by_mask[mask].add(n)
    return by_mask


def exhaustive():
    sets = impossible = budgets = 0
    for w in (3, 4, 5):
        for height in range(1, 7):
            for d in range(1, height + 1):
                width = 1 << min(d, w)
                if width > 16:
                    continue
                actual = enumerate_layers(d, w, height)
                top = max(max(ns) for ns in actual.values())
                for mask in range(1, 1 << width):
                    chosen = {i for i in range(width) if mask >> i & 1}
                    info = counts(d, chosen, w, height)
                    expected = actual.get(mask, set())
                    sets += 1
                    if info is None:
                        assert not expected
                        impossible += 1
                        continue
                    base, x, safe, groups, below = info
                    assert base == min(expected)
                    assert base + x + 3 * groups + below == max(expected)
                    predicted = {n for n in range(1, top + 2) if possible(info, n)}
                    assert predicted == expected, (d, w, height, mask, info)
                    budgets += top + 1
    print("sets", sets, "impossible", impossible, "budgets compared", budgets)


def examples():
    small = counts(3, {0, 1, 6, 7})
    print("depth 3", small)
    assert [n for n in range(1, 13) if possible(small, n)] == [6, 9, 10, 11, 12]
    assert counts(255, {0}) is None
    assert counts(32, {1 << 31}) is None
    assert counts(255, {0, 1, 6, 7})[0] == 258
    for w in range(6, 15):
        unit = 1 << (w - 4)
        chosen = {i for i in range(8 * unit) if i < 4 * unit or i // 2 % 2 == 0}
        stats = counts(w - 1, chosen, w, w + 2)
        assert stats == (7 * unit, 0, 0, unit, 0)
        feasible = [n for n in range(7 * unit, 10 * unit + 1) if possible(stats, n)]
        assert feasible == list(range(7 * unit, 10 * unit + 1, 3))
    # Each block spans four adjacent possible depth-31 positions.
    # Check the range of all grandchildren of the optional right parents.
    width = 1 << 32
    blocks = (1 << 31) // 4
    low = high = blocks // 2
    first = 2 * (4 * low + 2)
    last = 2 * (4 * blocks - 1) + 1
    assert width // 2 <= first <= last < width
    assert 2 * first >= width
    # In every high block, the two selected leaves contribute two.
    # The other parent either stays a leaf or gives four grandchildren.
    minimum = 4 * low + 3 * high
    maximum = 4 * low + 6 * high
    attainable = high + 1
    missing = maximum - minimum + 1 - attainable
    assert (minimum, maximum, missing) == (1879048192, 2684354560, 536870912)
    print("depth 31: first, last, excluded", minimum, maximum, missing)


if __name__ == "__main__":
    examples()
    exhaustive()
