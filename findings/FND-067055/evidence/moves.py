# SPDX-License-Identifier: MIT
"""Exact partition check and round-by-round replay for WOTS+C chain lengths."""
from collections import Counter
from functools import lru_cache
from itertools import product
from math import factorial, prod

def solve(lengths, width):
    assert len(lengths) <= 32 and sum(lengths) == 240 and all(0 < n <= 15 for n in lengths)
    T = 240 // width
    assert width*T == 240 and T >= 15
    freq = Counter(lengths)
    sizes = sorted(freq)
    weight = lambda x: sum(a*b for a,b in zip(sizes,x))

    @lru_cache(None)
    def groups(x):
        if not any(x):
            return ()
        i = next(j for j,n in enumerate(x) if n)
        options = []
        for y in product(*(range(n+1) for n in x)):
            if y[i] and weight(y)%T == 0:
                rest = tuple(a-b for a,b in zip(x,y))
                options.append((y,)+groups(rest))
        return max(options,key=len)

    parts = groups(tuple(freq[a] for a in sizes))
    grid = [[None]*T for _ in range(width)]
    offset = moves = 0
    recovered = []
    for part in parts:
        assert offset%T == 0
        for size,count in zip(sizes,part):
            for _ in range(count):
                slots = sorted((v%T,v//T) for v in range(offset,offset+size))
                assert len(set(t for t,lane in slots)) == size
                for step,(t,lane) in enumerate(slots):
                    assert grid[lane][t] is None
                    grid[lane][t] = (len(recovered),step)
                    moves += int(step>0 and lane!=slots[step-1][1])
                recovered.append(size)
                offset += size
    assert Counter(recovered)==freq and offset==240
    assert moves==width-len(parts)
    return moves

def main():
    for w in range(1,17):
        if 240%w: continue
        x={12:[13]*18+[6],15:[15]*16,16:[8]*30}.get(w,[11]*21+[9])
        result=solve(x,w)
        assert result==min(w-1,14)
        print('lanes, rounds, changes',w,240//w,result)
    total=0
    for x in ([14]*17+[2],[14]*17+[1,1],[14]*16+[15,1],[14]*15+[15,15]):
        counts=Counter(x+[0]*(32-len(x)))
        multiplicity=factorial(32)//prod(factorial(v) for v in counts.values())
        total+=multiplicity
        r=tuple(solve(x,w) for w in (4,8,16))
        print('histogram, multiplicity, changes',dict(counts),multiplicity,r)
        assert r[:2]==(3,6)
    assert total==289084309920
    print('total',total)
if __name__=='__main__':
    main()
