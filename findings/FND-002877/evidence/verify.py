"""Exact integer checks for FND-002877. Python 3.10+, standard library only."""

from heapq import heappop, heappush
from itertools import accumulate

N = 256


def size(d):
    return 1 + 16 + (min(d, 64) + 7) // 8 + 2 + 512 + 16 * d


def validate(leaves):
    """Cover the unit interval exactly, with integer endpoints."""
    assert len(leaves) == N
    height = max(d for d, _ in leaves)
    intervals = []
    for d, i in leaves:
        assert 1 <= d <= 255 and 0 <= i < min(1 << d, 1 << 32)
        intervals.append((i << (height - d), (i + 1) << (height - d)))
    cursor = 0
    for a, b in sorted(intervals):
        assert a == cursor
        cursor = b
    assert cursor == 1 << height


def fill(n, depth=0, index=0):
    """Make a full near-balanced n-leaf subtree under the indicated node."""
    if n == 1:
        return [(depth, index)]
    return (fill(n // 2, depth + 1, 2 * index)
            + fill(n - n // 2, depth + 1, 2 * index + 1))


def optimum(m):
    # Minimum weighted depth with m unit weights and one zero if needed.
    # Huffman merging counts each weight once per edge to the root.
    weights = [0] * (m < N) + [1] * m
    depth_sum = 0
    while len(weights) > 1:
        merged = heappop(weights) + heappop(weights)
        depth_sum += merged
        heappush(weights, merged)
    # Build an actual 256-leaf witness. Keep one short position available
    # to split between a counted leaf and the subtree of all uncounted leaves.
    if m == 0:
        counted, spare = [], fill(N)
    elif m == N:
        counted, spare = fill(N), []
    else:
        h = m.bit_length() - 1
        split = m - (1 << h)
        counted = [(h, j) for j in range(split + 1, 1 << h)]
        counted += [(h + 1, j) for j in range(2 * split + 1)]
        spare = fill(N - m, h + 1, 2 * split + 1)
    validate(counted + spare)
    assert len(counted) == m
    assert sum(d for d, _ in counted) == depth_sum
    result = sum(size(d) for d, _ in counted)
    assert result == 532 * m + 16 * depth_sum
    return result


def schedule(t):
    leaves = ([(7, j) for j in range(t)]
              + [(8, j) for j in range(2 * t, N - t)]
              + [(9, j) for j in range(512 - 2 * t, 512)])
    validate(leaves)
    return [size(d) for d, _ in leaves]


def worst(costs, best):
    # after k slots, dp[g] is the greatest cost of any subset that
    # discards exactly g slots. Each step considers both decisions.
    dp = [0]
    by_g = [0] * (N + 1)
    prefix = list(accumulate(costs, initial=0))
    for k, cost in enumerate(costs, 1):
        dp = ([dp[0] + cost]
              + [max(dp[g] + cost, dp[g - 1]) for g in range(1, k)]
              + [dp[-1]])
        for g, total in enumerate(dp):
            assert total == prefix[k] - prefix[g]  # check the exchange step
            by_g[g] = max(by_g[g], total - best[k - g])
    return list(accumulate(by_g, max))  # at most r, including zero


def main():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    best = [optimum(m) for m in range(N + 1)]
    savings = [m * size(8) - b for m, b in enumerate(best)]
    assert savings[64] == max(savings) == 2032 and savings[N] == 0
    for m in range(N):
        assert savings[m] <= min(16 * (m + 63), 2032, 16 * (255 - m))
    for r in range(1, 42):
        assert savings[N - r] == 16 * (r - 1)

    # Every nondecreasing schedule using depths from {7, 8, 9}.
    scores = [worst(schedule(t), best) for t in range(N // 3 + 1)]
    print("skips   t   optimum   fixed t=60   balanced")
    for r in range(N + 1):
        t, value = 0, 2032
        if r <= 40:
            surcharge = max(0, 32 * r - 16)
            t = (2032 + 16 * r - surcharge + 16) // 34
            value = max(2032 - 16 * (t - r), 18 * t + surcharge)
            assert r < t <= 60 and 1008 <= value < 2032
        assert scores[t][r] == value == min(row[r] for row in scores)
        assert scores[0][r] == 2032
        assert (scores[60][r] < 2032 if r <= 30 else scores[60][r] > 2032)
        if r in (0, 1, 2, 4, 8, 10, 16, 20, 24, 30, 31, 32, 39, 40, 41, 42, 256):
            print(f"{r:5} {t:3} {value:9} {scores[60][r]:12} {scores[0][r]:10}")
    print(f"Checked {len(best)} benchmark trees and {len(scores)} schedules, "
          f"{(N + 1) * (N + 2) // 2} states per schedule.")


if __name__ == "__main__":
    main()
