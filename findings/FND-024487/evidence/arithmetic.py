"""Integer cross-checks of the threshold, split distribution and traversal."""
from math import comb
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from snapshot import U, Q, BITS, K, descending
from restore import cap


def counts():
    for k in (K-1,K,K+1):
        plain = comb(U,k) << (8*k)
        marked = comb(U,k)*k*255 << (8*(k-1))
        if k <= K:
            header = 34 if k == K else 49
            limit = 524251 if k == K else 524225
            assert 4*plain < 3 << limit
            assert limit-1+2+header <= BITS-2
        else:
            assert marked > 1 << (BITS+2)
            assert (256**(65536+1)-1)//255 < marked
        print(k, "bits in the two counts",plain.bit_length(),marked.bit_length())
    assert 4*(6*32 + 256)*K <= Q
    assert cap(K)==283307


def direct():
    trials = entries = 0
    for level in range(32):
        h = 1 << level
        for t in range(min(128,h)+1):
            w = [comb(h,i)*comb(h,t-i) for i in range(t+1)]
            assert sum(w) == comb(2*h,t)
            assert w[::-1] == w
            saved = list(descending(h,t))
            assert [i for i,_ in saved] == list(range(t//2,0,-1))
            parts = [Q] + [x for _,x in reversed(saved)]
            s = 0
            for i,r in enumerate(parts):
                group = w[i]*(1 if 2*i == t else 2)
                s += group
                assert 0 <= r*group-Q*s <= 2*t*group
                assert r <= (t+1)*Q + 2*t
                if i:
                    for width in (Q+1, 2*Q, 4*Q-1, 4*Q):
                        yes = width*Q//r
                        assert 0 < yes < width
                        assert (Q-3*t-1)*width*group <= Q*yes*s
                        assert width*(s-group) <= (width-yes)*s
                    entries += 1
            assert s == sum(w)
            trials += 1
    print(trials,"exact distributions,",entries,"weighted decisions")


def main():
    if not __debug__:
        raise SystemExit("Use Python with assertions")
    counts()
    direct()


if __name__=="__main__":
    main()
