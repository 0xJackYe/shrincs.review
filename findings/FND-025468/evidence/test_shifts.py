"""Exhaustive check of all cuts including equal neighbors and sentinel cases."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shifts import marker, recover, target, mixed, replace_page
from itertools import product


def exhaustive(alphabet, n):
    cuts = finals = shifts = 0
    for k in range(n+1):
        seen = {}
        for word in product(alphabet, repeat=k):
            x = bytes(word)
            for t in range(k+1):
                m = marker(x,t)
                y = target(x,t)
                for b in range(t,k+2):
                    z = mixed(x,t,b)
                    assert recover(z,m) == y
                    key = z,m
                    assert seen.setdefault(key,y) == y
                    cuts += 1
                    finals += z == y
                    if n<=8:
                        for w in (1,2,3,5):
                            step=replace_page(z,y,w)
                            if z == y:
                                assert step is None
                            else:
                                i,z1=step
                                assert z1 != z and z1==mixed(x,t,max(i*w,t))
                                assert recover(z1,m)==y
                                shifts+=1
    print(len(alphabet), n, cuts,"cut decodes", finals,"already final", shifts,"next writes",flush=True)


if __name__=="__main__":
    exhaustive((0,1,255),8)
    exhaustive((0,255),12)
    for n in (0,1,4,31,255,4095,4096,4097,19267):
        for x in (bytes(n),bytes([255])*n,(bytes(range(256))*(1+n//256))[:n]):
            for t in {0,n//2,n}:
                y=target(x,t)
                m=marker(x,t)
                assert 0<=m[0]<2**15 and 0<=m[1]<2 and 0<=m[2]<2**15
                for b in {t,(n+t)//2,n,n+1}:
                    assert recover(mixed(x,t,b),m)==y
    print("Long runs through capacity passed.")
