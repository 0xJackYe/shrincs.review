"""Path storage on ordered binary trees. Python 3.9+, no packages or hashing."""

from collections import defaultdict
from functools import lru_cache
from random import Random


@lru_cache(None)
def trees(n):
    """All full ordered trees as tuples of root-to-leaf bit strings."""
    if n == 1:
        return (("",),)
    return tuple(tuple("0" + s for s in left) + tuple("1" + s for s in right)
                 for a in range(1, n) for left in trees(a) for right in trees(n - a))


def opposite(s):
    return s[:-1] + ("0" if s[-1] == "1" else "1")


def describe(paths):
    # Each non-root position gets a distinct bit. A set of labels is an integer.
    visits = defaultdict(list)
    for i, leaf in enumerate(paths):
        for d in range(len(leaf) + 1):
            visits[leaf[:d]].append(i)
    assert len(visits) == 2 * len(paths) - 1
    bit = {s: 1 << j for j, s in enumerate(sorted(set(visits) - {""}))}
    need, gain = [], []
    for leaf in paths:
        branch = [leaf[:d] for d in range(1, len(leaf) + 1)]
        need.append(sum(bit[opposite(s)] for s in branch))
        gain.append(sum(bit[s] for s in branch))

    # Visit order, which can differ from left-to-right order.
    splits = {}
    for parent in set(visits) - set(paths):
        a, b = sorted((parent + "0", parent + "1"), key=lambda s: visits[s][0])
        t = visits[b][0]
        end = visits[b][-1] + 1
        assert visits[a] == list(range(visits[a][0], t))
        assert visits[b] == list(range(t, end))
        splits[t] = (len(visits[a]), end, a, b)
    assert sorted(splits) == list(range(1, len(paths)))
    return bit, need, gain, splits


def required(need, gain, gap):
    """Work backwards from all possible next requests, without using tree splits."""
    n = len(need)
    req = [0] * (n + 1)
    for p in reversed(range(n)):
        for i in range(p, min(n, p + gap + 1)):
            req[p] |= need[i] | (req[i + 1] & ~gain[i])
    return req


def layout(bit, splits, gap):
    """Register every interval [start, stop) of a slot's life and check collisions."""
    n = len(splits) + 1
    change = [0] * (n + 1)
    free_at = [0] * (n - 1)

    def store(slot, name, start, stop):
        assert 0 <= free_at[slot] <= start < stop <= n
        free_at[slot] = stop
        change[start] ^= bit[name]
        change[stop] ^= bit[name]

    for t, (_, _, _, b) in splits.items():
        store(t - 1, b, 0, t)
    for t, (size, end, a, _) in splits.items():
        if size <= gap:
            free_at.append(0)
            store(len(free_at) - 1, a, 0, end)
        else:
            store(t - gap - 1, a, t - gap, end)
    live = []
    row = 0
    for delta in change:
        row ^= delta
        live.append(row)
    assert row == 0
    return live, len(free_at)


def histories(need, gain):
    """Directly try every nonempty sequence of successful writes on a small tree."""
    n = len(need)
    bucket = [0] * n
    for pattern in range(1, 1 << n):
        seen = p = gaps = initial = 0
        for i in range(n):
            if (pattern >> i) & 1:
                gaps = max(gaps, i - p)
                initial |= need[i] & ~seen
                seen |= gain[i]
                p = i + 1
        bucket[gaps] |= initial
    for g in range(1, n):
        bucket[g] |= bucket[g - 1]
    return bucket

def coding(paths, splits, values):
    """Test independent synthetic labels. No tree label is derived by hashing."""
    table = {a[:-1]: values[a] ^ values[b] for _, _, a, b in splits.values()}
    # A request at any leaf uses the same fixed table. Model a recovery step
    # by supplying the parent value only after checking the required sibling.
    for name in reversed(paths):
        while name:
            parent = name[:-1]
            assert values[name] ^ table[parent] == values[opposite(name)]
            name = parent

    # Decode *all* other child labels with just the earlier labels and table.
    known = {a: values[a] for _, _, a, _ in splits.values()}
    for name in paths:
        while name:
            parent = name[:-1]
            sibling = opposite(name)
            decoded = known[name] ^ table[parent]
            assert known.setdefault(sibling, decoded) == decoded
            name = parent
    assert known == values


def check(paths, small):
    n = len(paths)
    bit, need, gain, splits = describe(paths)
    direct = histories(need, gain) if small else None
    sizes = []
    for gap in range(n):
        live, slots = layout(bit, splits, gap)
        assert live == required(need, gain, gap)
        if small:
            assert live[0] == direct[gap]
        assert bin(live[0]).count("1") == slots
        sizes.append(slots)
    rng = Random(n)
    coding(paths, splits, {s: rng.getrandbits(128) for s in bit})
    if n <= 5:
        for x in range(1 << len(bit)):
            coding(paths, splits, {s: int(bool(b & x)) for s, b in bit.items()})
    return sizes


def main():
    shapes = sequences = labels = 0
    for n in range(2, 9):
        for paths in trees(n):
            check(paths, True)
            shapes += 1
            sequences += (1 << n) - 1
            if n <= 5:
                labels += 1 << (2 * n - 2)
    print("Small trees, update sequences, one-bit label assignments:",
          shapes, sequences, labels)
    # Binary strings encode leaf index with leading zeros up to the path depth.
    ux = tuple("0" * i + "1" for i in range(255)) + ("0" * 255,)
    bx = tuple(format(i, "08b") for i in range(256))
    u = check(ux, False)
    b = check(bx, False)
    assert u == [255] + [510] * 255
    assert b == [255 + sum(128 >> j for j in range(8) if 1 << j <= g)
                 for g in range(256)]
    print("Missed writes, UXMSS bytes, BXMSS bytes")
    for g in range(256):
        if not g or (u[g], b[g]) != (u[g - 1], b[g - 1]):
            print(g, 16 * u[g], 16 * b[g])


if __name__ == "__main__":
    main()
