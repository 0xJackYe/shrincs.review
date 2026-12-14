"""Exact finite checks for a returned-value probability comparison.

Uses only the Python standard library. No project code or input files.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product


def bound(hist, d, z, alphabet=2):
    """The one-parameter inequality, with exact rational arithmetic."""
    assert sum(hist.values()) == 1 and 0 < z < 1
    t = (1-z)**2 / (4*z)
    base = z + d*(1+2*z-3*z*z)/(4*z)
    extra = sum(p*t*(1-F(1, alphabet**k))/(t+F(1, alphabet**k))
                for k, p in hist.items())
    return base + extra


def fixed_example():
    counts = Counter(3-len(set(rows)) for rows in product(range(16), repeat=3))
    hist = {k: F(n, 16**3) for k, n in counts.items()}
    assert hist == {0: F(210, 256), 1: F(45, 256), 2: F(1, 256)}
    d = 1-F(15, 16)**3
    assert d == F(721, 4096)
    result = bound(hist, d, F(1, 4))
    assert result == F(7670321, 14483456)
    loss = sum(p*(1-F(1, 2**k)) for k, p in hist.items())
    # Bracket (d + sqrt(d*(4-3*d)))/2 + loss by squaring positive terms.
    lo, hi = F(56971, 100000), F(56972, 100000)
    assert 0 < 2*(lo-loss)-d
    assert (2*(lo-loss)-d)**2 < d*(4-3*d) < (2*(hi-loss)-d)**2
    assert result < lo
    print("16 rows", result, "repeat loss", loss)


def scalar_example():
    # In order: reject with no repeat, accept with no repeat, accept with one.
    p = (F(1, 12), F(2, 9), F(25, 36))
    ratio = (F(2), F(1, 2), F(4, 5))
    q = [x*r*r for x, r in zip(p, ratio)]
    d = F(1, 6)
    assert sum(p) == 1 and sum(q) == 1-d
    assert sum(x*(1-r)**2 for x, r in zip(p, ratio)) == d
    gap = p[1] + p[2] - q[1] - q[2]/2
    assert gap == bound({0: p[0]+p[1], 1: p[2]}, d, F(1, 3)) == F(23, 36)
    print("scalar equality", gap)


def measurement(table, first, kind):
    """Outcome weights with denominator 16 for one fixed binary table."""
    if kind == "none":
        return [(0, 16)]
    if kind == "two":
        addresses = (first, (first+1) % 4)
    else:
        assert kind == "four"
        addresses = range(4)
    # A uniform superposition, one phase query and a Walsh transform.
    width = len(addresses)
    result = []
    for out in range(width):
        amp = sum((-1)**(table[x] + bin(out & j).count("1"))
                  for j, x in enumerate(addresses))
        if amp:
            result.append((out, (16 // (width*width))*amp*amp))
    assert sum(w for _, w in result) == 16
    return result


def experiment(game, kind):
    """Enumerate first-column tables, row tapes and independent reply coins."""
    dist = Counter()
    bits = (0, 1)
    for start in product(bits, repeat=4):
        for i, j, k in product(range(4), repeat=3):
            for a, b, c in product(bits, repeat=3):
                table = list(start)
                if game != "fixed":
                    table[i] = a
                first = table[i]
                outcomes = measurement(table, i, kind)
                if game == "redraw" or (game == "once" and j != i):
                    table[j] = b
                second = table[j]
                for m, weight in outcomes:
                    same = (m & 1) == (first ^ second)
                    # A different column is touched only at this last call.
                    # Its previously unused bit is uniform in every game.
                    if not same or game == "redraw" or (game == "once" and k not in (i, j)):
                        last = c
                    else:
                        last = table[k]
                    calls = ((0, i, first), (0, j, second), (int(not same), k, last))
                    dist[calls, m] += weight
    total = 16 * 4**3 * 2**3 * 16
    assert sum(dist.values()) == total
    return {key: F(mass, total) for key, mass in dist.items()}


def projection(kind, fixed, once):
    """Compute the projected amplitudes backwards from the final table."""
    bits = (0, 1)
    real, second_moment = Counter(), Counter()
    loss, dist = F(0), F(0)
    # First column, independent last bit from another column, three rows.
    mass = F(1, 16 * 2 * 4**3)
    for table in product(bits, repeat=4):
        signs = [1-2*x for x in table]
        for i, j, k in product(range(4), repeat=3):
            if kind == "none":
                patterns = [[]]
            elif kind == "two":
                patterns = [[(i, 1), ((i+1) % 4, v)] for v in (1, -1)]
            else:
                patterns = [list(enumerate(row)) for row in (
                    (1, 1, 1, 1), (1, -1, 1, -1),
                    (1, 1, -1, -1), (1, -1, -1, 1))]
            for m, pattern in enumerate(patterns):
                same = (m & 1) == (table[i] ^ table[j])
                changed = {j, k} if same else {j}
                changed.discard(i)
                # A displaced independent fair sign averages to zero.
                # The cross terms vanish in the second moment.
                if kind == "none":
                    a = b = b2 = F(1)
                else:
                    width = len(pattern)
                    a = F(sum(v*signs[x] for x, v in pattern), width)
                    b = F(sum(v*signs[x] for x, v in pattern if x not in changed), width)
                    b2 = b*b + F(sum(x in changed for x, _ in pattern), width**2)
                for other_bit in bits:
                    last = table[k] if same else other_bit
                    calls = ((0, i, table[i]), (0, j, table[j]), (int(not same), k, last))
                    real[calls, m] += mass*a*a
                    second_moment[calls, m] += mass*b2
                    dist += mass*(a-b)**2
                    loss += mass*(b2-b*b)
    assert {k: p for k, p in real.items() if p} == fixed
    assert {k: p for k, p in second_moment.items() if p} == once
    cap = 0 if kind == "none" else 1-F(3, 4)**3
    assert 0 <= dist <= cap and 0 <= loss <= cap
    expected = {"none": 0, "two": F(11, 64), "four": F(33, 128)}
    assert dist == loss == expected[kind]
    print("projected squared distance", dist, "lost mass", loss)


def adaptive(kind):
    p, c, r = (experiment(game, kind) for game in ("fixed", "once", "redraw"))
    hist, other = Counter(), Counter()
    distance = F(0)
    for key in p.keys() | c.keys() | r.keys():
        calls, _ = key
        k = 3-len({(z, i) for z, i, value in calls})
        a, b, y = p.get(key, 0), c.get(key, 0), r.get(key, 0)
        hist[k] += a
        other[k] += b
        if len(set(calls)) == 3-k:
            assert y * 2**k == b
        else:
            assert a == b == 0
        distance += abs(a-y)
    distance /= 2
    loss = sum(w*(1-F(1, 2**k)) for k, w in hist.items())
    if kind == "none":
        assert p == c and distance == loss
    else:
        d = 1-F(3, 4)**3
        assert p != c
        assert all(distance <= bound(hist, d, F(j, 64)) for j in range(1, 64))
    assert distance == {"none": F(15, 64), "two": F(25, 64), "four": F(53, 128)}[kind]
    assert hist[0] == {"none": F(9, 16), "two": F(1, 2), "four": F(17, 32)}[kind]
    assert other[0] == F(9, 16)
    print(kind, "laws", len(p), len(c), len(r), "TV", distance)
    print("no repeat in fixed", hist[0], "in once", other[0])
    projection(kind, p, c)


if __name__ == "__main__":
    fixed_example()
    scalar_example()
    for mode in ("none", "two", "four"):
        adaptive(mode)
