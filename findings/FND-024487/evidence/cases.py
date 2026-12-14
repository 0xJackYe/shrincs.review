"""Deterministic snapshot cases. Each index identifies an abstract position."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from snapshot import BITS, SIZE, U, K, PACKETS, Mark, encode, unpack


def make(t, n, ordinal):
    if t == "empty" or t == "low":
        return list(range(n))
    if t == "high":
        return list(range(U-n,U))
    if t == "spread":
        return [i*U//n for i in range(n)]
    if t == "halves":
        return sorted([(i//2) + (i%2)*(U//2) for i in range(n)])
    if t == "affine":
        return sorted([(i*2654435761+ordinal*3571) % U for i in range(n)])
    if t == "gaps":
        return [i+i//31 for i in range(n)]
    if t == "boundary":
        return [0,1,30,31,32,33,511,512,513,65535,65536,2**31-1,2**31,U-33,U-32,U-2,U-1]
    raise AssertionError(t)


def cases():
    for n in (0,1,2,3,8,15,16,17,18,19,20,21,22,31,32,33,64,127,128,129,
              198,199,200,201,202,255,256,257,511,512,513,1024,1998,1999,2000,2001,2002,
              4095,4096,4097,K-1,K):
        yield "low", n
    yield "boundary", 17
    for t in ("high","spread","halves","affine","gaps"):
        for n in (1,2,7,33,128,255,256,257, K):
            yield t, n
    yield "affine", K-1
    yield "spread", K-1


def fixture(ordinal, layout, k):
    indices = make(layout,k,ordinal)
    assert len(indices) == k == len(set(indices))
    pairs = [(x,1+(i*37+ordinal)%256) for i,x in enumerate(indices)]
    if k == 1:
        m = Mark(indices[0]//32,indices[0]%32)
        pairs[0]=(indices[0],255)
    elif k and ordinal % 3 == 0:
        m = Mark(indices[-1]//32,indices[-1]%32)
        pairs[-1] = (indices[-1],1)
    elif ordinal % 3 == 1:
        m = Mark(PACKETS-1)
        if k:
            pairs[0]=(indices[0],256)
    else:
        m = Mark(0,0)
        if k and pairs[0][0] == 0:
            pairs[0]=(0,255)
    return pairs,m


def binary(pairs, m):
    return (struct.pack(">IQ",len(pairs),m.label())+
            b"".join(struct.pack(">IB",x,y-1) for x,y in pairs))


def native(path, payload):
    result = subprocess.run([str(path.resolve())],input=payload,
                            stdout=subprocess.PIPE,check=True).stdout
    assert len(result)==4+SIZE
    return result[4:], int.from_bytes(result[:4],"big")


def check(binaries=(), large=True):
    results=[]
    for ordinal,(layout,k) in enumerate(cases()):
        if not large and k >= 1000:
            continue
        pairs,mark=fixture(ordinal, layout, k)
        wire,used=encode(pairs,mark)
        assert len(wire)==SIZE and used < BITS
        assert unpack(wire)==(pairs,mark,used)
        assert wire[(used+7)//8:] == bytes(SIZE-(used+7)//8)
        if used % 8:
            assert wire[used//8] % (1 << (8-used%8)) == 0
        payload=binary(pairs,mark)
        for exe in binaries:
            assert native(exe,payload)==(wire,used),(ordinal,layout,k)
        record=dict(case=ordinal,layout=layout,active=k,marker=mark.label(),used=used,
                    image_sha256=sha256(wire).hexdigest())
        results.append(record)
        if k >= K-1:
            print(layout,k,used,BITS-used,flush=True)
    print(len(results),"cases,",len(binaries),"C builds,",max(r['used'] for r in results),
          "peak bits",flush=True)
    return results


if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--binary",type=Path,action="append",default=[])
    ap.add_argument("--quick",action="store_true")
    ap.add_argument("--save",type=Path)
    args=ap.parse_args()
    if not __debug__:
        ap.error("Use Python with assertions")
    rows=check(args.binary,not args.quick)
    if args.save:
        args.save.write_text(json.dumps(rows,sort_keys=True,indent=2)+"\n")
