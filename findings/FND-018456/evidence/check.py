"""First UXMSS authentication path, d = k*p - 1. Pure integer schedules."""

import sys


def tail(p, k, slots):
    r = p - 1
    if slots == p + 1:
        return r
    assert slots == p
    need = k - 2 + r * (r + 1) // 2
    return max(r, (need + r - 1) // r)


def construct(p, k, slots, cost):
    """Emit (finish, kind, worker). Worker r does one fewer leaf."""
    r = p - 1
    delay = [0] * r
    helper = 0
    limit = tail(p, k, slots)
    for row in range(1, k):
        for w in range(r):
            yield row * cost + delay[w], "leaf", w
        helper += cost
        yield helper, "leaf", r
        hashes = p - int(row == 1)
        if slots == p and row > 1:
            # Give one hash to any long worker with space in its final delay.
            w = next(i for i in range(r) if delay[i] < limit - r + i)
            delay[w] += 1
            yield row * cost + delay[w], "hash", w
            hashes -= 1
        for _ in range(hashes):
            helper += 1
            yield helper, "hash", r
    for w in range(r):
        yield k * cost + delay[w], "leaf", w
    for offset in sorted(delay):
        helper = max(helper, k * cost + offset) + 1
        yield helper, "hash", r


def replay(p, k, slots, cost, emit=False):
    """Check time, worker use and actual left/right dependencies in (depth, index)."""
    d = k * p - 1
    assert cost > d and min(p, k) >= 2
    leaves = [(d, 0)] + [(h, 1) for h in range(d, 1, -1)]
    ready = {}
    free = [0] * p
    peak = done = 0
    level = d
    if emit:
        print("worker start finish job depth index occupied")
    # At equal finish times a parent frees a slot before leaves are deposited.
    for end, kind, worker in sorted(construct(p, k, slots, cost)):
        start = end - (cost if kind == "leaf" else 1)
        assert free[worker] <= start
        free[worker] = end
        if kind == "leaf":
            node = leaves[done]
            done += 1
        else:
            assert level >= 2
            for index in (0, 1):
                arrival = ready.pop((level, index))
                assert arrival <= start
            level -= 1
            node = (level, 0)
        assert node not in ready
        ready[node] = end
        peak = max(peak, len(ready))
        assert peak <= slots
        if emit:
            print(worker, start, end, kind, *node, len(ready))
    assert done == d and ready == {(1, 0): end}
    assert end == k * cost + tail(p, k, slots)
    return end, peak


def search(n, p, slots, cost):
    """Breadth first, one time step per layer. No batching or load restrictions."""
    # State: unstarted leaves, live values, sorted remaining times of busy workers.
    states = {(n, 0, ())}
    seen = set(states)
    time = 0
    while states:
        if (0, 1, ()) in states:
            return time
        following = set()
        for todo, live, busy in states:
            free = p - len(busy)
            arrived = busy.count(1)
            active = tuple(x - 1 for x in busy if x > 1)
            for reduce_now in range(1 + int(free > 0 and live >= 2)):
                count = live - reduce_now + arrived
                if count <= slots:
                    for launch in range(min(todo, free - reduce_now) + 1):
                        jobs = active + (cost - 1,) * launch
                        following.add((todo - launch, count, jobs))
        states = following - seen
        seen.update(states)
        time += 1
    raise AssertionError("no schedule")


def check():
    count = faster = 0
    print("depth 255, workers | p slots | p+1 slots | steps saved")
    for p in range(2, 129):
        for k in range(2, 256 // p + 1):
            t, peak = replay(p, k, p, 521)
            u, extra_peak = replay(p, k, p + 1, 521)
            assert peak == p and extra_peak == p + int(k > 2)
            assert t >= u and (t > u) == (k > 2 + (p - 1) * (p - 2) // 2)
            if p * k == 256:
                print(p, t, u, t - u)
            count += 1
            faster += t > u
    print(count, "depth/worker pairs checked,", faster, "strict improvements")

    trials = 0
    for p, last_k in [(2, 8), (3, 5), (4, 3)]:
        for k in range(2, last_k + 1):
            n = p * k - 1
            for slots in (p, p + 1):
                for cost in (n + 1, n + 4):
                    optimum = search(n, p, slots, cost)
                    assert optimum == replay(p, k, slots, cost)[0]
                    trials += 1
    print(trials, "short-cost optima checked by exhaustive search")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run with assertions enabled")
    if len(sys.argv) == 1:
        check()
    elif len(sys.argv) == 4:
        depth, workers, capacity = map(int, sys.argv[1:])
        assert 3 <= depth <= 255 and 2 <= workers <= (depth + 1) // 2
        assert (depth + 1) % workers == 0 and capacity in (workers, workers + 1)
        replay(workers, (depth + 1) // workers, capacity, 521, emit=True)
    else:
        raise SystemExit("usage: check.py [depth workers slots]")
