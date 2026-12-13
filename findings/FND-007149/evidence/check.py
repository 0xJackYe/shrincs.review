"""Pair coverage at the WOTS+C conversion boundary. Synthetic inputs only."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import comb

# Each tuple gives the initial packed input, then one XOR mask per high bit
# of the selector, least significant first. The low four bits repeat throughout.
FIRST = (
    0x0000000000000000ffffffffffffffff,
    0x0123456789abcdef1032547698badcfe,
    0x02468ace3175b9fd4602ce8a7531fdb9,
    0x048c37bf62ea51d937bf048c51d962ea,
    0x083b6e5dc4f7a291c4f7a291083b6e5d,
)
EXTRA = (
    0x086eb3d5a2c4197ff7914c2a5d3be680,
    0x01453276cd89feba01453276cd89feba,
    0x028a64ecb931df57028a64ecb931df57,
    0x0437c8fb51629dae0437c8fb51629dae,
)


def inputs(initial, *masks):
    for selector in range(16 << len(masks)):
        word = initial ^ ((selector & 15) * 0x11111111111111111111111111111111)
        for bit, mask in enumerate(masks, start=4):
            if selector & (1 << bit):
                word ^= mask
        yield word.to_bytes(16, "big")


packed = list(inputs(*FIRST)) + list(inputs(*EXTRA))
assert len(packed) == len(set(packed)) == 384
digest = sha256(b"".join(packed)).hexdigest()
assert digest == "38b8b4cecb86bfdfa1b9f74be66fdb49d626fc1e6e603786ac6036a16a690e2e"
rows = [[v for byte in block for v in (byte >> 4, byte & 15)] for block in packed]
assert all(len(row) == 32 and sum(row) == 240 for row in rows)
assert all(Counter(col) == {i: 24 for i in range(16)} for col in zip(*rows))
assert all(len(set(col)) == 256 for col in zip(*packed[:256]))

before, after = Counter(), Counter()
for i, j in combinations(range(32), 2):
    values = [16 * row[i] + row[j] for row in rows]
    before[len(set(values[:256]))] += 1
    counts = Counter(values)
    assert len(counts) == 256
    after.update(counts.values())
assert before == {256: 256, 128: 240}
assert after == {1: 65280, 2: 61440, 9: 256}

# Removing any extra input loses a different choice at the same two positions.
choices = [(row[0], row[17]) for row in rows]
assert len(set(choices[:256])) == len(set(choices[256:])) == 128
assert set(choices[:256]).isdisjoint(choices[256:])
assert {y for x, y in choices[:256] if x == 0} == set(range(8, 16))
assert {y for x, y in choices[256:] if x == 0} == set(range(8))
assert choices[368] == (0, 0) and choices.count((0, 0)) == 1
assert packed[368].hex() == "0f962db4871ea53cf069d24b78e15ac3"

# Eight times the contribution per retained group in the lower bound.
def weight(n):
    return 8 * comb(n, 2) - 4 * 31 * comb(n - 15, 2) if n <= 20 else 0


assert [weight(n) for n in range(17, 21)] == [964, 852, 624, 280]
assert all(weight(n) >= 241 * (21 - n) for n in range(17, 22))
assert all(964 * (336 - n) > comb(n, 2) for n in range(272, 292))
assert 964 * (336 - 292) <= comb(292, 2)
print("384 distinct inputs, all 496 x 256 choices covered")
print("SHA-256", digest)
