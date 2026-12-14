"""BXMSS path coverage. Integer calculations only. Run with Python 3.10+."""

from functools import cache
from itertools import product


@cache
def merge(left, right):
    """Independent search. Each state is (slots, cost as sibling, peak path)."""
    candidates = set()
    for (a, x, u), (b, y, v) in product(left, right):
        # A peak of -1 means no path inside this subtree is required.
        peak = max(u + y if u >= 0 else -1, v + x if v >= 0 else -1)
        candidates.add((a + b, x + y, peak))
        candidates.add((a + b + 1, 0, peak))
    keep = []
    for slots, outside, peak in sorted(candidates):
        if not any(x <= outside and u <= peak for _, x, u in keep):
            keep.append((slots, outside, peak))
    return tuple(keep)


def profiles(n):
    """One entry per subset. Bit i marks a request for leaf i."""
    items = [((0, 1, -1), (1, 0, -1)), ((0, 1, 0), (1, 0, 0))]
    width = 1
    while width < n:
        items = [merge(a, b) for b in items for a in items]
        width *= 2
    return items


def placement(blocks, required):
    """Make the cut, using block numbers both for input and for intervals."""
    assert required and all(0 <= i < blocks for i in required)

    def split(lo, hi):
        if hi - lo == 1 or not any(lo <= i < hi for i in required):
            if len(required) > 1 or lo not in required:
                yield lo, hi
            return
        mid = (lo + hi) // 2
        yield from split(lo, mid)
        yield from split(mid, hi)

    return list(split(0, blocks))


def fewest(blocks, m):
    if m == 1:
        return blocks.bit_length() - 1
    return m + (blocks - m).bit_count()


def most(blocks, m):
    levels = blocks.bit_length() - 1
    if m == 1:
        return levels
    return 1 + sum(min(1 << i, m) for i in range(levels))


def search(states, budget):
    return min(k for k, outside, peak in states if peak <= budget)


def check_small():
    tested = 0
    for n in (4, 8, 16):
        choices = profiles(n)
        size = 2
        while size < n:
            blocks = n // size
            best = [n + 1] * (n + 1)
            worst = [0] * (n + 1)
            for mask, options in enumerate(choices):
                if not mask:
                    continue
                required = {i // size for i in range(n) if mask >> i & 1}
                predicted = len(placement(blocks, required))
                count = mask.bit_count()
                best[count] = min(best[count], predicted)
                worst[count] = max(worst[count], predicted)
                for budget in range(size - 1, 3 * size // 2 - 1):
                    actual = search(options, budget)
                    assert predicted == actual, (n, mask, budget, predicted, actual)
                    tested += 1
            for count in range(1, n + 1):
                assert best[count] == fewest(blocks, (count + size - 1) // size)
                assert worst[count] == most(blocks, min(count, blocks))
            if blocks == 2:
                # The first excluded limit permits one saved half-block.
                pair = (1 << (size // 2)) | (1 << size)
                assert search(choices[pair], 3 * size // 2 - 1) == 1
                assert search(choices[pair], 3 * size // 2 - 2) == 2
            size *= 2
    return tested


def path_cost(depth, block_height, kept, target):
    """Count work for any target in one marked block, identified by number."""
    width = 1 << (depth - block_height)
    size = 1 << block_height
    # Nothing inside the target block is cached below its root.
    total = 521 * (size - 1) + size - 1 - block_height

    def supply(lo, hi):
        if (lo, hi) in kept:
            return 0
        if hi - lo == 1:
            return 521 * size + size - 1
        mid = (lo + hi) // 2
        return supply(lo, mid) + supply(mid, hi) + 1

    lo, hi = 0, width
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if target < mid:
            total += supply(mid, hi)
            hi = mid
        else:
            total += supply(lo, mid)
            lo = mid
    return total


def example():
    depth, height = 26, 18
    blocks, size = 1 << (depth - height), 1 << height
    budget = 200_000_000
    max_good = 522 * (size - 1) + blocks - 1 - depth
    min_bad = 521 * (3 * size // 2 - 1)
    assert max_good <= budget < min_bad
    print("upper cost of construction, lower cost if too few slots", max_good, min_bad)
    print("percent, blocks touched, slots, bytes, peak on required paths")
    for percent in (50, 75, 90, 95, 99, 100):
        m = (percent * blocks + 99) // 100
        required = set(range(m))
        saved = set(placement(blocks, required))
        assert len(saved) == fewest(blocks, m)
        peak = max(path_cost(depth, height, saved, t) for t in required)
        assert peak == 522 * (size - 1) + len(saved) - 1 - depth
        print(percent, m, len(saved), 16 * len(saved), peak)
    assert max(m for m in range(1, blocks + 1) if fewest(blocks, m) <= 197) == 192
    for m in range(1, blocks + 1):
        packed = set(range(m))
        spread = {i * blocks // m for i in range(m)}
        assert len(placement(blocks, packed)) == fewest(blocks, m)
        assert len(placement(blocks, spread)) == most(blocks, m)
    assert len(placement(blocks, {0})) == 8
    boundary = set(placement(blocks, {0, 1}))
    assert len(boundary) == 9
    assert all(path_cost(depth, height, boundary, t) <= budget for t in (0, 1))
    print("bytes for 256 targets, packed and spread", 16 * fewest(blocks, 1), 16 * most(blocks, 256))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the assertions execute.")
    print("target sets and limits checked", check_small())
    example()
