"""Synthetic tests for the ten 13-bit FORS indexes. Python 3.10+."""

from hashlib import sha256
from itertools import combinations, islice
from math import comb
from struct import Struct


def small_test():
    """Eleven inputs, separate from the long sequence."""
    patterns = [1 + sum(1 << i for i in s)
                for s in combinations(range(1, 10), 4)]
    patterns += [sum(1 << i for i in s)
                 for s in islice(combinations(range(1, 10), 7), 10)]
    return [sum(((c >> r) & 1) << (135 - i) for i, c in enumerate(patterns))
            for r in range(11)]


def masks():
    result = [0x321, 0x594, 0x925, 0x11c7, 0x104, 0x107, 0x11d,
              0x155, 0x165, 0x185, 0x105, 0x101, 0x10d]
    for i in range(119):
        extra = sum((comb(i, j) % 2) << (13 + j) for j in range(7))
        result.append(result[i] ^ result[i+1] ^ result[i+3]
                      ^ result[i+4] ^ result[i+10] ^ extra)
    return result + [0x15ae, 0xc01eb, 0x84912, 0x421e5]


MASKS = masks()


def digest(r):
    """Row r of the long sequence as a big-endian integer."""
    n = 0
    for v in MASKS:
        n = 2 * n + (v & r).bit_count() % 2
    return n


def expected(n):
    return [(n >> (123 - 13 * i)) & 8191 for i in range(10)]


def rank(columns):
    pivots = {}
    for v in columns:
        while v:
            a = v.bit_length()
            if a not in pivots:
                pivots[a] = v
                break
            v ^= pivots[a]
    return len(pivots)


def check_masks():
    assert len(MASKS) == 136
    low = {v & 255 for v in MASKS}
    assert len(low) == 136 and 0 not in low
    assert all(v & 256 for v in MASKS)
    pairs = {(x ^ y) % 262144 for x, y in combinations(MASKS, 2)}
    assert len(pairs) == 9180 and 0 not in pairs
    checked = 0
    for w in range(13, 21):
        restricted = [v % (1 << w) for v in MASKS]
        for i in range(137 - w):
            assert rank(restricted[i:i+w]) == w
            checked += 1
    assert checked == 964


def columns(rows):
    """Pack each input position into an integer, one bit per test."""
    return [sum(((n >> (135 - i)) & 1) << r for r, n in enumerate(rows))
            for i in range(136)]


def missed_rules(rows):
    # For each input pair, the four bit sets represent 00, 01, 10, 11.
    # A truth table selects which of the four sets give an output one.
    c = columns(rows)
    target = {v: i for i, v in enumerate(c[:130])}
    assert len(target) == 130
    full = (1 << len(rows)) - 1
    missed = 0
    for i, j in combinations(range(136), 2):
        x, y = c[i], c[j]
        cells = (full ^ (x | y), y & ~x, x & ~y, x & y)
        assert all(cells)
        for t in range(16):
            z = sum(v for b, v in enumerate(cells) if (t >> b) & 1)
            # Only the two projection tables are correct for any output.
            wanted = {12: i, 10: j}.get(t)
            if wanted is not None and wanted < 130:
                assert target[z] == wanted
            elif z in target:
                missed += 1
    return missed


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions to check these tests")
    check_masks()
    short = small_test()
    assert len(set(short)) == 11 and missed_rules(short) == 0
    for n in short:
        print(n.to_bytes(17, 'big').hex(), *expected(n))

    base = [digest(r) for r in range(8192)]
    assert base[0] == 0 and base[256] == (1 << 136) - 1
    assert missed_rules(base[:256]) == 4625
    assert missed_rules(base[:512]) == 0
    nine = columns([base[i] for i in (0, 1, 2, 4, 8, 16, 32, 64, 128)])
    symbols = set(nine) | {0}
    assert len(symbols | {v ^ 511 for v in symbols}) == 274

    bits = columns(base[:512])
    assert (bits[0] ^ bits[1] ^ bits[89]) == ((1 << 256) - 1) << 256
    for i, j in ((12, 38), (0, 20)):
        assert ((bits[i] ^ bits[j]) & ((1 << 256) - 1)).bit_count() == 128

    # Linearity lets us generate each 8192-row block using one more mask pass.
    inputs, outputs = sha256(), sha256()
    pack = Struct(">10H").pack
    for block in range(128):
        offset = digest(block << 13)
        for value in base:
            n = value ^ offset
            inputs.update(n.to_bytes(17, 'big'))
            outputs.update(pack(*expected(n)))
    assert inputs.hexdigest() == (
        "2e062ace69be33df7256f1bf1c73b46b3b18b7afe420f8bc8dae70bf91913800")
    assert outputs.hexdigest() == (
        "014b031cc67055f0656cc31c14cab54b87d954acbb4a8072a7e533d1e5aad9da")
    print("Checked 964 windows and 10,485,760 indexes")


if __name__ == "__main__":
    main()
