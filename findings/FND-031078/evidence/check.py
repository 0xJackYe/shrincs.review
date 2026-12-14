"""Independent finite checks for matching complete path profiles.
Python 3.10+, assertions enabled. No inputs, network or project code.
"""
from itertools import permutations

if not __debug__:
    raise RuntimeError("Keep assertions enabled")


def counts(d, group):
    # Position numbering restarts at each height. Count siblings directly.
    return tuple(len({(x >> j) ^ 1 for x in group}) for j in range(d))


def candidates(n, omit):
    # The bits of omit say which individual leaves are outside a window.
    # The bits of result are possible subset sums of omitted block sizes.
    result = 1
    size = n
    while size:
        for start in range(0, n, size):
            block = ((1 << size)-1) << start
            if (omit & block) == block:
                result |= result << size
                omit ^= block
        size //= 2
    assert not omit
    return result


def multiply(a, b):
    # Coefficients in F_2[u] represented by their bits.
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
    return result


def product(a, b):
    # Now multiply polynomials in X with those coefficients, low first.
    c = [0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            c[i+j] ^= multiply(x,y)
    return c


def support_check(d):
    n = 1 << d
    basis = [[1]]
    first = [1]
    for i in range(n-1):
        first = product(first, [i,1])
        if (i & (i+1)) == 0:  # i+1 is a power of two
            basis += [product(q,first) for q in basis]
    assert len(basis) == n
    assert all(q[-1] == 1 and len(q) == t+1 for t,q in enumerate(basis))
    for omit in range((1 << n)-1):
        needed = candidates(n,omit)
        f = [1]
        for x in range(n):
            if (omit >> x) & 1:
                f = product(f,[x,1])
        for j in reversed(range(len(f))):
            if f[j]:
                assert (needed >> j) & 1
                top = f[j]
                for h,c in enumerate(basis[j]):
                    f[h] ^= multiply(top,c)
        assert not any(f)
    print("nonempty windows checked for polynomial support", (1<<n)-1)


def admits(rows):
    # Exact matching via dynamic programming over used columns.
    used = {0}
    for row in rows:
        nxt = set()
        for seen in used:
            available = row & ~seen
            while available:
                nxt.add(seen | (available & -available))
                available &= available-1
        used = nxt
    return (1 << len(rows))-1 in used


def order_check(d):
    n = 1 << d
    full = (1 << n)-1
    # Precompute allowable partners for each set. The candidates also
    # describe t minus the subset sums by taking complementary subsets.
    options = [0]*full
    for omit in range(full):
        options[omit] = candidates(n,omit)
        leaves = [i for i in range(n) if not (omit >> i) & 1]
        k = len(leaves)
        want = counts(d,leaves)
        for x in range(n-k+1):
            if (options[omit] >> x) & 1:
                got = counts(d,range(x,x+k))
                assert all(a<=b for a,b in zip(got,want))
    # Row order does not affect feasibility. Test identical matrices once.
    distinct = set()
    intervals = orders = 0
    for order in permutations(range(n)):
        orders += 1
        for k in range(1,n+1):
            partners = []
            omit = full
            for i,v in enumerate(order):
                omit ^= 1 << v
                if i >= k:
                    omit ^= 1 << order[i-k]
                if i+1 >= k:
                    partners.append(options[omit])
            for start in range(len(partners)):
                for end in range(start+1,len(partners)+1):
                    intervals += 1
                    distinct.add(tuple(sorted(partners[start:end])))
    # admits checks that exactly the first M bits can be used.
    assert all(admits(matrix) for matrix in distinct)
    print("leaves, orders, intervals, distinct lists",n,orders,intervals,len(distinct))
    return orders,intervals


def examples():
    profiles = [counts(4, range(i,i+6)) for i in range(11)]
    print("profiles for 6 paths", profiles)
    for i,j in enumerate([4,5,3]):
        assert all(a<=b for a,b in zip(profiles[i],profiles[j]))
    assert profiles[1][1] > profiles[4][1]
    print("fits at 12 through 15 slots",
          [sum(sum(p)<=cap for p in profiles) for cap in range(12,16)])
    # Independently sum the interval counts for the depth-20 example.
    d,k = 20,24
    total = 0
    for x in range((1<<d)-k+1):
        work = sum(1+((x+k-1)>>j)-(x>>j) for j in range(d))
        assert work==d+2*(k-1)+x.bit_count()-(x+k-1).bit_count()
        total += work <= 64
    assert total == 229376
    print("24 paths in 1024 bytes",total,"of",(1<<d)-k+1)


def main():
    cases = [order_check(d) for d in (1,2,3)]
    print("total orders and intervals",sum(r[0] for r in cases),sum(r[1] for r in cases))
    support_check(4)
    examples()


main()
