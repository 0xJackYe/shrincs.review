"""Synthetic tests for the 256-to-175 bit selection in the R1 stateless path."""

from hashlib import sha256
from itertools import combinations
import sys


SOURCES = range(256)
KEPT = (*range(130), *range(140, 176), *range(183, 192))
P16, P8 = 0x1100B, 0x11B
RULES = 2 * (1 + 256 + 256 * 255 // 2)


def irreducible(p):
    # A proper factorization has a factor of degree at most half.
    degree = p.bit_length() - 1
    for divisor in range(2, 1 << (degree // 2 + 1)):
        r = p
        while r.bit_length() >= divisor.bit_length():
            r ^= divisor << (r.bit_length() - divisor.bit_length())
        if r == 0:
            return False
    return True


def multiply(x, y, p):
    product = 0
    while y:
        if y & 1:
            product ^= x
        y >>= 1
        x <<= 1
        if x.bit_length() == p.bit_length():
            x ^= p
    return product


def transpose(labels, bits):
    # Source zero is the high bit of the first byte.
    return [bytes(sum(((labels[j + k] >> b) & 1) << (7 - k) for k in range(8))
                  for j in range(0, 256, 8)) for b in reversed(range(bits))]


def make_tests():
    assert irreducible(P16) and irreducible(P8)
    g = 1
    for _ in range(255):
        g = multiply(g, 2, P16)
    z = 1
    labels = []
    for _ in SOURCES:
        z = multiply(z, g, P16)
        labels.append(z ^ 1)
    assert multiply(z, g, P16) == 1
    assert len(set(labels)) == 256 and 0 not in labels
    fresh = [bytes(32)] + transpose(labels, 16)

    # Recreate the ten inputs described in GRV-002790, then add eight.
    x = [(i - 130) % 256 for i in SOURCES]
    old = [bytes(32)] + transpose(x, 8) + [bytes([255]) * 32]
    cubes = [multiply(t, multiply(t, t, P8), P8) for t in x]
    extended = old + transpose(cubes, 8)
    return fresh, extended


def indexes(digest):
    """Ten local FORS indexes, then the tree and leaf indexes."""
    assert len(digest) == 32
    # The first 17 bytes have six trailing bits outside the ten indexes.
    f = int.from_bytes(digest[:17], "big") >> 6
    local = [(f >> (13 * j)) & 8191 for j in reversed(range(10))]
    tree = int.from_bytes(digest[17:22], "big") & ((1 << 36) - 1)
    leaf = int.from_bytes(digest[22:24], "big") & 511
    return (*local, tree, leaf)


def expected(digest):
    fields = indexes(digest)
    bits = "".join(format(x, f"0{w}b") for x, w in zip(fields, (13,) * 10 + (36, 9)))
    raw = "".join(format(x, "08b") for x in digest)
    assert bits == "".join(raw[i] for i in KEPT)
    return bits


def columns(rows):
    return [sum(((d[i // 8] >> (7 - i % 8)) & 1) << j for j, d in enumerate(rows))
            for i in SOURCES]


def lookup(rows):
    """Map a column (first result in bit 0) to (constant, source positions)."""
    mask = (1 << len(rows)) - 1
    cols = columns(rows)
    table = {}
    for size in (0, 1, 2):
        for inputs in combinations(SOURCES, size):
            value = 0
            for i in inputs:
                value ^= cols[i]
            assert value not in table and mask ^ value not in table
            table[value] = (0, inputs)
            table[mask ^ value] = (1, inputs)
    assert len(table) == RULES
    return table


def fingerprint(rows):
    return sha256(b"".join(rows)).hexdigest()


def check_old(rows):
    # Compare against both published fingerprints before testing a new model.
    assert fingerprint(rows) == "e6a11ffb84bf4e185c5553ccd5b0b6691b8ebf79c81763ef43aa51e2f3dd5eef"
    output = "".join(map(expected, rows)).encode("ascii")
    assert sha256(output).hexdigest() == "8d0c8d20046472ed0a1e836705acf1882937cb4ad1d7423541900933edff78a4"
    cols = columns(rows)
    mask = (1 << len(rows)) - 1
    simple = {0, mask, *cols, *(mask ^ x for x in cols)}
    assert len(simple) == 514
    pairs = {}
    for a, b in combinations(cols, 2):
        pairs[a ^ b] = pairs.get(a ^ b, 0) + 1
    assert len(pairs) == 255 and set(pairs.values()) == {128}
    assert (cols[0] ^ cols[1]) == (cols[130] ^ cols[131])
    assert (cols[0] | cols[1]) == cols[1]  # OR is outside the XOR model.
    assert len(simple.union(pairs, (mask ^ v for v in pairs))) == 1024


def check_rows(rows, table):
    outputs = list(map(expected, rows))
    for j, source in enumerate(KEPT):
        value = sum(int(bits[j]) << k for k, bits in enumerate(outputs))
        assert table[value] == (0, (source,))
    assert len(set(rows)) == len(rows)
    print(len(rows), len(table), fingerprint(rows))


def add_parity(fresh):
    # Each affine output on the XOR of 17 inputs equals the XOR of its 17 results.
    word = 0
    for digest in fresh:
        word ^= int.from_bytes(digest, "big")
    extra = word.to_bytes(32, "big")
    return fresh + [extra]


def check_loss(table):
    assert all(v.bit_count() % 2 == 0 for v in table)
    for k in range(18):
        assert len({v & ~(1 << k) for v in table}) == RULES


def main(args):
    fresh, extended = make_tests()
    suites = {"fresh": fresh, "extended": extended, "parity": add_parity(fresh)}
    if args == ["--vectors"]:
        print("suite,row,digest," + ",".join(f"fors{i}" for i in range(10)) + ",tree,leaf")
        for name, rows in suites.items():
            for n, digest in enumerate(rows, 1):
                print(name, n, digest.hex(), *indexes(digest), sep=",")
        return
    if len(args) == 2 and args[0] in suites:
        rows, bits = suites[args[0]], args[1]
        if args[0] == "parity" and bits.count("?") == 1:
            bits = bits.replace("?", str(bits.count("1") % 2))
        if len(bits) != len(rows) or set(bits) - set("01"):
            raise SystemExit(f"Supply {len(rows)} binary digits in test order")
        answer = lookup(rows).get(int(bits[::-1], 2))
        if answer is None:
            raise SystemExit("No rule in the model matches")
        print("constant", answer[0], "sources", answer[1])
        return
    if args:
        raise SystemExit("Usage: check.py [--vectors | fresh BITS | extended BITS | parity BITS]")
    for i in SOURCES:
        expected((1 << (255 - i)).to_bytes(32, "big"))
    check_old(extended[:10])
    for name, rows in suites.items():
        table = lookup(rows)
        check_rows(rows, table)
        if name == "parity":
            check_loss(table)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main(sys.argv[1:])
