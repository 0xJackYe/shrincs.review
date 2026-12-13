"""FND-015028. Run with python3 -I verify.py, assertions enabled."""
from hashlib import sha256
from itertools import combinations

def parent(i, left, right):
    # R1 zero public seed, height 255-i, type 18 and index zero.
    address = bytes([255-i]) + bytes(8) + bytes([18]) + bytes(12)
    return sha256(bytes(64) + address + left + right).digest()[:16]

def reference():
    # Synthetic public labels. Accumulate siblings in leaf-to-root order.
    labels = [sha256(str(i).encode()).digest()[:16] for i in range(256)]
    paths = [[] for _ in labels]
    def build(i):
        if i == 255:
            return labels[i]
        left = build(i+1)
        paths[i].append(left)
        for j in range(i+1, 256):
            paths[j].append(labels[i])
        return parent(i, left, labels[i])
    build(0)
    return labels, paths

def rebuild(c, labels, fixed, roots, old, limit):
    leaves = dict(fixed)
    reads = work = 0
    # Read only the selected siblings. The old first node is S[c].
    for i in range(c-1):
        if reads == limit or old is None:
            break
        if i not in leaves:
            leaves[i] = old[-1-i]
            reads += 1

    def leaf(i):
        nonlocal work
        if i in leaves:
            return leaves[i]
        work += 521
        return labels[i]

    path = []
    if c < 255:
        end = next((i for i in sorted(roots) if i > c), 255)
        node = roots[end] if end in roots else leaf(255)
        for j in range(end-1, c, -1):
            node = parent(j, node, leaf(j))
            work += 1
        path.append(node)
    path.extend(leaf(i) for i in reversed(range(c)))
    return path, work, reads

def check_paths():
    labels, paths = reference()
    fixed = {i: labels[i] for i in (*range(120,127), *range(247,254))}
    roots = {i: paths[i-1][0] for i in (127,254)}
    for limit, expected in [(0,125561), (121,62520), (122,62125)]:
        costs = []
        for c in range(256):
            old = paths[c-1] if c and limit else None
            path, work, reads = rebuild(c,labels,fixed,roots,old,limit)
            assert path == paths[c] and reads <= limit
            costs.append(work)
        print(limit, max(costs), costs.index(max(costs)))
        assert max(costs) == expected

LEAF = 521

def solve(n, slots, cold, warm, limit=240):
    # key = occupied slots, saved leaves, previous leaf saved
    # value = tightest pending allowance and a witness layout
    states = {(0, 0, False): (0, (), ())}
    for i in range(n):
        out = {}
        for (used, saved, prev), (remaining, leaves, roots) in states.items():
            earlier = i - saved
            fresh = max(earlier-limit, int(i > 0 and not prev))
            budget = min(cold-LEAF*earlier, warm-LEAF*fresh)
            if budget < 0:
                continue
            for leaf in (False, True):
                for root in ((False, True) if 0 < i < n-1 else (False,)):
                    cost = used + leaf + root
                    if cost > slots:
                        continue
                    residual = budget
                    if i and not root:
                        pay = LEAF*(not leaf) + (i < n-1)
                        residual = min(residual, remaining-pay)
                    key = cost, saved+leaf, leaf
                    if residual > out.get(key, (-1,))[0]:
                        out[key] = (residual, leaves+((i,) if leaf else ()),
                                    roots+((i,) if root else ()))
        states = out
        if not states:
            return None
    return next(iter(states.values()))[1:]

def direct(n, leaves, roots, limit=240):
    # For each target walk the sibling subtrees independently.
    cold = warm = 0
    for c in range(n):
        prior = set(range(c)).difference(leaves)
        supplied = min(limit, len(prior.intersection(range(max(0,c-1)))))
        work = len(prior)*LEAF
        for j in range(c+1, n):
            if j in roots:
                break
            work += LEAF*(j not in leaves) + (j < n-1)
        cold = max(cold, work)
        warm = max(warm, work-LEAF*supplied)
    return cold, warm

def check_bounds():
    for cold, warm, limit, possible in [
        (125560,62520,240,False), (125561,62124,240,False),
        (125561,62125,121,False), (125561,62125,122,True),
        (125561,62520,121,True), (125561,62520,120,False),
    ]:
        layout = solve(256,16,cold,warm,limit)
        assert bool(layout) == possible
        if layout:
            a,b = direct(256,*layout,limit)
            assert a <= cold and b <= warm
    checks = 0
    for n in range(2,10):
        for slots in range(4):
            layouts = []
            for k in range(slots+1):
                for choice in combinations(range(2*n-2),k):
                    layouts.append(([i for i in choice if i<n],
                                    [i-n+1 for i in choice if i>=n]))
            for limit in {0,n//2,n}:
                pairs = {direct(n,*layout,limit) for layout in layouts}
                for cold in {a for a,b in pairs}:
                    best = min(b for a,b in pairs if a <= cold)
                    assert solve(n,slots,cold,best,limit)
                    assert not solve(n,slots,cold,best-1,limit)
                    checks += 2
    print('small feasibility checks', checks)

if __name__ == '__main__':
    check_paths()
    check_bounds()
