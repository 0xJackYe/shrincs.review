"""Count parallel chain rounds using integers only. Python 3.9+, no packages."""

from bisect import insort
from collections import Counter, defaultdict
from itertools import product
from math import comb


def counts(width, n, cap, work):
    """Count ordered length arrays by final round, with their sum fixed."""
    # The byte representation is a space saving for small workloads.
    assert 0 <= work <= 255 and width > 0
    states = {(n, bytes(width)): 1}
    for size in range(cap, 0, -1):
        next_states = defaultdict(int)
        for (free, loads), weight in states.items():
            remaining = work - sum(loads)
            # After k copies, the other free-k positions can hold at most size-1 each.
            first = max(0, remaining - free * (size - 1))
            last = min(free, remaining // size)
            row = list(loads)
            for k in range(last + 1):
                if k >= first:
                    next_states[free - k, bytes(row)] += weight * comb(free, k)
                if k < last:
                    insort(row, row.pop(0) + size)
        states = next_states
    out = Counter()
    for (_, loads), weight in states.items():
        assert sum(loads) == work
        out[loads[-1]] += weight  # all remaining positions have length zero
    return out


def simulate(lengths, width):
    """Advance all occupied lanes by one step per tick. No load sums."""
    todo = sorted(x for x in lengths if x)
    left = [0] * width
    ticks = 0
    while todo or any(left):
        for lane in range(width):
            if not left[lane] and todo:
                left[lane] = todo.pop()
            if left[lane]:
                left[lane] -= 1
        ticks += 1
    return ticks


def small_checks():
    # Include every work total, zero chains, tied completions and idle lanes.
    for width, n, cap in [(4, 6, 3), (8, 9, 2)]:
        expected = defaultdict(Counter)
        for lengths in product(range(cap + 1), repeat=n):
            expected[sum(lengths)][simulate(lengths, width)] += 1
        for work in range(n * cap + 1):
            assert counts(width, n, cap, work) == expected[work]
        print(width, "lanes, small arrays checked:", (cap + 1) ** n)


def main():
    small_checks()
    # Coefficient of x^240 in (1-x^16)^32 / (1-x)^32.
    total = sum((-1) ** j * comb(32, j) * comb(271 - 16 * j, 31)
                for j in range(16))
    extreme = comb(32, 17) * (comb(33, 2) - 17)
    assert total == 5181241160064611531897369560287267312
    assert extreme == 289084309920
    print("ordered arrays:", total)
    for width, low, high in [(4, 60, 70), (8, 30, 42)]:
        hist = counts(width, 32, 15, 240)
        assert sum(hist.values()) == total
        assert sorted(hist) == list(range(low, high + 1))
        assert hist[high] == extreme
        # Independently step through both ends and every maximum shape.
        assert simulate([15] * 16 + [0] * 16, width) == low
        for extra in range(3):
            head = [15] * extra + [14] * (17 - extra)
            for i in range(2 - extra + 1):
                tail = [i, 2 - extra - i] + [0] * 13
                assert simulate(head + tail, width) == high
        # A near miss has the same total but just 16 chains of length >=14.
        assert simulate([14] * 16 + [13, 3] + [0] * 14, width) == high - 1
        numerator = sum(t * c for t, c in hist.items())
        print(width, "lanes: rounds, ordered arrays")
        for ticks in sorted(hist):
            print(ticks, hist[ticks])
        print("mean:", numerator, "/", total, "=", numerator / total)


if __name__ == "__main__":
    main()
