"""Arithmetic only. Run with python3 -I check.py. No signature bytes needed."""

from collections import Counter, defaultdict
from itertools import combinations

TYPES = (1, 3, 7)
# Use None for the separate stateless case.
DEPTHS = (*range(1, 256), None)


def size(key, d):
    prefix = {1: 0, 3: 132, 7: 64 + 132}[key]
    if d is None:
        raw = 1 + 16 + 10 * 14 * 16 + 5 * (35 + 9) * 16
    else:
        raw = 1 + 16 + (min(d, 64) + 7) // 8 + 2 + 32 * 16 + d * 16
    return prefix + raw + 1


cases = [(k, d) for k in TYPES for d in DEPTHS]
at_size = defaultdict(list)
for case in cases:
    at_size[size(*case)].append(case)


def counts(table):
    lengths, depths, keys = Counter(), Counter(), Counter()
    for (k, d), n in table.items():
        lengths[size(k, d)] += n
        depths[d] += n
        keys[k] += n
    return lengths, depths, keys


def shared(lengths):
    """Make one edge per observed size with two possible cases."""
    edges = {}
    for length, choices in at_size.items():
        if len(choices) == 2 and lengths[length]:
            (a, end), (b, start) = choices
            assert (a, b, end) == (3, 7, start + 4)
            assert start not in edges
            edges[start] = length
    return edges


def chains(edges):
    for start in sorted(edges):
        if start - 4 in edges:
            continue
        path = [start]
        while path[-1] in edges:
            path.append(path[-1] + 4)
        yield path


def reconstruct(lengths, depths):
    """Reject inconsistent nonnegative integer counts."""
    if any(n < 0 or not isinstance(n, int)
           for hist in (lengths, depths) for n in hist.values()):
        raise ValueError("invalid count")
    if set(lengths) - set(at_size) or set(depths) - set(DEPTHS):
        raise ValueError("unknown size or depth")
    result, left = Counter(), Counter(depths)
    for length, choices in at_size.items():
        if len(choices) == 1:
            (k, d), = choices
            result[k, d] = lengths[length]
            left[d] -= lengths[length]
    for d, length in sorted(shared(lengths).items()):
        x = left[d]
        y = lengths[length] - x
        if min(x, y) < 0:
            raise ValueError("impossible split")
        result[7, d], result[3, d + 4] = x, y
        left[d] -= x
        left[d + 4] -= y
    if any(left.values()):
        raise ValueError("unmatched depth counts")
    return +result


def moved(a, b):
    assert sum(a.values()) == sum(b.values())
    return sum((a - b).values())


def count_plans(edges):
    """Count plans by missing cells, processing odd and even groups separately."""
    from itertools import product
    from math import comb

    starts = Counter((d + 1) // 2 for d in edges)
    assert Counter(starts.values()) == {1: 1, 2: 111}
    totals = Counter({0: 1})
    for first in (1, 2):
        states = Counter({(0, n): ways for n, ways in totals.items()})
        for group in range(first, 129, 2):
            following = Counter()
            # Each represented size has two rows. Choose the 0x07 count.
            for split in product(range(3), repeat=starts[group]):
                change = sum(x - 1 for x in split)
                lost = sum(x != 1 for x in split)
                for (prior, missing), ways in states.items():
                    if change == prior:
                        following[change, missing + lost] += ways
            states = following
        assert all(delta == 0 for delta, _ in states)
        totals = Counter({n: ways for (_, n), ways in states.items()})
    assert totals == {2*j: comb(111, j) * 2**j for j in range(112)}
    assert sum(totals.values()) == 3**111
    print("Paired depths: 3**111 tables, maximum omissions", max(totals))


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions by running without -O")
    assert len(cases) == 768 and len(at_size) == 545
    assert Counter(map(len, at_size.values())) == {1: 322, 2: 223}
    assert [size(k, None) for k in TYPES] == [5778, 5910, 5974]
    assert size(7, 1) == size(3, 5) == 745
    assert size(7, 2) == size(3, 6) == 761

    once = Counter(cases)
    lengths, depths, keys = counts(once)
    edges = shared(lengths)
    paths = list(chains(edges))
    assert Counter(len(p) - 1 for p in paths) == {1: 28, 48: 1, 49: 3}
    assert sorted(d for p in paths for d in p) == list(range(1, 256))
    assert len(edges) == 223
    count_plans(edges)
    assert reconstruct(lengths, depths) == once

    # Every interval, in both directions. The end counts change by one.
    intervals = 0
    for p in paths:
        for i, j in combinations(range(len(p)), 2):
            for source, dest in ((p[i], p[j]), (p[j], p[i])):
                changed = depths.copy()
                changed[source] -= 1
                changed[dest] += 1
                other = reconstruct(lengths, changed)
                assert counts(other)[:2] == (lengths, changed)
                assert moved(once, other) == j - i
                assert len(once - other) == j - i
                intervals += 1
    assert intervals == 9758

    # Two adjacent depth corrections. Compare all key totals as well.
    changed = depths.copy()
    for source, dest in ((58, 57), (253, 254)):
        changed[source] -= 1
        changed[dest] += 1
    other = reconstruct(lengths, changed)
    assert counts(other) == (lengths, changed, keys)
    assert moved(depths, changed) == 2 and moved(once, other) == 98
    assert Counter(other[c] for c in cases) == {0: 98, 1: 572, 2: 98}

    # Keep even the counts by (key type, pair of consecutive depths).
    def paired(table):
        groups = Counter()
        for (k, d), n in table.items():
            groups[k, None if d is None else (d - 1) // 2] += n
        return groups

    grouped = once.copy()
    pairs = 0
    for d in range(1, 255, 2):
        if d in edges and d + 1 in edges:
            grouped[3, d + 4] -= 1
            grouped[7, d] += 1
            grouped[7, d + 1] -= 1
            grouped[3, d + 5] += 1
            pairs += 1
    assert pairs == 111 and paired(grouped) == paired(once)
    sizes2, depths2, keys2 = counts(grouped)
    assert (sizes2, keys2) == (lengths, keys)
    assert Counter(grouped[c] for c in cases) == {0: 222, 1: 324, 2: 222}
    assert reconstruct(sizes2, depths2) == +grouped
    assert moved(depths, depths2) == 32
    print("Paired depths: 111 exchanges, 222 missing, 222 doubled")

    # A change across an index-width boundary cannot be reconciled here.
    bad = depths.copy()
    bad[8] -= 1
    bad[9] += 1
    try:
        reconstruct(lengths, bad)
    except ValueError:
        pass
    else:
        raise AssertionError("inconsistent totals accepted")

    # Sparse and repeated observations, including absent shared sizes.
    for scale in range(1, 32):
        sample = Counter({c: (i * i + 17 * i) % scale
                          for i, c in enumerate(cases)})
        a, b, _ = counts(sample)
        assert reconstruct(a, b) == +sample
    print("768 cases, 545 sizes, 223 shared, 32 paths")
    print(intervals, "directed intervals checked, maximum 49 changes")
    print("Two moves with fixed type counts: 98 missing, 98 doubled")


if __name__ == "__main__":
    main()
