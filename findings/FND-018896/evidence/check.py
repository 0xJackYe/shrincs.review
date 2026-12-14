"""Bounds for synthetic WOTS+C index tests. Python 3, standard library only."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import comb

WIDTH, VALUES = 32, 16
PAIRS = comb(WIDTH, 2)
DIGEST = "38b8b4cecb86bfdfa1b9f74be66fdb49d626fc1e6e603786ac6036a16a690e2e"


def pairs(n):
    return comb(n, 2)


def allocations(cost, choose, limit):
    """Extremize the sum of costs over 16 class sizes with each given total."""
    totals = {0: 0}
    for _ in range(VALUES):
        next_totals = {}
        for used, old in totals.items():
            for count, value in cost.items():
                total = used + count
                if total <= limit:
                    candidate = old + value
                    next_totals[total] = choose(next_totals.get(total, candidate), candidate)
        totals = next_totals
    return totals


def group_charges():
    # Up through 301 rows, at least 17 rows belong to each of the other 15 groups.
    limit = 301 - 15 * 17
    most = allocations({n: pairs(n) for n in range(1, limit + 1)}, max, limit)
    charges = {}
    for n in range(17, limit + 1):
        assert most[n] == pairs(n - 15)
        count = pairs(n)
        budget = count + 31 * most[n]
        # At fixed sum of k, moving one unit from a larger k to a smaller
        # one a distance >= 2 away lowers the sum of their reciprocals.
        t, rest = divmod(budget, count)
        charges[n] = Fraction(count - rest, t) + Fraction(rest, t + 1)
        assert charges[n] >= Fraction(482 - 75 * (n - 17), 4)
    for k in range(1, WIDTH + 1):
        for t in range(1, WIDTH + 1):
            assert Fraction(1, k) >= Fraction(2 * t + 1 - k, t * (t + 1))
    least = allocations(charges, min, 301)
    gap = {n: WIDTH * minimum - pairs(n) for n, minimum in least.items()}
    assert all(gap[n] > 0 for n in range(272, 301))
    assert (gap[300], gap[301]) == (46, -702)
    print("Group charges at sizes 17..23:", *(charges[n] for n in range(17, 24)))
    print("No cap: first size left open by the group count is 301")


def repeat_bound(n):
    small, large_count = divmod(n, VALUES)
    minimum = VALUES * pairs(small) + large_count * small
    return WIDTH * minimum - pairs(n) - PAIRS * (n - 256)


def check_caps():
    # Minimize the first agreement count again without assuming balanced sizes.
    least = allocations({n: pairs(n) for n in range(17, 426 - 15 * 17)}, min, 425)
    for n in range(272, 426):
        assert WIDTH * least[n] - pairs(n) - PAIRS * (n - 256) == repeat_bound(n)
        if n < 425:
            assert repeat_bound(n) > repeat_bound(n + 1)
    assert (repeat_bound(317), repeat_bound(318)) == (15114, 14909)
    assert (repeat_bound(424), repeat_bound(425)) == (52, -36)
    assert repeat_bound(384) == 4288
    for cap, first in [(3, 318), (2, 425)]:
        # Each of the 256 choices at one position pair must occur at least once.
        extra = {0: 0}
        for _ in range(256):
            new = {}
            for used, old in extra.items():
                for x in range(1, cap + 1):
                    total = used + x
                    new[total] = max(new.get(total, 0), old + pairs(x - 1))
            extra = new
        feasible = [n for n in range(272, 426) if repeat_bound(n) <= PAIRS * extra[n]]
        assert feasible[0] == first
        print(f"Cap {cap}: first size left open by the repeat count is {first}")


def multiply(a, b):
    """Polynomial product in the field used in FND-007149."""
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a & 16:
            a ^= 0b10011
    return result


def example():
    # Rebuild the two blocks from the published formulas, in selector order.
    for a in range(16):
        for k in range(16):
            left = [k ^ multiply(a, t) for t in range(16)]
            yield left + [v ^ multiply(a, a) ^ 15 for v in left]
    for c in range(8, 16):
        for k in range(16):
            left = [k ^ multiply(c, multiply(t, t)) for t in range(16)]
            yield left + [15 - v for v in left]


def histogram(rows):
    counts = Counter()
    for i, j in combinations(range(WIDTH), 2):
        freq = Counter((row[i], row[j]) for row in rows)
        counts[0] += 256 - len(freq)
        counts.update(freq.values())
    assert sum(counts.values()) == PAIRS * 256
    assert sum(x * f for x, f in counts.items()) == PAIRS * len(rows)
    return counts


def check_example():
    raw = b"".join(bytes(16 * a + b for a, b in zip(row[::2], row[1::2]))
                   for row in example())
    assert sha256(raw).hexdigest() == DIGEST
    rows = [tuple(int(v, 16) for v in raw[i:i + 16].hex()) for i in range(0, len(raw), 16)]
    assert len(rows) == len(set(rows)) == 384
    assert all(sum(row) == 240 for row in rows)
    freq = histogram(rows)
    assert freq[0] == 0 and [freq[x] for x in (1, 2, 9)] == [65280, 61440, 256]
    repeats = sum(count * pairs(x - 1) for x, count in freq.items() if x)
    assert repeats == 7168 >= repeat_bound(len(rows))

    # Check the two ways of counting, including pairs that never agree.
    matches = Counter(sum(a == b for a, b in zip(left, right))
                      for left, right in combinations(rows, 2))
    first = sum(pairs(n) for column in zip(*rows) for n in Counter(column).values())
    assert first == sum(k * f for k, f in matches.items())
    second = sum(pairs(k) * f for k, f in matches.items())
    assert second == sum(pairs(x) * f for x, f in freq.items())
    assert second == PAIRS * (len(rows) - 256) + repeats
    assert first - second <= pairs(len(rows))
    print("384 rows: R =", repeats, "with lower bound", repeat_bound(len(rows)))
    missing = histogram(rows[:-1])[0]
    assert missing == 240
    print("Omitting the last row leaves", missing, "choices uncovered")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    group_charges()
    check_caps()
    check_example()
