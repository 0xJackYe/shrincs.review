"""Check the leaf depth counts with integer arithmetic and explicit positions."""

from itertools import accumulate


REQUIRED = (1, 2, 4, 8, 16, 32, 64, 128)


def levels(limit):
    """Minimum leaf count by number of depths, without the gap formula.

    At each depth keep (number of internal nodes, occupied depths) and
    minimize leaves already stopped. Allow all widths for this lower bound.
    """
    best = {(1, 0): 0}
    last = REQUIRED[-1]
    for depth in range(1, last):
        new = {}
        for (parents, count), stopped in best.items():
            children = 2 * parents
            most = children - 1 if depth in REQUIRED else children
            for active in range(1, most + 1):
                done = stopped + children - active
                # Every continuing node will need at least two leaves.
                if done + 2 * active > limit:
                    break
                key = (active, count + (active < children))
                if done < new.get(key, limit + 1):
                    new[key] = done
        best = new
    # All children at the last depth must be leaves.
    result = {}
    for (parents, count), stopped in best.items():
        total = stopped + 2 * parents
        result[count + 1] = min(result.get(count + 1, limit + 1), total)
    return result


def minimum(depths):
    return 1 + sum(2**(b - a) - 1 for a, b in zip((0,) + depths, depths))


def explicit(gaps):
    """Expand actual positions. Stop all but the first node at a listed depth."""
    depths = tuple(accumulate(gaps))
    assert set(REQUIRED) <= set(depths) and depths[-1] == 128
    positions = {0}
    leaves = set()
    for d in range(1, 129):
        positions = {c for x in positions for c in (2 * x, 2 * x + 1)}
        assert max(positions) < 8
        if d in depths:
            keep = {0} if d < 128 else set()
            leaves.update((d, x) for x in positions - keep)
            positions = keep
    assert {d for d, _ in leaves} == set(depths)
    assert sum(2**(128 - d) for d, _ in leaves) == 2**128
    assert len(leaves) == minimum(depths)
    assert len({531 + (min(d, 64) + 7) // 8 + 16 * d for d, _ in leaves}) == len(gaps)
    return len(leaves), len(depths), max(i for d, i in leaves)


def small_trees(height, width):
    """Minimum size for each exact set of leaf depths, at actual positions."""
    def subtree(d, x):
        best = {frozenset([d]): 1}
        if d < height and 2 * x + 1 < 2**width:
            left = subtree(d + 1, 2 * x)
            right = subtree(d + 1, 2 * x + 1)
            for a, first in left.items():
                for b, second in right.items():
                    key = a | b
                    best[key] = min(best.get(key, 2**height), first + second)
        return best

    actual = subtree(0, 0)
    del actual[frozenset([0])]
    for mask in range(1, 2**height):
        seq = tuple(i + 1 for i in range(height) if mask >> i & 1)
        fits = max(b - a for a, b in zip((0,) + seq, seq)) <= width
        expected = minimum(seq) if fits else None
        assert actual.get(frozenset(seq)) == expected
    return 2**height - 1


def main():
    count = sum(small_trees(8, w) for w in range(1, 6))
    print("depth sets and widths checked:", count)
    excess = minimum(REQUIRED) - 2**64
    assert excess == 4_295_033_105
    print("excess over the leaf limit:", excess)
    feasible = []
    for extra in range(1, 128):
        if extra in REQUIRED:
            continue
        seq = tuple(sorted(REQUIRED + (extra,)))
        if max(b - a for a, b in zip((0,) + seq, seq)) <= 32:
            feasible.append((extra, minimum(seq)))
    assert feasible == [(96, 12_884_967_696)]
    print("one extra depth and minimum leaves:", feasible)

    best = levels(257)
    assert min(best) == 52 and best[52] == 257 and best[53] == 252
    print("fewest leaves for 52 and 53 depths:", best[52], best[53])

    # The last two groups span depths 32 to 64 and 64 to 128.
    tail = [2] + [3] * 10 + [2] * 11 + [3] * 14
    gaps = [1, 1, 2] + [1, 3] + [1, 3, 2, 2] + [2] * 8 + tail
    assert explicit(gaps) == (256, 53, 7)
    assert explicit([1, 1, 2] + [2] * 14 + tail) == (252, 53, 7)
    assert explicit([1, 1, 2] + [2] * 11 + [3, 3] + tail) == (257, 52, 7)
    print("leaves, depth count, greatest index:", explicit(gaps))


if __name__ == "__main__":
    main()
