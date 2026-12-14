"""Independent reconstruction checks. No wallet data."""
import argparse
from itertools import product
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cases import cases, fixture
from snapshot import Mark, encode, PACKETS, K
from restore import leaf, branch, defaults, lift, Fold, scan, cap


def reference(pairs, mark, other, height, dense):
    # Materialize the packet ranks by Horner evaluation in the opposite
    # direction to Fold. Rebuild a whole new tree for the second value.
    by_packet = {}
    for index,value in pairs:
        j,k = divmod(index,32)
        by_packet.setdefault(j,{})[k] = value
    z = defaults(height)
    roots = []
    total = height + 1
    for alt in range(1+int(mark.digit is not None)):
        if alt:
            digits = by_packet.setdefault(mark.packet,{})
            digits[mark.digit] = digits.get(mark.digit,0)+1
            assert digits[mark.digit] <= 256
        values = {}
        for j, row in by_packet.items():
            v = 0
            for d in range(31,-1,-1):
                v = v*257 + row.get(d,0)
            values[j] = v
        if not alt:
            for d in range(height+1):
                total += len({j>>d for j in values})
        else:
            total += height+1
        indices = range(1<<height) if dense else values
        level = {j:leaf(values.get(j,0)) for j in indices}
        saved = {j:values.get(j,0) for j in {mark.packet,other}}
        paths = {j:[] for j in saved}
        for d in range(height):
            for j in paths:
                paths[j].append(level.get((j>>d)^1,z[d]))
            parents = {j//2 for j in level}
            level = {j:branch(level.get(j*2,z[d]),level.get(j*2+1,z[d])) for j in parents}
        roots.append((level.get(0,z[height]),saved,paths))
    assert total <= cap(len(pairs),height)
    return roots,total


def compare(got,calls,pairs,m,other,h,dense=False):
    expect,cost = reference(pairs,m,other,h,dense)
    assert (got,calls) == (expect,cost)
    for root,saved,paths in got:
        for j,path in paths.items():
            assert lift(j,saved[j],path) == root


def tiny():
    count = 0
    for mask,first,second in product(range(256),range(8),range(8)):
        pairs = [(32*j+31,255) for j in range(8) if mask & (1<<j)]
        m = Mark(first,31)
        fold = Fold(3,m,second)
        for i,v in pairs:
            fold.take(i,v)
        got = fold.finish()
        compare(got,fold.calls,pairs,m,second,3,True)
        count += 1
    print(count,"dense eight-packet checks",flush=True)


def full():
    rows = []
    for seq,(layout,k) in enumerate(cases()):
        pairs,m = fixture(seq,layout,k)
        b,used = encode(pairs,m)
        other = (m.packet if seq%4 == 1 else (PACKETS-1-m.packet)
                 if seq%4 == 2 else (pairs[k//2][0]//32 if k else 0))
        got,calls,consumed = scan(b,other)
        assert consumed == used
        compare(got,calls,pairs,m,other,27)
        rows.append(dict(case=seq,calls=calls,other=other,roots=[r[0].hex() for r in got]))
    peak = max(t['calls'] for t in rows)
    print(len(rows),"large tree scans,",sum(len(r["roots"]) for r in rows),"roots, peak",peak,flush=True)
    assert peak == cap(K) == 283307
    return rows


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--full",action="store_true")
    args.add_argument("--save",type=Path)
    opt=args.parse_args()
    if not __debug__:
        args.error("Run with assertions")
    tiny()
    if opt.full:
        rows=full()
        if opt.save:
            opt.save.write_text(json.dumps(rows,sort_keys=True,indent=2)+"\n")
