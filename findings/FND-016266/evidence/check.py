"""FND-016266. Symbolic tree positions, Python 3.8+ standard library only."""
from functools import lru_cache
from itertools import combinations_with_replacement


def levels(depth, m, budget, copied):
    first = min(m, (budget + 1).bit_length() - 1)
    return range(first, depth, m if copied else m + 1)


def prediction(depth, m, budget, copied):
    return sum(1 << (depth - h) for h in levels(depth, m, budget, copied))


def exhaustive():
    """Eight leaves. Node 1 is the root and 8..15 are leaves."""
    paths = [[(i >> j) ^ 1 for j in range(3)] for i in range(8, 16)]
    tested = 0
    for copied in (False, True):
        # Enumerate all orders for evaluating each sibling subtree backwards.
        # Undo a parent operation by replacing that value with its two inputs.
        # Undo a load or generation by removing it. Direct reads need no slot.
        @lru_cache(None)
        def peak(saved, live):
            if not live:
                return 0
            choices = []
            for v in range(2, 16):
                if not (live & (1 << v)):
                    continue
                prev = live ^ (1 << v)
                if v < 8 and not (saved & (1 << v)):
                    children = 3 << (2 * v)
                    prev |= children if copied else children & ~saved
                choices.append(peak(saved, prev))
            return max(bin(live).count("1"), min(choices))

        def profile(root, saved):
            stack = [root]
            cached = fresh = 0
            while stack:
                v = stack.pop()
                if saved & (1 << v):
                    cached |= 1 << v
                elif v >= 8:
                    fresh += 1
                else:
                    stack.extend([2 * v, 2 * v + 1])
            live = 1 << root
            return fresh, peak(cached, live if copied else live & ~cached)

        best = {}
        for mask in range(1 << 14):
            saved = mask << 2
            costs = {v: profile(v, saved) for v in range(2, 16)}
            scratch = max(r for f, r in costs.values())
            work = max(sum(costs[v][0] for v in path) for path in paths)
            key = (scratch, work)
            best[key] = min(best.get(key, 15), bin(mask).count("1"))
            tested += 1
        for m in range(1, 4):
            for budget in range(8):
                optimum = min(n for (r, w), n in best.items() if r <= m and w <= budget)
                assert optimum == prediction(3, m, budget, copied)
    print("Eight-leaf layouts including both read modes", tested)


def prune(candidates):
    # Only keep layouts not dominated in all four costs.
    keep = []
    for c, f, r, w in sorted(candidates):
        if not any(F <= f and R <= r and W <= w for _, F, R, W in keep):
            keep.append((c, f, r, w))
    return keep


def optimize(depth, m, copied):
    # Cost for all paths *inside* the subtree is w. Its own value needs
    # f fresh leaves and r working values. c counts fixed saves.
    states = [(0, 1, 1, 0), (1, 0, int(copied), 0)]
    for h in range(1, depth + 1):
        next_states = set()
        answers = {}
        for (c, f, r, w), (C, F, R, W) in combinations_with_replacement(states, 2):
            work = max(w + F, W + f)
            cost = c + C
            # Stop here if h is the whole depth. No sibling is the public root.
            answers[work] = min(answers.get(work, cost), cost)
            # Otherwise this whole subtree is itself needed as a sibling.
            next_states.add((cost + 1, 0, int(copied), work))
            need = max(r, R) + int(r == R)
            if need <= m:
                next_states.add((cost, f + F, need, work))
        yield h, answers
        states = prune(next_states)


def all_depths():
    checked = 0
    for copied in (False, True):
        for m in range(1, 65):
            for depth, answers in optimize(64, m, copied):
                # The computed minimum can change only at a work cost in
                # answers. The prediction changes only at 2**j - 1.
                points = set(answers) | {(1 << j) - 1 for j in range(depth + 1)}
                index = sorted(answers, reverse=True)
                best = 1 << (depth + 1)
                for budget in sorted(points):
                    while index and index[-1] <= budget:
                        best = min(best, answers[index.pop()])
                    expect = prediction(depth, m, budget, copied)
                    assert best == expect, (copied, depth, m, budget, best, expect)
                    checked += 1
    print("Depth, buffer, read mode and budget checks", checked)


def example(saved, copied):
    """Emit the path bottom up. Track whole values during left-first recursion."""
    live = peak = fresh = reads = parents = 0

    def make(h, index):
        nonlocal live, peak, fresh, reads, parents
        if h in saved:
            reads += 1
            if not copied:
                return 0
        elif h == 0:
            fresh += 1
        else:
            left = make(h - 1, 2 * index)
            right = make(h - 1, 2 * index + 1)
            live -= left + right  # parent reuses one input if present
            parents += 1
        live += 1
        peak = max(peak, live)
        return 1

    # Level placement is uniform, so the counts do not depend on the target.
    target = 0xA50B3
    for h in range(20):
        occupied = make(h, (target >> h) ^ 1)
        live -= occupied
        assert live == 0
    count = sum(1 << (20 - h) for h in saved)
    return count, peak, fresh, reads, parents


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    cases = [
        ((9,), False, (2048, 10, 511, 2047, 2538)),
        ((9,), True, (2048, 11, 511, 2047, 2538)),
        ((9, 19), True, (2050, 10, 511, 1024, 1515)),
        ((10,), True, (1024, 10, 1023, 1023, 2026)),
        ((9, 18), True, (2052, 9, 511, 514, 1005)),
    ]
    print("Levels, copied, (saved nodes, peak slots, fresh leaves, reads, parents)")
    for saved, copied, expected in cases:
        got = example(saved, copied)
        print(saved, copied, got)
        assert got == expected
    exhaustive()
    all_depths()
