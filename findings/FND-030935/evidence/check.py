"""Compare expected leaf counts using exact integer weights.
Python 3.10 or later, assertions enabled. No project code or inputs.
"""
from fractions import Fraction
from functools import lru_cache
from math import comb

if not __debug__:
    raise RuntimeError("Keep assertions on")


def model(n, k):
    assert 0 < k < n and n & (n-1) == 0
    sizes = [1 << j for j in range(n.bit_length())]
    w = {s: comb(n-s, k) for s in sizes}
    s = max(sizes, key=lambda x: (x*w[x], x))
    return w, s


def minimum(n, m, w, s):
    # Numerator of mean cost, over common denominator w[1].
    if m*s <= n:
        gain = m*s*w[s]
    else:
        p = 1 << (m.bit_length()-1)
        block = n // p
        extra = m-p
        gain = (p-extra)*block*w[block]
        if extra:
            gain += 2*extra*(block//2)*w[block//2]
    return n*w[1] - gain


def capped(n, k, m, t, w, s):
    assert 0 <= t <= m <= k and m*s <= n
    return (n-t)*w[1] - (m-t)*s*w[s]


def allocation_check(n, k, w, s):
    # Direct optimization allowing nested positions. For each subtree
    # and budget, the third argument is the closest saved ancestor size.
    # Size n also denotes no saved ancestor, since w[n] is zero.
    @lru_cache(None)
    def best(b, budget, above):
        if budget == 0:
            return b*w[above]
        if budget >= b:
            return b*w[1]
        half = b//2
        results = []
        for take in (0, 1):
            remaining = budget-take
            parent = b if take else above
            results.extend(best(half, i, parent)+best(half, remaining-i, parent)
                           for i in range(max(0, remaining-half), min(half, remaining)+1))
        return max(results)

    for m in range(n+1):
        assert n*w[1] - best(n, m, n) == minimum(n, m, w, s)
    best.cache_clear()


def exhaustive(n):
    # Index each possible non-root slot by the bit set of leaves it covers.
    # For a drawn partition, record blocks lying in one range. Compute
    # the covered union for every subset, keeping both mean and worst case.
    nodes = []
    b = 1
    while b < n:
        for lo in range(0, n, b):
            nodes.append((lo, b, ((1 << b)-1) << lo))
        b *= 2
    size = 1 << len(nodes)
    selections = list(range(1, 1 << (n-1)))
    union = [0]*size
    slots = [mask.bit_count() for mask in range(size)]
    capped_tests = 0
    for k in range(1, n):
        w, s = model(n, k)
        totals = [0]*size
        peaks = [0]*size
        for cuts in selections:
            if cuts.bit_count()!=k:
                continue
            # Bit i of cuts denotes the gap after leaf i.
            valid = [0 if (cuts>>lo) & ((1 << (b-1))-1) else bits
                     for lo,b,bits in nodes]
            for mask in range(1, size):
                bit = mask & -mask
                union[mask] = union[mask-bit] | valid[bit.bit_length()-1]
            for mask, coverage in enumerate(union):
                cost = n-coverage.bit_count()
                totals[mask] += cost
                if cost > peaks[mask]:
                    peaks[mask] = cost
        for m in range(n+1):
            assert min(v for count,v in zip(slots,totals) if count<=m) == minimum(n,m,w,s)
            if m>k or m*s>n:
                continue
            for t in range(m+1):
                best = min(v for count,v,peak in zip(slots,totals,peaks)
                           if count<=m and peak<=n-t)
                assert best == capped(n,k,m,t,w,s)
                capped_tests += 1
    print("leaves, placements, partitions, cap checks",n,size,len(selections),capped_tests)


def examples():
    w,s = model(16,4)
    assert s == 2
    for t in (4,3,0):
        v = capped(16,4,4,t,w,s)
        print("16 leaves, cap",16-t,"mean",Fraction(v,w[1]))
    print("four groups of four", Fraction(16*(w[1]-w[4]),w[1]))
    n = 1 << 20
    k = m = 1024
    w,s = model(n,k)
    assert s == 1024 and m*s == n
    assert all(i*w[i]<s*w[s] for i in w if i!=s)
    benefit = Fraction(s*w[s], w[1])
    assert 37670848 < 100000*benefit < 37670849
    print("best block, expected saving",s,float(benefit))
    for t in (1024,1023,512,0):
        v = capped(n,k,m,t,w,s)
        print("depth 20, cap",n-t,"mean",float(Fraction(v,w[1])))


def main():
    cases = 0
    for n in (2,4,8,16,32,64):
        for k in range(1,n):
            w,s = model(n,k)
            allocation_check(n,k,w,s)
            cases += n+1
        if n<=8:
            exhaustive(n)
    print("allocation checks",cases)
    examples()


main()
