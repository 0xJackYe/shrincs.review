"""Direct tests for the 255 context bytes. Uses two checked-in JSONL files as data."""

from hashlib import sha1, sha256
import json
from pathlib import Path
import sys


N = 255 * 8
RULES = 2 * (N + 1)


def contexts(suite, blob, op):
    path = Path(__file__).resolve().parents[3] / "crosstest" / "vectors" / suite
    raw = (path / "vectors.jsonl").read_bytes()
    assert sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == blob
    for line in raw.splitlines():
        case = json.loads(line)
        if case["op"] == op:
            yield case, bytes.fromhex(case["input"]["ctx"])


def examples():
    node = list(contexts("TVS-000025", "9adf360a9415a3d080a9d6bdbadc08eba234f492",
                         "verify"))
    assert len(node) == 41 and not any(len(c) == 254 for _, c in node)
    full = [(r, c) for r, c in node if len(c) == 255]
    assert [r["input"]["case"] for r, _ in full] == [
        f"shrincs_vectors.json[{i}]" for i in (2, 8, 11, 23, 26)
    ]
    a = bytes(range(255))
    for row, ctx in full:
        assert row["expected"] is True and ctx == a
        assert row["input"]["sha256"]["ctx"] == sha256(ctx).hexdigest()
    b = a[:-1] + bytes([a[-1] ^ 1])

    other = contexts("TVS-000020", "1bd510d478acc0e7636acbde8816f3dfaff5375e",
                     "shrincs_verify")
    c = bytes([0xA5]) * 255
    assert [(r["id"], x) for r, x in other if len(x) == 255] == [
        ("TVS-000020/450-ctx-255", c)
    ]
    return a, b, c


def syndrome(word):
    value = 0
    for j, mask in enumerate((16, 17, *range(3, 16), 20, 22)):
        if word & (1 << j):
            value ^= mask
    return value


def build(a, c, length):
    """Choose one orientation of each pair, then transpose into test inputs."""
    assert length in (12, 17)
    mask = (1 << length) - 1
    pools = [[], []]
    for word in range(0, mask + 1, 2):
        if length == 12 or syndrome(word) == 0:
            pools[(word >> 1) & 1].append(word)
    assert list(map(len, pools)) == [1024, 1024]
    assert pools[0].pop(0) == 0  # Reserve both constant columns.
    source = int.from_bytes(a, "little")
    difference = source ^ int.from_bytes(c, "little")
    assert bin(difference).count("1") == 1020
    tests = [0] * length
    for i in range(N):
        word = pools[(difference >> i) & 1].pop()
        if (source >> i) & 1:
            word ^= mask
        for row in range(length):
            tests[row] |= ((word >> row) & 1) << i
    result = [x.to_bytes(255, "little") for x in tests]
    assert result[:2] == [a, c]
    return result


class AmbiguousObservation(Exception):
    pass


def check(tests, correct_one):
    """Read the actual bytes back and index all allowed observations by source."""
    assert len(set(tests)) == len(tests)
    assert all(len(ctx) == 255 for ctx in tests)
    columns = [0]  # constant zero
    for byte in range(255):
        for bit in range(8):
            columns.append(sum(((ctx[byte] >> bit) & 1) << j
                               for j, ctx in enumerate(tests)))
    flips = [0]
    if correct_one:
        flips.extend(1 << j for j in range(len(tests)))
    decoder = {}
    for i, word in enumerate(columns):
        for invert in (False, True):
            expected = word ^ ((1 << len(tests)) - 1 if invert else 0)
            for flip in flips:
                seen = expected ^ flip
                if seen in decoder:
                    raise AmbiguousObservation(decoder[seen], (i, invert, flip))
                decoder[seen] = (i, invert, flip)
    assert len(decoder) == RULES * len(flips)
    return len(decoder)


def differences(tests):
    return [i for i, ctx in enumerate(tests, 1)
            if (ctx[0] & 1) != ((ctx[0] >> 1) & 1)]


def main():
    a, b, c = examples()
    # Check the numeric parts of the lower bounds, independently of construction.
    assert RULES > 1 << 11
    assert RULES * 17 > 1 << 16
    assert N > 1 << 10
    assert min((16 - 2 * k) ** 2 for k in range(1, 16, 2)) == 4
    bound = (1 << 15) // (16 + 4)
    assert (N + 1 - bound, bound) == (403, 1638)

    plans = {}
    for m in (12, 17):
        base = build(a, c, m)
        plans[m] = base
        plans[m + 1] = base + [b]
    assert differences(plans[17]) == [2, 5, 16]
    assert differences([a, b] + plans[17][2:]) == [5, 16]
    if len(sys.argv) > 1:
        if len(sys.argv) != 2 or sys.argv[1] not in {str(n) for n in plans}:
            raise SystemExit("Pass 12, 13, 17 or 18 to emit the corresponding inputs")
        for ctx in plans[int(sys.argv[1])]:
            print(ctx.hex())
        return

    for size, tests in plans.items():
        seen = check(tests, size >= 17)
        print(f"{size} contexts, {seen} unique observations per output bit")
    # Replacing C with B must now give ambiguous observations.
    for size in (12, 17):
        altered = [a, b] + plans[size][2:]
        try:
            check(altered, size == 17)
        except AmbiguousObservation:
            continue
        raise AssertionError("unexpectedly distinguished all sources")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
