"""Classify additions from the missing pairs alone. Python 3.10+, no input files."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product

VALUES = range(16)
CHOICES = set(product(VALUES, repeat=2))
DIGEST = "38b8b4cecb86bfdfa1b9f74be66fdb49d626fc1e6e603786ac6036a16a690e2e"


def multiply(x, y):
    p = 0
    for bit in range(4):
        if (y >> bit) & 1:
            p ^= x << bit
    for degree in (6, 5, 4):
        if (p >> degree) & 1:
            p ^= 0b10011 << (degree - 4)
    return p


def initial(a, k):
    left = tuple(k ^ multiply(a, t) for t in VALUES)
    return left + tuple(x ^ multiply(a, a) ^ 15 for x in left)


def equations(first):
    """Infer a parity test for every gap directly from the first 256 rows."""
    masks = {}
    for i, j in product(VALUES, repeat=2):
        missing = CHOICES - {(r[i], r[16 + j]) for r in first}
        if i == j:
            assert not missing
            continue
        assert len(missing) == 128
        assert Counter(x for x, y in missing) == dict.fromkeys(VALUES, 8)
        differences = {x ^ y ^ 15 for x, y in missing}
        assert len(differences) == 8
        mask, = (m for m in range(1, 16)
                 if all((m & v).bit_count() % 2 for v in differences))
        assert masks.setdefault(i ^ j, mask) == mask
        bits = (mask << (4 * i)) | (mask << (64 + 4 * j))
        yield bits, 1 ^ (mask.bit_count() % 2)
    print("Masks by offset XOR", [masks[d] for d in range(1, 16)])


def candidates(first):
    pivots = {}
    for bits, rhs in equations(first):
        while bits:
            p = bits.bit_length() - 1
            if p not in pivots:
                pivots[p] = bits, rhs
                break
            known, value = pivots[p]
            bits ^= known
            rhs ^= value
        else:
            assert rhs == 0
    assert set(pivots) == set(range(11, 128))
    for word in range(1 << 11):
        for p in range(11, 128):
            bits, rhs = pivots[p]
            word |= (rhs ^ ((bits & word).bit_count() % 2)) << p
        yield tuple((word >> (4 * i)) & 15 for i in range(32))


def partners(rows, i):
    """Same left value, different at every right position except possibly i."""
    buckets = defaultdict(list)
    for r in rows:
        buckets[r[i]].append(r)
    right = [16 + j for j in VALUES if j != i]
    for r in rows:
        yield r, {s for s in buckets[r[i]] if all(r[j] != s[j] for j in right)}


def components(neighbors):
    unseen = set(neighbors)
    while unseen:
        todo = [unseen.pop()]
        group = set()
        while todo:
            r = todo.pop()
            group.add(r)
            todo.extend(unseen & neighbors[r])
            unseen.difference_update(neighbors[r])
        yield group


def classify(rows):
    # Every row needs seven partners at each offset. When only seven exist,
    # choosing any row forces its entire connected component.
    neighbors = {r: set() for r in rows}
    for i, size in enumerate((8, 64, 128)):
        for r, others in partners(rows, i):
            assert len(others) == 7
            neighbors[r].update(others)
        groups = list(components(neighbors))
        assert Counter(map(len, groups)) == {size: 2048 // size}
    return groups


def packed(r):
    return bytes(16 * hi + lo for hi, lo in zip(r[::2], r[1::2]))


def decode(r):
    k, v = r[:2]
    c = k ^ v
    left = tuple(k ^ multiply(c, multiply(t, t)) for t in VALUES)
    return c >= 8 and r == left + tuple(15 - x for x in left)


def substitutions(first, extra):
    # Every pair of changed positions touches at least 29 incomplete pairs.
    edges = [{i, 16 + j} for i, j in product(VALUES, repeat=2) if i != j]
    losses = Counter(sum(bool(edge & {i, j}) for edge in edges)
                     for i, j in combinations(range(32), 2))
    assert losses == {29: 240, 30: 256}
    for swaps, expected in [([(2, 19)], 29), ([(2, 3), (18, 19)], 58)]:
        changed = list(extra[0])
        for i, j in swaps:
            changed[i], changed[j] = changed[j], changed[i]
        replacement = tuple(changed)
        assert replacement[:2] == extra[0][:2] and not decode(replacement)
        other = first + [replacement] + extra[1:]
        assert len(set(other)) == 384 and sum(changed) == 240
        if expected == 58:
            assert all(changed[t] + changed[16 + t] == 15 for t in VALUES)
            assert all(changed[t] ^ changed[t + 1] == 8 for t in range(0, 32, 2))
        assert all(len({packed(r)[j] for r in other}) == 256 for j in VALUES)
        gaps = sum(256 - len({(r[i], r[j]) for r in other})
                   for i, j in combinations(range(32), 2))
        assert gaps == expected
        print("Replacement and missing choices", packed(replacement).hex(), gaps)


def main():
    first = [initial(a, k) for a, k in product(VALUES, repeat=2)]
    assert len(set(first)) == 256 and all(sum(r) == 240 for r in first)
    rows = set(candidates(first))
    passing = {r for r in rows if sum(r) == 240}
    assert (len(rows), len(passing)) == (2048, 1536)
    groups = classify(rows)
    counts = Counter(len(g & passing) for g in groups)
    assert counts == {64: 1, 80: 4, 96: 6, 112: 4, 128: 1}
    print("Passing rows per group", sorted(counts.items()))
    for g in groups:
        whole = first + list(g)
        for i, j in combinations(range(32), 2):
            assert {(r[i], r[j]) for r in whole} == CHOICES
    solution, = (g for g in groups if g <= passing)

    # With the sum check first, counting partners at offset zero alone suffices.
    local = {r: len(others) for r, others in partners(passing, 0)}
    assert Counter(local.values()) == {3: 64, 4: 320, 5: 576, 6: 448, 7: 128}
    assert {r for r in passing if local[r] >= 7} == solution
    print("Available partners at offset zero", sorted(Counter(local.values()).items()))

    # Decode the published selector order only after solving for the rows.
    extra = sorted(solution, key=lambda r: (r[0] ^ r[1], r[0]))
    for r, (c, k) in zip(extra, product(range(8, 16), VALUES), strict=True):
        assert r[:2] == (k, k ^ c) and decode(r)
    substitutions(first, extra)
    suite = first + extra
    assert sha256(b"".join(map(packed, suite))).hexdigest() == DIGEST
    histogram = Counter()
    for i, j in combinations(range(32), 2):
        hits = Counter((r[i], r[j]) for r in suite)
        histogram.update(hits.values())
        for (x, y), n in hits.items():
            assert (n == 9) == (j == i + 16 and x + y == 15)
    assert histogram == {1: 65280, 2: 61440, 9: 256}
    print("Occurrences over all choices", sorted(histogram.items()))
    print("384 packed inputs", DIGEST)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
