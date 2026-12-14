"""Independent exact interval check and differential C99 runner."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from codec import encode,decode
from paths import fold,gaps,spread,host,read,defaults
from sizes import plan,frontier


def reference(fields):
    """Forward full-width intervals. Intended only for short cases."""
    n = sum(not root for root,_ in fields)
    f = len(fields)-n
    i = sum(not root and x!=0 for root,x in fields)
    j = sum(root and x!=0 for root,x in fields)
    length,header,tag = plan(n,f,i,j)
    if not length:
        return b""
    free = [n,f]
    live = [i,j]
    w = 1 << 32
    total = 32
    a = 0
    for root,x in fields:
        if header == 2 and not root:
            lo,hi,d = x,x+1,257
        elif header == 2:
            lo,hi,d = 0,1,1
        else:
            d,r = free[root],live[root]
            lo,hi = (0,r) if x else (r,d)
            free[root] -= 1
            live[root] -= int(x!=0)
        end = a+w*hi//d
        a += w*lo//d
        w = end-a
        assert w
        while w < 1 << 31:
            a *= 2
            w *= 2
            total += 1
        if x and (root or header!=2):
            payload = 256 if root else 8
            a = (a << payload)+w*(x if root else x-1)
            total += payload
    h = 1 << 31
    cut = (a+h-1)//h
    assert a <= cut*h < a+w
    message = (tag << (total-31))+cut
    return (message << (length*8-header-total+31)).to_bytes(length,"big")


def layout(selected):
    kinds = []
    def packet(q):
        kinds.extend([False]*32)
        return b""
    def missing(h,q):
        kinds.append(True)
        return b""
    fold(selected,27,packet,missing)
    assert sum(kinds) == gaps(selected)
    return kinds


def arbitrary(selected,i,j,seed):
    rng = Random(seed)
    n,f = 32*len(selected),gaps(selected)
    a = [1+rng.randrange(256) for _ in range(i)]+[0]*(n-i)
    b = [1+rng.randrange((1<<256)-1) for _ in range(j)]+[0]*(f-j)
    if a and i:
        a[0] = 256
        if i > 1:
            a[1] = 1
    if b and j:
        b[0] = (1<<256)-1
        if j > 1:
            b[1] = 1
    rng.shuffle(a)
    rng.shuffle(b)
    fields = [(kind,(b if kind else a).pop()) for kind in layout(selected)]
    assert not a and not b
    return selected,fields


def cases(full):
    for i in range(33):
        for j in range(28):
            t = i*28+j
            yield arbitrary([(t*13771931)%(1<<27)],i,j,t)
    rng = Random(19)
    for r in [2,3,8,16,31,47,64,133]+([257,512,1024] if full else []):
        selected = spread(r)
        f,n = gaps(selected),32*r
        assert f == frontier(r)
        m = 256*n//257
        for i,j in [(0,0),(0,1),(0,f-1),(0,f//2),(1,0),(n,f-1),
                    (0,f),(n//2,f),(m,f),(m+1,f),(n,f)]:
            yield arbitrary(selected,i,j,53*r+i+j)
        mixed = sorted(rng.sample(range(1<<27),r))
        yield arbitrary(mixed,n//3,gaps(mixed)//4,1337+r)
    for sel in [[0],spread(16),list(range(16)),spread(64),spread(256),spread(1024)]:
        values = {j*1048573 % (1<<32):1+j%256 for j in range(1500)}
        values[32*sel[-1]+31] = 256
        root,fields = host(sel,values)
        assert read(sel,encode(fields)) == root
        yield sel,fields


def compare(executable,full):
    stats = Counter()
    cases_hash = sha256()
    stream,expect = bytearray(),bytearray()
    total = 0
    for selected,fields in cases(full):
        frame = encode(fields)
        size = len(frame)
        r = len(selected)
        assert size <= 33*r+32*gaps(selected)
        assert decode([a for a,v in fields],frame) == fields
        if r <= 3:
            assert reference(fields) == frame
        i = sum(not root and x!=0 for root,x in fields)
        j = sum(root and x!=0 for root,x in fields)
        h = plan(32*r,gaps(selected),i,j)[1]
        stats[h] += 1
        stream.extend(r.to_bytes(2,"big")+size.to_bytes(4,"big"))
        for x in selected:
            stream.extend(x.to_bytes(4,"big"))
        stream.extend(frame)
        total += len(fields)
        for root,value in fields:
            expect.extend(value.to_bytes(32 if root else 2,"big"))
    cases_hash.update(stream)
    cases_hash.update(expect)
    print("Fields",total,"frames",sum(stats.values()),sorted(stats.items()),flush=True)
    print("Stream and expected output",len(stream),len(expect),cases_hash.hexdigest(),flush=True)
    if executable:
        child = subprocess.run([str(executable.resolve())],input=bytes(stream),
                               stdout=subprocess.PIPE,check=True)
        assert child.stdout == expect
        print("C reader matched every field.")


if __name__=="__main__":
    args = ArgumentParser()
    args.add_argument("--full",action="store_true")
    args.add_argument("--reader",type=Path)
    ns = args.parse_args()
    compare(ns.reader,ns.full)
