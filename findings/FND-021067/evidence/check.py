"""R1 totals for independent signatures. Run without arguments for the checks."""

import sys
from random import Random


def ceil_div(a, b):
    return -(-a // b)


def counts(n, size, budget):
    """Inclusive endpoints for the stateless count, or None for impossible totals."""
    if n < 0:
        return None
    x = size - 16 * budget + 3532 * n
    y = budget - 254 * n
    # Bounds from the index widths and the least possible total depth.
    lo = max(0, ceil_div(-x, 35363))
    hi = min(n, (7 * n - x) // 35370, (y - n - 8 * x) // 285441)
    # First relax the upper depth bound, then put the remainder back.
    lo = max(lo, ceil_div(7 * y - 56 * n - 247 * x, 8753757 - 1386))
    m, r = n - lo, x + 35363 * lo
    if y - 2538 * lo > 8 * m + 8 * r + 191 * (r // 7):
        lo += 1
    return (lo, hi) if lo <= hi else None


def first_size(gap):
    """Fewest signatures permitting two counts this far apart."""
    return ceil_div(8753757 * gap + 191 * (gap % 7), 1386)


# Rebuild the 256 individual pairs from field sizes and compression counts.
# Depth zero here denotes the separate stateless choice.
def entry(d):
    if d == 0:
        return 1 + 16 + 10 * 14 * 16 + 5 * (35 + 9) * 16, 2792
    width = next(i for i in range(1, 9) if 256**i >= 2**min(d, 64))
    size = 1 + 16 + width + 2 + 32 * 16 + d * 16
    cost = 4 + 1 + (32 * 15 - 240) + (22 + 512 + 9 + 63) // 64 + d
    return size, cost


PAIRS = [entry(d) for d in range(256)]


def totals(histogram):
    assert all(0 <= d <= 255 and freq >= 0 for d, freq in histogram.items())
    size = sum(freq * PAIRS[d][0] for d, freq in histogram.items())
    cost = sum(freq * PAIRS[d][1] for d, freq in histogram.items())
    return sum(histogram.values()), size, cost


def small_batches(limit):
    # Direct addition, without any depth bounds or inverse formulas.
    states = {(0, 0): 0}
    tested = 0
    for n in range(1, limit + 1):
        next_states = {}
        for (size, cost), k in states.items():
            for d, (b, c) in enumerate(PAIRS):
                pair = size + b, cost + c
                new_k = k + (d == 0)
                assert next_states.setdefault(pair, new_k) == new_k
        states = next_states
        for (b, c), k in states.items():
            assert counts(n, b, c) == (k, k)
            assert (3959 * c - 247 * b - 872852 * n) // 8753757 == k
            for neighbor in ((b - 1, c), (b + 1, c), (b, c - 1), (b, c + 1)):
                if neighbor not in states:
                    assert counts(n, *neighbor) is None
            tested += 1
    print("Distinct feasible triples checked with their neighbors", tested)


def by_depth(n, size, budget):
    # Independent scan. Fix k, then find the smallest and largest extra
    # index widths at this depth sum (the question in GRV-006306).
    possible = []
    start = max(0, ceil_div(16 * budget - size - 3532 * n, 35363))
    stop = min(n, (16 * budget - size - 3525 * n) // 35370)
    for k in range(start, stop + 1):
        m = n - k
        depth = budget - 2792 * k - 254 * m
        if not m <= depth <= 255 * m:
            continue
        extra = size - 5777 * k - 532 * m - 16 * depth
        # A depth-8 path can grow by 247 for seven more bytes.
        q, rem = divmod(max(0, depth - 8 * m), 247)
        need = 7 * q + min(7, ceil_div(rem, 8))
        if need <= extra <= min(7 * m, (depth - m) // 8):
            possible.append(k)
    if not possible:
        return None
    assert len(possible) == 1 + possible[-1] - possible[0]
    return possible[0], possible[-1]


def large_batches():
    rng = Random(541934)
    categories = [0, 0, 0]
    for _ in range(12000):
        n = rng.choice([1, 4, 23, 6315, 6316, 12632, 82106, 82107, rng.randrange(1, 10**6)])
        k = rng.randrange(n + 1)
        x = rng.randrange(n - k + 1)
        depths = [rng.choice([1, 8, 9, 16, 56, 57, 64, 65, 255, rng.randrange(1, 256)])
                  for _ in range(2)]
        hist = {0: k, depths[0]: x}
        hist[depths[1]] = hist.get(depths[1], 0) + n - k - x
        _, b, c = totals(hist)
        offset = (b + rng.randrange(-800, 801), c + rng.randrange(-800, 801))
        for size, budget in [(b, c), offset, (b + 1, c), (b, c - 1)]:
            answer = by_depth(n, size, budget)
            assert counts(n, size, budget) == answer
            categories[0 if answer is None else 1 + (answer[0] != answer[1])] += 1
    print("Impossible, unique, multiple in sampled cases", categories)


def min_deficits():
    # Ignore the number of entries. Find the least loss for each residue
    # by combining individual choices from either stateful list.
    weights = [3959 * c - 247 * b - 872852 for b, c in PAIRS]
    low, high = min(weights[1:]), max(weights[1:])
    assert (low, high, weights[0]) == (0, 1386, 8753757)
    edges = []
    for (b, c), w in zip(PAIRS[1:], weights[1:]):
        p = b - 16 * c + 3532
        edges.extend([(p, high - w), (-p, w - low)])
    # Seven residues. A minimum path need not visit one twice.
    best = [0] + [float("inf")] * 6
    for _ in range(6):
        for i, current in enumerate(best.copy()):
            for step, loss in edges:
                j = (i + step) % 7
                best[j] = min(best[j], current + loss)
    return best


def check_thresholds(limit):
    losses = min_deficits()
    b, c = PAIRS[0]
    for gap in range(1, limit + 1):
        n = first_size(gap)
        residue = (gap * (b - 16 * c + 3532)) % 7
        # The two lists cannot make up the difference one entry earlier.
        assert (n - 1) * 1386 - gap * 8753757 < losses[residue]
        target = totals({0: gap, 57: n - gap})
        _, size, cost = target
        # Make an all-stateful list using the deepest member of each
        # chosen index width. Shorten some depth-eight paths to match.
        full, extra = divmod(size - 16 * cost + 3532 * n, 7)
        other = {255: full, 8: n - full - bool(extra)}
        if extra:
            other[8 * (extra + 1)] = 1
        drop = totals(other)[2] - cost
        assert drop >= 0
        whole, part = divmod(drop, 7)
        other[8] -= whole + bool(part)
        other[1] = whole
        if part:
            other[8 - part] = 1
        assert totals(other) == target
        assert counts(*target) == (0, gap)
        # One fewer depth-57 entry leaves the upper count possible.
        smaller = totals({0: gap, 57: n - 1 - gap})
        assert counts(*smaller) == (1, gap)
    print("Minimum losses", losses)
    print("Thresholds checked for gaps 1 through", limit)


def check():
    if not __debug__:
        raise SystemExit("Run without -O so the checks are enabled.")
    a = totals({255: 1263, 8: 5052, 12: 1})
    b = totals({57: 6315, 0: 1})
    assert a == b == (6316, 9168842, 1966757)
    assert counts(*a) == (0, 1)
    assert counts(0, 0, 0) == (0, 0)
    print("First shared totals", a)
    small_batches(5)
    large_batches()
    check_thresholds(4096)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        check()
    elif len(sys.argv) == 4:
        print(counts(*map(int, sys.argv[1:])))
    else:
        raise SystemExit("Usage: check.py [count raw_bytes verification_ceiling]")
