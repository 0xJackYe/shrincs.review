"""Exact recursive ranks for a set and for all sets fixing one position.

No per-file table is needed. Caches only memoize cardinalities.
"""
from bisect import bisect_left
from functools import lru_cache
from math import comb, lgamma, log


@lru_cache(maxsize=8192)
def choose(n, k):
    if k < 0 or k > n:
        return 0
    if n > 1 and n % 2 == 1:
        return choose(n+1, k)*(n+1-k)//(n+1)
    return comb(n, k)


@lru_cache(maxsize=4096)
def weight(a, b, k, i):
    return choose(a, i)*choose(b, k-i)


def next_weight(a, b, k, i, w):
    return w*((a-i)*(k-i))//((i+1)*(b-k+i+1))


def ratios(a, b, k, i, j):
    """Ratios w[j]/w[i], sum(w[i:j])/w[i], with a shared denominator."""
    if j-i <= 12:
        p, q, s = 1, 1, 0
        for z in range(i, j):
            u = (z+1)*(b-k+z+1)
            s = (s+p)*u
            p *= (a-z)*(k-z)
            q *= u
        return p, q, s
    m = (i+j)//2
    p, q, s = ratios(a,b,k,i,m)
    r, t, v = ratios(a,b,k,m,j)
    return p*r, q*t, s*t+p*v


@lru_cache(maxsize=4096)
def prefix(a, b, k, d):
    """Number of sets with strictly fewer than d elements in the left half."""
    lo, hi = max(0,k-b), min(a,k)
    if d <= lo:
        return 0
    if d > hi:
        return choose(a+b,k)
    if d-lo > hi-d+1:
        return choose(a+b,k)-prefix(b,a,k,k-d+1)
    if a != b:
        h = max(a,b)
        assert abs(a-b) == 1
        f = d*(h-k+d)*weight(h,h,k,d)
        t = h*(2*h-k)*prefix(h,h,k,d)
        return (t+(f if a < b else -f))//(2*h*h)
    m = k//2
    if d-lo <= m-d:
        _, q, s = ratios(a,b,k,lo,d)
        return weight(a,b,k,lo)*s//q
    mid = weight(a,b,k,m)
    total = (choose(a+b,k)-(mid if k%2 == 0 else 0))//2
    # For odd k the central cut is m+1. For even k the cut is m.
    if k%2:
        total -= mid
    if d == m:
        return total
    if d > m:
        assert k%2 and d == m+1
        return total+mid
    p, _, s = ratios(a,b,k,d,m)
    return total-mid*s//p


def findrow(a, b, k, z):
    """Return left count and offset in its row. Logs only choose a start."""
    total = choose(a+b,k)
    assert 0 <= z < total
    if z >= total-z:
        i, r = findrow(b,a,k,total-1-z)
        return k-i, weight(b,a,k,i)-1-r
    lo, hi = max(0,k-b), min(a,k)
    if z == 0 or lo == hi:
        return lo,z
    i = k//2
    if i-lo > 24:
        # Estimate the last left-tail row with individual weight below z+1.
        bound = log(z+1)-lgamma(a+1)-lgamma(b+1)
        x, y = lo, i
        while x < y:
            u = (x+y)//2
            v = -(lgamma(u+1)+lgamma(a-u+1)+lgamma(k-u+1)+lgamma(b-k+u+1))
            if v >= bound:
                y = u
            else:
                x = u+1
        i = x
    z -= prefix(a,b,k,i)
    w = weight(a,b,k,i)
    while z < 0:
        w = next_weight(b,a,k,k-i,w)
        i -= 1
        z += w
    while z >= w:
        z -= w
        w = next_weight(a,b,k,i,w)
        i += 1
    assert lo <= i <= hi and 0 <= z < w
    return i,z


def rank(u, a):
    """Rank sorted distinct positions in [0,u) for a known cardinality."""
    k = len(a)
    if k == 0 or k == u:
        return 0
    if k == 1:
        return u-1-a[0]
    h = u//2
    i = bisect_left(a,h)
    return (prefix(h,h,k,i)+rank(h,a[:i])*choose(h,k-i)
            +rank(h,[x-h for x in a[i:]]))


def unrank(u,k,z):
    if k == 0 or k == u:
        assert z == 0
        return list(range(k))
    if k == 1:
        assert 0 <= z < u
        return [u-1-z]
    h = u//2
    i, r = findrow(h,h,k,z)
    s, t = divmod(r,choose(h,k-i))
    return unrank(h,i,s)+[h+x for x in unrank(h,k-i,t)]


def lift(u,k,j,e,q):
    """Embed dense rank q with forced membership e of j.

    There are k elements other than j. Also return the count below j.
    """
    assert 0 <= q < choose(u-1,k) and 0 <= j < u
    if u == 1:
        return 0,0
    h = u//2
    left = j < h
    a, b = h-int(left), h-int(not left)
    i, r = findrow(a,b,k,q)
    s, t = divmod(r,choose(b,k-i))
    l = i+(e if left else 0)
    start = prefix(h,h,k+e,l)
    if left:
        z,at = lift(h,i,j,e,s)
        return start+z*choose(h,k-i)+t,at
    z,at = lift(h,k-i,j-h,e,t)
    return start+s*choose(h,k-i+e)+z,i+at


def below(u,k,j,e,z):
    """Count dense ranks q with lift(...,q)[0] strictly less than z."""
    if z < 0:
        return 0,False
    if z >= choose(u,k+e):
        return choose(u-1,k),False
    if u == 1:
        return 0,True
    h = u//2
    left = j < h
    a, b = h-int(left), h-int(not left)
    l, r = findrow(h,h,k+e,z)
    i = l-(e if left else 0)
    start = prefix(a,b,k,i)
    if not (0 <= i <= a and 0 <= k-i <= b):
        return start,False
    s, t = divmod(r,choose(h,k+e-l))
    if left:
        prev,fits = below(h,i,j,e,s)
        return start+prev*choose(h,k-i)+(t if fits else 0),fits
    prev,fits = below(h,k-i,j-h,e,t)
    return start+s*choose(b,k-i)+prev,fits


def cut(u,k,j,e,z):
    if z <= 0:
        return 0
    return below(u,k,j,e,z)[0]
