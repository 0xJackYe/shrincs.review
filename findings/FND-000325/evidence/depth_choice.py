"""Independent integer check of the R1 UXMSS cost comparison. Python 3.9+.

No inputs, dependencies or project code. Counts are model values, not timings.
The quantity compared is extra total cost relative to the best fixed depth
with the number of successful uses known. One key, consecutive counters.
"""
from fractions import Fraction
from itertools import accumulate

DEPTHS = range(1, 256)
USES = range(1, 257)


def means():
    # Sum of 32 independent base-16 digits. The checksum has the same law.
    weights = [1]
    for _ in range(32):
        new = [0] * (len(weights) + 15)
        for x, count in enumerate(weights):
            for digit in range(16):
                new[x + digit] += count
        weights = new
    total = sum(weights)
    assert total == 2**128
    common = 279 + Fraction(total, weights[240])
    finish = sum(count*(64 + 15*(x//16 + x//256))
                 for x, count in enumerate(weights))
    fallback = 7 + 245753 + 5*292351 - Fraction(finish, total)
    assert round(fallback) == 1707229
    return common, fallback


def columns(d, extra, cache=False):
    # Deduct the same common term for each call. Key generation is counted once.
    scale = extra.denominator
    work = [scale*(292351 + 521*(d+1) + d)]
    size = [0]
    # Enumerate the path lengths in counter order including the final repeat.
    for h in [*range(1, d+1), d]:
        cost = 0 if cache else 521*d + (d-h)
        work.append(scale*cost)
        size.append(531 + 16*h + (min(h, 64)+7)//8)
    work.extend([extra.numerator]*(255-d))
    size.extend([5777]*(255-d))
    return list(accumulate(work)), list(accumulate(size))


def compare(table):
    best = {q: min(table[d][q] for d in DEPTHS) for q in USES}
    for q in USES:
        assert table[max(1,q-1)][q] == best[q]
    worst = {}
    for d in DEPTHS:
        loss = [table[d][q]-best[q] for q in USES]
        worst[d] = (max(loss), 1 + loss.index(max(loss)))
    winner = min(DEPTHS, key=lambda d: worst[d][0])
    assert sum(worst[d][0] == worst[winner][0] for d in DEPTHS) == 1
    return winner, worst


def main():
    common, fallback = means()
    print("Common, stateless, difference:", float(common), float(fallback), float(fallback-common))
    for x in (fallback-common, Fraction(1700000), Fraction(1710000)):
        work, size, cached = {}, {}, {}
        for d in DEPTHS:
            work[d], size[d] = columns(d,x)
            cached[d], _ = columns(d,x,True)
        assert all(len(row)==257 for row in work.values())
        for table, expected, value, scale in (
            (work,250,8287271,x.denominator),
            (size,255,17,1),
            (cached,255,132588,x.denominator),
        ):
            winner, worst = compare(table)
            assert winner == expected and worst[winner][0] == value*scale
            print("Depth, worst excess, first peak:",winner,value,worst[winner][1])
        if x == fallback-common:
            for q in (17,18,65,66,69,70,256):
                trio = (16,64,255)
                rows = [round(float(Fraction(work[d][q],x.denominator)+common*q)) for d in trio]
                print(q, 'bytes', [size[d][q] for d in trio], 'expected work',rows)
            for table, cut in ((size,66),(work,70),(cached,66)):
                for q in USES:
                    expected = 16 if q <= 17 else 64 if q < cut else 255
                    assert min((16,64,255), key=lambda d:table[d][q]) == expected


if __name__ == "__main__":
    main()
