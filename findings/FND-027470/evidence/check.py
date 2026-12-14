"""Certify sample sizes for the two four-layer scalar means. Python 3.10+.
Use python3 -I -B check.py without -O. No files or packages needed.
"""
from array import array
from fractions import Fraction
from itertools import accumulate
from math import comb

if not __debug__:
    raise RuntimeError("Run with assertions on")

UNITS = 1 << 62
WIDTH = 16   # bytes per polynomial coefficient, before rescaling
INPUTS = 1 << 128
LIMIT = 1939


def count_layer():
    # Count 21 full digits with sum <= s by inclusion and exclusion.
    def through(s):
        return sum((-1)**i * comb(21, i) * comb(s - 64*i + 21, 21)
                   for i in range(min(21, s // 64) + 1))

    # Bucket b means 2+b units of 63 steps. Include the last partial digit.
    a = [sum(through(64*(b+1)-1-t) - through(64*b-1-t)
             for t in (15, 31, 47, 63)) for b in range(22)]
    assert sum(a) == INPUTS
    assert 64 * sum(i*v for i, v in enumerate(a, 2)) == 797 * INPUTS
    return a


def pack(a):
    return int.from_bytes(b''.join(x.to_bytes(WIDTH, "little") for x in a),
                          "little")


def add(p, q):
    """Sum independent variables. Store (first index, lower cell masses)."""
    lo, a = p
    start, b = q
    # Product coefficients <= UNITS**2 < 256**WIDTH. No carries.
    raw = (pack(a) * pack(b)).to_bytes(WIDTH*(len(a)+len(b)-1), "little")
    c = [int.from_bytes(raw[i:i+WIDTH], "little") // UNITS
         for i in range(0, len(raw), WIDTH)]
    while c[-1] == 0:
        c.pop()
    i = next(k for k, v in enumerate(c) if v)
    return lo + start + i, c[i:]


def cdf(p):
    lo, v = p
    q = array("Q", accumulate(v, initial=0))
    # q[i] counts all atoms strictly below lo+i.
    assert 0 <= UNITS - q[-1] and (UNITS - q[-1]) * 10**11 < UNITS
    return lo, q


def below(c, k):
    lo, v = c
    return v[max(0, min(k-lo, len(v)-1))]


def failure(n, a, m, b):
    # Success means 13 + 63*(X/n-Y/m) > 0. Count the complement.
    lo, v = a
    total = b[1][-1]
    r = 0
    for j in range(len(v)-1):
        cutoff = -((-m*(13*n + 63*(lo+j))) // (63*n))
        r += (v[j+1]-v[j]) * (total - below(b, cutoff))
    return r


def status(n, a, m, b):
    # Both events receive only retained mass. Use integer tests throughout.
    failed = failure(n, a, m, b)
    passed = a[1][-1]*b[1][-1] - failed
    win = 20*passed >= 19*UNITS**2
    lose = 20*failed > UNITS**2
    assert win != lose
    return win, passed / UNITS**2


def envelopes(group, samples):
    # Thresholds t=j/512. Use minima of left and right tail counts
    # separately as the size varies over the group.
    grid = range(49*512, 51*512+1)
    left, right = [UNITS]*len(grid), [UNITS]*len(grid)
    for n in group:
        c = samples[n]
        for i, j in enumerate(grid):
            end = n*j//512
            start = -((-n*(63*j + 13*512)) // (63*512))
            left[i] = min(left[i], below(c, end+1))
            right[i] = min(right[i], c[1][-1] - below(c, start))
    # left and right are nondecreasing and nonincreasing respectively.
    # Consecutive differences integrate right over a distribution with
    # the smallest permitted left tail, with leftover mass at infinity.
    steps = [h-l for h, l in zip(left, [0]+left)]
    return steps, right


def budgets(samples):
    groups = [range(i, min(i+16, LIMIT)) for i in range(1, LIMIT, 16)]
    blocks = [(g, *envelopes(g, samples)) for g in groups]
    winners, covered, direct = [], 0, 0
    for g, steps, _ in blocks:
        for h, _, right in blocks:
            if g.start + h.start > LIMIT:
                break
            lower = sum(x*y for x, y in zip(steps, right))
            for n in g:
                end = min(h.stop, LIMIT+1-n)
                covered += max(0, end-h.start)
                if 20*lower > UNITS**2:
                    continue
                for m in range(h.start, end):
                    direct += 1
                    if status(n, samples[n], m, samples[m])[0]:
                        winners.append((n, m))
    assert covered == LIMIT*(LIMIT-1)//2
    assert winners == [(970, 969)]
    print("Ordered allocations, direct checks, winners:", covered, direct, winners)


def equal_tail(counts):
    # Exact rational exponential bound beyond the finite search.
    r = Fraction(75, 74)

    def moment(z):
        return sum(c*z**i for i, c in enumerate(counts, 2)) / INPUTS

    f = (moment(r) * moment(1/r))**4
    assert f**63/r**13 < Fraction(917, 1000)
    assert 20 * 917**35 < 1000**35
    return 35 * 63


def example():
    # Inputs are the two chain totals reported in FND-007981 and GRV-017346.
    mean_a = 228 + 4*63*Fraction(797, 64)
    mean_b = 215 + 4*63*Fraction(797, 64)
    a = 228 + Fraction(201096, 64)
    b = 215 + Fraction(202293, 64)
    assert mean_a - mean_b == 13 and a - b == Fraction(-365, 64)
    assert 100*abs(a-mean_a) < mean_a and 100*abs(b-mean_b) < mean_b
    assert 101*mean_a/4641 < 99*mean_b/4433
    print("Means, reported sample averages:", mean_a, mean_b, a, b)


def main():
    example()
    counts = count_layer()
    unit = 2, [x*UNITS//INPUTS for x in counts]
    half = add(unit, unit)
    row = add(half, half)
    samples = [None]
    p = 0, [UNITS]
    wins = []
    for n in range(1, equal_tail(counts)):
        p = add(p, row)
        c = cdf(p)
        if n < LIMIT:
            samples.append(c)
        if status(n, c, n, c)[0]:
            wins.append(n)
    assert wins == [970, 971] + list(range(975, 2205))
    print("First equal size, first sustained size:", wins[0], wins[2])
    budgets(samples)
    for n, m in [(64, 64), (176, 189), (970, 969), (969, 970),
                 (969, 969), (970, 970), (971, 971), (972, 972),
                 (973, 973), (974, 974), (975, 975)]:
        ok, value = status(n, samples[n], m, samples[m])
        print(n, m, ok, f"{value:.8f}")


main()
