"""Integer checks for one known custom FXMSS transition. Python 3.10+."""
from collections import Counter
from itertools import combinations, product


def threshold(depth, extra, m, h=8):
    # First leaf count where m additional nodes can fail to match
    # an uncached balanced path of depth h. None means impossible.
    r = depth - 1 - m
    capacities = [1 << (j + extra) for j in range(r)]
    target = 1 << h
    assert 0 <= r < target
    if sum(capacities) < target:
        return None
    t = 1
    while sum(min(c, t) for c in capacities) < target:
        t += 1
    sizes = [min(c, t - 1) for c in capacities]
    for j in range(target - sum(sizes)):
        i = r - 1 - j
        assert sizes[i] == t - 1
        sizes[i] += 1
    return sizes + [t] * m


def path_cost(sizes, m):
    # Compute each whole sibling afresh or use its saved root.
    costs = sorted(521 * s + s - 1 for s in sizes)
    return sum(costs[:len(costs) - m])


def enumerate_sizes(depth, extra, h):
    # All ordered size lists, not just sorted ones.
    limits = [1 << (j + extra) for j in range(depth - 1)]
    first = [None] * depth
    budget = 521 * ((1 << h) - 1) + ((1 << h) - 1 - h)
    for sizes in product(*(range(1, n + 1) for n in limits)):
        cost = sum(522 * n - 1 for n in sizes)
        for m, n in enumerate(sorted(sizes, reverse=True)):
            if cost > budget:
                count = 2 + sum(sizes)
                if first[m] is None or count < first[m]:
                    first[m] = count
            cost -= 522 * n - 1
        assert cost == 0
    for m, actual in enumerate(first):
        witness = threshold(depth, extra, m, h)
        assert actual == (None if witness is None else 2 + sum(witness))


def tree(sizes, extra):
    """Build every position. Keys are (depth from root, index)."""
    depth = len(sizes) + 1
    nodes = {}

    def add(d, i, children):
        assert d <= depth + extra <= 255 and 0 <= i < 2**32
        assert (d, i) not in nodes
        nodes[d, i] = children

    def fill(d, i, n):
        if n == 1:
            add(d, i, ())
        else:
            add(d, i, ((d + 1, 2 * i), (d + 1, 2 * i + 1)))
            fill(d + 1, 2 * i, n // 2)
            fill(d + 1, 2 * i + 1, n - n // 2)

    add(1, 1, ())             # first leaf
    add(depth, 0, ())         # next leaf
    for d in range(depth):
        add(d, 0, ((d + 1, 0), (d + 1, 1)))
    for j, s in enumerate(sizes):
        fill(depth - j, 1, s)
    assert len(nodes) == 2 * (2 + sum(sizes)) - 1
    assert sum(not v for v in nodes.values()) == 2 + sum(sizes)
    assert Counter(c for pair in nodes.values() for c in pair) == Counter(set(nodes) - {(0, 0)})
    return nodes


def demands(nodes, depth, cache):
    # Match the ordinary bottom-up sibling list and allow any stored nodes.
    def visit(v):
        if v in cache:
            return 0
        if not nodes[v]:
            return 521
        return 1 + sum(visit(c) for c in nodes[v])

    # The first leaf (1,1) is already known, so stop just below it.
    return sum(visit((d, 1)) for d in range(depth, 1, -1))


def try_descendants():
    # Allow all nodes, including nested choices and ancestors of the target.
    for sizes in ([1, 2, 4], [2, 3, 1], [1, 1, 1, 3]):
        d = len(sizes) + 1
        nodes = tree(sizes, 1)
        for m in range(d):
            best = min(demands(nodes, d, set(x)) for x in combinations(nodes, m))
            assert best == path_cost(sizes, m)


def check_examples(extra):
    budget = 521 * 255 + 247
    assert budget == 133_102
    maximum = 245 + extra
    last = 0
    table = {}
    for m in range(254):
        sizes = threshold(254, extra, m)
        if m >= maximum:
            assert sizes is None
            continue
        assert sizes is not None and sizes == sorted(sizes)
        assert 1 <= sizes[0] <= sizes[-1] <= 65
        n = 2 + sum(sizes)
        assert last < n == 258 + m * sizes[-1]
        last = n
        nodes = tree(sizes, extra)
        keep = {(d, 1) for d in range(2, 2 + m)}
        cost = demands(nodes, 254, keep)
        assert cost == path_cost(sizes, m) > budget
        assert demands(nodes, 254, keep | {(2 + m, 1)}) <= budget
        table[m] = n

    assert last == (16_118, 16_183)[extra]
    assert cost == (133_623, 133_624)[extra]
    print("Maximum depth", 254 + extra, "first failing leaf counts by slots",
          {m: table.get(m) for m in (0, 16, 128, 240, 243, 244, 245, 246)})
    print("Last example", last, "leaves, peak requirement", maximum, "saved nodes")
    # Same leaf count and endpoints, with all excess leaves at depth-2 sibling.
    easy = [1] * 252 + [last - 254]
    nodes = tree(easy, extra)
    assert demands(nodes, 254, set()) > budget
    assert demands(nodes, 254, {(2, 1)}) == 252 * 521 < budget


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks are active.")
    try_descendants()
    for e in (0, 1):
        for d in range(2, 7):
            for h in (3, 4):
                enumerate_sizes(d, e, h)
        check_examples(e)
