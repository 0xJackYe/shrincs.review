"""Exact tests for the layout comparison. No external data or imports."""
from collections import Counter
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import comb


def pool(levels, ordered):
    nodes = [()]
    for _ in range(levels):
        pairs = product(nodes, repeat=2) if ordered else combinations_with_replacement(nodes, 2)
        nodes = [()] + list(pairs)
    return nodes[1:]


def words(tree, path=""):
    if not tree:
        yield path
        return
    yield from words(tree[0], path+"0")
    yield from words(tree[1], path+"1")


def canonical(depths):
    n = 1
    split = []
    for leaves in depths:
        split.append(n-leaves)
        assert split[-1] >= 0
        n = split[-1]*2
    assert n == 0

    def node(h, i):
        if i >= split[h]:
            return ()
        return (node(h+1, 2*i), node(h+1, 2*i+1))
    return node(0, 0)


@lru_cache(maxsize=None)
def polynomial(tree):
    if not tree:
        return {(0, 0): 1, (1, 0): 1}
    out = Counter()
    for (k, s), n in polynomial(tree[0]).items():
        for (l, t), m in polynomial(tree[1]).items():
            out[k+l, s+t+int(k>0)+int(l>0)] += n*m
    return dict(out)


def by_positions(paths):
    # Sibling identity = prefix with last edge exchanged, not the prefix
    # itself. Assign a distinct bit to every such identity.
    index = {}
    masks = []
    for path in paths:
        bits = 0
        for i, b in enumerate(path):
            sibling = path[:i]+("0" if b == "1" else "1")
            bits |= 1 << index.setdefault(sibling,len(index))
        masks.append(bits)
    sums = Counter()

    def record(j, used, mask):
        if j == len(masks):
            sums[used, mask.bit_count()] += 1
        else:
            record(j+1,used,mask)
            record(j+1,used+1,mask | masks[j])
    record(0,0,0)
    return dict(sums)


def multiply(a, b):
    result = Counter()
    for (k,s),v in a.items():
        for (l,t),w in b.items():
            result[k+l,s+t] += v*w
    return result


D = {(1,0): -1, (1,1): 2, (2,2): 1}
FACTOR = multiply({(0,0):1, (0,1):-1}, multiply(D,D))


def certificate(greedy, other, count):
    """Divide the difference by the claimed factor over the integers."""
    rest = Counter(greedy)
    rest.subtract(other)
    if not any(rest.values()):
        return 0
    terms = 0
    # The lowest power of x is 2. At that power the lowest power of y
    # is 0 with coefficient 1. Later terms never disturb a previous slot.
    for k in range(2,count+1):
        for j in range(2*count-1):
            a = rest[k,j]
            if not a:
                continue
            assert a > 0
            terms += 1
            for (s,t),v in FACTOR.items():
                rest[k+s-2,j+t] -= a*v
    assert not any(rest.values())
    return terms


def stop_loss(greedy, other, count):
    checks = 0
    for k in range(count+1):
        a = b = c = d = 0
        for j in range(2*count-2, -1,-1):
            # Before taking the mass at j, c and d are sums of (S-j)_+.
            assert c <= d
            checks += 1
            a += greedy.get((k,j),0)
            b += other.get((k,j),0)
            c += a
            d += b
        assert a == b == comb(count,k)
    return checks


def splits(tree):
    return {w[:j] for w in words(tree) for j in range(len(w))}


def from_splits(internal, word=""):
    if word not in internal:
        return ()
    return from_splits(internal, word+"0"), from_splits(internal, word+"1")


def below(s, x):
    return {w[len(x):] for w in s if w.startswith(x)}


def sibling(w):
    return w[:-1]+("0" if w[-1] == "1" else "1")


def side_condition(s, x, y):
    while x[:-1] != y[:-1]:
        if not below(s, sibling(x)) >= below(s, sibling(y)):
            return False
        x, y = x[:-1], y[:-1]
    return True


def move(s):
    # Try siblings first, then same-depth pairs from shallowest to deepest.
    pairs = [(u+"0", u+"1") for u in sorted(s)]
    children = sorted([a+c for a in s for c in ("0", "1")], key=lambda w: (len(w), w))
    pairs.extend((u, v) for i, u in enumerate(children)
                 for v in children[i+1:] if len(u) == len(v))
    for u, v in pairs:
        diff = below(s, v) - below(s, u)
        if diff:
            assert side_condition(s, u, v)
            changed = (s - {v+w for w in diff}) | {u+w for w in diff}
            assert splits(from_splits(changed)) == changed
            assert sorted(map(len, s)) == sorted(map(len, changed))
            return changed
    return s


def check_moves(tree, target, count):
    def rank(internal):
        # An earlier first change among the splits gives a smaller list
        # of (depth, binary path) positions and a larger bit string.
        return sorted((len(w), w) for w in internal)

    current = splits(tree)
    steps = 0
    while True:
        new = move(current)
        if new == current:
            break
        assert rank(new) < rank(current)
        certificate(polynomial(from_splits(new)), polynomial(from_splits(current)), count)
        steps += 1
        current = new
    assert from_splits(current) == target
    return steps


def compare(levels, ordered):
    forms = pool(levels,ordered)
    direct = comparisons = terms = different = moves = 0
    profiles = set()
    for tree in forms:
        paths = tuple(words(tree))
        n = len(paths)
        depths = Counter(map(len, paths))
        key = tuple(depths[h] for h in range(max(depths)+1))
        profiles.add(key)
        best = canonical(key)
        assert max(int(p,2) for p in words(best)) <= max(int(p,2) for p in paths)
        left, right = polynomial(best), polynomial(tree)
        moves += check_moves(tree, best, n)
        if ordered:
            assert right == by_positions(paths)
            direct += 2**n
        total = certificate(left, right, n)
        different += int(total>0)
        terms += total
        comparisons += stop_loss(left, right, n)
    print("height",levels,"ordered",ordered,"trees",len(forms),"profiles",len(profiles),
          "nonzero differences",different,"quotient terms",terms)
    print("individual moves", moves, "direct subsets",direct,"excess comparisons",comparisons)


def toy():
    results = []
    for leaves in [("000","001","010","011","10","11"),
                   ("00","010","011","10","110","111")]:
        d = by_positions(leaves)
        print("lengths at k=3",[(s,d.get((3,s),0)) for s in (5,6,7)])
        results.append([d.get((3,s),0) for s in (5,6,7)])
        assert sum(results[-1]) == 20
    assert results == [[0,12,8], [2,6,12]]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to run this check")
    toy()
    compare(4, True)
    compare(5, False)
