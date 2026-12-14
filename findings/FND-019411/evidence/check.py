"""Exact first-path schedules for UXMSS depth p*k-1. Python 3, standard library."""
from collections import deque
from itertools import chain
from sys import argv

C = 521


def pairs(n):
    return n * (n - 1) // 2


def extra(p, k, slots):
    r = p - 1
    b = p + 1 - slots
    needed = pairs(p) + pairs(b) + b * (k - 2)
    return max(r, (needed + r - 1) // r)


def construct(p, k, slots, cost):
    """Return one timeline per worker. Each entry is (start, name), in time order."""
    r, b = p - 1, p + 1 - slots
    jobs = [[] for _ in range(p)]
    # Offset from i * cost for each long worker's next completion.
    delay = [max(0, j + 1 - slots) for j in range(1, p)]
    offsets = (u for h in range(b, extra(p, k, slots))
               for u in range(h - 1, max(-1, h - r - 1), -1))
    short = 0
    for i in range(1, k + 1):
        for worker in range(r):
            jobs[worker].append(((i - 1) * cost + delay[worker], "leaf"))
        if i == k:
            # Combine the final arrivals one at a time as soon as possible.
            for x in sorted(delay):
                short = max(short, k * cost + x)
                jobs[r].append((short, "parent"))
                short += 1
            break
        jobs[r].append((short, "leaf"))
        short += cost
        if i > 1:
            # A worker can take consecutive slots without delaying anyone else.
            for u in sorted([next(offsets) for _ in range(b)]):
                worker = delay.index(u)
                jobs[worker].append((i * cost + u, "parent"))
                delay[worker] += 1
        for _ in range(r if i == 1 else p - b):
            jobs[r].append((short, "parent"))
            short += 1
    return jobs


def replay(jobs, depth, slots, cost, emit=False):
    """Use only the actual timelines, independent of the offset construction."""
    leaves, parents = [], []
    for worker, line in enumerate(jobs):
        available = 0
        for start, kind in line:
            assert start >= available
            available = start + (cost if kind == "leaf" else 1)
            if kind == "leaf":
                leaves.append((available, worker))
            else:
                assert kind == "parent"
                parents.append((start, worker))
    leaves.sort()
    parents.sort()
    assert len(leaves) == depth and len(parents) == depth - 1
    assert all(a[0] < b[0] for a, b in zip(parents, parents[1:]))
    # The first parent needs two leaves. Each next parent needs one more.
    for index, (start, _) in enumerate(parents):
        assert leaves[index + 1][0] <= start
    # Count parent completions before simultaneous leaf arrivals. New parents
    # starting at this boundary cannot free space until the next boundary.
    events = sorted(chain(((t, 1) for t, _ in leaves), ((s + 1, -1) for s, _ in parents)))
    live = peak = 0
    for _, change in events:
        live += change
        assert 1 <= live <= slots
        peak = max(peak, live)
    assert live == 1
    if emit:
        # Node coordinates use (height, index), in increasing completion order.
        base = 255 - depth
        listing = [(end - cost, w, "leaf", base + max(0, j - 1), int(j != 0))
                   for j, (end, w) in enumerate(leaves)]
        listing += [(s, w, "parent", base + j + 1, 0)
                    for j, (s, w) in enumerate(parents)]
        print("start worker job height index")
        for entry in sorted(listing):
            print(*entry)
    return parents[-1][0] + 1, peak


def shortest(p, d, cap, cost):
    """Breadth-first search, allowing idle steps and all feasible job starts."""
    start = (d, (), 0)
    todo, seen = deque([(0, start)]), {start}
    while todo:
        t, (left, busy, live) = todo.popleft()
        if left == 0 and not busy and live == 1:
            return t, len(seen)
        continuing = tuple(x - 1 for x in busy if x > 1)
        free = p - len(busy)
        for h in range(1 + int(free > 0 and live >= 2)):
            new = live - h + busy.count(1)
            if new > cap:
                continue
            for n in range(1 + min(left, free - h)):
                state = (left - n, continuing + (cost - 1,) * n, new)
                if state not in seen:
                    todo.append((t + 1, state))
                    seen.add(state)
    raise AssertionError("no schedule")


def check(p, k, slots, cost=C, emit=False):
    d = p * k - 1
    assert 2 <= p and 2 <= k and d <= 255 and 2 <= slots <= p + 1
    jobs = construct(p, k, slots, cost)
    end, peak = replay(jobs, d, slots, cost, emit)
    t = end - k * cost
    assert t == extra(p, k, slots) < cost
    # Check that one step less fails the bounds by direct summation.
    forced = sum(max(0, j - slots) for j in range(1, p + 1))
    forced += (k - 2) * (p + 1 - slots)
    assert t - 1 < p - 1 or sum(t - 1 - j for j in range(1, p)) < forced
    return end, peak


def main():
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    if len(argv) == 4:
        d, p, slots = map(int, argv[1:])
        if not (2 <= p <= 128 and 2 * p <= d + 1 <= 256
                and (d + 1) % p == 0 and 2 <= slots <= p + 1):
            raise SystemExit("Require d+1 = p*k <= 256, p,k >= 2 and 2 <= slots <= p+1")
        check(p, (d + 1) // p, slots, emit=True)
        return
    if len(argv) != 1:
        raise SystemExit("Usage: python3 -I evidence/check.py [depth workers slots]")
    cases = searches = states = 0
    for p in range(2, 129):
        for k in range(2, 256 // p + 1):
            d = p * k - 1
            for slots in range(2, p + 2):
                end, peak = check(p, k, slots)
                cases += 1
                if d == 255 and p == 4:
                    print(f"{slots} slots take {end} steps with peak {peak}")
                if d <= 11 and p <= 5:
                    best, seen = shortest(p, d, slots, d + 1)
                    assert check(p, k, slots, d + 1)[0] == best
                    searches += 1
                    states += seen
    assert cases == 20926
    print(cases, "schedules verified")
    print(searches, "small exhaustive searches,", states, "states visited")


if __name__ == "__main__":
    main()
