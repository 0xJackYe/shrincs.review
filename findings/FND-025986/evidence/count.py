"""Independent integer checks of field counts and the one-byte bound."""
from math import comb, prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sizes import bits, row, allbits, frontier, plan, pure

Q = (1 << 256)-1


def capacity(b):
    """Every byte string of length at most b, including the empty string."""
    return ((1 << (8*(b+1)))-1)//255


def lower(count):
    assert count >= 1
    # capacity(b) >= count iff 256^(b+1) >= 255*count+1.
    return ((255*count).bit_length()-1)//8


def cell(n,f,i,j):
    return (comb(n,i)*comb(f,j)*pow(Q,j)) << (8*i)


def exact(n,f):
    """Tally full families by explicit products for small configurations."""
    total = 0
    seen = 0
    for k in range(n+f+1):
        for i in range(max(0,k-f),min(k,n)+1):
            j = k-i
            total += cell(n,f,i,j)
            length,h,tag = plan(n,f,i,j)
            if h == 6:
                assert pure(n,f,length,tag) == (i,j)
            seen = max(seen,length)
        b = lower(total)
        assert capacity(b-1) < total <= capacity(b)
        assert b <= seen <= b+1
        assert seen <= (n*33+31)//32+32*f
        yield k,total,b,seen
    assert total == pow(257,n) << (256*f)


def rows(n):
    """Use the exact recurrence, independent of rounded products."""
    c = 1
    for k,g in enumerate(row(n)):
        if k:
            c = c*(n-k+1)//k
        assert (c-1).bit_length() <= g <= (c-1).bit_length()+1
        assert c <= 1 << g and (1 << (g+2)) < 9*c
    target = pow(257,n)
    h = allbits(n)
    assert target <= 1 << h and (1 << (h+2)) < 9*target


def spacing(n):
    """Count recovery for every admissible coefficient of this size."""
    head = list(row(n))
    best = -1
    before = [-1]*47
    i = 0
    while i*257 <= n*256:
        g = head[min(i,n-i)]
        b = i+(g+14)//8
        assert before[i%47] < b
        before[i%47] = b
        best = max(best,b)
        i += 1
    assert best <= (n*33+31)//32
    assert (allbits(n)+10)//8 <= (n*33+31)//32
    return i


def check():
    assert prod(range(129,176)) > 2048*128**47
    assert all(frontier(r)<=17408 for r in range(1,1025))
    assert frontier(1024)==17408
    assert sum(range(32769))+sum(range(17409)) < 1 << 30
    assert 257*32768 < 1 << 30
    trials = 0
    for n,f in [(a,b) for a in range(1,10) for b in range(10)]+[(32,27),(64,52),(96,76),(128,100)]:
        trials += sum(1 for _ in exact(n,f))
    print(trials,"exact families checked",flush=True)
    for n in [1,2,31,32,257,258,4113,17408,32767,32768]:
        rows(n)
    cases = sum(spacing(32*r) for r in range(1,1025))
    print(cases,"pure label counts at all 1024 sizes",flush=True)


if __name__=="__main__":
    check()
