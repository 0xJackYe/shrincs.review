"""Check UXMSS path schedules using only integers. Run with python3 -I check.py."""

from bisect import bisect_right

C = 32 * (1 + 15) + (22 + 512 + 9 + 63) // 64
assert C == 521


def check_shape(d):
    # Each tuple describes an internal node. None is a leaf.
    tree = None
    for _ in range(d):
        tree = (tree, None)

    def visit(node):
        if node is None:
            return (1, 0), [[]]
        a, right_paths = visit(node[1])
        b, left_paths = visit(node[0])
        counts = (a[0] + b[0], a[1] + b[1] + 1)
        paths = [path + [b] for path in right_paths]
        paths.extend(path + [a] for path in left_paths)
        return counts, paths

    counts, paths = visit(tree)
    assert counts == (d + 1, d) and len(paths) == d + 1
    for counter, path in enumerate(paths):
        q = min(d, counter + 1)
        assert path == [(d - q + 1, d - q)] + [(1, 0)] * (q - 1)


def plan(d, q, p):
    """Return extra ticks and parent counts in reverse block order."""
    m = d - q
    k, r = divmod(d, p)
    if r:
        late = max(0, r - q + 1)
        return late, [late, m - late]

    h = min(p, k)

    def capacity(t):
        # Sum the independent per-offset upper bounds, capped at h.
        ramp = min(t, max(0, h - q))
        return ramp * q + ramp * (ramp - 1) // 2 + (t - ramp) * h

    lo, hi = -1, m
    while hi - lo > 1:
        mid = (hi + lo) // 2
        if capacity(mid) >= m:
            hi = mid
        else:
            lo = mid
    blocks = []
    left = m
    for b in range(h):
        take = min(left, max(0, hi - max(0, b + 1 - q)))
        blocks.append(take)
        left -= take
    assert left == 0
    return hi, blocks


def replay(d, q, p):
    """Construct each worker's timeline, then check every parent input."""
    extra, blocks = plan(d, q, p)
    k = (d + p - 1) // p
    r = d - (k - 1) * p
    deadline = k * C + extra
    leaves, parents = [], []
    for worker in range(p):
        now = 0
        count = k if worker < r else k - 1
        # If the last batch is short, use a worker with no last leaf
        # for the earlier block. In a full batch each block has its own worker.
        b = worker if r == p else {0: 0, r: 1}.get(worker)
        for i in range(1, count + 1):
            now += C
            leaves.append(now)
            if b is not None and b < len(blocks) and i == k - b:
                parents.extend(range(now, now + blocks[b]))
                now += blocks[b]
        assert now <= deadline
    leaves.sort()
    parents.sort()
    assert len(leaves) == d and len(parents) == d - q
    assert len(set(parents)) == len(parents)
    for j, start in enumerate(parents):
        assert bisect_right(leaves, start) >= j + 2
    assert max(leaves[-1], parents[-1] + 1 if parents else 0) == deadline
    return deadline


def search(d, q, p, cost):
    """Breadth first in single ticks, including intentional idle time."""
    # A state records the number of unstarted leaves, positive remaining
    # durations of busy workers, and completed parents. No batch assumptions.
    states = {(d, (), 0)}
    seen = set(states)
    elapsed = 0
    while states:
        following = set()
        for todo, busy, made in states:
            if not todo and not busy and made == d - q:
                return elapsed
            ready = d - todo - len(busy)
            can_hash = made < d - q and ready >= made + 2
            remaining = tuple(x - 1 for x in busy if x > 1)
            for parent in range(1 + int(can_hash)):
                free = p - len(busy) - parent
                for n in range(1 + min(free, todo)):
                    jobs = remaining + (cost - 1,) * n
                    following.add((todo - n, jobs, made + parent))
        states = following - seen
        seen.update(states)
        elapsed += 1
    raise AssertionError("no feasible schedule")


def main():
    small = played = positions = grouped = 0
    for d in range(1, 256):
        check_shape(d)
        positions += d + 1
        for p in range(1, d + 1):
            for q in range(1, d + 1):
                if d % p and d > 8 and d != 255:
                    # Check the two blocks by counts instead of expanding jobs.
                    ready = (d // p) * p
                    t, (late, early) = plan(d, q, p)
                    assert early == min(ready - 1, d - q) < C
                    assert early + late == d - q and t == late
                    grouped += 1
                    continue
                deadline = replay(d, q, p)
                played += 1
                if d <= 8:
                    k = (d + p - 1) // p
                    assert search(d, q, p, d + 1) == deadline - k * (C - d - 1)
                    small += 1
    print("positions", positions, "replays", played, "grouped", grouped, "searches", small)
    print("workers, first path, last path")
    for p in (1, 2, 3, 4, 8, 15, 16, 17, 85, 128, 255):
        print(p, replay(255, 1, p), replay(255, 255, p))


if __name__ == "__main__":
    main()
