"""Public-data checks for FND-007259. Python 3.10+ standard library.

No keys or signing. The leaf labels are arbitrary 16-byte values. Every
inner hash uses the R1 FXMSS address and the R1 SHA-256 construction.
"""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations

LEAF = 521
N = 256
CUTS = tuple(range(16, 242, 15))


def parent(i, left, right):
    # S_i has height 255-i, index zero. Public seed is sixteen zero bytes.
    address = bytes([255-i]) + bytes(8) + bytes([18]) + bytes(12)
    return sha256(bytes(64) + address + left + right).digest()[:16]


def model():
    labels = [sha256(f"public leaf {i}".encode()).digest()[:16] for i in range(N)]
    # Standalone recursive construction. Keys are (height, node index).
    tree = {}
    def build(h, i):
        if i == 1:
            node = labels[254-h]
        elif h == 0:
            node = labels[255]
        else:
            node = parent(255-h, build(h-1, 0), build(h-1, 1))
        tree[h, i] = node
        return node

    root = build(255, 0)
    paths = []
    for c in range(N):
        h, i = (254-c, 1) if c < 255 else (0, 0)
        paths.append([tree[h+j, (i >> j) ^ 1] for j in range(255-h)])
    cache = {s: tree[255-s, 0] for s in CUTS}
    return labels, root, paths, cache


def assisted(c, labels, cache, old, take):
    # Use only the final 'take' siblings of a previously available path.
    counts = [0, 0]
    def fresh(j):
        counts[0] += 1
        return labels[j]

    assert 0 <= take <= max(0, len(old)-1)
    path = []
    if c < N-1:
        end = next((s for s in cache if s > c), N)
        node = cache[end] if end < N else fresh(N-1)
        for j in range(min(end, N-1)-1, c, -1):
            node = parent(j, node, fresh(j))
            counts[1] += 1
        path.append(node)
    path.extend(fresh(j) for j in range(c-1, take-1, -1))
    if take:
        path.extend(old[-take:])
    return path, counts[0]*LEAF + counts[1]


def check_paths():
    labels, root, paths, cache = model()
    checked = 0
    for c in range(N):
        # -1 represents no earlier path. Check every possible earlier path.
        for p in range(-1, c):
            old = paths[p] if p >= 0 else []
            got, _ = assisted(c, labels, cache, old, min(240, max(p, 0)))
            assert got == paths[c]
            checked += 1
    print("path pairs including missing history", checked)
    # Recover the root by walking each selected path in its wire order.
    for c, path in enumerate(paths):
        current = labels[c]
        for level, sibling in enumerate(path):
            pos = len(path)-1-level
            left, right = ((sibling, current) if level == 0 and c != 255
                           else (current, sibling))
            current = parent(pos, left, right)
        assert current == root
    print("synthetic root", root.hex())
    for w in (*range(1, 14), 256):
        costs, reads = [], []
        for c in range(N):
            p = max(0, c-w)
            old = paths[p] if c >= w else []
            end = next((s for s in CUTS if s > c), N)
            take = end-16 if w == 1 else min(p, 240)
            got, work = assisted(c, labels, cache, old, take)
            assert got == paths[c]
            costs.append(work)
            reads.append(16*take)
        if w <= 13:
            assert max(costs) == max(7830, 7308+521*w)
        print("distance, peak, sum of row costs, max bytes, sum of row bytes",
              w, max(costs), sum(costs), max(reads), sum(reads))


def placements(n, slots, cap, bandwidth, feasible_only=False):
    """Count all fixed placements at or below cap, for consecutive calls.

    Scan leaf positions from left to right. A pending request needs the
    remaining subtree S_i. Its remaining allowance must pay each uncached
    leaf and merge until a saved S_i ends the request. The smallest
    allowance dominates because every pending request needs the same S_i.
    A negative sentinel (-1) means there is no pending request.
    """
    states = {(0, 0, False, -1): 1}
    for i in range(n):
        out = defaultdict(int)
        for (used, saved, previous, budget), ways in states.items():
            # A path offers all previous leaves except i-1. Skip duplicates.
            need = max(int(i > 0 and not previous), i-saved-bandwidth)
            allowance = cap-LEAF*need
            if allowance < 0:
                continue
            for leaf in (0, 1):
                for spine in range(2 if 0 < i < n-1 else 1):
                    k = used+leaf+spine
                    if k > slots:
                        continue
                    new = allowance
                    if budget >= 0 and not spine:
                        left = budget-LEAF*(1-leaf)-int(i < n-1)
                        if left < 0:
                            continue
                        new = min(new, left)
                    out[k, saved+leaf, bool(leaf), new] += ways
        if feasible_only:
            # A larger allowance can always mimic a smaller one for the
            # same counts and last-leaf flag. Use only for yes/no queries.
            best = {}
            for used, saved, previous, residual in out:
                key = (used, saved, previous)
                best[key] = max(best.get(key, -1), residual)
            states = {(*key, residual): 1 for key, residual in best.items()}
        else:
            states = out
        if not states:
            return 0
    return sum(states.values())


def threshold(b):
    lo = max(7829, (255-16-b)*LEAF-1)
    hi = LEAF*(N-1)+N-2
    while hi-lo > 1:
        mid = (lo+hi)//2
        if placements(N, 16, mid, b, True):
            hi = mid
        else:
            lo = mid
    assert placements(N, 16, hi, b, True)
    assert not placements(N, 16, hi-1, b, True)
    return hi


def brute(n, k, bandwidth):
    # Direct set enumeration over all 2n-2 non-root nodes for small trees.
    counts = defaultdict(int)
    for size in range(k+1):
        for selection in combinations(range(2*n-2), size):
            chosen = set(selection)
            peak = 0
            for c in range(n):
                before = set(range(c))-chosen
                eligible = before & set(range(max(0, c-1)))
                cost = LEAF*(len(before)-min(len(eligible), bandwidth))
                for j in range(c+1, n):
                    if j < n-1 and n+j-1 in chosen:
                        break
                    cost += int(j < n-1) + LEAF*(j not in chosen)
                peak = max(peak, cost)
            counts[peak] += 1
    return counts


def check_optimum():
    tests = 0
    for n in range(2, 10):
        for k in range(4):
            for b in range(n):
                hist = brute(n, k, b)
                for cap in {x+d for x in hist for d in (-1, 0) if x+d >= 0}:
                    assert placements(n, k, cap, b) == sum(v for t, v in hist.items() if t <= cap)
                    assert bool(placements(n, k, cap, b, True)) == (min(hist) <= cap)
                    tests += 1
    print("small comparisons", tests)
    for k, cap, b, expected in [
        (16, 7829, 256, 0), (16, 7830, 256, 1),
        (16, 7837, 239, 0), (16, 7837, 240, 1), (15, 7837, 256, 0),
    ]:
        count = placements(N, k, cap, b)
        print("slots, cap, inputs, placements", k, cap, b, count)
        assert count == expected


if __name__ == "__main__":
    check_paths()
    check_optimum()
    for b, expected in [(0,125040), (32,108399), (64,91759), (128,58887),
                        (192,26609), (224,13026), (239,8349), (240,7830)]:
        result = threshold(b)
        assert result == expected
        print('bytes, optimal peak', 16*b, result)
