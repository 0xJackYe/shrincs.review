"""Exact worst-case sizes for a fixed number of supplied fields.

See the accompanying derivation. A dominant row brackets the entire
cardinality. Both comparisons with byte-ball thresholds are strict
integer tests. An inconclusive bracket never reports a guessed size.
"""
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sizes import row, frontier, allbits, octets
from count import lower, exact

R = 1 << 160


def certify(x):
    """If volume is close to x times 256^m, the byte minimum is b+m."""
    b = lower(x)
    top = 1 << (8*b)
    if not (R*top <= 255*(R-1)*x and 255*R*x < 256*(R-1)*top):
        raise ArithmeticError("Insufficient resolution")
    return b


def envelopes(n,f):
    """Yield occupancy budget, exact optimum and exact frame maximum."""
    assert 1 <= n <= 32768 and 0 <= f <= 17408
    yield 0,0,0
    high,part = 0,1
    hs = list(row(f))
    for j in range(1,f+1):
        part = part*(f-j+1)//j
        b = 32*j+certify(part)
        high = max(high,32*j+octets(7+hs[min(j,f-j)]))
        assert b <= high <= b+1
        yield j,b,high
    hs = list(row(n))
    dense = 32*f+octets(3+allbits(n))
    x,term = 1,1
    for i in range(1,n+1):
        term = term*(n-i+1)*256//i
        x += term
        b = 32*f+certify(x)
        length = (32*f+i+octets(7+hs[min(i,n-i)])
                  if 257*i<=256*n else dense)
        high = max(high,length)
        assert b <= high <= b+1
        yield f+i,b,high
    assert x == 257**n


def metrics(r,f,k):
    """Costs for comparison methods, with no charge for request addresses."""
    n = 32*r
    j = min(k,f)
    i = min(k-j,n)
    shared = 33*r+32*f
    siblings = 33*r+octets(f)+32*j
    masks = octets(n+f)+32*j+i
    return shared,siblings,masks


def audit():
    small = 0
    for n,f in [(a,b) for a in range(1,10) for b in range(10)]+[(32,27),(64,52),(96,76),(128,100)]:
        for a,b in zip(exact(n,f),envelopes(n,f),strict=True):
            assert a[0] == b[0] and a[2:] == b[1:]
            small += 1
    print(small,"matches with exact enumeration",flush=True)
    groups = Counter()
    for r in [1,2,4,8,16,32,64,128,256,512,1024]:
        for f in sorted({((1<<27)-r).bit_count(),frontier(r)}):
            gaps = Counter()
            for k,b,h in envelopes(32*r,f):
                shared,_,_ = metrics(r,f,k)
                assert h<=shared
                gaps[h-b] += 1
            print(r,f,"exact",gaps[0],"one more",gaps[1],flush=True)
            groups.update(gaps)
    print("Budget cases",sum(groups.values()),"exact",groups[0],"one more",groups[1],flush=True)


if __name__=="__main__":
    audit()
