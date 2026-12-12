"""Exact R1 batch planner. Pure Python 3.8+, with counts only. No imports from the project.

    python3 reserve.py                     # examples and independent small cases
    python3 reserve.py 2 2 3 3 3 1         # B, q, then the group sizes in order

A batch is an accounting period, not necessarily a transaction or a block.
"""
from collections import deque
from itertools import accumulate
import sys


BALANCED = [(5, 16522), (8, 133447), (10, 534341),
            (12, 2137923), (16, 34209599), (20, 547356475)]


def check_averages():
    """Recompute the rounded R1 table entries with integer coefficient counts."""
    from fractions import Fraction
    ways = [1]
    for _ in range(32):
        nxt = [0] * (len(ways) + 15)
        for i, count in enumerate(ways):
            for digit in range(16):
                nxt[i + digit] += count
        ways = nxt
    assert sum(ways) == 2**128
    tries = Fraction(sum(ways), ways[240])
    checksum = lambda n: n // 256 + (n // 16) % 16 + n % 16
    u = Fraction(sum(w * (s + checksum(480-s)) for s, w in enumerate(ways)), sum(ways))
    for depth, cost in [(31,16510), (255,133326)]:
        paths = list(range(1, depth + 1)) + [depth]
        h = Fraction(sum(paths), len(paths))
        assert round(279 + tries + 522 * depth - h) == cost
    for d, cost in BALANCED:
        assert round(279 + tries + 522 * (2**d - 1) - d) == cost
    tip = (22 + 35*16 + 9 + 63)//64
    full_layer = 512 * (35*16 + tip) + 511
    sl = 7 + 10*(3*8192-1) + 3 + 5*full_layer - (525 - u + tip + 9)
    assert tip == 10 and round(sl) == 1707229
    assert 1 + 16 + 10*14*16 + 5*(35+9)*16 == 5777
    print("Recomputed 9 averages. Stateless unrounded model", float(sl))


def thresholds(prefix, B, q, m, K):
    """Return (lower threshold, number one higher) or None. O(g) per K."""
    V = B * (K // q)
    for k in range(1, q):
        V = min(V, (B * K - prefix[k - 1]) // (q - k))
    if V < 0:
        return None
    a, r = divmod(V, B)
    for k, total in enumerate(prefix, 1):
        capacity = ((B - r) * min(m, K + (k - q) * a)
                    + r * min(m, K + (k - q) * (a + 1)))
        if total > capacity:
            return None
    return a, r


def solve(sizes, B, q):
    """Return optimal preassigned slots, optimum after learning groups, thresholds."""
    if (not all(type(x) is int and x > 0 for x in [*sizes, B, q])
            or q > len(sizes) or sum(sizes) % B):
        raise ValueError("Positive integer counts, q <= group count, B divides total")
    m = sum(sizes) // B
    prefix = list(accumulate(sorted(sizes, reverse=True)))
    D = (prefix[q - 1] + B - 1) // B
    lo, hi = D, m
    while lo < hi:
        mid = (lo + hi) // 2
        if thresholds(prefix, B, q, m, mid) is None:
            lo = mid + 1
        else:
            hi = mid
    a, r = thresholds(prefix, B, q, m, lo)
    return lo, D, (a, r)


def construct(sizes, B, q):
    """Integral witness from a small augmenting-path flow. Rows are batches."""
    K, D, (a, r) = solve(sizes, B, q)
    N, g = sum(sizes), len(sizes)
    m = N // B
    source, sink = g + 2 * B, g + 2 * B + 1
    residual = [dict() for _ in range(sink + 1)]

    def add(u, v, capacity):
        residual[u][v] = capacity
        residual[v][u] = 0

    for i, n in enumerate(sizes):
        add(source, i, n)
    for j in range(B):
        row, pool = g + j, g + B + j
        v = a + int(j < r)
        for i in range(g):
            add(i, row, v)
            add(i, pool, N)
        add(pool, row, K - q * v)
        add(row, sink, m)
    sent = 0
    while sent < N:
        prev = {source: None}
        queue = deque([source])
        while queue and sink not in prev:
            u = queue.popleft()
            for v, capacity in residual[u].items():
                if capacity and v not in prev:
                    prev[v] = u
                    queue.append(v)
        assert sink in prev
        v, inc = sink, N
        while v != source:
            inc = min(inc, residual[prev[v]][v])
            v = prev[v]
        v = sink
        while v != source:
            u = prev[v]
            residual[u][v] -= inc
            residual[v][u] += inc
            v = u
        sent += inc
    rows = [[residual[g+j][i] + residual[g+B+j][i] for i in range(g)] for j in range(B)]
    assert all(min(row) >= 0 and sum(row) == m for row in rows)
    assert list(map(sum, zip(*rows))) == list(sizes)
    assert max(sum(sorted(row, reverse=True)[:q]) for row in rows) == K
    return K, D, rows


def compositions(n, g):
    if g == 1:
        yield (n,)
    else:
        for i in range(n + 1):
            for tail in compositions(n - i, g - 1):
                yield (i,) + tail


def exhaustive():
    """Independent DP, adding every possible row. No flow or threshold in oracle."""
    cases = 0
    for g in range(1, 6):
        for m in range(1, 6):
            rows = list(compositions(m, g))
            for q in range(1, g + 1):
                costs = [(row, sum(sorted(row, reverse=True)[:q])) for row in rows]
                table = {(0,) * g: 0}
                for B in range(1, 5):
                    new = {}
                    for old, peak in table.items():
                        # All permutations of the old totals are equivalent because
                        # every permutation of the next row is in costs.
                        for row, price in costs:
                            sizes = tuple(sorted(x + y for x, y in zip(old, row)))
                            new[sizes] = min(new.get(sizes, m), max(peak, price))
                    table = new
                    for sizes, actual in table.items():
                        if sizes[0] == 0:
                            continue
                        K, D, _ = construct(sizes, B, q)
                        assert actual == K
                        assert 0 <= K - D <= min(m, q) - (q + B - 1) // B
                        cases += 1
    return cases


def report(sizes, B, q):
    K, D, rows = construct(sizes, B, q)
    m = sum(sizes) // B
    print("groups", len(sizes), "batches", B, "size", m, "q", q, "advance", K, "informed", D)
    for d, work in BALANCED:
        s = 531 + 16*d + (d+7)//8
        def costs(k):
            return (m*s + k*(5777-s), m*work + k*max(0, 1707229-work))
        print("BXMSS", d, "(signature bytes, peak sum of signing averages)", costs(K), costs(D))
    return rows


if __name__ == "__main__":
    if len(sys.argv) > 1:
        B, q, *sizes = map(int, sys.argv[1:])
        for j, row in enumerate(report(sizes, B, q), 1):
            print("batch", j, row)
    else:
        check_averages()
        for sizes, B, q, K, D in [([3,3,3,1], 2, 2, 4, 3),
                                  ([5,3,3,1], 2, 2, 4, 4),
                                  ([6,3,3,3,1], 2, 1, 3, 3),
                                  ([6,3,3,3,1], 2, 3, 6, 6),
                                  ([9]*80, 8, 8, 16, 9)]:
            assert solve(sizes, B, q)[:2] == (K, D)
            report(sizes, B, q)
        print("small cases checked", exhaustive())
