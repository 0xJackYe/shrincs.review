"""Integer scheduling and counting only. No SHA-256, keys or messages."""

from collections import defaultdict
from math import comb
from random import Random


# First block that needs any byte of each tip after the cached prefix.
FIRST = tuple((22 + 16 * i) // 64 for i in range(32))


def rounds(lengths, workers):
    """Minimum rounds for the given remaining chain lengths and T_sf."""
    assert workers >= 1 and len(lengths) == 32 and sum(lengths) == 240
    assert all(0 <= x <= 15 for x in lengths)
    path = max(x + 9 - b for x, b in zip(lengths, FIRST))
    overlap = min(
        (workers - 1) * a + sum(min(x, max(0, b - a)) for x, b in zip(lengths, FIRST))
        for a in range(9)
    )
    return max(path, 9 + (240 - overlap + workers - 1) // workers)


def blocks():
    # Build the actual byte placement, including the end padding.
    tags = [-1] * 22
    for i in range(32):
        tags.extend([i] * 16)
    tags.extend([-1] * 9)
    tags.extend([-1] * (-len(tags) % 64))
    return [set(tags[k:k+64]) - {-1} for k in range(0, len(tags), 64)]


BLOCKS = blocks()
START = [next(j for j, tips in enumerate(BLOCKS) if i in tips) for i in range(32)]


def simulate(lengths, workers):
    # Hu's highest-level-first rule, using the unfinished operations.
    # A block waits for every tip that contributes bytes, including split tips.
    pending = list(lengths)
    block = elapsed = 0
    while block < len(BLOCKS):
        ready = [(x + len(BLOCKS) - START[i], i) for i, x in enumerate(pending) if x]
        if all(pending[i] == 0 for i in BLOCKS[block]):
            ready.append((len(BLOCKS) - block, -1))
        assert ready
        for _, i in sorted(ready, reverse=True)[:workers]:
            if i == -1:
                block += 1
            else:
                pending[i] -= 1
        elapsed += 1
    assert not any(pending)
    return elapsed


def cumulative(limit):
    """Count all ordered sum-240 arrays finishing within limit on eight workers."""
    assert 33 <= limit <= 37
    # Residual requirements for a = 7, ..., 0. The a = 8 test always passes.
    need = tuple(max(0, 240 - 8 * (limit - 9) - 7 * a) for a in range(7, -1, -1))
    # Each value packs the counts by total length in base 2**129.
    # All coefficients are at most 16**32, so there is no carry.
    table = {need: 1}
    for b in range(8, -1, -1):
        contribution = [tuple(min(x, j) for j in range(1, b + 1)) for x in range(16)]
        for _ in range(FIRST.count(b)):
            nxt = defaultdict(int)
            for req, ways in table.items():
                for x, effect in enumerate(contribution):
                    left = tuple(max(0, r - e) for r, e in zip(req, effect))
                    nxt[left] += ways << (129 * x)
            table = nxt
        if b:
            # No later position can contribute when a = b - 1.
            table = {r[1:]: ways for r, ways in table.items() if r[0] == 0}
    return (table[()] >> (129 * 240)) & ((1 << 129) - 1)


def count_slowest():
    # Separate, unpacked count using just the a = 2 test.
    table = {(0, 0): 1}
    for b in START:
        nxt = defaultdict(int)
        for (total, credit), ways in table.items():
            for x in range(min(15, 240 - total) + 1):
                new = credit + min(x, max(0, b - 2))
                if new <= 9:
                    nxt[total + x, new] += ways
        table = nxt
    return sum(table[240, j] for j in range(10))


def check_positions():
    # For any missing early and late position, exhibit a pair agreeing
    # everywhere else and requiring different numbers of rounds.
    for i in range(11):
        for j in range(11, 32):
            x = [0] * 32
            for k in range(11):
                if k != (i + 1) % 11:
                    x[k] = 15
            for b in (3, 4):
                group = [k for k in range(32) if START[k] == b and k != j]
                for k in group[:3]:
                    x[k] = 15
            assert rounds(x, 8) == simulate(x, 8) == 37
            x[i] -= 1
            x[j] += 1
            assert rounds(x, 8) == simulate(x, 8) == 36
    print("Pairs of omitted positions checked", 11 * 21)


def examples():
    # Select the 240 lowest levels among all possible steps.
    slots = sorted((9 - b + k, i) for i, b in enumerate(FIRST) for k in range(1, 16))
    fast = [0] * 32
    for _, i in slots[:240]:
        fast[i] += 1
    early = [15] * 16 + [0] * 16
    return fast, early, early[::-1]


def check():
    if not __debug__:
        raise SystemExit("Run without -O so the checks are enabled.")
    assert len(BLOCKS) == 9 and tuple(START) == FIRST
    fast, early, late = examples()
    assert rounds(early, 8) == 37 and rounds(late, 8) == 33
    print("Workers, minimum, maximum")
    for p in (1, 2, 4, 8, 12, 16, 24, 32):
        print(p, rounds(fast, p), rounds(early, p))

    rng = Random(21172)
    cases = [fast, early, late]
    for _ in range(128):
        order = early.copy()
        rng.shuffle(order)
        cases.append(order)
        while True:
            sample = [rng.randrange(16) for _ in range(31)]
            last = 240 - sum(sample)
            if 0 <= last <= 15:
                cases.append(sample + [last])
                break
    for p in range(1, 33):
        lo, hi = rounds(fast, p), rounds(early, p)
        for lengths in cases:
            t = simulate(lengths, p)
            assert lo <= t <= hi and t == rounds(lengths, p)
    print("Schedules checked", len(cases) * 32)
    check_positions()

    total = sum((-1)**k * comb(32, k) * comb(240 - 16*k + 31, 31) for k in range(16))
    print("Rounds, arrays, fraction")
    previous = 0
    for t in range(33, 38):
        current = cumulative(t)
        count = current - previous
        assert count > 0
        if t == 37:
            assert count == count_slowest() == 65520776924
        print(t, count, count / total)
        previous = current
    assert previous == total
    print("All arrays", total)


if __name__ == "__main__":
    check()
