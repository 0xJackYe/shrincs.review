"""Python 3.9+, standard library, assertions enabled. No signer or keys."""
from functools import lru_cache
from collections import Counter

def width(d):
    return (min(64, d) + 7) // 8

def size(d):
    return 531 + 16*d + width(d)

def ceiling_log(n):
    return (n-1).bit_length()

def bound(n, c, b):
    assert 2 <= n <= 256 and 0 <= c < n and 1 <= b <= n-c
    if c+b == n:
        d = ceiling_log(min(c+2, n))
        return 5777-size(d), d, None
    u = n-c-b
    gap = b-1 + (u.bit_length()-1)
    # Ties go to the shallowest possible first depth.
    d = max(range(ceiling_log(c+2), c+2), key=lambda j: width(j+gap)-width(j))
    return size(d+gap)-size(d), d, d+gap

def prefix(m, d):
    # Make d+1 leaves on a spine, then split a shallowest leaf as needed.
    assert d+1 <= m <= 1<<d
    counts = Counter(range(1,d+1))
    counts[d] += 1
    low = 1
    for _ in range(m-d-1):
        while counts[low] == 0:
            low += 1
        assert low < d
        counts[low] -= 1
        counts[low+1] += 2
    return counts

def construct(n, c, b, d):
    if c == n-1:
        return prefix(n,d)
    a = prefix(c+2,d)
    a[d] -= 1
    if c+b == n:
        b = 1                    # only the start depth matters on fallback
    for i in range(1,b):
        a[d+i] += 1
    u = n-c-b
    k = u.bit_length()-1
    extra = u - (1<<k)
    a[d+b-1+k] += (1<<k)-extra
    if extra:
        a[d+b+k] += 2*extra
    return a

def verify(n, c, b):
    delta, d, last = bound(n,c,b)
    a = construct(n,c,b,d)
    # Assign internal nodes the lowest indices at each level. All live
    # nodes then have consecutive indices starting at zero.
    live, used = 1, 0
    assert max(a) <= 255 and min(a) >= 1
    for depth in range(1,max(a)+1):
        live *= 2
        assert 0 <= a[depth] <= live <= 2**32
        live -= a[depth]
        if used <= c < used+a[depth]:
            assert depth == d
        if used <= c+b < used+a[depth]:
            assert depth == last
        used += a[depth]
    assert live == 0 and used == n
    assert (last is None) == (c+b == n)
    assert delta == (5777 if last is None else size(last))-size(d)
    # Price b outputs, then shift that window by one. Generate lengths
    # separately from the formula by counting index bytes with thresholds.
    lengths = [531+16*z+1+sum(z>i for i in range(8,64,8))
               for z in range(1,max(a)+1) for _ in range(a[z])] + [5777]
    assert sum(lengths[c+1:c+b+1])-sum(lengths[c:c+b]) == delta
    return delta

@lru_cache(None)
def profiles(n):
    # Independent root partition. Sorting removes order within a level.
    if n == 1:
        return {(0,)}
    return {tuple(sorted(x+1 for x in left+right))
            for i in range(1,n//2+1)
            for left in profiles(i) for right in profiles(n-i)}

def exhaustive(n):
    costs = [tuple(531+16*x+min(8,1+(x-1)//8) for x in row)+(5777,)
             for row in profiles(n)]
    for c in range(n):
        for b in range(1,n-c+1):
            actual = max(row[c+b]-row[c] for row in costs)
            assert verify(n,c,b) == actual, (n,c,b,actual)
    return len(costs)

def csv_table():
    batches = (1,2,4,8,16,32)
    print("start,remaining," + ",".join("extra_bytes_"+str(b) for b in batches))
    for c in range(256):
        # Once the displaced endpoint is stateless, its size stays 5777.
        row = [bound(256,c,min(b,256-c))[0] for b in batches]
        print(",".join(map(str,[c,256-c]+row)))

if __name__ == "__main__":
    import sys
    if not __debug__:
        raise SystemExit("Enable assertions")
    if sys.argv[1:] == ["--csv"]:
        csv_table()
        raise SystemExit(0)
    print("profiles through 18",sum(exhaustive(n) for n in range(2,19)))
    tests = 0
    for c in range(256):
        for b in range(1,257-c):
            verify(256,c,b)
            tests += 1
    print("256-leaf checks",tests)
    for b in (1,2,3,8,16,32,64,128,254,255):
        deltas = [bound(256,c,b)[0] for c in range(256-b)]
        c = deltas.index(max(deltas))
        print("skips, first maximizing counter, (increase, start, end)",b,c,bound(256,c,b))
    for c in (0,1,126,127,128,247,251,252,253,254,255):
        print("one",c,bound(256,c,1))
    assert max(bound(256,c,1)[0] for c in range(255)) == 113
    assert max(bound(256,c,8)[0] for c in range(248)) == 226
    assert max(size(d+g)-size(d) for d in range(1,256)
               for g in range(min(32,255-d)+1)) == size(33)-size(1) == 516
    assert size(255)-size(1) == 4071
    assert bound(256,1,1) == (113,2,9)
    assert bound(256,255,1) == (5117,8,None)
