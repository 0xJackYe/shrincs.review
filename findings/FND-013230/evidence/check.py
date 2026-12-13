"""Integer checks for pauses in R1 fors_sign. Python 3.10+, no hash inputs."""

from bisect import bisect_right
from collections import Counter

A, K = 13, 10
N = 1 << A


def verify_partitions():
    # The ten choices are independent, so check every choice in each tree.
    for x in range(K * N):
        base = x - x % N
        spans = [(x, x + 1)]
        for j in range(A):
            p = (x >> j) ^ 1
            assert p < K * (N >> j)
            spans.append((p << j, (p + 1) << j))
        end = base
        for left, right in sorted(spans):
            assert left == end
            end = right
        assert end == base + N


def bound(h, slots):
    if slots == 0:
        return 3 * (1 << h) - 1
    if slots > h:
        return 2
    return 3 * (1 << (h - slots))


def possible(h, slots, limit):
    """Try all legal evaluation orders on a small complete tree.

    Bits in done name computed positions in heap order, root 1. For the
    same set of computed positions it suffices to keep the smallest cost
    since a pause. An extra pause, when permitted, can only help here.
    """
    leaves = 1 << h
    states = {0: 0}
    leaf_mask = ((1 << leaves) - 1) << leaves
    for _ in range(2 * leaves - 1):
        more = {}
        for done, cost in states.items():
            nlive = 2 * (done & leaf_mask).bit_count() - done.bit_count()
            for v in range(1, 2 * leaves):
                if done & (1 << v):
                    continue
                leaf = v >= leaves
                if not leaf and (done >> (2 * v)) & 3 != 3:
                    continue
                since = cost + (2 if leaf else 1)
                if since > limit:
                    continue
                if nlive + (1 if leaf else -1) <= slots:
                    since = 0
                new = done | (1 << v)
                more[new] = min(since, more.get(new, since))
        states = more
    return bool(states)


def jobs(reordered):
    # -1 is the selected preimage, 0..12 are sibling heights.
    if not reordered:
        return [(i, j) for i in range(K) for j in range(-1, A)]
    first = list(range(12, 4, -1)) + [-1, 1]
    return [(i, j) for group in (first, [4, 3, 2, 0])
            for i in range(K) for j in group]


def trace(order):
    """Check symbolic positions in both orders, recording every possible stop."""
    choices = (0, 1, 2, 123, 4095, 4096, 5461, 7000, 8190, 8191)
    output = {}
    seen = set()
    live = []
    steps = [(0, 0)]

    def record(cost):
        steps.append((steps[-1][0] + cost, len(live)))

    def visit(h, p, root):
        if h:
            visit(h - 1, 2 * p, False)
            visit(h - 1, 2 * p + 1, False)
            assert live.pop() == (h - 1, 2 * p + 1)
            assert live.pop() == (h - 1, 2 * p)
        assert 0 <= p < K * (N >> h) and (h, p) not in seen
        seen.add((h, p))
        if not root:
            live.append((h, p))
        record(1 if h else 2)

    for i, j in order:
        x = i * N + choices[i]
        offset = 16 * (i * (A + 1) + j + 1)
        assert offset not in output
        if j == -1:
            output[offset] = ("preimage", x)
            record(1)
        else:
            p = (x >> j) ^ 1
            visit(j, p, True)
            output[offset] = (j, p)
        assert not live

    assert sorted(output) == list(range(0, 2240, 16))
    assert len(seen) == 81_910 + 81_780
    assert {p for h, p in seen if h == 0} == set(range(K * N)) - {
        i * N + x for i, x in enumerate(choices)
    }
    assert len(steps) == 163_701 and steps[-1] == (245_610, 0)
    return steps, output


def intervals(steps, slots, limit):
    # Furthest permissible stop each time in this fixed order.
    stops = [t for t, live in steps if live <= slots]
    histogram = Counter()
    t = 0
    while t < stops[-1]:
        nxt = stops[bisect_right(stops, t + limit) - 1]
        assert t < nxt <= t + limit
        histogram[nxt - t] += 1
        t = nxt
    assert sum(length * n for length, n in histogram.items()) == 245_610
    return histogram


def main():
    if not __debug__:
        raise SystemExit("Run without -O so the checks are active.")
    verify_partitions()
    for h in range(4):
        for m in range(h + 2):
            cap = bound(h, m)
            assert possible(h, m, cap)
            assert not possible(h, m, cap - 1)

    normal, fields = trace(jobs(False))
    changed, other = trace(jobs(True))
    assert fields == other
    for m in range(14):
        cap = bound(12, m)
        for steps in (normal, changed):
            stops = [t for t, live in steps if live <= m]
            assert max(y - x for x, y in zip(stops, stops[1:])) == cap
        print(m, "hashes retained, smallest possible cap", cap)

    a = intervals(normal, 7, 96)
    b = intervals(changed, 7, 96)
    assert a == {96: 2404, 95: 156, 6: 1}
    assert b == {96: 2530, 95: 28, 70: 1}
    assert sum(b.values()) == (245_610 + 95) // 96
    print("In order", sum(a.values()), dict(a))
    print("Reordered", sum(b.values()), dict(b))


if __name__ == "__main__":
    main()
