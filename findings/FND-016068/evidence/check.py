"""FND-016068. Formal node labels only. Requires Python 3, no input files."""

from functools import reduce
from itertools import combinations, combinations_with_replacement
from operator import xor


def close(known):
    """Eight leaves numbered 8..15. Each bit represents a distinct position."""
    for node in range(7, 1, -1):
        children = 3 << (2 * node)
        if known & children == children:
            known |= 1 << node
    return known


def single_slot(limit):
    # All XORs of non-root positions, including zero and all whole nodes.
    masks = set(range(0, 1 << 16, 4))
    # It suffices to try exactly limit fresh leaves since extras can be ignored.
    for target in range(8, 16):
        path = sum(1 << ((target >> j) ^ 1) for j in range(3))
        options = []
        for leaves in combinations(range(8, 16), limit):
            known = close(sum(1 << v for v in leaves))
            assert known & path != path
            # One equation can give a new node only if exactly one unknown
            # remains. Check which individual nodes would complete the path.
            good = set()
            for v in range(2, 16):
                if close(known | (1 << v)) & path == path:
                    good.add(1 << v)
            if good:
                options.append((known, good))
        masks = {m for m in masks if any((m & ~seen) in good for seen, good in options)}
    return masks


def whole_peak(cache):
    def generate(v):
        if v in cache:
            return 0
        if v >= 8:
            return 1
        return generate(2 * v) + generate(2 * v + 1)

    return max(sum(generate((t >> j) ^ 1) for j in range(3)) for t in range(8, 16))


def small():
    assert single_slot(3) == set()
    assert single_slot(4) == {(1 << 2) ^ (1 << 3)}
    print("One-slot XORs tested per limit", 1 << 14)
    for count in range(1, 5):
        placements = list(combinations_with_replacement(range(2, 16), count))
        normal = min(whole_peak(c) for c in placements)
        loss = min(max(whole_peak(c[:i] + c[i + 1:]) for i in range(count))
                   for c in placements)
        assert (normal, loss) == [(7, 7), (3, 7), (3, 5), (1, 3)][count - 1]
        print("Whole slots, placements, reliable peak, one-loss peak",
              count, len(placements), normal, loss)


def protect(payload):
    """Use slot zero for parity. Check every possible single missing word."""
    slots = [reduce(xor, payload)] + payload
    for i, wanted in enumerate(slots):
        survivors = slots[:i] + slots[i + 1:]
        assert reduce(xor, survivors) == wanted
    return slots


def upper(p):
    # Number each child by twice its parent, plus one for a right child.
    # An individual label is a unit vector, independent even of its children.
    pairs = protect([3 << (2 * v) for v in range(1, p)])
    roots = protect([1 << v for v in range(p, 2 * p)])
    assert (len(pairs), len(roots)) == (p, p + 1)
    height = p.bit_length() - 1
    for target in range(p, 2 * p):
        # The local block root is available for the pair method.
        this = 1 << target
        for level in range(height):
            v = target >> level
            peer = this ^ pairs[v // 2]
            assert peer == 1 << (v ^ 1)
            left, right = (peer, this) if v & 1 else (this, peer)
            assert left == 1 << (v & ~1) and right == 1 << (v | 1)
            this = 1 << (v // 2)  # ordered parent computation

        # The root method can skip the selected block altogether.
        ready = {v for v in range(p, 2 * p) if v != target and
                 roots[1 + v - p] == 1 << v}
        for v in range(p - 1, 0, -1):
            if 2 * v in ready and 2 * v + 1 in ready:
                ready.add(v)
        assert all(((target >> level) ^ 1) in ready for level in range(height))
        assert not any((target >> level) in ready for level in range(height + 1))
    print("Upper paths, checked single losses for pairs and roots", p, p, p + 1)


def lower(size):
    # All local paths. Start at the selected leaf's siblings and expand
    # their descendants. This must visit every leaf except the selected one.
    height = size.bit_length() - 1
    for target in range(size, 2 * size):
        stack = [(target >> j) ^ 1 for j in range(height)]
        seen = set()
        parents = 0
        while stack:
            v = stack.pop()
            if v >= size:
                seen.add(v)
            else:
                stack.extend((2 * v, 2 * v + 1))
                parents += 1
        assert seen == set(range(size, 2 * size)) - {target}
        assert parents == size - 1 - height
    print("Local offsets, other leaves, local parent hashes", size, size - 1, parents)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    small()
    upper(1024)
    lower(1024)
