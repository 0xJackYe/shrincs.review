"""What can a WOTS+C test see? All inputs are synthetic, after H_grind."""
from collections import Counter
from itertools import combinations


def bits(digits):
    # Four bits per digit, least significant first for scoring.
    return tuple((d >> b) & 1 for d in digits for b in range(4))


def columns(rows):
    return list(zip(*(bits(row) for row in rows)))


# Compare all the returned indexes on these five inputs.
ordered = [[15 * ((i >> j) & 1) for i in range(32)] for j in range(5)]
# Check only whether the sum is 240 on these three.
decisions = [[8 * (i >= 2) for i in range(32)],
             [4 + 8 * (i < 2 or i >= 20) for i in range(32)],
             [2 + 8 * (i < 20 or i >= 30) for i in range(32)]]
assert all(sum(row) == 240 for row in ordered + decisions)
for row in ordered + decisions:
    print("".join(format(d, "x") for d in row))

weights = [1, 2, 4, 8] * 32
labels = columns(ordered)
assert all(len(set(labels[b::4])) == 32 for b in range(4))
scores = [2 * a + 2 * b + c for a, b, c in columns(decisions)]
assert [dict(Counter(scores[b::4])) for b in range(4)] == [
    {0: 32}, {1: 32}, {2: 32}, {3: 20, 4: 10, 5: 2}]
assert sum(s * w for s, w in zip(sorted(scores), sorted(weights))) == 1200
# Any inversion between different weight groups loses at least one.
assert all((scores[i] - scores[j]) * (weights[i] - weights[j]) > 0
           for i, j in combinations(range(128), 2) if weights[i] != weights[j])

# Ties inside a group cannot change which bits receive that weight.
# A strict cut at all three boundaries fixes all four groups.
ranked = sorted(scores)
assert all(ranked[n-1] < ranked[n] for n in (32, 64, 96))

# Seven full comparisons can use each seven-bit label once.
full = ordered + [[sum(1 << b for b in range(4) if ((b ^ i) >> j) & 1)
                   for i in range(32)] for j in (0, 1)]
assert all(sum(row) == 240 for row in full)
all_labels = columns(full)
assert len(set(all_labels)) == 128
# Downgrading any one comparison admits a permutation flipping just that row.
where = {label: i for i, label in enumerate(all_labels)}
for j in range(7):
    perm = [where[tuple(bit ^ (r == j) for r, bit in enumerate(label))]
            for label in all_labels]
    assert sorted(perm) == list(range(128)) and all(i != x for i, x in enumerate(perm))
    for r, row in enumerate(full):
        source = bits(row)
        moved = tuple(source[x] for x in perm)
        assert moved == tuple(bit ^ (r == j) for bit in source)
        assert sum(x * w for x, w in zip(moved, weights)) == 240
print("Three decisions, five ordered comparisons and seven controls passed.")
