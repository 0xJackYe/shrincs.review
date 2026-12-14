"""Independent finite check of the guards and recovery on monotone list pairs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bisect import bisect_left
from itertools import combinations, product
from math import comb
from transfer import Transfer


def scan(left,right,w,n,stats):
    kernel=Transfer(left.__getitem__,right.__getitem__,
                    lambda z:bisect_left(left,z),lambda z:bisect_left(right,z),w,n)
    scale = 1 << w
    def digits(z):
        return [(z//scale**i)%scale for i in range(n)]+[z//scale**n]
    observed={}
    for q,(x,y) in enumerate(zip(left,right,strict=True)):
        stats["inputs"]+=1
        code=kernel.plan(q)
        if code is None:
            stats["fallback"]+=1
            continue
        stats["direct"]+=1
        if x>y:stats["negative"]+=1
        assert code<1<<n.bit_length()
        orig=digits(x)
        dest=digits(y)
        assert all(a!=b for a,b in zip(orig[:-1],dest[:-1],strict=True))
        for k in range(n,-1,-1):
            touched=orig[:k]+dest[k:]
            z=sum(t*scale**i for i,t in enumerate(touched))
            assert observed.setdefault((z,code),(q,k))==(q,k)
            assert kernel.read(z,code)==(x,y,k)
            stats["states"]+=1


def exhaustive(m,width,pages):
    stats=dict(pairs=0,inputs=0,direct=0,fallback=0,negative=0,states=0)
    for k in range(1,m+1):
        words=list(combinations(range(m),k))
        for a,b in product(words,repeat=2):
            stats["pairs"]+=1
            scan(a,b,width,pages,stats)
    assert stats["pairs"]==comb(2*m,m)-1
    assert stats["states"]==(pages+1)*stats["direct"]
    assert stats["negative"] and stats["fallback"]
    print(m,width,pages,stats,flush=True)


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Assertions required")
    for a in ((8,1,3),(8,1,2),(8,2,1),(8,2,2),(10,3,1)):
        exhaustive(*a)
