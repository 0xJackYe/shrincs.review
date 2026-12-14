"""Exercise all small increasing embeddings, independent of subset ranks."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from itertools import combinations
from bisect import bisect_left
from mixes import mix, recover, color, identify


def test():
    functions = cuts = edges = wraps = touches = 0
    for n in range(1,15):
        for v in combinations(range(14),n):
            functions += 1
            image = v.__getitem__
            below = lambda t:bisect_left(v,t)
            for b,d in ((1,0),(1,1),(1,2),(1,3),(2,0),(2,2),(3,0),(3,3),(4,0)):
                p = 2**d
                r = 2**(b+d)
                starts,ends,labels = {},{},{}
                for q,x in enumerate(v):
                    a = (x//r)*r+q%r
                    h = (x//p)*p+q%p
                    assert mix(x,q,d+b)==a and mix(x,q,d)==h
                    assert a not in starts and h not in ends
                    starts[a],ends[h] = q,q
                    assert recover(a,b+d,n,image,below)==(q,x)
                    assert recover(h,d,n,image,below)==(q,x)
                    cuts += 2
                    c = color(x,q,d,b,n,image,below)
                    if a==h:
                        assert c is None
                        continue
                    assert 0 <= c < 2*(2*(2*b-1).bit_length()-1).bit_length() <= 10
                    assert identify(a,c,d,b,n,image,below)==(q,x,True)
                    assert identify(h,c,d,b,n,image,below)==(q,x,False)
                    assert (a,c) not in labels and (h,c) not in labels
                    labels[a,c] = labels[h,c] = q
                    edges += 1
                for z in starts.keys() & ends.keys():
                    i,j = ends[z],starts[z]
                    if i != j:
                        touches += 1
                        wraps += i//r!=j//r
    assert wraps>0
    print(functions,"increasing lists,",cuts,"mixes,",edges,"transitions,",
          touches,"shared states,",wraps,"wraps")


if __name__=="__main__":
    test()
