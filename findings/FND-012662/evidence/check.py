"""Check public selector data and emit paired scalar cases. No keys or signing."""
from hashlib import sha1
from itertools import combinations, permutations
from math import comb
from pathlib import Path
import json
import sys

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("python -I check.py REVIEW/crosstest/vectors")


def load(n, blob):
    path = Path(sys.argv[1]) / f"TVS-{n:06}" / "vectors.jsonl"
    data = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha1(b"blob %d\0" % len(data) + data).hexdigest() == blob
    return [json.loads(line) for line in data.splitlines()]


scalar = load(18, "e94165808e86af148c0a7ff9f288e76c92a114c7")
batch = load(37, "02244c6373a5c9ced9c148f6ce40e5d038ce564d")
sign = load(43, "e2a08d0600854a4cfae0ec9af9087a5ab1dcc580")
assert (len(scalar), len(batch), len(sign)) == (38, 323, 32)
H, M = 1 << 63, (1 << 64) - 1
depth = {"013f": 63, "0140": 64}
old = {63: set(), 64: set()}


def expected(d, c):
    if c is None or c >= 2**d:
        return None
    return [str(c), 255-d]


def check(d, c, answer):
    assert answer == expected(d, c)
    if c is not None and H <= c <= M:
        old[d].add(c)


for row in scalar:
    x = row["input"]
    if x["sf_structure"] not in depth:
        continue
    c = x["state_ctr"]
    if c is not None and not 0 <= c <= M:
        continue
    y = row["observed"]["r1_reference"]
    ans = None if y["result"] == "None" else [str(y["leaf_index"]), y["leaf_height"]]
    check(depth[x["sf_structure"]], c, ans)
assert old == {63: {H}, 64: {M}}

for row in batch:
    x = row["input"]
    if x["sf_structure"] in depth:
        for c, y in zip(x["state_ctr"], row["expected"], strict=True):
            check(depth[x["sf_structure"]], None if c is None else int(c), y)
assert old == {63: {H, M}, 64: {M-1, M}}
# Structure bytes 64 and 65 of the recorded synthetic signing inputs.
assert [(i, x["state_ctr"]) for i, r in enumerate(sign, 1) for x in [r["input"]]
        if x["shrincs_seckey"][128:132] in depth] == [(11, None), (31, M+1)]


def covered(values):
    return {(i, j, c >> i & 1, c >> j & 1)
            for i, j in combinations(range(63), 2) for c in values}


common = old[63] & old[64]
assert [len(covered(s)) for s in (old[63], old[64], common)] == [3906, 2015, 1953]

# Assign each low bit a different four-element subset of eight row numbers.
# The first added interior case labels each nibble with a different digit.
ramp = 0xfedcba9876543210
subsets = list(combinations(range(8), 4))
pool = {b: iter([s for s in subsets if (0 in s) == b]) for b in (0, 1)}
columns = [next(pool[(ramp >> i) & 1]) for i in range(63)]
extra = [H + sum(1 << i for i, s in enumerate(columns) if r in s) for r in range(8)]
assert extra[0] == ramp and len(set(extra)) == 8
cases = [H, M] + extra
assert all(H <= c <= M for c in cases)
assert len(covered(cases)) == 4 * comb(63, 2)
assert [len(set(cases) - old[d]) for d in (63, 64)] == [8, 9]
# Countercheck the combinatorial bounds used in the proof.
assert max(comb(7, k) for k in range(8)) == 35
assert max(comb(8, k) for k in range(5, 9)) == 56
for mask in range(256):
    # Selected starts of length-four intervals in an eight-cycle.
    if mask & (mask >> 4):
        continue
    shadow = mask | (mask >> 1) | ((mask & 1) << 7)
    assert 4 * shadow.bit_count() >= 5 * mask.bit_count()
# Independent count of the 8! cyclic orders containing a fixed k-set.
for k in (4, 5):
    assert sum(set(p[:k]) == set(range(k)) for p in permutations(range(8))) * comb(8, k) == 40320

for c in cases:
    # Independent byte-level oracle. Only bit 63 controls exhaustion at 63.
    raw = c.to_bytes(8, "big")
    assert raw[0] & 128
    index = 0
    for octet in raw:
        index = 256 * index + octet
    assert expected(63, c) is None and expected(64, c) == [str(index), 191]
    record = {"state_ctr": str(c), "hex_be": raw.hex(),
              "expected": {k: expected(d, c) for k, d in depth.items()},
              "add": [k for k, d in depth.items() if c not in old[d]]}
    print(json.dumps(record, separators=(",", ":")))
