"""Count ordered pairs of six benchmark variants. No external files or timings."""

from collections import Counter
from itertools import permutations

LABELS = tuple(range(6))


def shift(row, by):
    return tuple((v + by) % 6 for v in row)


def original(n):
    return [shift(LABELS, r) for r in range(n)]


def counts(rows):
    return Counter(pair for row in rows for pair in zip(row, row[1:]))


def check(rows):
    old = original(len(rows))
    assert all(tuple(sorted(row)) == LABELS for row in rows)
    assert all((a[0], a[-1]) == (b[0], b[-1]) for a, b in zip(old, rows))
    assert list(map(Counter, zip(*rows))) == list(map(Counter, zip(*old)))


def fill(columns, j=1):
    # The outer columns are fixed. Permute each inner column independently.
    if j == 5:
        yield list(zip(*columns))
        return
    for col in permutations(columns[j]):
        if any(col[r] in row for r, row in enumerate(zip(*columns[:j], columns[-1]))):
            continue
        yield from fill(columns[:j] + [col] + columns[j + 1:], j + 1)


def five():
    old = original(5)
    assert len(counts(old)) == 6
    distribution = Counter()
    best = []
    for rows in fill(list(zip(*old))):
        check(rows)
        score = len(counts(rows))
        distribution[score] += 1
        if score == 22:
            best.append(["".join(map(str, row)) for row in rows])
    assert sum(distribution.values()) == 168 and max(distribution) == 22
    assert sorted(best) == [
        ["024315", "135420", "253041", "340152", "412503"],
        ["034125", "142350", "253041", "315402", "420513"],
    ]
    print("Five rounds, distinct pairs and schedule counts", sorted(distribution.items()))


def fifteen():
    rows = [shift(row, r) for row in ((0, 2, 4, 3, 1, 5), (0, 3, 2, 4, 1, 5))
            for r in range(6)] + original(3)
    check(rows)
    old = original(15)
    assert len(counts(old)) == 6
    freq = counts(rows)
    assert Counter(freq.values()) == {2: 15, 3: 15}
    # Each unchanged round spends five of the six forward pairs' 18 uses.
    kept = sum(a == b for a, b in zip(old, rows))
    assert kept == (6 * 3) // 5 == 3
    print("Fifteen rounds, pair multiplicities", sorted(Counter(freq.values()).items()))
    print("Changed rounds", len(rows) - kept)


if __name__ == "__main__":
    five()
    fifteen()
