"""Generate and check synthetic WOTS+C index conversion cases. Python 3."""
import sys
from itertools import combinations, product

VALUES = range(16)
PAIRS = list(combinations(range(32), 2))
# Walk alternately along pairings 30 and 29. Each byte uses pairing 30.
ORDER = [31] + [(30 + (j - 1 if j % 2 else -j)) % 31 for j in range(1, 32)]


def multiply(a, b):
    """Polynomial product over two elements, reduced by X^4 + X + 1."""
    value = 0
    while b:
        if b & 1:
            value ^= a
        b >>= 1
        a <<= 1
        if a & 16:
            a ^= 0x13
    return value


def batch(t, r):
    # Reuse a pairing with a different tag r. Positions 0..30 wrap around.
    offsets = [0, 0, 0, 1, r & 15, r >> 4] + [0] * 10
    for a, b in product(VALUES, repeat=2):
        at = [None] * 32
        for z in VALUES:
            i = (t + z) % 31 if z else 31
            j = (t - z) % 31
            at[i] = a ^ multiply(b, z) ^ offsets[z]
            at[j] = 15 - at[i]
        digits = [at[i] for i in ORDER]
        raw = bytes(16 * hi + lo for hi, lo in zip(digits[::2], digits[1::2]))
        yield raw, digits


def emit(size, deficit):
    if not 1 <= deficit <= size <= 31:
        raise SystemExit("Require 1 <= D <= B <= 31")
    for s in range(size):
        for raw, digits in batch(*divmod(s, deficit)):
            print(raw.hex(), *digits)


def check_batch(t, r, seen):
    """Count from the packed bytes, without using the pairing formula."""
    tables = [[0] * 256 for _ in PAIRS]
    for raw, expected in batch(t, r):
        assert len(raw) == 16 and raw not in seen
        seen.add(raw)
        x = int.from_bytes(raw, "big")
        digits = [(x >> shift) & 15 for shift in range(124, -1, -4)]
        assert digits == expected and sum(digits) == 240
        for counts, (i, j) in zip(tables, PAIRS):
            counts[16 * digits[i] + digits[j]] += 1
    # Each table is one of two known arrays. Store just the second kind.
    special = []
    ordinary = [1] * 256
    paired = [16 if x + y == 15 else 0 for x, y in product(VALUES, repeat=2)]
    for p, counts in enumerate(tables):
        if counts != ordinary:
            assert counts == paired
            special.append(p)
    assert len(special) == 16
    assert sorted(i for p in special for i in PAIRS[p]) == list(range(32))
    return special


def check():
    assert sorted(ORDER) == list(range(32))
    seen, cache = set(), {}
    cases = 0
    for d in range(1, 32):
        hits = [0] * len(PAIRS)
        for size in range(1, 32):
            key = divmod(size - 1, d)
            if key not in cache:
                cache[key] = check_batch(*key, seen)
            for p in cache[key]:
                hits[p] += 1
            if size < d:
                continue
            # At each pair, the two counts are B-h and B+15h.
            k = (size + d - 1) // d
            assert min(size - h for h in hits) == size - d
            assert hits.count(0) == 16 * (31 - k)
            assert sum(hits) == 16 * size
            for h, (i, j) in zip(hits, PAIRS):
                if j == i + 1 and i % 2 == 0:
                    assert (h == 0) == (k <= 30)
                elif j == i + 1 or (i, j) == (0, 31):
                    assert (h == 0) == (k <= 29)
            cases += 1
            if size == 12 and d in (1, 2, 3, 4, 6, 12):
                print(f"B=12 D={d} minimum={12-d} balanced={hits.count(0)}")
    assert cases == 496 and len(seen) == 256 * len(cache)
    print(f"{cases} schedules, {len(cache)} different batches, {len(seen)} distinct inputs")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    if len(sys.argv) == 1:
        check()
    elif len(sys.argv) == 3:
        emit(int(sys.argv[1]), int(sys.argv[2]))
    else:
        raise SystemExit("Run without arguments to check, or supply B D to emit")
