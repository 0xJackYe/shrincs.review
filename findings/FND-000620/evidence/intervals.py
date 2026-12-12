"""Independent interval and storage checks. No hashes or keys."""
from collections import Counter


def siblings(target, height):
    """Split a range in half, saving the half away from the target."""
    start = 0
    for j in reversed(range(height)):
        mid = start + (1 << j)
        if target < mid:
            yield mid, j
        else:
            yield start, j
            start = mid
    assert start == target


def cover(target, height):
    """Check ordered sibling positions and exact coverage of all other units."""
    parts = list(siblings(target, height))
    assert len(parts) == height
    for start, j in parts:
        assert start == (((target >> j) ^ 1) << j)
    cursor = 0
    for start, j in sorted(parts + [(target, 0)]):
        assert start == cursor
        cursor += 1 << j
    assert cursor == 1 << height
    return parts


def trace(parts):
    """Reduce adjacent aligned intervals, yielding one step per input unit."""
    done = []
    for start, height in parts:
        stack = []
        for index in range(start, start + (1 << height)):
            before = len(done) + len(stack)
            x, j = index, 0
            while stack and stack[-1][1] == j:
                left, _ = stack.pop()
                assert left + (1 << j) == x
                assert left % (2 << j) == 0
                x, j = left, j + 1
            stack.append((x, j))
            yield before, j, len(done) + len(stack)
        assert stack == [(start, height)]
        done.append(stack.pop())
    assert done == parts


def verify(h):
    width = 1 << h
    # The same interval check applies to a target inside a block and
    # to a target block in the upper tree. Absolute positions only
    # translate aligned subtrees, leaving the stack heights unchanged.
    for t in range(width):
        parts = cover(t, h)
        assert [j for _, j in parts] == list(reversed(range(h)))
        if h <= 7:
            assert list(trace(parts)) == list(trace(cover(0, h)))
    path = list(trace(cover(width - 1, h)))
    root = list(trace([(0, h)]))
    assert len(path) == width - 1
    assert sum(m for _, m, _ in path) == width - 1 - h
    assert sum(m for _, m, _ in root) == width - 1
    # Charge one extra slot for a separate output digest.
    path_space = max(before + 1 for before, _, _ in path)
    root_space = max(before + 1 for before, _, _ in root)
    assert (path_space, root_space) == (h, h + 1)
    retained, peak, work = 0, 0, []
    lower = 521 * len(path) + sum(m for _, m, _ in path)
    prepare = 521 * len(root) + sum(m for _, m, _ in root)
    for i in range(width):
        held = path[i - 1][2] if i else 0
        retained = max(retained, h + held)
        peak = max(peak, h + held + path_space + 1)
        if i < len(path):
            before, extra, after = path[i]
            assert before == held and after <= h
            peak = max(peak, h + before + root_space + 1)
            work.append(lower + prepare + extra)
        else:
            assert held == h  # complete next path before handoff
            work.append(lower)
    assert (retained, peak) == (2 * h, 3 * h + 1)
    # The final block does no preparation. All other blocks have this trace.
    assert max(work) == lower + prepare + h - 1
    return retained * 16, peak * 16, max(work), Counter(work)


def main():
    for h in range(1, 8):
        verify(h)
    kept, peak, path_work, counts = verify(13)
    assert (kept, peak, path_work) == (416, 640, 8551924)
    assert counts[path_work] == 1
    assert sum(counts.values()) == 8192
    assert path_work + 7 + 32 + 240 + 65536 == 8617739
    # Spread whole jobs evenly using quotient and remainder.
    scores = []
    for r in range(27):
        w = 1 << r
        whole, rem = divmod((1 << (26 - r)) - 1, w)
        scores.append((w - 1 + w * (whole + bool(rem)), r))
    assert sorted(scores)[:2] == [(16383, 13), (20479, 12)]
    print("retained bytes, peak digest bytes, peak path work:", kept, peak, path_work)
    print("best two (peak fresh leaves, bottom height):", sorted(scores)[:2])


if __name__ == "__main__":
    main()
