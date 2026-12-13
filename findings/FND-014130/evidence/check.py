"""Integer checks for shared authentication path positions. Python 3.10+."""

from collections import defaultdict


def bounds(w, h, d, m, r):
    """Uncapped range of total leaves for m marked depth-d leaves.

    h is the height limit. The final d-r siblings are common to all m.
    Intersect the answer with any separate limit on the total leaf count.
    """
    assert 2 <= w <= d <= h and m >= 2
    s = (m - 1).bit_length()
    if not s <= r <= w:
        return None
    low = d + m - (m - 1).bit_count() + r - s
    width = 1 << w
    top = (h - w + 2) * (width // 2)
    if r < w or d == h:
        loss = 0
    elif m <= width // 2:
        loss = 1
    else:
        loss = sum(max(0, width // 2 - ((width - m) << j))
                   for j in range(h - d))
    return low, top - loss


def exhaustive(w, h, d):
    """Build every attainable state bottom up using the actual child rule.

    Each state records total leaves, how many were marked at depth d, and
    distance up to their common ancestor. A leaf need not be marked.
    """
    def subtree(level, i):
        states = {(1, 0, 0)}
        if level == d:
            states.add((1, 1, 0))
        if level < h and 2 * i + 1 < 1 << w:
            left = subtree(level + 1, 2 * i)
            right = subtree(level + 1, 2 * i + 1)
            for nl, ml, rl in left:
                for nr, mr, rr in right:
                    meet = d - level if ml and mr else max(rl, rr)
                    states.add((nl + nr, ml + mr, meet))
        return states

    actual = defaultdict(set)
    for n, m, r in subtree(0, 0):
        if m >= 2:
            actual[m, r].add(n)
    predicted = {}
    for m in range(2, (1 << w) + 1):
        for r in range(1, d + 1):
            interval = bounds(w, h, d, m, r)
            if interval:
                low, high = interval
                predicted[m, r] = set(range(low, high + 1))
    assert predicted == actual, (w, h, d)
    return len(actual), sum(map(len, actual.values()))


def witness(d, m, r):
    """Two aligned groups of marked leaves. Count the ancestors explicitly."""
    first = 1 << ((m - 1).bit_length() - 1)
    start = 1 << (r - 1)
    indices = set(range(first)) | set(range(start, start + m - first))
    assert len(indices) == m
    splits = set()
    paths = []
    for i in indices:
        path = []
        for j in range(d):
            path.append((d - j, (i >> j) ^ 1))
            splits.add((d - j - 1, i >> (j + 1)))
        paths.append(path)
    shared = sum(len(set(row)) == 1 for row in zip(*paths))
    assert shared == d - r
    return 1 + len(splits)


def main():
    cases = pairs = totals = 0
    for w in range(2, 7):
        for h in range(w, 8):
            for d in range(w, h + 1):
                a, b = exhaustive(w, h, d)
                cases += 1
                pairs += a
                totals += b
    print("width/height/depth cases", cases, "intervals", pairs, "totals", totals)

    for w in (32, 64):
        for m in (2, 3, 5, 15, 16, 17, 26, 33):
            for r in range((m - 1).bit_length(), w + 1):
                assert witness(255, m, r) == bounds(w, 255, 255, m, r)[0]
        feasible = []
        for r in range(1, w + 1):
            endpoints = bounds(w, 255, 255, 16, r)
            if endpoints and endpoints[0] <= 270 <= endpoints[1]:
                feasible.append(255 - r)
        assert sorted(feasible) == list(range(248, 252))
        print("width", w, "common siblings at budget 270", sorted(feasible))

    top = 225 * 2**31
    assert bounds(32, 255, 254, 2, 32)[1] == top - 1
    assert bounds(32, 255, 254, 2, 31)[1] == top
    assert bounds(32, 255, 255, 2, 32)[1] == top
    assert bounds(64, 255, 65, 2**64, 64)[0] == 2**64 + 1
    print("largest 32-bit trees at depth 254", top - 1, top)


if __name__ == "__main__":
    main()
