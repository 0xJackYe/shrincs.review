"""Check FND-014840 with Python 3.10+ and assertions enabled.

A request is (attachment depth, relative depth, bits needed locally).
All arithmetic is on positions. A path is a binary string from the root.
"""

from itertools import combinations_with_replacement, product


def forced(a, b, w):
    return max(0, a - max(0, w - b))


def minimum(requests, w):
    """Minimum number of leaves outside the requested subtrees, or None."""
    A = max(a for a, b, bits in requests)
    demand = [0] * (A + 1)
    for a, b, bits in requests:
        if a + b > 255 or bits > w:
            return None
        demand[forced(a, b, w)] += 1 << (A - a)
    used = 0
    for t in range(A, -1, -1):
        used += demand[t]
        if used > 1 << (A - t):
            return None
    return ((1 << A) - used).bit_count()


def construct(requests, w):
    """For feasible input, place each root and return all outside leaves."""
    groups = {}
    for i, (a, b, _) in enumerate(requests):
        groups.setdefault(forced(a, b, w), []).append((i, a))
    top = max(groups)
    free = {top: "0" * top}
    roots = [None] * len(requests)
    for t in range(top, -1, -1):
        if t < top:
            assert t + 1 not in free
            free[t + 1] = "0" * t + "1"
        for i, a in groups.get(t, []):
            d = max(k for k in free if k <= a)
            path = free.pop(d)
            while len(path) < a:
                assert len(path) + 1 not in free
                free[len(path) + 1] = path + "1"
                path += "0"
            roots[i] = path
    return roots, list(free.values())


def spine(b):
    return ["0" * j + "1" for j in range(b)] + ["0" * b]


def paths(a):
    return ["".join(p) for p in product("01", repeat=a)]


def explicit(options, w):
    """Independent search. Append each local path and test the actual index.

    Use a 16-bit mask for the depth-four positions below an attachment.
    Another bit set counts the proper ancestors needed to connect all roots.
    """
    choices = []
    for label, (a, leaves) in enumerate(options):
        for root in paths(a):
            if any(int(root + leaf, 2) >= 1 << w for leaf in leaves):
                continue
            width = 1 << (4 - a)
            mask = ((1 << width) - 1) << (int(root, 2) * width)
            parents = sum(1 << int("1" + root[:i], 2) for i in range(a))
            choices.append((label, mask, parents))

    best = {}

    def visit(start, labels, occupied, parents):
        if labels:
            # Treat each requested root as one leaf. Every full tree has
            # one more leaf than internal nodes. Missing siblings are leaves.
            extra = parents.bit_count() + 1 - len(labels)
            best[labels] = min(best.get(labels, extra), extra)
        if len(labels) == 4:
            return
        for j in range(start, len(choices)):
            label, mask, above = choices[j]
            if not occupied & mask:
                visit(j + 1, labels + (label,), occupied | mask, parents | above)

    visit(0, (), 0, 0)
    return best


def verify_leaves(leaves, w):
    assert all(1 <= len(p) <= 255 and int(p, 2) < 1 << w for p in leaves)
    ordered = sorted(leaves)
    assert not any(y.startswith(x) for x, y in zip(ordered, ordered[1:]))
    assert sum(1 << (255 - len(p)) for p in leaves) == 1 << 255


def check_small(w):
    shapes = [[""], paths(1), spine(2), ["0", "10", "11"],
              paths(2), spine(3), paths(3)]
    options = list(product(range(1, 5), shapes))
    best = explicit(options, w)
    count = 0
    for n in range(1, 5):
        for labels in combinations_with_replacement(range(len(options)), n):
            chosen = [options[i] for i in labels]
            requests = [(a, max(map(len, leaves)),
                         max(int(p or "0", 2) for p in leaves).bit_length())
                        for a, leaves in chosen]
            expected = best.get(labels)
            assert minimum(requests, w) == expected
            count += 1
            if expected is None:
                continue
            roots, extra = construct(requests, w)
            assert len(extra) == expected
            leaves = extra + [p + q for p, (_, local) in zip(roots, chosen)
                              for q in local]
            assert all(len(p) == a for p, (a, _) in zip(roots, chosen))
            verify_leaves(leaves, w)
    print("width", w, "multisets", count, "feasible", len(best))


def examples():
    # Three 32-leaf spines. Test the actual leaf positions for both widths.
    for depths, w, result in [([200, 200, 201], 32, None),
                             ([200, 201, 201], 32, 199),
                             ([200, 200, 201], 64, 200)]:
        req = [(a, 31, 1) for a in depths]
        assert minimum(req, w) == result
        if result is not None:
            roots, extra = construct(req, w)
            leaves = extra + [p + q for p in roots for q in spine(31)]
            assert len(leaves) == result + 96
            verify_leaves(leaves, w)
            print(w, depths, [int(p, 2) for p in roots], len(leaves))

    # Relax the grouping of the impossible three-spine example.
    loose = [(a + len(p), 0, 0) for a in (200, 200, 201) for p in spine(31)]
    assert minimum(loose, 32) == 200
    roots, extra = construct(loose, 32)
    assert len(extra) == 200
    assert all(len(p) == a for p, (a, _, _) in zip(roots, loose))
    verify_leaves(roots + extra, 32)

    # Balanced examples use only integer sizes. Check the cap separately.
    assert minimum([(200, 60, 60)], 64) is None
    assert minimum([(195, 60, 60)], 32) is None
    for n, extra in [(15, 192), (16, 191)]:
        assert minimum([(195, 60, 60)] * n, 64) == extra
        assert (n * (1 << 60) + extra <= 1 << 64) == (n == 15)
    assert minimum([(4, 60, 60)] * 16, 64) == 0
    assert minimum([(200, 32, 32)], 32) == 200
    assert minimum([(200, 33, 33)], 32) is None


if __name__ == "__main__":
    examples()
    for bits in range(1, 5):
        check_small(bits)
