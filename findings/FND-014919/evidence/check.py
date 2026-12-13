"""Integer checks for FND-014919. Python 3, assertions enabled.

Positions are (depth from the root, index). A counter label is its
original position. No hashes, secrets or signature bytes are needed.
"""

from bisect import bisect_right
from collections import Counter
from itertools import combinations


def size(d):
    return 531 + 16 * d + (min(d, 64) + 7) // 8


def spine(d, i, bottom):
    leaves = set()
    while d < bottom:
        d += 1
        i *= 2
        leaves.add((d, i + 1))
    leaves.add((d, i))
    return leaves


def original(h):
    return spine(1, 0, h) | spine(1, 1, h)


def verify(tree, w, h):
    # Combine terminal pairs from the bottom. A node cannot be both an
    # input leaf and a parent, and every node needs its sibling.
    assert len(tree) == 2 * h
    assert all(1 <= d <= h and 0 <= i < 1 << min(w, d) for d, i in tree)
    below = set()
    for d in range(h, 0, -1):
        layer = {i for depth, i in tree if depth == d}
        assert not layer & below
        layer |= below
        assert all(i ^ 1 in layer for i in layer)
        below = {i // 2 for i in layer}
    assert below == {0}


def same_depth(h, w):
    result = set()
    second = 1
    for d in range(2, h + 1):
        children = {0, 1, 2 * second, 2 * second + 1}
        if d < h:
            second = 1 if (d - 1) % (w - 1) == 0 else 2 * second
            children -= {0, second}
        result.update((d, x) for x in children)
    return result


def exact(h, w):
    # Independent optimization. Retain the best score for each pair of
    # internal nodes. Try every way to choose the next pair, including
    # those with neither index zero nor index one.
    old = original(h)
    scores = {(0, 1): 0}
    for d in range(2, h + 1):
        step = {}
        for (x, y), score in scores.items():
            children = (2 * x, 2 * x + 1, 2 * y, 2 * y + 1)
            if children[-1] >= 1 << w:
                continue
            for active in combinations(children, 2 if d < h else 0):
                saved = sum((d, i) in old for i in children if i not in active)
                step[active] = max(step.get(active, -1), score + saved)
        scores = step
    return scores[()]


def most_positions(w):
    # Keep every position that fits except (128, 1). The right branch
    # ends at depth w. Replace (128, 1) by a tree of 256 - w leaves.
    tree = spine(1, 0, 255) | spine(1, 1, w)
    tree.remove((128, 1))
    x = 1
    for d in range(129, 144):
        x *= 2
        tree.add((d, x + 1))
    tree.update(spine(144, 2 * x, 128 + w - 1))
    # Start with 128 leaves at depth 151 and split some once.
    for j in range(128):
        i = (2 * x + 1) * 128 + j
        if j < 129 - 2 * w:
            tree.update([(152, 2 * i), (152, 2 * i + 1)])
        else:
            tree.add((151, i))
    return tree


def possible(old, w, bound):
    # A necessary test for retaining all but one encodable position.
    # Give the depth-w vacancy to the earliest moved counter. This
    # optimistically removes the largest demand on the replacement tree.
    lengths = [size(d) for d in range(256)]
    fixed = {(d, i) for d, i in old if i < 1 << w}
    missing = old - fixed
    for d, i in fixed:
        bottom = min(255, d + w - i.bit_length())
        if bottom <= d or size(bottom) + bound < size(255):
            continue
        moved = sorted(missing | {(d, i)})
        units = 0
        for depth, _ in moved[1:]:
            latest = bisect_right(lengths, size(depth) + bound) - 1
            units += 1 << (bottom - min(bottom, latest))
        if units <= 1 << (bottom - d):
            return True
    return False


def check():
    for w in range(2, 8):
        for h in range(w + 1, 19):
            tree = same_depth(h, w)
            verify(tree, w, h)
            assert Counter(d for d, i in tree) == Counter(d for d, i in original(h))
            expected = h + w - 1 - (h - 2) // (w - 1)
            assert len(tree & original(h)) == exact(h, w) == expected

    old = original(255)
    for w, count, peak in [(32, 278, 1537), (64, 314, 1024)]:
        fit = {(d, i) for d, i in old if i < 1 << w}
        equal = same_depth(255, w)
        near = most_positions(w)
        verify(equal, w, 255)
        verify(near, w, 255)
        assert len(fit) == 254 + w
        assert len(old & equal) == count
        assert fit - near == {(128, 1)}
        for tree, expected in [(equal, 0), (near, peak)]:
            # Leave every common position in place. Match the rest
            # in increasing order of depth, breaking ties by index.
            before, after = sorted(old - tree), sorted(tree - old)
            assert len(before) == len(after)
            delta = [abs(size(a) - size(b)) for (a, _), (b, _) in zip(before, after)]
            assert max(delta) == expected
        assert possible(old, w, peak)
        assert not possible(old, w, peak - 1)
        print(w, len(fit), len(old & equal), len(old & near), peak)


if __name__ == "__main__":
    check()
