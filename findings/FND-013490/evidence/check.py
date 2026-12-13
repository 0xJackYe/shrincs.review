"""Arithmetic checks for sequences of BXMSS path requests. Python 3.10+."""

from array import array
from collections import Counter
from math import comb


def positions(d, x):
    return [(255 - d + j, (x >> j) ^ 1) for j in range(d)]


def walk(d, cache, target):
    """Count from actual sibling positions, using saved descendants too."""
    def node(h, i):
        if (h, i) in cache:
            return 0
        if h == 255 - d:
            return 521
        return 1 + node(h - 1, 2 * i) + node(h - 1, 2 * i + 1)

    return sum(node(h, i) for h, i in positions(d, target))


def work(x, y):
    assert x < y
    j = (x ^ y).bit_length() - 1
    return 522 * (1 << j) - 1


def starts(n, width, step, missed, length):
    """Starting indices allowing the full run with at most missed omissions."""
    room = n - length * step
    if room <= 0:
        return 0
    if step >= width:
        return room
    gap = width - step
    first = max(gap, length * gap - missed * width)
    if first >= width:
        return 0
    whole, part = divmod(room, width)
    return whole * (width - first) + max(0, part - first)


def longest(n, width, step, missed):
    if step >= width:
        return (n - 1) // step
    return min(((missed + 1) * width - 1) // (width - step),
               n // width - 1 + missed,
               (n - width + step - 1) // step)


def check_positions():
    for d in range(1, 8):
        n = 1 << d
        for x in range(n):
            assert walk(d, set(), x) == 522 * (n - 1) - d
            saved = set(positions(d, x))
            for y in range(x + 1, n):
                assert walk(d, saved, y) == work(x, y)


def check_sequences():
    # Every strictly increasing subsequence, every pattern of missed
    # updates between its requests. Track identical outcomes together.
    for d in range(2, 5):
        n = 1 << d
        costs = {(x, y): walk(d, set(positions(d, x)), y)
                 for x in range(n) for y in range(x + 1, n)}
        for h in range(1, d):
            width = 1 << h
            limit = 522 * (width // 2) - 1
            cases = Counter()
            for mask in range(1, 1 << n):
                xs = [i for i in range(n) if mask & (1 << i)]
                r = len(xs) - 1
                if r < 1:
                    continue
                # (old position, misses so far) -> multiplicity
                ways = Counter({(xs[0], 0): 1})
                for k, y in enumerate(xs[1:], 1):
                    next_ways = Counter()
                    for (x, t), count in ways.items():
                        if costs[x, y] > limit:
                            next_ways[y, t] += count
                            if k < r:
                                next_ways[x, t + 1] += count
                    ways = next_ways
                actual = Counter()
                for (y, t), count in ways.items():
                    actual[t] += count
                groups = [x // width for x in xs]
                forced = sum(a == b for a, b in zip(groups[1:], groups[2:]))
                expected = Counter()
                if groups[0] != groups[1]:
                    for t in range(forced, r):
                        expected[t] = comb(r - 1 - forced, t - forced)
                assert actual == expected
                g = xs[1] - xs[0]
                if xs[-1] - xs[0] == r * g and all(
                        b - a == g for a, b in zip(xs, xs[1:])):
                    if actual:
                        cases[g, r, min(actual)] += 1
            for g in range(1, n):
                for t in range(n):
                    best = 0
                    for r in range(1, (n - 1) // g + 1):
                        count = sum(cases[g, r, i] for i in range(t + 1))
                        assert count == starts(n, width, g, t, r)
                        if count:
                            best = r
                    assert best == longest(n, width, g, t)


def census(n, width, g, max_misses):
    """Independent recurrence. Try each possible first successful save."""
    limit = 522 * (width // 2) - 1
    rows = []
    for t in range(max_misses + 1):
        row = array("L", [0]) * n
        rows.append(row)
        for x in range(n - g - 1, -1, -1):
            best = 0
            for j in range(1, t + 2):
                y = x + j * g
                if y >= n or work(x, y) <= limit:
                    break
                # Omit j-1 saves, save y, then start again with fewer misses.
                best = max(best, j + rows[t + 1 - j][y])
            row[x] = best
        freq = Counter(row)
        peak = max(freq)
        assert peak == longest(n, width, g, t)
        count = 0
        for r in range((n - 1) // g, 0, -1):
            count += freq[r]
            assert count == starts(n, width, g, t, r)
        print("step", g, "misses", t, "maximum", peak,
              "starting indices at maximum", freq[peak])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks are active.")
    check_positions()
    check_sequences()
    assert 522 * (2**20 - 1) - 20 == 547_356_130
    assert work(0, 1000) == 267_263
    assert work(24, 1024) == 534_527
    assert work(524287, 524288) == 273_678_335
    # The long example has just one necessary omission, after request 42.
    xs = [1016 + 1000 * i for i in range(86)]
    bad = [i for i in range(85) if work(xs[i], xs[i + 1]) <= 267_263]
    assert bad == [42]
    assert work(xs[41], xs[43]) > 267_263
    assert (xs[42], xs[43], xs[85]) == (43_016, 44_016, 86_016)
    for g in (512, 1000):
        census(2**20, 1024, g, 2)
