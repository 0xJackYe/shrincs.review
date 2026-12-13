"""Count path work and signature sizes using only integer arithmetic.
Run with python3 -I -S check.py, with assertions enabled.
"""

from collections import Counter


def pareto(rows):
    # For equal leaf and slot counts a smaller value is better in every column.
    best = []
    for (u, w), d in sorted(rows.items()):
        if not any(v <= u and z <= w and e <= d for v, z, e in best):
            best.append((u, w, d))
    return best


def optimize():
    # A row gives the uncovered leaves seen from outside, the maximum
    # uncovered count for an inside target (including it), and the sum
    # of leaf depths from this root. Work in a relaxation with no address
    # width or depth constraints. The explicit witness checks both.
    trees = {1: {0: [(1, 1, 0)], 1: [(0, 1, 0)]}}
    for n in range(2, 137):
        candidates = [{} for _ in range(17)]
        for a in range(1, n // 2 + 1):
            b = n - a
            for i, left in trees[a].items():
                for j, right in trees[b].items():
                    k = i + j
                    if k > 16:
                        continue
                    for u, w, d in left:
                        for v, z, e in right:
                            worst = max(w + v, z + u)
                            # Even the 136-leaf tail allows at most 24-k
                            # uncovered leaves with k slots spent here.
                            if worst > 24 - k:
                                continue
                            total = n + d + e
                            rows = candidates[k]
                            key = (u + v, worst)
                            rows[key] = min(total, rows.get(key, total))
                            if k < 16 and worst <= 24 - (k + 1):
                                rows = candidates[k + 1]
                                key = (0, worst)
                                rows[key] = min(total, rows.get(key, total))
        trees[n] = {k: pareto(rows) for k, rows in enumerate(candidates) if rows}
    return trees


def minima(trees, n, slots=16):
    # Give all spare slots to the individual early leaves.
    result = {}
    for k, rows in trees[n].items():
        if k > slots:
            continue
        costs = [d for _, w, d in rows if n - w + (slots - k) >= 128]
        if costs:
            result[k] = min(costs)
    return result


def shapes(n):
    if n == 1:
        yield ("",)
    for i in range(1, n):
        for a in shapes(i):
            for b in shapes(n - i):
                yield tuple("0" + p for p in a) + tuple("1" + p for p in b)


def crosscheck(trees):
    # Enumerate ordered trees and subsets directly. A stored node covers
    # the leaves below it exactly when the target is outside that node.
    cases = 0
    for n in range(1, 7):
        by_slots = [{} for _ in range(2 * n)]
        for leaves in shapes(n):
            nodes = {p[:d] for p in leaves for d in range(len(p) + 1)}
            masks = [sum(1 << i for i, p in enumerate(leaves) if p.startswith(s))
                     for s in sorted(nodes)]
            depth = sum(map(len, leaves))
            for chosen in range(1 << len(masks)):
                stored = [m for j, m in enumerate(masks) if chosen >> j & 1]
                missing = []
                for i in range(n + 1):  # i = n stands for an external target
                    seen = 0
                    for m in stored:
                        if not (m >> i & 1):
                            seen |= m
                    missing.append(n - bin(seen).count("1"))
                key = (missing[-1], max(missing[:-1]))
                row = by_slots[len(stored)]
                row[key] = min(depth, row.get(key, depth))
                cases += 1
        for k, row in enumerate(by_slots):
            assert pareto(row) == trees[n][k]
    print("Small tree and cache combinations", cases)


def layout(slots):
    # Strings of left (0) and right (1) edges starting at the tree root.
    early = ["0" * i + "1" for i in range(120)]
    stem = "0" * 120
    if slots == 16:
        blocks = [(f"{i:03b}", 14) for i in range(6)]
        blocks += [(f"{i:04b}", 13) for i in range(12, 16)]
    else:
        assert slots == 17
        blocks = [(f"{i:04b}", 8 + (i >= 8)) for i in range(16)]
    saved = set(early[:slots - len(blocks)])
    late = []
    for path, size in blocks:
        root = stem + path
        saved.add(root)
        for i in range(8):
            node = root + f"{i:03b}"
            if i < size - 8:
                late.extend((node + "0", node + "1"))
            else:
                late.append(node)
    return early + sorted(late, key=lambda x: (len(x), x)), saved


def check_layout(slots):
    counters, saved = layout(slots)
    leaves = set(counters)
    parents = {p[:d] for p in leaves for d in range(len(p))}
    nodes = leaves | parents
    assert len(counters) == len(leaves) == 256 and len(parents) == 255
    assert not (leaves & parents) and saved <= nodes and len(saved) == slots
    assert all(p + bit in nodes for p in parents for bit in "01")
    assert all(len(p) <= 255 and int(p or "0", 2) < 2**32 for p in nodes)
    assert [len(p) for p in counters[:120]] == list(range(1, 121))

    def cost(node, use_cache):
        if use_cache and node in saved:
            return 0
        if node in leaves:
            return 521
        return 1 + cost(node + "0", use_cache) + cost(node + "1", use_cache)

    totals = []
    margins = []
    for p in counters:
        siblings = [p[:i] + ("1" if bit == "0" else "0") for i, bit in enumerate(p)]
        cold = sum(cost(s, False) for s in siblings)
        warm = sum(cost(s, True) for s in siblings)
        assert cold == 522 * 255 - len(p)
        assert 2 * warm < cold
        margins.append(cold - 2 * warm)
        totals.append(warm)

    def size(d):
        return 1 + 16 + (min(d, 64) + 7) // 8 + 2 + 512 + 16 * d

    distribution = Counter(map(len, counters[120:]))
    lengths = [size(len(p)) for p in counters]
    assert lengths == sorted(lengths) and max(lengths) == 2587
    assert sum(lengths[:120]) == 180616
    print(slots, "saved nodes, tail depths", dict(distribution))
    print("  total bytes", sum(lengths), "max cached work", max(totals),
          "min cold - 2 * warm", min(margins))
    return sum(lengths)


if __name__ == "__main__":
    trees = optimize()
    crosscheck(trees)
    for n in (135, 136):
        print(n, "remaining leaves, best relative depth sums", minima(trees, n))
    assert minima(trees, 135) == {}
    assert minima(trees, 136, slots=15) == {}
    assert minima(trees, 136) == {10: 980, 11: 983, 12: 984, 13: 983, 14: 980}
    assert check_layout(16) == 530720
    assert check_layout(17) == 530528
