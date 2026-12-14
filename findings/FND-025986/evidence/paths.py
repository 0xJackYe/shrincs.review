"""Synthetic path union. Shared order is left subtree first at every fork.

The leaf and branch examples are from FND-024487. This file only reads
synthetic labels. There is no signing, storage operation or network use.
"""
from bisect import bisect_left
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from codec import Reader, encode
from sizes import DEPTH, PACKETS, frontier


def leaf(rank):
    return sha256(b'p'+rank.to_bytes(33,"big")).digest()


def branch(l,r):
    return sha256(b'n'+l+r).digest()


def defaults(depth):
    z = [leaf(0)]
    for _ in range(depth):
        z.append(branch(z[-1],z[-1]))
    return z


def check(selected,d):
    assert 1 <= len(selected) <= PACKETS and 0 <= d <= DEPTH
    assert 0 <= selected[0] and selected[-1] < 1 << d
    assert all(a < b for a,b in zip(selected,selected[1:]))


def spread(r,d=DEPTH):
    """Distribute the r requested packets to attain the maximum frontier."""
    return [(j << d)//r for j in range(r)]


def gaps(selected,d=DEPTH):
    """Count missing siblings from adjacent packet positions."""
    check(selected,d)
    return d+sum((a^b).bit_length()-2 for a,b in zip(selected,selected[1:]))


def fold(selected,d,get_packet,get_root):
    """Interpret one common shape. Both callbacks can consume a stream."""
    def walk(h,q,a,b):
        if a == b:
            return get_root(h,q)
        if not h:
            return get_packet(q)
        mid = bisect_left(selected,(2*q+1) << (h-1),a,b)
        x = walk(h-1,2*q,a,mid)
        y = walk(h-1,2*q+1,mid,b)
        return branch(x,y)
    return walk(d,0,0,len(selected))


def host(selected,values,d=DEPTH):
    """Build the populated nodes bottom up, then emit one ordered opening."""
    check(selected,d)
    z = defaults(d)
    rows = {}
    for index,v in values.items():
        assert 0 <= index < 32 << d and 1 <= v <= 256
        p,i = divmod(index,32)
        rows[p] = rows.get(p,0)+v*257**i
    tree = [{q:leaf(x) for q,x in rows.items()}]
    for h in range(d):
        src = tree[-1]
        tree.append({q:branch(src.get(2*q,z[h]),src.get(2*q+1,z[h]))
                     for q in {i//2 for i in src}})
    root = tree[d].get(0,z[d])
    fields = []
    def packet(q):
        fields.extend((False,values.get(32*q+i,0)) for i in range(32))
        return tree[0].get(q,z[0])
    def gap(h,q):
        v = tree[h].get(q,z[h])
        fields.append((True,int.from_bytes(v,"big") ^ int.from_bytes(z[h],"big")))
        return v
    assert fold(selected,d,packet,gap) == root
    assert sum(k for k,v in fields) == gaps(selected,d)
    assert sum(v!=0 for k,v in fields) <= len(values)
    return root,fields


def read(selected,data,d=DEPTH):
    """One forward read. No field array is stored."""
    check(selected,d)
    z = defaults(d)
    r = Reader(32*len(selected),gaps(selected,d),data)
    def packet(q):
        rank = 0
        power = 1
        for _ in range(32):
            rank += power*r.field(False)
            power *= 257
        return leaf(rank)
    def gap(h,q):
        return (r.field(True) ^ int.from_bytes(z[h],"big")).to_bytes(32,"big")
    value = fold(selected,d,packet,gap)
    r.finish()
    return value


def demo():
    for selected in [[0],spread(16),list(range(16)),spread(64),spread(256),spread(1024)]:
        indices = {j*1048573 % (1<<32):1+j%256 for j in range(1500)}
        indices[32*selected[-1]+31] = 256
        root,fields = host(selected,indices)
        data = encode(fields)
        assert read(selected,data)==root
        r = len(selected)
        f = gaps(selected)
        assert f <= frontier(r)
        i = sum(k==0 and x!=0 for k,x in fields)
        j = sum(k==1 and x!=0 for k,x in fields)
        print("packets",r,"gaps",f,"labels",i,"roots",j,
              "full",33*r+32*f,"frame",len(data),root.hex()[:14])


if __name__=="__main__":
    demo()
