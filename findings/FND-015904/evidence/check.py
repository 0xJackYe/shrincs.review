"""Count positions in synthetic full binary trees. Standard Python 3 only."""

from fractions import Fraction


def capacity(height, count, width=32):
    if count == 0:
        return 0
    bits = min(height, width)
    left = height - bits
    return left + sum(min(count, (left + 2) << j) for j in range(bits))


def small_trees(height, width):
    """Try stopping or splitting at each legal node, without using the bound."""
    def solve(depth, index):
        # Keys count all leaves and marked leaves. The root may not stop.
        best = {(1, 0): 0, (1, 1): 0} if depth else {}
        if depth == height or 2 * index + 1 >= 1 << width:
            return best
        left = solve(depth + 1, 2 * index)
        right = solve(depth + 1, 2 * index + 1)
        for (n, k), x in left.items():
            for (m, j), y in right.items():
                key = (n + m, k + j)
                # The edge into a child contributes once if the child has marks.
                value = x + y + (k > 0) + (j > 0)
                best[key] = max(best.get(key, -1), value)
        return best

    result = solve(0, 0)
    largest = (height - width + 2) << (width - 1)
    assert max(n for n, k in result) == largest
    for n in range(2, largest + 1):
        for k in range(1, n + 1):
            assert result[n, k] == min(n + k - 2, capacity(height, k, width))
    return sum(k > 0 for n, k in result)


def unrestricted():
    """Compute best increments on each fully expanded tree, retaining 256."""
    def join(left, right):
        gains = ([left[0] + 1] + left[1:] + [right[0] + 1] + right[1:])
        return sorted(gains, reverse=True)[:256]

    full = [0]
    for depth in range(1, 256):
        # The right subtree has at most 31 further edges after its first 1.
        if depth <= 32:
            side = full
        full = join(full, side)
        total = 0
        for k, gain in enumerate(full, 1):
            total += gain
            assert total == capacity(depth, k)


def ratios():
    tied, best = {}, {}
    for d in range(8, 256):
        least = sum((255 >> (d - i)) + 1 for i in range(1, d + 1))
        assert least == d + 502
        tied[d] = Fraction(capacity(d, 256), least)
        if d < 16:
            best[d] = Fraction(256 * d, least)
            continue
        base = capacity(d - 1, 256)
        assert base - capacity(d - 1, 255) >= 8
        best[d] = max(Fraction(base + b, least + b - 1) for b in range(1, 257))
    for bounds, depth, peak in ((tied, 62, Fraction(7678, 564)),
                                (best, 63, Fraction(7679, 565))):
        assert max(bounds.values()) == peak
        assert [d for d in bounds if bounds[d] == peak] == [depth]
        print("Peak bound", depth, peak)


def example(depth):
    # Start with paths up to depth 62. Take eight from each of 32 groups.
    starts = ["0" * j + "1" for j in range(30)] + ["0" * 30 + b for b in "01"]
    mixed = {s + format(x, "03b") + "0" * 28 for s in starts for x in range(8)}
    if depth == 63:
        mixed.remove("0" * 62)
        mixed.add("0" * 63)
    deep = {"0" * (depth - 8) + format(x, "08b") for x in range(256)}
    assert len(deep) == len(mixed) == 256

    # Split exactly the proper prefixes, adding both children of each split.
    parents = {s[:j] for s in mixed | deep for j in range(len(s))}
    children = {p + bit for p in parents for bit in "01"}
    leaves = children - parents
    assert "" in parents and parents - {""} <= children
    assert len(leaves) == len(parents) + 1
    assert mixed | deep <= leaves
    assert all(len(s) <= depth and int(s, 2) < 1 << 32 for s in children)
    longest = {s for s in leaves if len(s) == depth}
    assert deep <= longest

    def positions(sample):
        # Directly count (height, index) pairs in bottom-up order.
        siblings = {(255 - len(s) + j, (int(s, 2) >> j) ^ 1)
                    for s in sample for j in range(len(s))}
        edges = {s[:i] for s in sample for i in range(1, len(s) + 1)}
        assert siblings == {(255 - len(e), int(e, 2) ^ 1) for e in edges}
        return sum(map(len, sample)), len(siblings)

    def gains(node, eligible):
        if node in leaves:
            return [0] if node in eligible else []
        terms = []
        for bit in "01":
            child = gains(node + bit, eligible)
            if child:
                child[0] += 1
                terms.extend(child)
        return sorted(terms, reverse=True)[:256]

    saved = positions(mixed)
    baseline = positions(deep)
    assert sum(gains("", leaves)) == saved[1]
    widest = sum(gains("", longest))
    if depth == 63:
        assert longest == deep and widest == 565
        assert (len(leaves), saved, baseline) == (7672, (12153, 7679), (16128, 565))
    else:
        assert (len(leaves), len(longest), widest) == (7671, 286, 995)
        assert (saved, baseline) == ((12152, 7678), (15872, 564))
    print("Depth, leaves, longest", depth, len(leaves), len(longest))
    print("Entries and positions", saved, baseline, "best among longest", widest)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    cases = sum(small_trees(h, w) for h in range(1, 8) for w in range(1, h + 1))
    print("Tree size and sample size cases", cases)
    unrestricted()
    ratios()
    example(62)
    example(63)
