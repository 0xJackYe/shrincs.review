"""Check whole-chain schedule bounds by two simulators and a prefix search.

Only length multisets are used. Python standard library, no input files.
"""
from collections import Counter
from functools import lru_cache


def replay(width, jobs):
    """One round at a time. At ties refill in increasing lane order."""
    todo = iter(x for x in jobs if x)
    lanes = [0]*width
    elapsed = 0
    while True:
        for j, remaining in enumerate(lanes):
            if not remaining:
                lanes[j] = next(todo, 0)
        if not any(lanes):
            return elapsed
        lanes = [max(x-1, 0) for x in lanes]
        elapsed += 1


def example(groups, expected):
    m = len(groups)
    jobs = sorted(sum(groups, ()), reverse=True)
    assert all(sum(g) == 240//m for g in groups)
    assert len(jobs) <= 32 and min(jobs) > 0 and max(jobs) <= 15
    jobs.extend([0]*(32-len(jobs)))
    assert sum(15-s for s in jobs) == 240
    loads = [0]*m
    for s in jobs:
        loads[0] += s
        loads.sort()
    assert loads == expected and replay(m, jobs) == loads[-1]
    # Read the equal-length lanes' jobs by planned start time.
    starts = sorted((sum(g[:i]), lane, s)
                    for lane, g in enumerate(groups) for i, s in enumerate(g))
    assert replay(m, [s for t, lane, s in starts]) == 240//m
    print(m, "lanes", loads, "optimum", 240//m)


def packable(prefix, width, capacity):
    """Assign the prefix in all ways up to exchanging equal residual loads."""
    @lru_cache(maxsize=None)
    def fit(i, free):
        if i == len(prefix):
            return True
        s = prefix[i]
        for j, x in enumerate(free):
            if x < s or (j and x == free[j-1]):
                continue
            rest = sorted((*free[:j], *free[j+1:], x-s))
            if fit(i+1, tuple(rest)):
                return True
        return False

    result = fit(0, (capacity,)*width)
    fit.cache_clear()
    return result


def candidates(width, gap):
    """Search for any prefix ending with a job that could witness this gap."""
    least = (gap*width + width-2)//(width-1)
    average = 240//width
    counts = Counter()
    possible = []

    def visit(remaining, largest, loads, items):
        if len(items) >= 32:
            return
        for s in range(min(remaining, largest), least-1, -1):
            prefix = items + (s,)
            finish = loads[0] + s
            cap = finish - gap
            if cap >= average:
                # At least one lane must receive this many prefix jobs.
                k = (len(prefix)+width-1)//width
                if sum(prefix[-k:]) <= cap:
                    counts[s] += 1
                    if packable(prefix, width, cap):
                        possible.append(prefix)
            visit(remaining-s, s, tuple(sorted((*loads[1:], finish))), prefix)

    visit(240, 15, (0,)*width, ())
    print(width, "lanes, gap at least", gap, "last lengths", sorted(counts.items()),
          "packable prefixes", len(possible))
    return possible


if __name__ == "__main__":
    example([(15,)*4]*3 + [(12,)*5], [57, 57, 57, 69])
    example([(11, 11, 8)]*5 + [(10,)*3]*2 + [(8, 8, 7, 7)], [29]*6+[30, 36])
    assert not candidates(4, 10)
    assert candidates(4, 9) == [(15,)*12+(12,)*5]
    assert not candidates(8, 7)
