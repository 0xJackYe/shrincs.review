"""Whole node values for one FXMSS root. Python 3.10+, standard library."""

from functools import lru_cache
from itertools import permutations


def bound(n, p, balanced):
    if not balanced:
        return 2 if p == 1 else n
    q = min(p, n // 2)
    return 2 + sum(min(1 << d, q) for d in range(n.bit_length() - 1)) - q


def bits(mask):
    while mask:
        low = mask & -mask
        yield low
        mask ^= low


def game(n, p, balanced):
    """Solve both the adaptive and the left-to-right launch games."""
    full = (1 << n) - 1
    # Each complete internal subtree saves one slot by combining its children.
    if balanced:
        blocks = [((1 << k) - 1) << i
                  for k in (2, 4, 8) if k <= n for i in range(0, n, k)]
    else:
        blocks = [(1 << k) - 1 for k in range(2, n + 1)]
    assert len(blocks) == n - 1
    waiting = [m.bit_count() - sum(m & b == b for b in blocks)
               for m in range(1 << n)]

    @lru_cache(None)
    def visit(done, active):
        todo = full ^ (done | active)
        if todo and active.bit_count() < p:
            launch = [visit(done, active | x) for x in bits(todo)]
            return min(a for a, _ in launch), launch[0][1]
        if not active:
            assert done == full
            return 0, 0
        # The next delivery can come from any worker. Count it before combining.
        now = waiting[done] + 1
        finish = [visit(done | x, active ^ x) for x in bits(active)]
        return max(now, max(a for a, _ in finish)), max(now, max(b for _, b in finish))

    result = visit(0, 0)
    visit.cache_clear()
    return result


def deliver(live, i, balanced):
    """Update an explicit set of (depth from root, index) for 256 leaves."""
    if balanced:
        d, j = 8, i
    else:
        d, j = (255, 0) if i == 0 else (256 - i, 1)
    peak = len(live) + 1
    while (d, j ^ 1) in live:
        live.remove((d, j ^ 1))
        d, j = d - 1, j // 2
    assert (d, j) not in live
    live.add((d, j))
    return peak


def witness(p, balanced):
    # For left-to-right launches, the last leaf of a group starts last.
    if balanced:
        q = min(p, 128)
        k = 1 << (q.bit_length() - 1)
        width = 256 // k
        slow = set(range(width - 1, 256, width))
        slow.update(i * width + width // 2 - 1 for i in range(q - k))
        assert len(slow) == q
    else:
        slow = {0} if p >= 2 else set()
    live, active = set(), set()
    launch = peak = 0
    for _ in range(256):
        while launch < 256 and len(active) < p:
            active.add(launch)
            launch += 1
        fast = active - slow
        assert fast or launch == 256
        i = min(fast or active)
        active.remove(i)
        peak = max(peak, deliver(live, i, balanced))
    assert live == {(0, 0)}
    return peak


def quartets(balanced):
    live = set()
    peak = 0
    for start in range(0, 256, 4):
        # The next group starts in the same state after all 24 orders.
        end = None
        for order in permutations(range(start, start + 4)):
            trial = live.copy()
            for i in order:
                peak = max(peak, deliver(trial, i, balanced))
            assert end is None or end == trial
            end = trial
        live = end
    assert live == {(0, 0)}
    return peak


if __name__ == "__main__":
    for balanced in (True, False):
        name = "BXMSS" if balanced else "UXMSS"
        sizes = (2, 4, 8) if balanced else range(2, 9)
        for n in sizes:
            for p in range(1, n + 1):
                expected = bound(n, p, balanced)
                assert game(n, p, balanced) == (expected, expected), (name, n, p)
        print(name, "adaptive and fixed launch games passed")
        peaks = [witness(p, balanced) for p in range(1, 257)]
        assert peaks == [bound(256, p, balanced) for p in range(1, 257)]
        grouped = quartets(balanced)
        assert grouped == (9 if balanced else 5)
        print(name, "256 leaves, p = 1, 2, 3, 4, 8, 128, 256",
              [peaks[p - 1] for p in (1, 2, 3, 4, 8, 128, 256)])
        print(name, "groups of four", grouped)
