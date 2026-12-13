"""Exact R1 WOTS-TW cost comparisons. No inputs or external packages."""
from collections import Counter
from fractions import Fraction


def blocks(length):
    return (length + 9 + 63) // 64


def steps(digit_sum):
    high, low = divmod(480 - digit_sum, 256)
    middle, last = divmod(low, 16)
    return digit_sum + high + middle + last


def statistics(histogram):
    count = sum(histogram.values())
    mean = Fraction(sum(x * n for x, n in histogram.items()), count)
    variance = sum((x - mean) ** 2 * n for x, n in histogram.items()) / count
    return mean, variance


# The two SHA-256 calls for the digest, then the two HMAC suffixes.
framing = sum(map(blocks, (98, 64, 66, 32)))
fors = 10 * (3 * 8192 - 1) + blocks(22 + 10 * 16)
combine = blocks(22 + 35 * 16)
leaf = 35 * 16 + combine
sign = 511 * leaf + 35 + 511 - 9
recover = 35 * 15 + combine + 9
fixed = framing + fors + 4 * (sign + recover) + sign
verify = 4 + 10 * (1 + 13) + blocks(22 + 10 * 16) + 5 * recover
assert (framing, fors, leaf, fixed, verify) == (7, 245753, 570, 1706971, 2867)

# Convolve with one uniform hexadecimal digit at a time.
weights = [1]
for _ in range(32):
    nxt = [0] * (len(weights) + 15)
    for total, n in enumerate(weights):
        for digit in range(16):
            nxt[total + digit] += n
    weights = nxt
full = Counter()
for total, n in enumerate(weights):
    full[steps(total)] += n
assert sum(full.values()) == 2**128
assert len(full) == 31 and all(x % 15 == 0 for x in full)

# Every column contains 0 through 15 exactly once.
rows = [(i, 15-i) * 15 + (i, 15-(i ^ 1 if i < 6 else i)) for i in range(16)]
assert len(set(rows)) == 16
assert all(sorted(col) == list(range(16)) for col in zip(*rows))
assert all(sum(row[:2]) == 15 for row in rows)
sample = Counter(steps(sum(row)) for row in rows)
assert sample == {255: 13, 270: 3}
assert statistics(sample) == (Fraction(4125, 16), Fraction(8775, 256))

for name, hist in (("uniform", full), ("sixteen", sample)):
    mean, var = statistics(hist)
    assert round(fixed + mean) == 1707229
    assert round(verify - 5 * mean) == 1578
    print(name, "mean steps", mean, "variance", var)
assert statistics(full)[1] > 26 * statistics(sample)[1]

# K is the sum of steps divided by 15 across equally likely outcomes.
# Enumerate a superset, allowing every multiple from 0 to 525.
for bits in range(5):
    count = 2**bits
    possible = [k for k in range(35 * count + 1)
                if round(fixed + Fraction(15 * k, count)) == 1707229]
    assert possible == ([275] if bits == 4 else [])
    print(bits, "bits", possible)
