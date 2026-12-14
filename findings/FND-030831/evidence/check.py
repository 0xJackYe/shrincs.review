"""Counting windows at the smallest possible cache size. Python 3.10+."""
from itertools import permutations

if not __debug__:
    raise RuntimeError("Keep assertions on")


def low(d, k):
    return sum((k + (1 << j) - 1) >> j for j in range(d))


def place(a, n):
    # The nth nonnegative integer with no bit in common with a, zero-based.
    z = n
    mask = a
    while mask:
        bit = mask & -mask
        rank = bit >> (a & (bit-1)).bit_count()
        z += bit * (n // rank)
        mask -= bit
    return z


def positions(d):
    # Bit vectors for the sets of actual sibling positions. Each level has
    # its own interval of bit numbers starting at 2**(d-j).
    return [sum(1 << ((1 << (d-j)) + ((x >> j) ^ 1)) for j in range(d))
            for x in range(1 << d)]


def check_starts(xs, a, order):
    # xs sorted. Every sublist of length m must have the required span.
    for i, left in enumerate(xs):
        for j in range(i, len(xs)):
            assert xs[j] - left >= order[j-i]
    assert len(xs) <= len(order)
    if len(xs) == len(order):
        assert xs == order
    # Also check disjointness of all translates by subsets of the bits.
    translations = [t for t in range(a+1) if (t & a) == t]
    assert len({x+t for x in xs for t in translations}) == len(xs)*len(translations)


def exhaustive(d):
    n = 1 << d
    bits = positions(d)
    limits = [low(d,k) for k in range(n+1)]
    best = [[x for x in range(n-a) if (x & a) == 0] for a in range(n)]
    count = 0
    for perm in permutations(range(n)):
        seen = [[] for _ in range(n)]
        for i in range(n):
            union = 0
            for j in range(i,n):
                union |= bits[perm[j]]
                k = j+1-i
                assert union.bit_count() >= limits[k]
                if union.bit_count() == limits[k]:
                    seen[k-1].append(i)
        for a,xs in enumerate(seen):
            check_starts(xs, a, best[a])
        if count == 0:  # increasing order
            assert seen == best
        count += 1
    return count


def runs(xs, a):
    # Enforce just the necessary gap conditions in the proof.
    for j in range(a.bit_length()):
        if (a >> j) & 1:
            b = 2 << j
            r = 1 + (a % b)
            prev = -r
            for x in xs:
                if x-prev >= r:
                    start = x
                if x-start > b-r:
                    return False
                prev = x
    return True


def relaxed():
    # All subsets of starts on 16 positions for every window length,
    # including subsets that may not come from any permutation.
    accepted = 0
    for a in range(16):
        best = [x for x in range(16-a) if (x & a) == 0]
        for sub in range(1 << (16-a)):
            xs = [i for i in range(16-a) if (sub >> i) & 1]
            if runs(xs, a):
                check_starts(xs, a, best)
                accepted += 1
    return accepted


def scan(d, k):
    n = 1 << d
    total = 0
    low_count = low(d,k)
    first = []
    for x in range(n-k+1):
        used = d + sum(((x+k-1) >> j) - (x >> j) for j in range(d))
        fit = used == low_count
        assert fit == ((x & (k-1)) == 0)
        if fit:
            if len(first) < 10:
                first.append(x)
            assert place(k-1, total) == x
            total += 1
    assert total == n >> (k-1).bit_count()
    print("depth, length, bytes", d, k, 16*low_count, "fits", total,
          "starts", n-k+1, "first fits", first)


def wide():
    for d in range(1,65):
        n = 1 << d
        for k in {1, 2, n, n-1, n//2+1, n//2, n//3+1}:
            a = k-1
            assert low(d,k) == d + 2*a - a.bit_count()
            size = n >> a.bit_count()
            assert place(a,size-1) == n-k and place(a,size) == n
            for i in (0,size//3,size//5):
                for j in (0,size//4,size-1):
                    assert place(a,i+j+1) <= place(a,i)+place(a,j)+k


print("permutations",sum(exhaustive(d) for d in (1,2,3)))
print("sets passing the gap test",relaxed(),"of",2**17-2)
wide()
scan(4,6)
scan(20,25)
