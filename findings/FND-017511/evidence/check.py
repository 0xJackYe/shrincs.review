"""WOTS-TW message-map fixtures and bounds. Only integer and byte operations."""

from itertools import combinations
import sys


# Each hex string is an independent 16-byte input in chain order.
BASE = """\
eeffcacdedffefff6dff86ae29bafd4c
fdfafffcccdfabaeffbaeb6afc782978
5b9ffeafbacbfefffa95c4bfbe9b039f
ffec4dbaf6f4d766cfdfb8d63bf6cc0f
af7ee7598fb8ff78ec8e4f25f3f4bf1a
d7c6a2ffd5e09cd5a4cdff0f9d2e51d7
b8d9bfde6fa36dc2d7e00c714fc582c9
6684dce8fb41c5eb86fcd58406ac60f1
1cab9913ae75b9b75b772ee0c880376e
8a3d64663186713d1eabf313d759de35
93b12b94781c8823b8165d5765d39a82
c947888b0397565a900269c2716da6f0
24285645545d3a412549779ce242ff26
41657127402e238c4933a0f814e744e3
72531071226a141431589a398f11e8b4
30023300993902907361124ba03f7b5d
0510053217024009022431fd5a0f15ab
""".split()

# Bit i picks message digit i, high digit first, for the checksum-255 part.
MASKS = (0x0ebfffff, 0x03bfffff, 0x01ffffbf, 0x006fffff, 0x001fffdf)


def messages(cap):
    result = BASE[:]
    for i in range(5, 0, -1):
        if 300 + 15 * i <= cap:
            break
        original = BASE[11 + i]
        mask = MASKS[i - 1]
        left, right = zip(*[(x, "f") if (mask >> j) & 1 else ("f", x)
                             for j, x in enumerate(original)])
        result[11 + i] = "".join(right)
        result.append("".join(left))
    return result


def digits(message):
    raw = bytes.fromhex(message)
    assert len(raw) == 16
    data = [d for x in raw for d in divmod(x, 16)]
    checksum = 480 - sum(data)
    return data + [int(x, 16) for x in f"{checksum:03x}"]


def steps(row):
    return sum(len(range(d, 15)) for d in row)


def coverage(rows):
    return {(i, d) for row in rows for i, d in enumerate(row)}


def verify(cap):
    cases = messages(cap)
    assert len(set(cases)) == len(cases)
    rows = [digits(x) for x in cases]
    if cap == 375:
        assert [480 - sum(row[:32]) for row in rows] == (
            list(range(96, 233, 17)) + [255, 269, 270] + list(range(284, 345, 15))
        )
        assert all(sum(row[i] == 15 for row in rows) == 2 for i in range(32))
    for j in range((375 - cap) // 15):
        assert 480 - sum(rows[17 + j][:32]) == 255
        assert 480 - sum(rows[16 - j][:32]) == 14 + 15 * (5 - j)
    want = {(i, d) for i in range(35) for d in range(2 if i == 32 else 16)}
    assert coverage(rows) == want and len(want) == 546
    for i in range(len(rows)):
        assert coverage(rows[:i] + rows[i + 1:]) != want
    assert len(set(zip(rows[3], rows[6]))) == 35
    columns = list(zip(*rows))
    assert min(sum(x != y for x, y in zip(a, b))
               for a, b in combinations(columns, 2)) == 12
    costs = [steps(row) for row in rows]
    assert max(costs) == cap
    return len(cases), sum(costs)


def relaxed(cap):
    """Allow checksum choices without constructing any of the message columns."""
    choices = {i: set() for i in range(16)}
    choices[None] = set()
    for c in range(481):
        hi, mid, lo = (int(x, 16) for x in f"{c:03x}")
        cost = c + (15 - hi) + (15 - mid) + (15 - lo)
        if cost <= cap:
            choices[mid].add((cost, c - lo))
            choices[None].add((cost, c - lo))

    # Retain all (cost, checksum sum without low digits) pairs.
    # Require each middle digit once, then allow any extra rows.
    states = {(0, 0)}
    for size, digit in enumerate(list(range(16)) + [None] * 6, 1):
        states = {(total + cost, subtotal + contribution)
                  for total, subtotal in states
                  for cost, contribution in choices[digit]}
        if size >= 16:
            lo = sum(range(16))
            hi = lo + 15 * (size - 16)
            for total, subtotal in states:
                # The low column adds between lo and hi. Each of the 32
                # message columns contributes between lo and hi as well.
                if subtotal + lo <= 32 * hi and subtotal + hi >= 32 * lo:
                    yield size, total


def main():
    if len(sys.argv) > 1:
        if len(sys.argv) != 2 or not sys.argv[1].isdigit() or int(sys.argv[1]) < 300:
            raise SystemExit("Pass a step limit of 300 or more to print the messages")
        for value in messages(int(sys.argv[1])):
            print(value)
        return
    assert min(c + 45 - sum(int(x, 16) for x in f"{c:03x}")
               for c in range(256, 481)) == 300
    for limit in range(300, 511, 15):
        peak = min(limit, 375)
        size, total = verify(peak)
        assert len(messages(limit)) == size
        assert (size, total) == (22 - (peak - 300) // 15, 4725 - peak)
        pairs = list(relaxed(limit))
        assert min(n for n, _ in pairs) == size
        assert min(t for _, t in pairs) == total
        if limit <= 375:
            print(f"peak {peak}, inputs {size}, total {total}, pairs 546")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
