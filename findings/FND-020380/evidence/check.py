"""Count FXMSS signature sizes and bytes for 256 leaves. Python 3.10+."""

import sys
from collections import Counter
from functools import lru_cache
from itertools import accumulate, product
from math import comb

N = 256


def size(d):
    return 531 + 16 * d + (min(d, 64) + 7) // 8


@lru_cache(None)
def capacity(r, gaps):
    """Stop here, or make the complete expansion to the next permitted depth."""
    if not gaps or gaps[0] >= r:
        return 1
    g = gaps[0]
    return sum(comb(g, j) * capacity(r - j, gaps[1:]) for j in range(g + 1))


def cheapest(slots, depths):
    """Return a minimum byte total and its leaf positions, or None if infeasible."""
    @lru_cache(None)
    def costs(d, r):
        # Map leaf count to (minimum cost, left leaf count). Zero denotes a leaf.
        row = {1: (size(d), 0)} if d in depths else {}
        if r > 1 and d < depths[-1]:
            left, right = costs(d + 1, r), costs(d + 1, r - 1)
            for i, (a, _) in left.items():
                for j, (b, _) in right.items():
                    n = i + j
                    if n <= N and (n not in row or a + b < row[n][0]):
                        row[n] = (a + b, i)
        return row

    def positions(d, index, r, n):
        i = costs(d, r)[n][1]
        if i == 0:
            yield d, index
        else:
            yield from positions(d + 1, 2 * index, r, i)
            yield from positions(d + 1, 2 * index + 1, r - 1, n - i)

    if N not in costs(0, slots):
        return None
    return costs(0, slots)[N][0], set(positions(0, 0, slots, N))


def unrestricted(slots):
    # Split the shallowest positions with at most slots-2 right turns.
    queue = [(0, 0)]
    leaves = set()
    for d, i in queue:
        if len(queue) < 2 * N - 1 and i.bit_count() <= slots - 2:
            queue.extend([(d + 1, 2 * i), (d + 1, 2 * i + 1)])
        else:
            leaves.add((d, i))
    return leaves


def replay(leaves, slots):
    """Compute each node once, left subtree first. Track whole live values."""
    assert len(leaves) == N
    seen = set()
    live = set()
    lengths = []
    peak = 0

    def visit(d, i):
        nonlocal peak
        assert d <= 255 and i < 2 ** min(32, d)
        assert (d, i) not in seen
        seen.add((d, i))
        if (d, i) in leaves:
            assert d > 0
            index_bytes = sum(d > threshold for threshold in range(0, 64, 8))
            lengths.append(1 + 16 + index_bytes + 2 + 32 * 16 + 16 * d)
        else:
            visit(d + 1, 2 * i)
            visit(d + 1, 2 * i + 1)
            live.remove((d + 1, 2 * i))
            live.remove((d + 1, 2 * i + 1))
        live.add((d, i))
        peak = max(peak, len(live))

    visit(0, 0)
    assert live == {(0, 0)} and peak <= slots and len(seen) == 2 * N - 1
    assert len(lengths) == N and leaves <= seen
    return len(set(lengths)), max(lengths), sum(lengths)


def solve(slots, cap, depth_limit=255):
    # Include all shorter lists. A list can have unused permitted depths.
    largest = 0
    best = None
    shortest = 256
    for k in range(1, cap + 1):
        for gaps in product(range(1, slots), repeat=k):
            if sum(gaps) > depth_limit:
                continue
            upper = capacity(slots, gaps)
            largest = max(largest, upper)
            if upper < N:
                continue
            depths = tuple(accumulate(gaps))
            assert depths[-1] <= 32
            result = cheapest(slots, depths)
            if result is None:
                continue
            shortest = min(shortest, depths[-1])
            cost, leaves = result
            longest = max(d for d, _ in leaves)
            if best is None or (cost, longest) < best[:2]:
                best = (cost, longest, leaves)

    if best is None:
        return largest, None
    cost, longest, leaves = best
    assert longest == shortest
    count, maximum, total = replay(leaves, slots)
    assert count <= cap and maximum == size(shortest) and total == cost
    return largest, leaves


# Each entry gives (distinct lengths, maximum bytes, total bytes). The final
# entry per slot count is also optimal when all signature lengths are allowed.
TABLE = {
    2: [(255, 4619, 664080)],
    3: [(22, 902, 202092)],
    4: [(9, 725, 178676), (10, 725, 176936)],
    5: [(5, 693, 173044), (6, 677, 171226)],
    6: [(3, 677, 172000), (4, 677, 170280), (5, 677, 169770)],
    7: [(3, 677, 169450), (4, 677, 169138)],
    8: [(3, 677, 168978)],
    9: [(1, 660, 168960)],
}


def main(show):
    # Two slots force a single branch. With three, the first gap adds
    # at most three leaves and gap i >= 2 adds at most i+1.
    assert capacity(2, (1,) * 254) == 255 < N
    assert 1 + 3 + sum(i + 1 for i in range(2, 22)) == 254 < N
    assert capacity(3, (2,) + (1,) * 20) == 254
    assert solve(5, 5, depth_limit=9) == (236, None)
    assert capacity(5, (4, 2, 1, 1, 1)) == 236
    assert capacity(5, (4, 1, 1, 1, 1, 1)) == N
    limits = {4: 226, 5: 240, 6: 144, 7: 394, 8: 1088}
    print("slots  sizes  maximum  total")
    for m, rows in TABLE.items():
        if m in limits:
            upper, witness = solve(m, rows[0][0] - 1)
            assert upper == limits[m] and witness is None
        for expected in rows:
            if expected == rows[-1]:
                leaves = unrestricted(m)
            else:
                _, leaves = solve(m, expected[0])
            assert replay(leaves, m) == expected
            print(f"{m:5} {expected[0]:6} {expected[1]:8} {expected[2]:6}")
            if m == show:
                print("  leaves by depth:", dict(sorted(Counter(d for d, _ in leaves).items())))


if __name__ == "__main__":
    args = sys.argv[1:]
    if not __debug__ or len(args) > 1 or (args and args[0] not in map(str, TABLE)):
        sys.exit("Run python3 -I check.py [slots from 2 to 9] without -O")
    main(int(args[0]) if args else None)
