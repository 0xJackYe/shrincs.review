"""Reproduce the verification density comparison. Standard library, Python 3.10+.

With no arguments use the four totals below. Pass the pinned blocks.json
and optionally blocks-lowmem.json to check the counts. No node is needed.
"""

import hashlib
import json
import sys
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path


TOTALS = (1000, 4594198, 7862437, 10457834)  # blocks, transactions, inputs, outputs
BLOBS = ("a79e882ce8831cde4b2b2a90f170ced74c72cfac",
         "b6605d43082ea76ab6026980d5607f5becbcbeef")
REFERENCE = Q("1.85"), Q("2.39")
PRINTED = Q("1.71"), Q("2.28")
TWEAK = Q("0.73")
RATE = 127
SETS = (
    (45, 5, 10, 13, 16), (40, 5, 10, 15, 32), (42, 6, 9, 15, 64),
    (40, 5, 9, 16, 64), (40, 4, 9, 16, 64), (44, 4, 8, 16, 64),
    (42, 3, 7, 19, 64),
)


def measured(paths):
    assert len(paths) <= len(BLOBS)
    previous = None
    for path, blob in zip(paths, BLOBS):
        raw = Path(path).read_bytes()
        header = f"blob {len(raw)}\0".encode()
        assert hashlib.sha1(header + raw).hexdigest() == blob
        data = json.loads(raw)
        rows = data["stats"]
        assert sorted(row["height"] for row in rows) == list(range(972944, 973944))
        counts = [(r["height"], r["txs"], r["ins"], r["outs"]) for r in rows]
        assert previous is None or previous == counts
        previous = counts
        totals = (len(rows), *(sum(column) for column in list(zip(*counts))[1:]))
        assert totals == TOTALS
        print("Verified archived totals", totals)
    blocks, txs, inputs, outputs = TOTALS
    # The calibration uses distinct denominators for inputs and outputs.
    return Q(inputs, txs - blocks), Q(outputs, txs)


def schnorr(shape):
    inputs, outputs = shape
    return 230 + (42 + 172 * outputs) / inputs


def node_blocks(values):
    return (22 + 16 * values + 9 + 63) // 64


@lru_cache(None)
def layer(w):
    # Count the sum of the message digits, padding only the last digit.
    bits = w.bit_length() - 1
    n = (128 + bits - 1) // bits
    c = ((n * (w - 1)).bit_length() + bits - 1) // bits
    freq = [1]
    for start in range(0, 128, bits):
        step = 1 << max(0, start + bits - 128)
        out = [0] * (len(freq) + w - 1)
        for digit in range(0, w, step):
            for j, count in enumerate(freq):
                out[j + digit] += count
        freq = out
    assert sum(freq) == 1 << 128
    # s - digit_sum(s) = (w-1) times the sum of the successive quotients.
    total = 0
    for j, count in enumerate(freq):
        s = n * (w - 1) - j
        total += count * (w - 1) * (c + sum(s // w**k for k in range(1, c)))
    return n + c, Q(total, 1 << 128)


def stateless(params):
    h, d, k, a, w = params
    length, expected = layer(w)
    size = 17 + 16 * (k * (a + 1) + h + d * length)
    fixed = 4 + k * (a + 1) + node_blocks(k) + h + d * node_blocks(length)
    return size, fixed + d * expected


def stateful(depth, w):
    n = 127 // (w.bit_length() - 1) + 1
    size = 19 + (min(depth, 64) + 7) // 8 + 16 * (n + depth)
    return size, 5 + n * (w - 1) // 2 + node_blocks(n) + depth


def ratio(case, weight, tweak, rate=RATE, extra=0):
    """Direct comparison using the serialized sizes and both work counts."""
    size, cost = case
    assert 253 <= size < 65535
    common = weight - 66
    witness = 1 + (3 + size + extra) + (1 + 51) + (1 + 33)
    return (cost + 3 + rate * tweak) * weight / (rate * (common + witness))


def main():
    archived = measured(sys.argv[1:])
    assert tuple(round(x, 2) for x in archived) == PRINTED
    shapes = [(label, schnorr(pair)) for label, pair in (
        ("one each", (Q(1), Q(1))), ("reference", REFERENCE),
        ("archive", archived), ("printed", PRINTED))]
    case = stateless(SETS[0])
    size, cost = case
    assert size == 5777 and stateful(8, 16) == (660, 262)
    assert Q("1577.6145234") < cost < Q("1577.6145235")
    assert [shapes[0][1] + x for x in (0, 660 + 24, size + 24)] == [444, 1128, 6245]
    print("Expected signature compressions", float(cost))
    print("Mix, Schnorr WU, P2TR ratio, P2MR ratio, P2TR break-even rate")
    for label, weight in shapes:
        rate = (cost + 3) / (1 + (size + 24) / weight - TWEAK)
        print(label, *(round(float(x), 9) for x in
                       (weight, ratio(case, weight, TWEAK), ratio(case, weight, 0), rate)))
    for tweak in (TWEAK, 0):
        cutoff = (size + 24) / ((cost + 3) / RATE + tweak - 1)
        if tweak:
            assert Q("476.43750") < cutoff < Q("476.43751")
        print("Equality in WU", float(cutoff))
        for _, weight in shapes:
            assert (weight <= cutoff) == (ratio(case, weight, tweak) <= 1)
    for outputs in (239, 240, 241):
        weight = schnorr((Q(185, 100), Q(outputs, 100)))
        assert (ratio(case, weight, TWEAK) <= 1) == (outputs <= 240)

    # Extreme weights in the closed half-unit ranges around each printed pair.
    eps = Q(1, 200)
    for (i, o), passes in [(REFERENCE, True), (PRINTED, False)]:
        lo = schnorr((i + eps, o - eps))
        hi = schnorr((i - eps, o + eps))
        print("Weight interval", float(lo), float(hi))
        for weight in (lo, hi):
            for tweak in (TWEAK - eps, TWEAK + eps):
                for extra in (0, 1):
                    assert (ratio(case, weight, tweak, extra=extra) <= 1) == passes
                    assert ratio(case, weight, 0, extra=extra) < 1

    # Check every listed SHRINCS case under both commitments at all three rates.
    cases = [stateless(p) for p in SETS] + [stateful(1, w) for w in (16, 32, 64)]
    for _, alt in shapes[2:]:
        changes = [(i, tweak, rate) for i, example in enumerate(cases)
                   for tweak in (0, TWEAK) for rate in (127, 202, 696)
                   if (ratio(example, shapes[1][1], tweak, rate) <= 1)
                   != (ratio(example, alt, tweak, rate) <= 1)]
        assert changes == [(0, TWEAK, RATE)], changes
    print("Only the base-16 stateless P2TR case at 127 changes in either comparison")
    for (label, weight), first in zip(shapes, (18, 23, 24, 24)):
        passing = [h for h in range(1, 256)
                   if ratio(stateful(h, 16), weight, TWEAK) <= 1]
        assert passing == list(range(first, 256))
        print(label, "first passing base-16 P2TR depth", first)


if __name__ == "__main__":
    main()
