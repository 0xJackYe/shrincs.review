"""Integer tree check for FND-014754. Run with Python 3, assertions on.

For one fixed placement a profile is (root, path, root_loss, path_loss).
Root counts fresh leaves to supply this node to a caller. Path counts the
worst authentication path within this subtree. The last two coordinates
each allow one unavailable slot anywhere in this subtree.
"""


def keep(profiles):
    # At equal cost all four coordinates are minimized. Since the profiles
    # are sorted, a later one cannot dominate an earlier one.
    best = []
    for p in sorted(profiles):
        if not any(x[1] <= p[1] and x[2] <= p[2] and x[3] <= p[3]
                   for x in best):
            best.append(p)
    return best


def combine(x, y):
    a, b, c, d = x
    e, f, g, h = y
    # On a path only one child contains the target. An erasure also
    # belongs to only one child. Consider both choices independently.
    return (a + e, max(b + e, f + a),
            max(c + e, a + g), max(d + e, b + g, h + a, f + c))


def join(left, right, copies, limit):
    rows = [set() for _ in range(limit + 1)]
    for i, xs in enumerate(left):
        for j, ys in enumerate(right[:limit + 1 - i]):
            k = i + j
            for x in xs:
                for y in ys:
                    p = combine(x, y)
                    rows[k].add(p)
                    # Saving this root can never shorten a path below it.
                    if k + 1 <= limit:
                        rows[k + 1].add((0, p[1], p[0], p[3]))
                    if copies and k + 2 <= limit:
                        rows[k + 2].add((0, p[1], 0, p[3]))
    return [keep(row) for row in rows]


def solve(nleft, b, copies, limit):
    leaf = [[(1, 0, 1, 0)], [(0, 0, 1, 0)]]
    if copies:
        leaf.append([(0, 0, 0, 0)])
    spine = balanced = leaf
    for _ in range(nleft - 1):
        spine = join(spine, leaf, copies, limit)
    for _ in range(b):
        balanced = join(balanced, balanced, copies, limit)
    table = join(spine, balanced, copies, limit)
    return [(min(p[1] for p in row), min(p[3] for p in row))
            for row in table]


def toy(copies):
    # Independent exhaustive enumeration with the root at the empty string.
    # A saved position covers a leaf iff it is above that leaf (or equal)
    # and is not on the target path. No recursive cost rule is used here.
    from itertools import combinations, combinations_with_replacement

    leaves = ("000", "001", "01", "100", "101", "110", "111")
    nodes = sorted({t[:i] for t in leaves for i in range(len(t) + 1)})
    choose = combinations_with_replacement if copies else combinations

    def cost(saved):
        peak = 0
        for t in leaves:
            available = tuple(p for p in saved if not t.startswith(p))
            work = sum(u != t and not u.startswith(available) for u in leaves)
            peak = max(peak, work)
        return peak

    for k, expected in enumerate(solve(3, 2, copies, 4)):
        normal = lost = len(leaves)
        for saved in choose(nodes, k):
            if any(saved.count(p) > 2 for p in saved):
                continue
            intact = cost(saved)
            normal = min(normal, intact)
            worst = max([intact] + [cost(saved[:i] + saved[i + 1:])
                                    for i in range(k)])
            lost = min(lost, worst)
        assert expected == (normal, lost)


def first(curve, coordinate):
    return next(i for i, pair in enumerate(curve) if pair[coordinate] <= 255)


def check(b):
    blocks = 1 << (b - 8)
    limit = 2 * blocks + 3
    distinct = solve(255, b, False, limit)
    repeated = solve(255, b, True, limit)
    assert distinct[0] == repeated[0] == (254 + (1 << b),) * 2
    assert [row[1] for row in distinct[-3:]] == [382, 381, 255]
    answer = first(distinct, 0), first(distinct, 1), first(repeated, 1)
    assert answer == (blocks + 1, 2 * blocks + 3, 2 * blocks + 2)
    print(b, *answer)


if __name__ == "__main__":
    toy(False)
    toy(True)
    print("b reliable distinct_loss repeated_loss")
    for depth in range(8, 17):
        check(depth)
