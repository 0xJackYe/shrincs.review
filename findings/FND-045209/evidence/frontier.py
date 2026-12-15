"""Exact FXMSS byte-ratio classification. Run with Python 3. No dependencies."""
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate

def size(d):
    return 531 + 16*d + (min(d,64)+7)//8

def optimum(n):
    # Balanced tree with a spare leaf until the last signature.
    u = min(n+1,256)
    h = (u-1).bit_length()
    return 532*n + 16*((h+1)*u - 2**h - (h if n<256 else 0))

R = Fraction(41827,40208)
cap = [int(R*optimum(n)) for n in range(257)]

@lru_cache(None)
def allowance(n,s,d):
    """Necessary upper bound on bytes spent before s subtrees at depth d."""
    remaining = 256-n
    budget = cap[n]
    for k in range(s,remaining+1):
        a = (k//s).bit_length()-1
        extra = (a+2)*k - (2<<a)*s + int(k<remaining)
        budget = min(budget,cap[n+k]-k*size(d)-16*extra)
    return budget

def visit(n,s,d,b,hist):
    """Choose how many of s nodes stop at this depth, in increasing depth order."""
    if s==0:
        if n==256:
            yield hist
        return
    if s>256-n or b>allowance(n,s,d):
        return
    for x in range(s+1):
        if b+x*size(d)>cap[n+x]:
            break
        yield from visit(n+x,2*(s-x),d+1,b+x*size(d),hist+(x,))

def count(hist):
    """Append depth symbols, counting words with the same remaining inventory together."""
    costs = [size(d) for d in range(1,len(hist)+1)]
    layer = {hist:1}
    for n in range(1,257):
        nxt = {}
        for state,ways in layer.items():
            b = sum((orig-x)*c for orig,x,c in zip(hist,state,costs))
            for j,h in enumerate(state):
                if h and b+costs[j]<=cap[n]:
                    new = state[:j]+(h-1,)+state[j+1:]
                    nxt[new] = nxt.get(new,0)+ways
        layer = nxt
    return layer[(0,)*len(hist)]

if __name__=='__main__':
    total = 0
    histograms = list(visit(0,2,1,0,()))
    assert len(histograms)==3
    tails = []
    for hist in histograms:
        depths = [d for d,h in enumerate(hist,1) for _ in range(h)]
        assert len(depths)==256 and sum(Fraction(1,2**d) for d in depths)==1
        costs = list(accumulate(map(size,depths)))
        ratios = [Fraction(b,optimum(n)) for n,b in enumerate(costs,1)]
        assert max(ratios)==R and ratios[63]==R
        tails.append(list(accumulate(map(size,reversed(depths)))))
        ways = count(hist)
        total += ways
        print(hist, costs[63], costs[-1], ways)
    for other in tails[1:]:
        assert all(a<=b for a,b in zip(tails[0],other))
        assert other[-1]-tails[0][-1]==16
    print('Ratio' ,R,'ordered depth sequences',total)
