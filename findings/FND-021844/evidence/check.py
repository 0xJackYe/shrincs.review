"""Storage for consecutive BXMSS paths. Python 3.10+, standard library."""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations


def minimum(d, k):
    return sum((k + (1 << j) - 1) >> j for j in range(d))


def peak(d, k):
    # At most one partial block at each end of an interval.
    return sum(min(1 << (d - j), 2 + ((k - 2) >> j)) for j in range(d))


def fit_count(d, k, slots):
    """Maximum number of fitting starts, for k a power of two."""
    n = 1 << d
    assert 1 <= k <= n and k.bit_count() == 1
    spare = slots - minimum(d, k)
    if spare < 0:
        return 0
    if spare >= d:
        return n - k + 1
    total = n // k
    b = 1
    while b < k:
        size = min(n, b << (spare + 1))
        if size >= k:
            total += (n // size) * ((size - k) // (2 * b))
        b *= 2
    return total


def interval(d, start, k):
    """Direct index order, using the sum of right shifts."""
    end = start + k - 1
    return d + 2 * (k - 1) + start.bit_count() - end.bit_count()


def path_mask(d, index):
    # Number nodes like a heap with root 1. Each sibling has its own bit.
    node = (1 << d) + index
    mask = 0
    while node > 1:
        mask |= 1 << (node ^ 1)
        node //= 2
    return mask


def all_costs(paths):
    costs = [[] for _ in range(len(paths) + 1)]
    for start in range(len(paths)):
        union = 0
        for end in range(start, len(paths)):
            union |= paths[end]
            costs[end - start + 1].append(union.bit_count())
    return costs


def small_trees():
    orders = 0
    for d in range(1, 9):
        n = 1 << d
        paths = [path_mask(d, i) for i in range(n)]
        natural = all_costs(paths)
        for k in range(1, n + 1):
            values = natural[k]
            assert values == [interval(d, i, k) for i in range(n - k + 1)]
            assert (min(values), max(values)) == (minimum(d, k), peak(d, k))
            if k.bit_count() == 1:
                for cap in range(min(values) - 1, max(values) + 2):
                    assert sum(x <= cap for x in values) == fit_count(d, k, cap)
            values.sort()
        if n <= 8:
            for perm in permutations(paths):
                orders += 1
                for k, values in enumerate(all_costs(perm)[1:], 1):
                    assert max(values) >= natural[k][-1]
                    if k.bit_count() == 1:
                        # Sorted costs compare the counts for every cap at once.
                        assert all(a <= b for a, b in zip(natural[k], sorted(values)))
    print("All orders through eight leaves:", orders)


def distribution(d, m):
    """Group starts by offset within a group of k and by the boundary crossed."""
    k = 1 << m
    low = minimum(d, k)
    counts = Counter({low: 1 << (d - m)})
    for p in range(1, m + 1):
        for q in range(1, d - m + 1):
            counts[low + p + q - 1] += (1 << (p - 1)) * (1 << (d - m - q))
    return counts


def all_depths():
    cases = 0
    for d in range(1, 65):
        for m in range(d + 1):
            k = 1 << m
            counts = distribution(d, m)
            assert max(counts) == peak(d, k)
            total = 0
            for slots in range(min(counts) - 1, max(counts) + 2):
                total += counts[slots]
                assert fit_count(d, k, slots) == total
            assert total == (1 << d) - k + 1
            cases += 1
    print("Depth and group size pairs:", cases)


def example():
    counts = Counter(interval(20, x, 8) for x in range(2**20 - 7))
    assert counts == distribution(20, 3)
    assert counts[50] == 4 and interval(20, 2**19 - 1, 8) == 50
    for size in (496, 512, 544, 640, 784, 800):
        fits = sum(count for cost, count in counts.items() if 16 * cost <= size)
        assert fits == fit_count(20, 8, size // 16)
        print(size, "bytes:", fits, "of", sum(counts.values()))
    print("Total bytes over starts:", 16 * sum(v * c for v, c in counts.items()))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, nargs=3, metavar=("DEPTH", "PATHS", "BYTES"))
    args = parser.parse_args()
    if args.count is None:
        small_trees()
        all_depths()
        example()
        return
    d, k, size = args.count
    if not (1 <= d <= 64 and 1 <= k <= 1 << d and k.bit_count() == 1 and size >= 0):
        parser.error("depth 1..64, a power of two up to the leaf count, nonnegative bytes")
    print("Best and worst in index order (bytes):", 16 * minimum(d, k), 16 * peak(d, k))
    print("Fitting starts:", fit_count(d, k, size // 16), "of", (1 << d) - k + 1)


if __name__ == "__main__":
    main()
