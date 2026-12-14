"""Exact R1 WOTS-TW work averages. Run with python3 -I check.py."""

from collections import Counter
from fractions import Fraction
from math import comb


def steps(s):
    """Add the three hexadecimal digits of the checksum to the message sum."""
    return s + sum(int(d, 16) for d in format(480 - s, "03x"))


def prefixes():
    counts = [1]
    for _ in range(31):
        longer = [0] * (len(counts) + 15)
        for t, n in enumerate(counts):
            for x in range(16):
                longer[t + x] += n
        counts = longer
    return counts


def full_count(s):
    """Coefficient of z**s in (1-z**16)**32 / (1-z)**32."""
    return sum((-1)**k * comb(32, k) * comb(s - 16*k + 31, 31)
               for k in range(s // 16 + 1))


def average(hist, f):
    return Fraction(sum(n * f(s) for s, n in hist.items()), sum(hist.values()))


def costs(mu):
    def blocks(n):
        return (n + 9 + 63) // 64

    leaf = 35 * 16 + blocks(582)
    layer = 511 * leaf + 35 + 502 + mu
    recover = 525 - mu + blocks(582) + 9
    sign = (sum(map(blocks, (98, 64, 66, 32))) + 10 * (3 * 8192 - 1)
            + blocks(182) + 5 * layer + 4 * recover)
    verify = 4 + 10 * 14 + blocks(182) + 5 * recover
    assert (sign, verify) == (1706971 + mu, 2867 - 5 * mu)
    return sign, verify


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are enabled")
    prefix = prefixes()
    assert len(prefix) == 466 and sum(prefix) == 16**31
    assert [sum(prefix[i::16]) for i in range(16)] == [16**30] * 16
    low, high, full = Counter(), Counter(), Counter()
    for t, n in enumerate(prefix):
        row = [steps(t + x) for x in range(16)]
        a, b = -t % 16, (1 - t) % 16
        assert row == sorted(row)
        assert [x for x in range(16) if row[x] == row[0]] == list(range(a + 1))
        assert [x for x in range(16) if row[x] == row[-1]] == list(range(b, 16))
        assert row[-1] - row[0] == 15 * ((t % 16 != 1) + (210 <= t <= 224))
        low[t + a] += n
        high[t + b] += n
        for x in range(16):
            full[t + x] += n

    assert sum(full.values()) == 16**32
    assert sum(low.values()) == sum(high.values()) == 16**31
    for s in range(481):
        n = full_count(s)
        assert full[s] == n
        assert low[s] == (n if s % 16 == 0 else 0)
        assert high[s] == (n if s % 16 == 1 else 0)
        c = 480 - s
        assert steps(s) == 480 - 15 * (c // 16 + c // 256)
        assert 16 * steps(s) == 480 + 15 * (s + c % 16) - 240 * (c // 256)

    laws = (low, full, high)
    for k in range(32):
        assert len({average(h, lambda s: s**k) for h in laws}) == 1
    for threshold in range(482):
        tails = [average(h, lambda s: steps(s) >= threshold) for h in laws]
        assert tails == sorted(tails)

    for name, hist, rounded in zip(("minimum D", "uniform", "maximum D"), laws,
                                   ((1707220, 1620), (1707229, 1578), (1707237, 1536))):
        mu = average(hist, steps)
        last = average(hist, lambda s: (480 - s) % 16)
        first = average(hist, lambda s: s <= 224)
        assert average(hist, lambda s: s) == 240
        assert mu == 255 + 15 * last / 16 - 15 * first
        sign, verify = costs(mu)
        assert (round(sign), round(verify)) == rounded
        print(name, "E[D] =", mu)
        print(f"  E[L] {last}, E[H] {float(first):.10f}, E[D] {float(mu):.10f}")
        print(f"  sign {float(sign):.6f}, verify {float(verify):.6f}")

    gap = average(high, steps) - average(low, steps)
    assert gap == Fraction(225, 16) + 15 * Fraction(sum(prefix[210:225]), 16**31)
    print(f"Verification gap before rounding: {float(5 * gap):.10f}")


if __name__ == "__main__":
    main()
