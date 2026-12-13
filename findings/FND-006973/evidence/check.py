"""Bounds for two lists of recorded R1 signature lengths. No signer or keys."""
from itertools import accumulate


def size(c):
    depth = min(c + 1, 255)
    return 531 + 16 * depth + (min(depth, 64) + 7) // 8


sizes = [size(c) for c in range(256)]
total = [0] + list(accumulate(sizes))
assert all(x % 2 == 0 for x in total[::2])
target = [x // 2 for x in total[::2]]
assert target[128] == 332040
assert all(x % 16 == 539 % 16 for x in sizes[56:])


def residues(limit):
    # After i entries, count and subtotal for list A determine those of B.
    states = {(0, 0)}
    for i, size_i in enumerate(sizes[:56]):
        candidates = states | {(a + 1, x + size_i) for a, x in states}
        states = set()
        for a, x in candidates:
            b = i + 1 - a
            y = total[i + 1] - x
            if abs(x - target[a]) <= limit and abs(y - target[b]) <= limit:
                states.add((a, x))
    possible = {(x + (128 - a)*539 - target[128]) % 16 for a, x in states}
    print(limit, "states", len(states), "residues", sorted(possible))
    return len(states), possible


assert residues(7) == (0, set())
assert residues(23) == (3, {8})
assert residues(87) == (457, set(range(1, 16)))


def check(word, peak, expected):
    assert len(word) == 256 and set(word) == {"A", "B"}
    worst = 0
    sums = []
    for group in "AB":
        row = [x for x, label in zip(sizes, word) if label == group]
        assert len(row) == 128
        sums.append(sum(row))
        worst = max(worst, max(x - y for x, y in zip(accumulate(row), target[1:])))
    print("peak", worst, "totals", sums)
    assert (worst, sorted(sums)) == (peak, expected)


check("AB"*128, 1016, [331024, 333056])
check("ABBA"*64, 8, [332032, 332048])
check("BAAABBBB" + "AAAABBBB"*6 + "AABAABBA" + "ABBAABBA"*23 + "ABABABBA",
      24, [332039, 332041])
check("AAABBBBB" + "AAAABBBB"*5 + "AAABBBBB" + "AAAAABBA" + "ABBAABBA"*23 + "AABAABBB",
      88, [332040, 332040])
