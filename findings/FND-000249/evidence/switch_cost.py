"""SHRINCS R1 cumulative signature sizes. Python 3, standard library only.

No keys, signatures or network operations. Run with --csv for all switch points.
Depth is distance from the root. A position is (depth, index).
"""
import csv
from itertools import accumulate
import sys

N = 256
SL = 5777


def size(d):
    return 1 + 16 + 2 + 32 * 16 + 16 * d + (min(d, 64) + 7) // 8


def check_tree(order):
    # Verify that leaves tile the binary interval exactly, with no overlaps.
    assert len(order) == N
    end = 0
    for d, index in sorted(order, key=lambda t: t[1] << (255 - t[0])):
        assert 1 <= d <= 255 and 0 <= index < min(1 << d, 1 << 32)
        width = 1 << (255 - d)
        assert index * width == end
        end += width
    assert end == 1 << 255


def comb(count, depth):
    # All-left root. The final two leaves are at equal depth.
    return [(depth + i, 1) for i in range(1, count)] + [(depth + count - 1, 0)]


def hindsight(n):
    # Leave a single all-left subtree for counters n through 255.
    if n in (0, N):
        return [(8, i) for i in range(N)]
    h = n.bit_length() - 1
    split = 2 * (1 << h) - n
    shallow = [(h, i) for i in range(1, split)]
    deep = [(h + 1, i) for i in range(2 * split, 1 << (h + 1))]
    return shallow + deep + [(h + 1, 1)] + comb(N - n, h + 1)


def layout(k):
    # Collapse k pairs at level 8. Split k other level-8 positions.
    return ([(7, i) for i in range(k)] +
            [(8, i) for i in range(2 * k, N - k)] +
            [(9, i) for i in range(2 * (N - k), 2 * N)])


def totals(order):
    check_tree(order)
    prefix = [0] + list(accumulate(size(d) for d, _ in order))
    return [p + SL * (N - n) for n, p in enumerate(prefix)]


def min_depth_sums():
    # Independent recurrence for minimum external path length. The second
    # column allows one extra, zero-weight leaf representing unused capacity.
    full, spare = [0, 0], [0]
    for n in range(1, N + 1):
        if n > 1:
            full.append(n + min(full[i] + full[n-i] for i in range(1, n)))
        spare.append(n + min(full[i] + spare[n-i] for i in range(1, n+1)))
    return spare[:N] + [full[N]]


def main():
    baseline = []
    for n, minimum in enumerate(min_depth_sums()):
        tree = hindsight(n)
        assert sum(d for d, _ in tree[:n]) == minimum
        total = totals(tree)[n]
        assert total == 532 * n + 16 * minimum + SL * (N - n)
        if 0 < n < N:
            h = n.bit_length() - 1
            assert minimum == h * n + 2 * (n - (1 << h)) + 1
        baseline.append(total)

    # The lower bound for arbitrary layouts uses one inequality per depth.
    for d in range(1, 256):
        if d < 8:
            assert (1 << (8 - d)) - 1 >= 8 - d
        elif d > 8:
            scale = 1 << (d - 8)
            assert (size(d) - 660) * scale >= 34 * (scale - 1)
    assert min(max(2032 - 16*t, 18*t) for t in range(7*N + 1)) == 1080

    def gaps(costs):
        return [x - y for x, y in zip(costs, baseline)]

    b, u, fixed = totals(layout(0)), totals(comb(N, 0)), totals(layout(60))
    assert b[64] - baseline[64] == 2032
    assert max(gaps(b)) == 2032 and max(gaps(u)) == 495120
    assert max(gaps(fixed)[:-1]) == 1072 and gaps(fixed)[N] == 1080
    assert all(u[n] < b[n] for n in range(1, 15))
    assert all(b[n] < u[n] for n in range(15, N + 1))
    assert min((max(gaps(totals(layout(k)))), k) for k in range(N//3 + 1)) == (1080, 60)
    if sys.argv[1:] == ["--csv"]:
        out = csv.writer(sys.stdout)
        out.writerow(["stateful", "stateless", "best_with_hindsight_bytes", "fixed_bytes",
                      "B8_bytes", "U255_bytes", "fixed_excess", "B8_excess", "U255_excess"])
        for n in range(N + 1):
            out.writerow([n, N-n, baseline[n], fixed[n], b[n], u[n],
                          fixed[n]-baseline[n], b[n]-baseline[n], u[n]-baseline[n]])
    else:
        print("All 257 hindsight witnesses and all 255 depth inequalities passed.")
        for label, vals in (("B8", b), ("U255", u), ("60/76/120", fixed)):
            gap = gaps(vals)
            print(label, "maximum excess", max(gap), "first attained at", gap.index(max(gap)))


if __name__ == "__main__":
    main()
