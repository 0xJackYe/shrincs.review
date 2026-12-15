"""Generate and count synthetic 16-byte conversion tests. Python 3.10+."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import comb
import sys


POSITIONS = range(32)
DIGITS = range(16)
STAGES = ((1, 7552), (3, 22560), (7, 52576))
ORIGINAL = "f99d10217b2144be09e7e02bc3d9edd3d8b0d5599e7342b56fe6da5745065c3d"


def multiply(x, y, polynomial):
    product = 0
    while y:
        if y & 1:
            product ^= x
        y >>= 1
        x <<= 1
        if x.bit_length() == polynomial.bit_length():
            x ^= polynomial
    return product


def pack(values):
    indexes = list(values)
    assert len(indexes) == 32 and all(v in DIGITS for v in indexes)
    return bytes(16 * indexes[i] + indexes[i + 1] for i in range(0, 32, 2))


def first_block():
    # Rebuild the design specified in FND-010152, in its published order.
    images = [0]
    for value in (0, 1, 8, 2, 12):
        images += [entry ^ value for entry in images]
    projected = [[images[multiply(x, a, 0b100101)] for x in POSITIONS]
                 for a in range(1, 32)]
    for b in range(1, 16):
        for c in DIGITS:
            labels = [multiply(b, t, 0b10011) ^ c for t in DIGITS]
            for row in projected:
                yield pack(labels[t] for t in row)


def relabel(block, j):
    digits = list(DIGITS)
    digits[0], digits[j] = digits[j], digits[0]
    table = bytes(16 * digits[t // 16] + digits[t % 16] for t in range(256))
    return [row.translate(table) for row in block]


def split_rows(masks, low_values):
    for mask in masks:
        for d in low_values:
            for bit in (0, 1):
                yield pack(d if (x & mask).bit_count() % 2 == bit else 15 - d
                           for x in POSITIONS)


def shorter_extension():
    yield from split_rows(range(1, 8), range(5))
    for d in range(5, 11):
        for group in range(4):
            yield pack(30 - 3 * d if x // 8 == group else d for x in POSITIONS)


def decode(block, amounts, balanced):
    columns = [bytearray() for _ in POSITIONS]
    for packed in block:
        # Read the hex characters separately from the packing arithmetic.
        row = [int(ch, 16) for ch in packed.hex()]
        assert len(row) == 32 and sum(row) == 240
        assert sorted(Counter(row).values()) == amounts
        for column, digit in zip(columns, row):
            column.append(digit)
    if balanced:
        for column in columns:
            assert all(column.count(d) * 16 == len(block) for d in DIGITS)
    return columns


def build():
    base = list(first_block())
    assert len(base) == 7440 and sha256(b"".join(base)).hexdigest() == ORIGINAL
    parts = []
    prefix = []
    old_r, start = 0, 1
    for r, size in STAGES:
        for j in range(old_r, r):
            block = relabel(base, j)
            parts.append(decode(block, [2] * 16, True))
            prefix.extend(block)
        stop = 4 * (r + 1)
        added = list(split_rows(range(start, stop), range(8)))
        parts.append(decode(added, [16, 16], True))
        prefix.extend(added)
        assert len(prefix) == len(set(prefix)) == size
        old_r, start = r, stop
    short = list(shorter_extension())
    assert len(set(base + short)) == 7534
    other = [decode(short[:70], [16, 16], False), decode(short[70:], [8, 24], False)]
    return prefix, base + short, parts, other


def lower_bounds(r):
    # Each type contributes to just one of these two counts.
    mixed = comb(32, 3) * 3 * 16 * 14 * r
    assert mixed % (16 * 28) == 0
    per_pair = (30 * r + 13) // 14
    per_position = (31 * per_pair + 14) // 15
    return mixed // (16 * 28), 16 * per_position


def count_at(counts, columns, x, y, z):
    for a, b, c in zip(columns[x], columns[y], columns[z]):
        counts[256 * a + 16 * b + c] += 1


def check(parts, other):
    for x, y, z in combinations(POSITIONS, 3):
        counts = bytearray(4096)
        count_at(counts, parts[0], x, y, z)
        assert counts.count(1) == 2400 and counts.count(3) == 1680
        assert all(counts[273 * d] == 0 for d in DIGITS)
        alternative = counts.copy()
        for block in other:
            count_at(alternative, block, x, y, z)
        assert min(alternative) == 1

        # A stage ends with its new masks, after r blocks of 7,440 in total.
        used = 1
        for stage, (r, _) in enumerate(STAGES, start=1):
            while used < r + stage:
                count_at(counts, parts[used], x, y, z)
                used += 1
            assert min(counts) == r
            assert counts[1] == r  # (0,0,1) cannot occur in a split row.
            if (x, y, z) == (0, 1, 2):
                assert counts[0] == r


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    rows, shorter, parts, other = build()
    if len(sys.argv) > 1:
        sizes = {"7534", *(str(size) for _, size in STAGES)}
        if len(sys.argv) != 2 or sys.argv[1] not in sizes:
            raise SystemExit("usage: check.py [7534|7552|22560|52576]")
        n = int(sys.argv[1])
        selection = shorter if n == 7534 else rows[:n]
        for packed in selection:
            print(packed.hex())
        return

    check(parts, other)
    print(comb(32, 3) * 16**3, "choices checked per set")
    print("minimum, rows, SHA-256 of concatenated inputs")
    print(1, len(shorter), sha256(b"".join(shorter)).hexdigest())
    for r, size in STAGES:
        assert sum(lower_bounds(r)) == size
        print(r, size, sha256(b"".join(rows[:size])).hexdigest())


if __name__ == "__main__":
    main()
