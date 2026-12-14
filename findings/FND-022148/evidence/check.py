"""Check archived ratio comparisons. Python 3.10+, standard library only.

For the complete check, supply an unmodified directory of jonasnick/shrincs-bench at
13dd66d11acad092b0bf2dae64c511eb5570bd67. Only the two data files are read.
With no argument, check the proof on small cases and the two rank examples.
"""
import argparse
import hashlib
import json
from decimal import Decimal
from itertools import combinations, permutations
from pathlib import Path


def millionths(x):
    value = x * 1_000_000
    assert value == int(value)
    return int(value)


def bounds(a, b):
    """Minimum and maximum counts of a < b over bijective pairings."""
    assert len(a) == len(b) and set(a).isdisjoint(b)
    events = [(x, 1) for x in a] + [(y, -1) for y in b]
    diff = lo = opposite = 0
    for _, step in sorted(events):
        diff += step
        lo = max(lo, diff)
        opposite = max(opposite, -diff)
    return lo, len(a) - opposite


def test_bounds():
    # Every relative order through five rounds, checked by direct matching.
    for n in range(1, 6):
        ranks = range(2 * n)
        for a in combinations(ranks, n):
            b = [v for v in ranks if v not in a]
            scores = [sum(x < y for x, y in zip(a, order))
                      for order in permutations(b)]
            assert bounds(a, b) == (min(scores), max(scores))


def position_bounds(a, b):
    # Each variant returns to the same position every six rounds.
    parts = [bounds(a[t::6], b[t::6]) for t in range(6)]
    return tuple(map(sum, zip(*parts)))


def test_examples():
    # Ranks in the combined list for each pair, in recorded round order.
    examples = [
        ([3, 8, 2, 9, 5], [7, 6, 1, 10, 4], [1, 4], (1, 4), (2, 2)),
        ([26, 15, 2, 11, 9, 18, 19, 10, 21, 5, 28, 25, 8, 29, 13],
         [14, 12, 7, 6, 23, 4, 3, 1, 16, 17, 20, 22, 30, 27, 24],
         [3, 5, 10, 13, 15], (1, 12), (4, 11)),
    ]
    for a, b, wins, free, fixed in examples:
        n = len(a)
        assert sorted(a + b) == list(range(1, 2 * n + 1))
        assert sorted(a)[n // 2] < sorted(b)[n // 2]
        assert [i + 1 for i in range(n) if a[i] < b[i]] == wins
        assert bounds(a, b) == free and position_bounds(a, b) == fixed


def compare(root, name, blob, groups, n):
    raw = (root / "results" / name).read_bytes()
    header = f"blob {len(raw)}".encode() + bytes([0])
    if hashlib.sha1(header + raw).hexdigest() != blob:
        raise ValueError(f"Unexpected Git blob for {name}")
    rows = [json.loads(line, parse_float=Decimal) for line in raw.splitlines()]
    assert len(rows) == groups * 6
    variants = [row["variant"] for row in rows[:6]]
    assert len(set(variants)) == 6

    def key(row):
        return tuple(row.get(k) for k in
                     ("set", "rep", "compiler", "path", "bytes", "signatures"))

    seen = set()
    reversals = []
    pairs = flexible = by_slot = fixed_reverse = leaders = 0
    worst_leader = n
    gap = None
    print(name)
    for start in range(0, len(rows), 6):
        block = rows[start:start + 6]
        group = key(block[0])
        assert group not in seen and all(key(row) == group for row in block)
        seen.add(group)
        assert [row["variant"] for row in block] == variants
        values = [[millionths(x) for x in row["rounds"]] for row in block]
        assert all(len(a) == n for a in values)
        med = [sorted(a)[n // 2] for a in values]
        printed = [millionths(row["bip340_per_verification"]) for row in block]
        order = sorted(range(6), key=med.__getitem__)
        assert all(abs(x - y) <= 500 for x, y in zip(med, printed))
        for i, j in combinations(order, 2):
            assert med[i] < med[j] and printed[i] < printed[j]
            pairs += 1
            a, b = values[i], values[j]
            closest = min(abs(x - y) for x in a for y in b)
            gap = closest if gap is None else min(gap, closest)
            assert closest > 1
            wins = [t for t, (x, y) in enumerate(zip(a, b), 1) if x < y]
            lo, hi = bounds(a, b)
            slot_lo, slot_hi = position_bounds(a, b)
            assert lo <= slot_lo <= len(wins) <= slot_hi <= hi
            flexible += 2 * lo < n < 2 * hi
            by_slot += 2 * slot_lo < n < 2 * slot_hi
            fixed_reverse += 2 * slot_hi < n
            if i == order[0]:
                leaders += 1
                worst_leader = min(worst_leader, lo)
            if 2 * len(wins) < n:
                lines = (start + i + 1, start + j + 1)
                reversals.append((*lines, wins))
                print("Lines", lines, "medians", med[i], med[j], "wins", wins,
                      "all", (lo, hi), "position", (slot_lo, slot_hi))
    counts = (pairs, flexible, by_slot, fixed_reverse, leaders, worst_leader, gap)
    print("Pairs, flexible, flexible by position, fixed opposite by position,"
          " leader pairs, fewest leader wins, smallest gap:", counts)
    return reversals, counts


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks are enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, nargs="?")
    root = parser.parse_args().checkout
    test_bounds()
    test_examples()
    if root is None:
        print("Small cases and both rank examples passed. Supply the checkout for all pairs.")
        raise SystemExit(0)
    older = compare(root, "i7-6700/results-i7-6700.jsonl",
                    "948a68063bdce79bef04af6b7eb3b88fb2ae458a", 60, 5)
    newer = compare(root, "i7-1280P/results-i7-1280P-cpu4.jsonl",
                    "f78b4524c10559599e258e7ac03f19368729de1c", 18, 15)
    assert older == ([(137, 136, [1, 4])], (900, 3, 0, 1, 300, 4, 32))
    assert newer == ([(18, 15, [3, 5, 10, 13, 15])], (270, 11, 6, 0, 90, 15, 21))
