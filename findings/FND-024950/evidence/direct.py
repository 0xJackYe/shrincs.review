"""Independent small cardinalities, lists and marked-set order."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from itertools import combinations
from math import comb
from ranks import prefix,findrow,rank,unrank,lift,below


def key(u,s):
    if u == 1:
        return ()
    h = u//2
    a = [x for x in s if x<h]
    b = [x-h for x in s if x>=h]
    return (len(a),key(h,a),key(h,b))


def check():
    rows = order = marked = 0
    for h in (1,2,4,8,16,32,64,128):
        for a,b in ((h,h),(h,h-1),(h-1,h)):
            for k in range(a+b+1):
                total = 0
                for i in range(max(0,k-b),min(k,a)+1):
                    size = comb(a,i)*comb(b,k-i)
                    assert total == prefix(a,b,k,i)
                    for r in {0,size//2,size-1}:
                        assert findrow(a,b,k,total+r) == (i,r)
                    total += size
                    rows += 1
                assert total == comb(a+b,k) == prefix(a,b,k,k+1)
    for u in (1,2,4,8,16):
        lists = []
        for k in range(u+1):
            s = sorted(combinations(range(u),k),key=lambda t:key(u,t))
            for z,v in enumerate(s):
                assert rank(u,v)==z and unrank(u,k,z)==list(v)
                order += 1
            lists.append(s)
        for j in range(u):
            for k in range(u):
                if u==16 and 3<=k<13:
                    continue
                dom = [v for v in lists[k] if j not in v]
                for e in range(2):
                    q = 0
                    for z,v in enumerate(lists[k+e]):
                        ok = (j in v)==bool(e)
                        assert below(u,k,j,e,z)==(q,ok)
                        if ok:
                            assert dom[q]==tuple(x for x in v if x!=j)
                            assert lift(u,k,j,e,q)==(z,sum(x<j for x in v))
                            q += 1
                        marked += 1
                    assert q==len(dom) and below(u,k,j,e,z+1)==(q,False)
    print(rows,"rows,",order,"rank pairs,",marked,"marked prefixes")


if __name__=="__main__":
    check()
