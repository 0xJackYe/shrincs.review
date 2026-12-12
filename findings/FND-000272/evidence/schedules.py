"""Exact unit-compression schedules for the eight SHRINCS R1 keygen examples.

Python 3, standard library. No hash computations, key material or network.
The two roots share workers. A ready common seed midstate is assumed.
Run with --verify to build and check individual schedules for the examples.
"""
from collections import Counter
from array import array
import sys

ROWS = {"U31": 309054, "U255": 425982, "B5": 309054, "B8": 425982,
        "B10": 826878, "B12": 2430462, "B16": 34502142, "B20": 547649022}
MAXIMA = {"U31": (7, 2602), "U255": (5, 1321), "B5": (7, 4728),
          "B8": (6, 3197), "B10": (7, 7798), "B12": (6, 25519),
          "B16": (6, 223383), "B20": (6, 3177320)}


def profile(name):
    # A list of (depth, number of leaves, number of internal nodes).
    h = int(name[1:])
    if name.startswith("B"):
        return [(d, 0, 1 << d) for d in range(h)] + [(h, 1 << h, 0)]
    return [(0, 0, 1)] + [(d, 1, 1) for d in range(1, h)] + [(h, 2, 0)]


def cuts(name, stream):
    # Level 1 is an output root. Entries at level j have j-1 successors.
    counts = Counter()
    for shape, tips in (("B9", 35), (name, 32)):
        # SHA-256 requires at least nine padding bytes before rounding up.
        blocks = (22 + 16 * tips + 9 + 63) // 64
        first = Counter((22 + 16*i) // 64 if stream else 0 for i in range(tips))
        for d, leaves, merges in profile(shape):
            counts[d+1] += merges
            if not leaves:
                continue
            for t in range(blocks):
                counts[d + blocks - t] += leaves
                for offset in range(1, 17):
                    counts[d + blocks - t + offset] += leaves * first[t]
    result = []
    total = 0
    for j in range(max(counts), 0, -1):
        total += counts[j]
        result.append((j, total))
    assert total == ROWS[name]
    return result


def optimum(bounds, workers):
    assert workers > 0
    return max(j - 1 + (s + workers - 1)//workers for j, s in bounds)


def saturation(bounds):
    longest = bounds[0][0]
    need = max((s + longest - j)//(longest - j + 1) for j, s in bounds)
    assert optimum(bounds, need) == longest
    assert optimum(bounds, need - 1) > longest
    return need


def peak_saving(whole, streamed):
    """Maximum saving and its first witness, covering every positive m."""
    start = 1
    best = -1
    height = streamed[0][0]
    while True:
        time = optimum(streamed, start)
        gap = optimum(whole, start) - time
        assert 0 <= gap <= 8
        if gap > best:
            best, first = gap, start
        # The whole-input time cannot rise on this constant-time interval.
        # The final interval extends through every larger worker count.
        if time == height:
            return best, first
        # T(m) >= time iff some level satisfies m*(time-j) < S(j).
        last = max((s - 1)//(time - j) for j, s in streamed)
        assert last >= start and optimum(streamed, last) == time
        assert optimum(streamed, last + 1) < time
        start = last + 1


def simulate(name, stream, workers):
    # Independent construction from individual tree nodes. The next consumer
    # of each compression is the unique outgoing edge, or -1 at a root.
    consumer, level, missing = array('i'), array('H'), bytearray()

    def job(parent):
        index = len(consumer)
        consumer.append(parent)
        level.append(1 if parent < 0 else level[parent] + 1)
        missing.append(0)
        if parent >= 0:
            missing[parent] += 1
        return index

    def tree(parent, height, unbalanced, tips):
        if height > 0:
            root = job(parent)
            tree(root, height - 1, unbalanced, tips)
            tree(root, 0 if unbalanced else height - 1, unbalanced, tips)
            return
        # Tag each byte by its source tip, then split into compression blocks.
        message = [-1]*22 + [i for i in range(tips) for _ in range(16)]
        message.extend([-1]*(9 + (-(len(message) + 9)) % 64))
        assert len(message) % 64 == 0
        first_use = {}
        # Visit blocks backwards so earlier uses replace later ones.
        for start in reversed(range(0, len(message), 64)):
            parent = job(parent)
            for source in message[start:start+64]:
                if source >= 0:
                    first_use[source] = parent
        assert len(first_use) == tips
        for first_block in first_use.values():
            node = first_block if stream else parent
            for _ in range(16):
                node = job(node)

    tree(-1, 9, False, 35)
    tree(-1, int(name[1:]), name[0] == "U", 32)
    assert len(consumer) == ROWS[name]
    ready = [[] for _ in range(1 + max(level))]
    for i, need in enumerate(missing):
        if need == 0:
            ready[level[i]].append(i)
    tick = 0
    done = array('I', [0]) * len(consumer)
    remaining = len(consumer)
    high = len(ready) - 1
    while remaining:
        batch = []
        while len(batch) < workers and high:
            if ready[high]:
                batch.append(ready[high].pop())
            else:
                high -= 1
        assert batch and len(batch) <= workers
        tick += 1
        remaining -= len(batch)
        for i in batch:
            assert missing[i] == 0 and done[i] == 0
            done[i] = tick
            p = consumer[i]
            if p >= 0:
                missing[p] -= 1
                if missing[p] == 0:
                    ready[level[p]].append(p)
                    high = max(high, level[p])
    assert all(done[i] < done[p] for i, p in enumerate(consumer) if p >= 0)
    assert tick == optimum(cuts(name, stream), workers)
    return tick


def main():
    print("tree work span minimum_workers_whole minimum_workers_streamed",
          "max_rounds_saved first_workers_at_max")
    for name in ROWS:
        a, b = cuts(name, False), cuts(name, True)
        assert a[0][0] == b[0][0]
        peak = peak_saving(a, b)
        assert peak == MAXIMA[name]
        print(name, ROWS[name], a[0][0], saturation(a), saturation(b), *peak)
    small = [cuts(t, s) for s in (False, True) for t in ("B5", "U31")]
    flips = []
    for w in range(1, max(map(saturation, small)) + 1):
        a, b, c, d = (optimum(graph, w) for graph in small)
        if (a-b)*(c-d) < 0:
            flips.append(w)
    assert flips == [615, 620, 625, 634, 638, 642, 653, 660]
    print("32-leaf strict reversals", flips)
    assert [optimum(g, 615) for g in small] == [512, 511, 510, 511]
    assert [saturation(cuts("B8", s)) for s in (False, True)] == [25088, 19241]
    if "--verify" in sys.argv:
        for tree, m in (("B5", 615), ("U31", 615), ("B8", 19240), ("B8", 19241),
                        ("B8", 25087), ("B8", 25088), ("U255", 1576), ("U255", 1605),
                        ("U255", 2048), ("B8", 2048), ("B8", 3197),
                        ("B5", 4728), ("U31", 2602), ("U255", 1321)):
            print(tree, m, "whole/streamed ticks", *(simulate(tree, s, m) for s in (False, True)))


if __name__ == "__main__":
    main()
