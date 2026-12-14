"""Independent shape checks. Sum child omissions bottom up."""
from collections import defaultdict
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import gaps,spread,frontier,host,read
from codec import encode


def count(selected,d):
    nodes = set(selected)
    f = 0
    for _ in range(d):
        f += sum((x^1) not in nodes for x in nodes)
        nodes = {x>>1 for x in nodes}
    assert nodes == {0}
    return f


def check():
    cases = reads = 0
    for d in range(5):
        n = 1 << d
        costs = defaultdict(set)
        values = {32*i+i%32:1+((i*127)%256) for i in range(n)}
        for x in range(1,1<<n):
            selected = [i for i in range(n) if x>>i&1]
            f = count(selected,d)
            assert f == gaps(selected,d)
            costs[len(selected)].add(f)
            cases += 1
            if d<4 or x%167==0:
                r,fields = host(selected,values,d)
                assert read(selected,encode(fields),d) == r
                reads += 1
        for k,c in costs.items():
            assert min(c) == (n-k).bit_count()
            assert max(c) == frontier(k,d)
    print(cases,"path sets",reads,"synthetic roots",flush=True)
    for r in range(1,1025):
        for selected,target in [(list(range(r)),((1<<27)-r).bit_count()),
                                (spread(r),frontier(r))]:
            assert gaps(selected)==target==count(selected,27)
    print("All 2,048 extremal placements checked.")


if __name__=="__main__":
    check()
