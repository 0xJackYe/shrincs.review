"""Count and export FXMSS leaf positions. No keys or signature operations."""

from itertools import combinations
from math import comb
import sys


def required(bits, pairs):
    """Integer masks for the empty set, participating bits and requested pairs."""
    singles = set(bits)
    for i, j in pairs:
        assert 0 <= i < j
        singles.update((i, j))
    return {0} | {1 << i for i in singles} | {(1 << i) | (1 << j) for i, j in pairs}


def leaf_count(depth, masks):
    return depth + 1 + sum((m & -m).bit_length() - 1 for m in masks if m)


def layout(depth, tests):
    """Split exactly those nodes with selected descendants. Yield (depth, index)."""
    ancestors = {(depth - k, x >> k) for x in tests for k in range(1, depth + 1)}
    for level, x in ancestors:
        for i in (2 * x, 2 * x + 1):
            if (level + 1, i) not in ancestors:
                yield level + 1, i


def best(depth, width, budget, all_bits):
    """Maximize the number of tested pairs under a whole-tree leaf budget."""
    best_plan = None
    for q in range(width if all_bits else 1, width + 1):
        left = budget - depth - 1 - comb(q, 2)
        if left < 0:
            break
        pairs = []
        for i, j in combinations(range(q), 2):  # nondecreasing smaller bit
            if left < i:
                break
            left -= i
            pairs.append((i, j))
        if best_plan is None or len(pairs) > len(best_plan[1]):
            best_plan = q, pairs
    return best_plan


def build(depth, width, budget, all_bits):
    plan = best(depth, width, budget, all_bits)
    if plan is None:
        raise ValueError("budget too small even for the required single bits")
    q, pairs = plan
    tests = required(range(q), pairs)
    leaves = sorted(layout(depth, tests))
    assert len(leaves) == leaf_count(depth, tests) <= budget
    assert len(tests) == 1 + q + len(pairs)
    assert {(depth, x) for x in tests} <= set(leaves)

    # Rebuild the tree bottom up. Every non-root node must have a sibling.
    levels = [set() for _ in range(depth + 1)]
    for level, x in leaves:
        assert 1 <= level <= depth and 0 <= x < (1 << min(level, width))
        levels[level].add(x)
    for level in range(depth, 0, -1):
        group = levels[level]
        assert all((x ^ 1) in group for x in group)
        parents = {x >> 1 for x in group}
        assert not parents.intersection(levels[level - 1])
        levels[level - 1].update(parents)
    assert levels[0] == {0}
    assert all(1 << i in tests for i in range(q))
    for i, j in pairs:
        assert all((a << i) + (b << j) in tests for a in range(2) for b in range(2))
    return tests, leaves, pairs


def check_small():
    """Enumerate arbitrary test sets, including those using nonzero fixed bits."""
    depth = 4
    positions = range(1 << depth)
    pairs = list(combinations(range(depth), 2))
    n = depth + len(pairs)
    cases = 1 << n
    fewest_tests = [99] * cases
    fewest_leaves = [99] * cases

    def complete(xs, h):
        if not xs or not h:
            return 1
        half = 1 << (h - 1)
        return complete({x for x in xs if x < half}, h - 1) + complete(
            {x - half for x in xs if x >= half}, h - 1)

    for raw in range(1, 1 << len(positions)):
        xs = {x for x in positions if raw >> x & 1}
        seen = 0
        for i in range(depth):
            if any(x ^ (1 << i) in xs for x in xs):
                seen |= 1 << i
        for k, (i, j) in enumerate(pairs, depth):
            a, b = 1 << i, 1 << j
            if any(x ^ a in xs and x ^ b in xs and x ^ a ^ b in xs for x in xs):
                seen |= 1 << k
        fewest_tests[seen] = min(fewest_tests[seen], len(xs))
        fewest_leaves[seen] = min(fewest_leaves[seen], complete(xs, depth))

    # Additional comparisons may come for free. Minimize over all supersets.
    for i in range(n):
        for need in range(cases):
            more = need | (1 << i)
            for counts in (fewest_tests, fewest_leaves):
                counts[need] = min(counts[need], counts[more])
    all_singles = (1 << depth) - 1
    for need in range(cases):
        singles = {i for i in range(depth) if need >> i & 1}
        wanted = [p for k, p in enumerate(pairs, depth) if need >> k & 1]
        masks = required(singles, wanted)
        assert fewest_tests[need] == len(masks)
        assert fewest_leaves[need] == leaf_count(depth, masks)
    for budget in range(depth + 1, 1 + (1 << depth)):
        for all_bits in (False, True):
            plan = best(depth, depth, budget, all_bits)
            possible = [bin(need >> depth).count("1") for need in range(cases)
                        if fewest_leaves[need] <= budget
                        and (not all_bits or need & all_singles == all_singles)]
            assert (None if plan is None else len(plan[1])) == max(possible, default=None)
    print("checked 65,535 selections, 1,024 requests and 24 budget cases")


def check():
    check_small()
    print("depth width pairs selected deepest total")
    for d, w in [(4, 4), (32, 32), (65, 32), (255, 32), (255, 64)]:
        total = d + 1 + comb(w, 2) + comb(w, 3)
        tests, leaves, pairs = build(d, w, total, True)
        deepest = sum(h == d for h, _ in leaves)
        assert len(pairs) == comb(w, 2)
        assert deepest == 2 * (w + comb(w - 1, 2))
        assert len(leaves) == total
        print(d, w, len(pairs), len(tests), deepest, total)
    # Exact cutoffs on either side of the 1,024-leaf example.
    for all_bits, count, limit in [(True, 143, 1024), (True, 144, 1028),
                                   (False, 155, 1022), (False, 156, 1029)]:
        assert len(best(255, 32, limit - 1, all_bits)[1]) < count
        assert len(best(255, 32, limit, all_bits)[1]) == count
    print("budget require_all pairs selected total")
    for budget in [752, 1024, 2048, 4096, 5712]:
        for all_bits in [True, False]:
            tests, leaves, pairs = build(255, 32, budget, all_bits)
            print(budget, all_bits, len(pairs), len(tests), len(leaves))


def export(depth, width, budget, mode):
    if not (1 <= depth <= 255 and 1 <= width <= min(64, depth)
            and 1 <= budget <= 2**64 and mode in ("all", "any")):
        raise ValueError("check depth, usable width, leaf budget and mode")
    tests, leaves, _ = build(depth, width, budget, mode == "all")
    print("counter,depth,height,index_hex,selected")
    for counter, (d, x) in enumerate(leaves):
        encoded = x.to_bytes((min(64, d) + 7) // 8, "big")
        selected = d == depth and x in tests
        print(counter, d, 255 - d, encoded.hex(), int(selected), sep=",")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run with assertions enabled")
    if len(sys.argv) == 1:
        check()
    elif len(sys.argv) == 5:
        export(*map(int, sys.argv[1:4]), sys.argv[4])
    else:
        raise SystemExit("usage: check.py [depth width leaf_budget all|any]")
