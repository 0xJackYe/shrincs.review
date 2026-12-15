"""Binary tree calculation. Run with python3 -I -B check.py (assertions on).

An integer is a leaf label. A pair is a full subtree. Early leaves have
labels -1 through -126. Each cache entry denotes one whole tree position.
This is a work count. It does not compute any hashes or generate keys.
"""
from collections import Counter
from functools import lru_cache

if not __debug__:
    raise RuntimeError("Run with assertions enabled")


def split(xs):
    if len(xs) == 1:
        return xs[0]
    i = len(xs)//2
    return split(xs[:i]), split(xs[i:])


@lru_cache(None)
def leaves(t):
    if isinstance(t, int):
        return frozenset([t])
    return leaves(t[0]) | leaves(t[1])


def design():
    # The first nine leaves of the tail.
    a = (0, 1)
    c = (2, 3)
    d = (4, 5)
    e = (6, (7, 8))
    f = (d, e)
    b = (c, f)
    initial = {a, c, d, f}
    blocks, labels = {}, {}
    start = 9
    for i in range(5, 17):
        size = i-1 if i in (5, 7, 9, 11, 13) else i
        labels[i] = list(range(start, start+size))
        start += size
        xs = labels[i]
        blocks[i] = (split(xs[:-1]), xs[-1])
        initial.add(blocks[i])
    assert start == 130

    # Store changes as (target, old, new). None in a change denotes an
    # early leaf. None for both old and new means keep all current values.
    plan = []

    def visit(x, old=None, new=None):
        plan.append((x, old, new))

    for i in range(1,127):
        visit(-i)
    visit(2, f)
    visit(7, None, 6)
    visit(8, 6)
    visit(6, d, (7,8))
    visit(4, (7,8), e)
    visit(5, c)
    visit(3, e, f)
    visit(0, f, b)

    x, y = a, b
    for i in (5, 7, 9, 11, 13):
        h, g = blocks[i], blocks[i+1]
        p = (x, y)
        spare = 2 if i < 13 else 6
        first, rest = labels[i][:-spare], labels[i][-spare:]
        visit(first[0], x, p)
        # The unvisited leaf 1 of the first pair supplies the short block.
        visit(1 if i == 5 else first[1], y)
        for t in first[1 if i == 5 else 2:-1]:
            visit(t)
        visit(first[-1], g)
        if i == 13:
            break

        # Make h's last two visits only after visiting all of g.
        x, y = (p, h), g
        group = labels[i+1]
        visit(group[0], h, x)
        for t in group[1:-1]:
            visit(t)
        visit(group[-1], None, g[0])
        visit(rest[0], g[0], g)
        visit(rest[1], p)

    # Block 13 hangs off the far side. Reuse it for two merges.
    for i in (14, 15, 16):
        g = blocks[i]
        merged = (p, g)
        if i < 16:
            for t in labels[i][:-1]:
                visit(t)
            visit(labels[i][-1], None, g[0])
            first, rest = rest[:3], rest[3:]
            visit(first[0], g[0], merged)
            visit(first[1], p)
            visit(first[2], blocks[i+1])
        else:
            for t in labels[i]:
                visit(t)
        p = merged
    assert rest == []
    root = (p, blocks[13])
    for i in range(126, 0, -1):
        root = (root, -i)
    return root, initial, plan

def check_tree():
    root, slots, plan = design()
    targets = [t for t, _, _ in plan]
    assert sorted(targets) == list(range(-126,130))
    assert len(slots) == 16
    loc = {}

    def locate(tree, depth, pos):
        assert tree not in loc and depth <= 255 and pos < 2**32
        loc[tree] = (depth, pos)
        if isinstance(tree, tuple):
            for bit, child in enumerate(tree):
                locate(child, depth+1, 2*pos+bit)
    locate(root, 0, 0)
    assert len(loc) == 511 and leaves(root) == frozenset(targets)
    assert slots <= loc.keys()
    costs, covered_counts, changed = [], [], []
    depths = [loc[t][0] for t in targets]
    assert depths[:126] == list(range(1,127)) and depths[126] != 127
    for n, (t, old, new) in enumerate(plan):
        made, hit = set(), set()

        def compute(node):
            if node in slots:
                hit.add(node)
                return 0
            made.add(node)
            if isinstance(node, int):
                return 521
            return 1 + compute(node[0]) + compute(node[1])

        path, cur = [], root
        while isinstance(cur, tuple):
            bit = int(t in leaves(cur[1]))
            path.append(cur[1-bit])
            cur = cur[bit]
        assert cur == t and len(path) == depths[n]
        actual = sum(map(compute, path))
        # Separate check via maximal saved subtrees missing the target.
        used = {node for node in slots if t not in leaves(node)}
        top = {v for v in used if not any(leaves(v)<leaves(w) for w in used)}
        assert top == hit
        covered = sum(len(leaves(v)) for v in top)
        cold = 522*255 - depths[n]
        assert actual == cold - 522*covered + len(top)
        assert covered >= 128 and 2*actual < cold, (n,t,covered,slots)
        costs.append(actual)
        covered_counts.append(covered)
        if old is None and new is None:
            continue
        if old is None:
            old = max(x for x in slots if isinstance(x, int) and x < 0)
        if new is None:
            new = max(x for x in made if isinstance(x, int) and x < 0)
        assert old in slots and new in made and new not in slots, (n,t)
        slots.remove(old)
        slots.add(new)
        changed.append(n)
        assert len(slots) == 16
    print("calls",len(plan),"changes",len(changed),"max depth",max(depths))
    print("largest index anywhere",max(p for _,p in loc.values()))
    print("least covered", min(covered_counts),"max cost",max(costs))
    print("calls covering 128 leaves",covered_counts.count(128))
    print("peak at counters",[n for n,v in enumerate(costs) if v==max(costs)])
    print("tail depths", sorted(Counter(depths[126:]).items()))

    # At the leaf boundaries either extremum suffices, for all depths.
    assert 2*(522*127-1) < 522*255-255
    assert 2*(522*128-128) > 522*255-1


def upper():
    # q, z and W are as in the proof. Rule out all choices directly.
    for q in range(1, 18):
        W = sum(17-q+i for i in range(1, q+1)) - 129
        if W < 0:
            continue
        candidates = [z for z in range(q+1)
                      if sum(17-q+i for i in range(1, z)) <= W]
        largest = max(candidates)
        print("q, W, largest z, required W", q, W, largest, 2*q-largest-2)
        assert W < 2*q-largest-2


check_tree()
upper()
