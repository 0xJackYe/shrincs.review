"""Minimum distinct FORS results retained across pauses. Integer jobs only."""

from functools import lru_cache
from math import inf
import sys


@lru_cache(None)
def tree(n, m):
    """Minimum saves inside a subtree of n equal blocks, excluding its own root."""
    if m == 0:
        return inf, ()
    if n == 1:
        return 1, ()
    # The first input must be a proper subtree. All later ones are smaller than n.
    return choose(n, m, n // 2)


@lru_cache(None)
def choose(remaining, m, largest):
    """Return a cost and a list of input sizes in evaluation order."""
    if not remaining:
        return 0, ()
    if not m:
        return inf, ()
    best = inf, ()
    for i in range(largest.bit_length()):
        size = 1 << i
        cost, _ = tree(size, m)
        rest = remaining - size
        later, order = choose(rest, m - 1, rest)
        if cost + 1 + later < best[0]:
            best = cost + 1 + later, (size,) + order
    return best


def schedule(first, n, m, block):
    """One (first leaf, leaf count) per interval, relative to this sibling."""
    if n == 1:
        yield first, block // 2
    else:
        _, order = tree(n, m)
        # Place long ranges first for alignment, then compute in the chosen order.
        starts = [None] * len(order)
        pos = first
        for i in sorted(range(len(order)), key=lambda j: -order[j]):
            starts[i] = pos
            pos += block * order[i]
        assert pos == first + block * n
        for i, size in enumerate(order):
            yield from schedule(starts[i], size, m - i, block)
    yield first, block * n


def replay(height, m, block=64, emit=False):
    """Compute each node not already available. Verify every pause separately."""
    leaves = 1 << height
    cap = 3 * block // 2
    if leaves < block:
        intervals = [(0, leaves)]
        predicted = 0
    else:
        predicted, _ = tree(leaves // block, m)
        if predicted == inf:
            return inf
        intervals = schedule(0, leaves // block, m, block)
    live, done = set(), set()

    def evaluate(start, size):
        node = (start, size)
        if node in live:
            live.remove(node)
            return 0
        assert node not in done
        done.add(node)
        if size == 1:
            return 2
        half = size // 2
        return evaluate(start, half) + evaluate(start + half, half) + 1

    total = saves = 0
    if emit:
        print("first_leaf leaf_count compressions newly_saved live_after")
    for start, size in intervals:
        assert start % size == 0 and 0 <= start < start + size <= leaves
        used = evaluate(start, size)
        assert 1 <= used <= cap
        total += used
        if size < leaves:
            live.add((start, size))
            saves += 1
        assert len(live) <= m
        if emit:
            print(start, size, used, int(size < leaves), len(live))
    assert not live and (0, leaves) in done and len(done) == 2 * leaves - 1
    assert total == 3 * leaves - 1 and saves == predicted
    return saves


def brute(height, cap, m):
    """Shortest path over ALL completed node sets, without assuming component order."""
    base = 1 << height  # binary heap numbering, root 1, leaves base .. 2*base-1

    def ideals(node):
        bit = 1 << node
        if node >= base:
            return [0, bit]
        partial = [a | b for a in ideals(2 * node) for b in ideals(2 * node + 1)]
        return partial + [max(partial) | bit]

    states = []
    for mask in ideals(1):
        work = live = 0
        for i in range(1, 2 * base):
            if mask & (1 << i):
                work += 1 + (i >= base)
                if i != 1 and not mask & (1 << (i // 2)):
                    live |= 1 << i
        if live.bit_count() <= m:
            states.append((work, mask, live))
    states.sort()
    costs = {0: 0}
    for i, (work, after, live) in enumerate(states[1:], 1):
        cost = inf
        for j in range(i - 1, -1, -1):
            old, before, _ = states[j]
            if work - old > cap:
                break
            if before & after == before:
                cost = min(cost, costs[before] + (live & ~before).bit_count())
        costs[after] = cost
    return costs[states[-1][1]]


def check():
    for height in range(4):
        for block in (2, 4, 8):
            for m in range(1, 5):
                assert replay(height, m, block) == brute(height, 3 * block // 2, m)
    print("48 exhaustive small checks passed")
    print("slots | saves by height 6 to 12 | total saves | bytes")
    previous = None
    for m in range(1, 65):
        counts = [replay(h, m) for h in range(13)]
        assert counts[:6] == [0] * 6
        total = 10 * sum(counts)
        assert (total == inf) == (m < 7)
        if m >= 7 and counts != previous:
            print(m, counts[6:], total, total * 16)
        previous = counts
    assert 10 * (1 + sum(3 * (1 << h) - 1 for h in range(13))) == 245610


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run with assertions enabled")
    if len(sys.argv) == 1:
        check()
    elif len(sys.argv) == 3:
        slots, height = map(int, sys.argv[1:])
        assert 1 <= slots <= 64 and 0 <= height <= 12
        if replay(height, slots, emit=True) == inf:
            print("infeasible")
    else:
        raise SystemExit("usage: check.py [slots sibling_height]")
