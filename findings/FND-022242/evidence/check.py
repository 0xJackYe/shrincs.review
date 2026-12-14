"""Run with python3 -I check.py (Python 3.10+). No input files or imports."""


def bound(n, m, k):
    if m == 0:
        return n
    if m >= n:
        return 0
    size = n // (1 << (m.bit_length() - 1))
    return min(n - m, k * size, n - (m - k) * (size // 2))


def outside(n, cuts):
    """Heap indices. Bit i marks the boundary after leaf i."""
    ends = [0] + [i + 1 for i in range(n - 1) if cuts >> i & 1] + [n]
    required = set()
    for lo, hi in zip(ends, ends[1:]):
        for leaf in range(lo, hi):
            node, width = n + leaf, 1
            while node > 1:
                sibling = node ^ 1
                start = (sibling - n // width) * width
                if start + width <= lo or start >= hi:
                    required.add(sibling)
                node //= 2
                width *= 2
    return required


def enumerate_paths(n):
    # Every collection of nonempty adjacent ranges with at least one cut.
    requests = [(c.bit_count(), outside(n, c)) for c in range(1, 1 << (n - 1))]
    best = [[n] * n for _ in range(2 * n - 1)]
    # Only the public root is omitted. No requested path uses it as a sibling.
    layouts = 1 << (2 * n - 2)
    for saved in range(layouts):
        need = [0] * (2 * n)
        for node in range(2 * n - 1, 1, -1):
            if saved >> (node - 2) & 1:
                continue
            if node >= n:
                need[node] = 1 << (node - n)
            else:
                need[node] = need[2 * node] | need[2 * node + 1]
        peak = [0] * n
        for k, siblings in requests:
            leaves = 0
            for node in siblings:
                leaves |= need[node]
            peak[k] = max(peak[k], leaves.bit_count())
        m = saved.bit_count()
        for k in range(1, n):
            best[m][k] = min(best[m][k], peak[k])
    for m in range(n + 1):
        for k in range(1, n):
            if m:
                best[m][k] = min(best[m][k], best[m - 1][k])
            assert best[m][k] == bound(n, m, k), (n, m, k, best[m][k])
    print(f"{n} leaves: {layouts} layouts x {len(requests)} partitions passed")


def undominated(curves):
    # Sorting puts every possible strict componentwise improvement first.
    keep = []
    for curve in sorted(curves):
        if not any(all(a <= b for a, b in zip(old, curve)) for old in keep):
            keep.append(curve)
    return keep


def combine(left, right):
    # At most k cuts. Test all allocations inside the children, without
    # assuming the increments decrease. The last cut is at the midpoint.
    h = len(left)
    values = tuple(
        max(left[j] + right[k - j] for j in range(max(0, k - h + 1), min(h, k + 1)))
        for k in range(2 * h - 1)
    )
    return values + (values[-1],)


def check_trees(depth):
    # Index by slots used, then keep every incomparable worst-case curve.
    # A subtree with more slots than leaves can just keep all its leaves.
    trees = [[(1,)], [(0,)]]
    checked = 0
    for d in range(1, depth + 1):
        n = 1 << d
        candidates = [set() for _ in range(n + 1)]
        for a, lefts in enumerate(trees):
            for b in range(a + 1):
                for left in lefts:
                    for right in trees[b]:
                        curve = combine(left, right)
                        candidates[a + b].add(curve)
                        if a + b < n:
                            candidates[a + b + 1].add((0,) + curve[1:])
        trees = [undominated(group) for group in candidates]
        best = [n] * n
        for m, group in enumerate(trees):
            for k in range(1, n):
                best[k] = min(best[k], min(curve[k] for curve in group))
                assert best[k] == bound(n, m, k), (n, m, k, best[k])
                checked += 1
    print(f"Through {1 << depth} leaves: {checked} tree, slot and cut counts passed")


def example():
    n = 1 << 20
    examples = [(1024, 1024, 2048), (2046, 1024, 2048),
                (2047, 1024, 1536), (2048, 512, 1024)]
    for m, one, two in examples:
        # Split one 1024-leaf block into two 512-leaf blocks per extra slot.
        blocks = [1024] * (2048 - m) + [512] * (2 * (m - 1024))
        assert sum(blocks) == n
        assert len(blocks) == m
        assert blocks[0] == one == bound(n, m, 1)
        assert sum(blocks[:2]) == two == bound(n, m, 2)
        print(f"{m * 16} bytes: one cut {one}, two cuts {two}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active")
    for leaves in (2, 4, 8):
        enumerate_paths(leaves)
    check_trees(6)
    example()
