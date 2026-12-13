"""Count logical authentication-path writes. Python 3, no file or network access."""

from itertools import permutations


def small_trees(limit):
    # One representative per unordered full binary tree, leaves as bit strings.
    trees = {1: [("",)]}
    for size in range(2, limit + 1):
        trees[size] = []
        for a in range(1, size // 2 + 1):
            b = size - a
            for left in trees[a]:
                for right in trees[b]:
                    if a == b and left > right:
                        continue
                    paths = tuple("0" + x for x in left) + tuple("1" + x for x in right)
                    trees[size].append(paths)
                    yield paths


def siblings(bits):
    # R1 sibling positions, in slots from root to leaf instead of wire order.
    index = int(bits, 2)
    return tuple((255 - depth, (index >> (len(bits) - depth)) ^ 1)
                 for depth in range(1, len(bits) + 1))


def bounds(paths, width=1):
    counts = {}
    for path in paths:
        for i in range(1, len(path) + 1):
            counts[path[:i]] = counts.get(path[:i], 0) + 1
    n = len(paths)
    assert len(counts) == 2 * n - 2
    internal = [k for p, k in counts.items() if k > 1 and len(p) % width == 0]
    return n + len(internal), n + sum(min(k, n + 1 - k) for k in internal)


def exhaustive():
    shapes = orders = 0
    for paths in small_trees(8):
        shapes += 1
        # Compare actual sibling slots. A shorter path drops the trailing slots.
        cache = [siblings(p) for p in paths] + [()]
        costs = {}
        for i, old in enumerate(cache):
            for j, new in enumerate(cache[:-1]):
                delta = [k for k, x in enumerate(new) if k >= len(old) or old[k] != x]
                costs[i, j] = [len({k // w for k in delta}) for w in (1, 2, 3)]
        low, high = [float("inf")] * 3, [0] * 3
        predicted = [bounds(paths, w) for w in (1, 2, 3)]
        hit_low = hit_high = False
        for order in permutations(range(len(paths))):
            a = b = c = 0
            i = len(paths)
            for j in order:
                x, y, z = costs[i, j]
                a += x
                b += y
                c += z
                i = j
            for w, value in enumerate((a, b, c)):
                low[w] = min(low[w], value)
                high[w] = max(high[w], value)
            hit_low |= (a, b, c) == tuple(v[0] for v in predicted)
            hit_high |= (a, b, c) == tuple(v[1] for v in predicted)
            orders += 1
        assert list(zip(low, high)) == predicted and hit_low and hit_high
    print("Small trees and orders", shapes, orders)


def global_max(n):
    # Optimize over every binary split, independently of the three-branch proof.
    # Include the incoming edge, except for the root of the entire tree.
    score = [0, 1]
    for k in range(2, n + 1):
        edge = 0 if k == n else min(k, n + 1 - k)
        score.append(edge + max(score[i] + score[k - i] for i in range(1, k)))
    return score[n]


def measure(paths, order):
    assert sorted(order) == list(range(len(paths)))
    old = ()
    slots = [0] * max(map(len, paths))
    sizes, pages = [], []
    for i in order:
        new = siblings(paths[i])
        changed = [j for j, value in enumerate(new)
                   if j >= len(old) or old[j] != value]
        for j in changed:
            slots[j] += 1
        sizes.append(len(changed))
        pages.append(len({j // 16 for j in changed}))
        old = new
    return sum(sizes), max(sizes), max(slots), sum(pages), max(pages)


def large():
    u = ["0" * i + "1" for i in range(255)] + ["0" * 255]
    b = [format(i, "08b") for i in range(256)]
    assert bounds(u) == (510, 16766)
    assert bounds(b) == (510, 2048)
    assert bounds(u, 16) == (271, 1287)
    assert bounds(b, 16) == (256, 256)
    assert global_max(256) == 16766
    natural = list(range(256))
    early_jump = [0] + list(range(255, 0, -1))
    alternate = [i for j in range(128) for i in (j, 128 + j)]
    capped = alternate[-2:] + alternate[:-2]
    jump = [128, 0, 255] + alternate[2:-2] + [127]
    print("Order, total, peak, busiest slot, total pages, peak pages")
    for name, tree, order, expected in [
        ("balanced", b, natural, (510, 8, 256, 256, 1)),
        ("spine", u, natural, (510, 2, 2, 271, 2)),
        ("spine jump", u, early_jump, (510, 255, 2, 271, 16)),
        ("balanced alternating", b, alternate, (2048, 8, 256, 256, 1)),
        ("spine capped", u, capped, (16766, 129, 129, 1287, 9)),
        ("spine maximum jump", u, jump, (16766, 255, 129, 1287, 16)),
    ]:
        result = measure(tree, order)
        print(name, *result)
        assert result == expected


if __name__ == "__main__":
    exhaustive()
    large()
