"""Independent counts by direct masks through height 3 and by quarter at height 27."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from certificate import Box, check, join, leaf, make, PARAM, render


def explicit_small(h):
    # Heap indices start at zero. Build all reached nodes as a bit set,
    # without combining any cost summaries or propagating any price bounds.
    first = (1 << h) - 1
    nodes = 2*first + 1
    tips = range(first, nodes)
    branches = (1 << first) - 1
    tip_mask = ((1 << nodes) - 1) ^ branches
    paths, below = [], []
    for i in range(nodes):
        path = 1 << i
        while i:
            i = (i-1)//2
            path |= 1 << i
        paths.append(path)
    for j in range(nodes):
        below.append(sum(1 << i for i in range(nodes) if i != j and paths[i] >> j & 1))

    # Table of all nodes removed by the union of the stored, inactive cuts.
    removed = [0] * (1 << nodes)
    for cut in range(1, 1 << nodes):
        low = cut & -cut
        removed[cut] = removed[cut-low] | below[low.bit_length()-1]
    choices = [0] + [paths[i] for i in tips]
    choices += [paths[i] | paths[j] for i, j in combinations(tips, 2)]

    def by_summary(i, mask):
        keep = bool(mask >> i & 1)
        if i >= first:
            return leaf(keep)
        return join(by_summary(2*i+1, mask), by_summary(2*i+2, mask), keep)

    for mask in range(1 << nodes):
        read, calls = [], []
        for paths_used in choices:
            inactive = mask & ~paths_used
            visit = ~removed[inactive]
            fetched = (inactive & visit).bit_count()
            packet = (tip_mask & visit & ~inactive).bit_count()
            inner = (branches & visit & ~inactive).bit_count()
            read.append(33*packet + 32*fetched)
            calls.append(packet + inner)
            assert packet + fetched == inner + 1
        ends = 1 + len(tips)
        ref = Box(mask.bit_count(), read[0], max(read[1:ends]), max(read[1:]),
                  calls[0]+1, max(calls[1:ends])+1, max(calls[1:])+1)
        assert by_summary(0, mask) == ref, (h, mask, ref)
    return 1 << nodes, len(choices) << nodes


# These are depths from the root. Each quarter has a separate list.
FINE = (3, 10, 18)
COARSE = (2, 10, 18)
LAYOUTS = {
    'A': (COARSE,)*4,
    'B': (COARSE,) + (FINE,)*3,
    'C': (FINE,)*4,
    'D': ((3, 9, 18),)*4,
    'Omitted': ((10, 18),) + (FINE,)*3,
}
EXPECTED = {
    'A': (8421504, 66500, 3097),
    'B': (8421600, 62500, 2972),
    'C': (8421632, 58436, 2845),
    'D': (8405248, 70724, 3229),
    'Omitted': (8421568, 66564, 3099),
}


def representatives():
    # Within a quarter, flags are constant at each depth. Swaps below its
    # root preserve the layout. The highest differing bit specifies the orbit.
    starts = [i << 25 for i in range(4)]
    for x in starts:
        yield (x,), 1 << 25
        for i in range(25):
            yield (x, x + (1 << i)), 1 << (24+i)
    for x, y in combinations(starts, 2):
        yield (x, y), 1 << 50


def direct(group, targets):
    # Walk the actual node coordinates. Count one hash at each reached packet
    # or expanded branch. No charge for hashing a saved digest a second time.
    paths = {(d, i >> (27-d)) for i in targets for d in range(28)}
    pending = [(0, 0)]
    counts = Counter()
    while pending:
        d, i = pending.pop()
        if d >= 2 and d in group[i >> (d-2)] and (d, i) not in paths:
            counts['digest'] += 1
        elif d == 27:
            counts['packet'] += 1
        else:
            counts['branch'] += 1
            pending.extend([(d+1, 2*i), (d+1, 2*i+1)])
    assert counts['branch'] + 1 == counts['packet'] + counts['digest']
    return (4 + 33*counts['packet'] + 32*counts['digest'],
            counts['packet'] + counts['branch'] + 28)


def check_big():
    reps = list(representatives())
    n = 1 << 27
    assert len(reps) == 110 and sum(r for _, r in reps) == n*(n+1)//2
    for name, group in LAYOUTS.items():
        memory = 32*sum(1 << (d-2) for part in group for d in part)
        values = [direct(group, ids) for ids, _ in reps]
        actual = (memory, max(b for b, _ in values), max(w for _, w in values))
        assert actual == EXPECTED[name], (name, actual)
        print(name, *actual)


def check_certificates():
    proof = (Path(__file__).parent / 'Placement.lean').read_text(encoding='utf-8')
    assert proof.count(render().strip()) == 1
    for tag, (r, w, _, goal) in PARAM.items():
        rows = make(tag)
        assert rows[-1] == goal
        check(rows, r, w)
        print(tag, sum(map(len, rows)), 'bounds,', sum(len(x)**2 for x in rows[:-1]),
              'ordered pairs, both root choices checked')
        # The bound is tight. Increasing the required number of saved
        # digests by one in the cheapest box must break the certificate.
        bad = [goal[0]._replace(m=goal[0].m+1), *goal[1:]]
        try:
            check(rows[:-1]+[bad], r, w)
        except AssertionError:
            pass
        else:
            raise AssertionError('accepted a false storage claim')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python without optimization')
    check_certificates()
    for i in range(4):
        print('Height', i, 'layouts and visits', *explicit_small(i))
    check_big()
