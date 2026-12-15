"""Check a 125-size start with one cache replacement per signature.

Run with: python3 -I -S check.py   (standard library only, no input files)

Part 1 replays all 256 counters of one explicit 256-leaf tree with 16
saved node values and at most one replacement after each signature.
Part 2 evaluates the counting bound that rules out 128 or more sizes.
Part 3 searches every small tail tree exhaustively (the relaxed tail game).
"""

LEAF = 521          # SHA-256 compressions for one WOTS+C leaf public key
SLOTS = 16
R = 125             # leading counters whose sizes equal UXMSS-255
BLOCKS = [5, 4, 3, 3, 3, 5, 8, 9, 10, 11, 12, 13, 14, 15, 16]


class Node:
    def __init__(self, left=None, right=None):
        self.left, self.right, self.parent = left, right, None
        self.depth = self.index = None
        if left is not None:
            left.parent = right.parent = self
        self.leaves = 1 if left is None else left.leaves + right.leaves


def balanced(n):
    if n == 1:
        return Node()
    return Node(balanced(n - n // 2), balanced(n // 2))


def leaves_of(node, out):
    if node.left is None:
        out.append(node)
    else:
        leaves_of(node.left, out)
        leaves_of(node.right, out)
    return out


def build():
    """Return root, the leaves in counter order and the named nodes."""
    order, block_root, block_body, prefix = [], [], [], []
    tail = None
    for j, size in enumerate(BLOCKS):
        body, last = balanced(size - 1), Node()
        blk = Node(body, last)
        order += leaves_of(body, []) + [last]
        block_root.append(blk)
        block_body.append(body)
        tail = blk if tail is None else Node(tail, blk)
        prefix.append(tail)
    early = [Node() for _ in range(R)]
    node = tail
    for i in range(R - 1, -1, -1):
        node = Node(node, early[i])      # the left child continues
    root = node

    def place(v, depth, index):
        v.depth, v.index = depth, index
        if v.left is not None:
            place(v.left, depth + 1, 2 * index)
            place(v.right, depth + 1, 2 * index + 1)
    place(root, 0, 0)
    return root, early + order, early, tail, block_root, block_body, prefix


def path_work(target, cache):
    """Compressions for the authentication path, covered leaves, computed nodes."""
    cost = covered = 0
    computed = set()
    v = target
    while v.parent is not None:
        p = v.parent
        stack = [p.right if p.left is v else p.left]
        while stack:
            w = stack.pop()
            if w in cache:
                covered += w.leaves
                continue
            computed.add(w)
            if w.left is None:
                cost += LEAF
            else:
                cost += 1
                stack += [w.left, w.right]
        v = p
    return cost, covered, computed


def size_bytes(depth):
    return 531 + 16 * depth + (min(depth, 64) + 7) // 8


def replay():
    root, order, early, tail, block_root, block_body, prefix = build()
    k = len(BLOCKS) - 1
    assert len(order) == 256 == root.leaves and len(set(order)) == 256
    assert sum(BLOCKS) == 256 - R
    # Custom shape limits: height at most 255 and index below 2**32.
    assert max(v.depth for v in order) <= 255
    assert all(v.index < 2 ** 32 for v in order)
    # The first R sizes are those of UXMSS-255 (counter c at depth c + 1).
    assert all(order[c].depth == c + 1 for c in range(R))
    assert len({size_bytes(c + 1) for c in range(R)}) == R

    # Position of each tail counter: (block number, 1-based place in block).
    where = {}
    c = R
    for j, size in enumerate(BLOCKS):
        for i in range(1, size + 1):
            where[c] = (j, i)
            c += 1

    cache = set([tail, early[0]] + block_root[1:])
    assert len(cache) == SLOTS
    next_early = 1
    worst = (0, None)
    least_cover = 256
    writes = 0
    for c, target in enumerate(order):
        full, _, _ = path_work(target, set())
        assert full == 522 * 255 - target.depth
        cost, covered, computed = path_work(target, cache)
        assert 2 * cost < full, (c, cost, full)
        least_cover = min(least_cover, covered)
        worst = max(worst, (cost, c))
        # At most one replacement, by a node computed for this path.
        swap = None
        if c == R - 1:
            swap = (tail, early[next_early])
            next_early += 1
        elif c >= R:
            j, i = where[c]
            if i == BLOCKS[j] and j < k:
                swap = (block_root[j + 1], block_body[j])
            elif i == 1 and j >= 1:
                swap = (block_body[j - 1], prefix[j - 1])
            elif i == 2 and j >= 2:
                swap = (prefix[j - 2], early[next_early])
                next_early += 1
        if swap is not None:
            old, new = swap
            assert old in cache and new not in cache and new in computed, c
            cache.remove(old)
            cache.add(new)
            writes += 1
        assert len(cache) <= SLOTS
    return worst, least_cover, writes, max(v.depth for v in order)


def bound(budget, slots=SLOTS):
    """Largest tail the counting bound allows (one unit of overhead per event)."""
    return max(budget - p + sum(budget - 1 - i for i in range(p))
               for p in range(slots + 1) if p <= budget)


def closed_form(budget, slots=SLOTS):
    """Tail size reached by the block construction (overhead 2, then 3)."""
    best = budget                      # no saved tail node at all
    for k in range(1, min(slots, budget - 2) + 1):
        sizes = [budget - k, budget - k - 1] + [budget - k + j - 3 for j in range(2, k + 1)]
        if min(sizes) >= 1:
            best = max(best, sum(sizes))
    return best


# ---- Part 3: exhaustive tail game on small trees -------------------------

def shapes(n, memo={}):
    if n not in memo:
        if n == 1:
            memo[n] = [()]
        else:
            seen = set()
            for a in range(1, n // 2 + 1):
                for x in shapes(a):
                    for y in shapes(n - a):
                        seen.add(tuple(sorted((x, y), key=repr)))
            memo[n] = sorted(seen, key=repr)
    return memo[n]


def tail_game(shape, budget, slots):
    """True if some start, order and write policy visits every leaf with
    uncovered leaves (target included) + saved tail nodes <= budget."""
    left, right, parent, leaf_nodes = [], [], [], []

    def make(t):
        if t == ():
            left.append(-1); right.append(-1); parent.append(-1)
            leaf_nodes.append(len(left) - 1)
            return len(left) - 1
        a, b = make(t[0]), make(t[1])
        left.append(a); right.append(b); parent.append(-1)
        parent[a] = parent[b] = len(left) - 1
        return len(left) - 1
    root = make(shape)
    n, m = len(left), len(leaf_nodes)
    sibs = []
    for x in leaf_nodes:
        s, v = [], x
        while parent[v] >= 0:
            p = parent[v]
            s.append(right[p] if left[p] == v else left[p])
            v = p
        sibs.append(s)
    dead = set()
    full = (1 << m) - 1

    def step(x, cache):
        unc, comp, stack = 1, [], list(sibs[x])
        while stack:
            v = stack.pop()
            if cache >> v & 1:
                continue
            comp.append(v)
            if left[v] < 0:
                unc += 1
            else:
                stack += [left[v], right[v]]
        return unc, comp

    def go(seen, cache):
        if seen == full:
            return True
        if (seen, cache) in dead:
            return False
        held = [a for a in range(n) if cache >> a & 1]
        for x in range(m):
            if seen >> x & 1:
                continue
            unc, comp = step(x, cache)
            if unc + len(held) > budget:
                continue
            nxt = seen | 1 << x
            options = {cache}
            options.update(cache & ~(1 << a) for a in held)
            for b in comp:
                if len(held) < slots:
                    options.add(cache | 1 << b)
                options.update(cache & ~(1 << a) | 1 << b for a in held)
            if any(go(nxt, o) for o in options):
                return True
        dead.add((seen, cache))
        return False

    def starts(first, room, cache):
        if go(0, cache):
            return True
        return room > 0 and any(starts(v + 1, room - 1, cache | 1 << v)
                                for v in range(first, n) if v != root)
    return starts(0, min(slots, budget - 1), 0)


def small_cases():
    rows = []
    for budget, slots, m in [(3, 3, 3), (3, 3, 4), (4, 4, 5), (4, 4, 6), (5, 5, 7), (5, 5, 8)]:
        rows.append((budget, slots, m, any(tail_game(s, budget, slots) for s in shapes(m))))
    return rows


if __name__ == "__main__":
    worst, least_cover, writes, deepest = replay()
    print("replay ok: worst path cost", worst[0], "at counter", worst[1],
          "| fewest covered leaves", least_cover, "| writes", writes,
          "| deepest leaf", deepest)
    for r in (125, 126, 127, 128, 129):
        b = 144 - r
        print("r", r, "budget", b, "tail", 256 - r, "block construction reaches",
              closed_form(b), "counting bound", bound(b))
    assert closed_form(19) >= 131 and closed_form(18) < 130
    assert bound(17) >= 129 and all(bound(144 - r) < 256 - r for r in range(128, 143))
    for row in small_cases():
        print("tail game: budget %d slots %d leaves %d feasible %s" % row,
              "| block construction reaches", closed_form(row[0], row[1]))
