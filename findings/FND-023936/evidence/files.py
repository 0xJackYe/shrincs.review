"""Read 4 KiB pages at their actual offsets in sparse temporary files.

Records are synthetic. A repeated test pattern makes a separate reference
calculation possible. The file traversal never uses the pattern as a shortcut.
"""
import argparse
from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from layout import Layout, PLANS, N, PAGE, RUN, BLOCK


def word(i, digit=0):
    return bytes([digit]) + sha256((i%BLOCK).to_bytes(2, 'big')).digest()


def packet(data):
    return sha256(b'p'+data).digest()


def branch(a, b):
    return sha256(b'n'+a+b).digest()


@lru_cache(None)
def ordinary(d, j):
    if d == 27:
        return packet(word(j))
    return branch(ordinary(d+1, j*2%BLOCK), ordinary(d+1, (j*2+1)%BLOCK))


def reference(values, d=0, j=0):
    if not any(x >> (27-d) == j for x in values):
        return ordinary(d, j%BLOCK)
    if d == 27:
        return packet(word(j, values[j]))
    return branch(reference(values, d+1, 2*j), reference(values, d+1, 2*j+1))


def record_file(layout, cursor, indices, values):
    stream = TemporaryFile('w+b')
    size = layout.packet(N)
    stream.truncate(size)
    stream.seek(0)
    stream.write(cursor.to_bytes(4, 'big'))
    # Populate the whole upper directory, including stale digests on the
    # selected paths. Those digests must never be used by the traversal.
    for (d,i), address in layout.upper.items():
        stream.seek(address)
        stream.write(ordinary(d,0))
    stream.seek((1+layout.middle)*PAGE)
    table = ordinary(18,0)*128
    for _ in range(2048):
        stream.write(table)
    for b in sorted({x//BLOCK for x in indices}):
        lo = b*BLOCK
        stream.seek(layout.packet(lo))
        stream.write(b''.join(word(i, values.get(i,0)) for i in range(lo,lo+BLOCK)))
    stream.flush()
    assert os.fstat(stream.fileno()).st_size == size
    return stream


def trial(plan, cursor, other):
    labels = {cursor:1, other:2}
    indices = set(labels)
    cache = {}
    calls = reads = 0
    siblings = []
    with record_file(plan, cursor, indices, labels) as stream:
        def get(offset, size):
            nonlocal reads
            reads += size
            first = offset//PAGE
            last = (offset+size-1)//PAGE
            data = []
            for p in range(first,last+1):
                if p not in cache:
                    block = os.pread(stream.fileno(), PAGE, p*PAGE)
                    assert len(block)==PAGE
                    cache[p] = block
                data.append(cache[p])
            joined = b''.join(data)
            return joined[offset%PAGE : offset%PAGE+size]

        assert int.from_bytes(get(0,4),'big')==cursor

        def visit(d,j):
            nonlocal calls
            pos = plan.digest(d,j)
            if pos is not None and not any(x>>(27-d)==j for x in indices):
                return get(pos,32)
            calls += 1
            if d == 27:
                return packet(get(plan.packet(j),33))
            a,b = visit(d+1,2*j),visit(d+1,2*j+1)
            if cursor >> (27-d) == j:
                bit = (cursor >> (26-d)) & 1
                siblings.append((bit,a if bit else b))
            return branch(a,b)

        root = visit(0,0)
        assert root == reference(labels)
        assert len(siblings)==27
    # The alternative root consumes only the sibling results already in RAM.
    alt = packet(word(cursor,3))
    for right,value in siblings:
        alt = branch(value,alt) if right else branch(alt,value)
    labels[cursor]=3
    assert alt == reference(labels)
    predicted = {0}
    for i in indices:
        predicted.update(plan.pages_at(i//RUN))
        start = plan.packet((i//BLOCK)*BLOCK)//PAGE
        predicted.update(range(start,start+5))
    assert set(cache)==predicted
    order=sorted(cache)
    return dict(name=plan.name,first=cursor,second=other,logical=reads,
                calls=calls+28, pages=len(order),transferred=PAGE*len(order),
                offsets=order,first_root=root.hex(),second_root=alt.hex())


def testcases():
    yield 0,0
    yield N-1,N-1
    yield 0,N-1
    yield N-1,0
    yield 0,1
    yield 0,511
    yield 0,512
    yield 0,2*BLOCK
    yield RUN-1,RUN
    for i in [1,2,3,4,5,6,7,8,9,127,128,129]:
        yield i*BLOCK-1,i*BLOCK
    for i in [2,223,224,225,255,256,257,478,479,480,481,511,512,513,768,1920,2047]:
        yield i*RUN-1,i*RUN
        yield 0,i*RUN
        yield i*RUN,N-1


def run():
    cases = list(dict.fromkeys(testcases()))
    result = []
    for name,(_,_,bound) in PLANS.items():
        plan = Layout(name)
        rows = [trial(plan,a,b) for a,b in cases]
        assert max(v["pages"] for v in rows)==bound
        print(name,len(rows),bound,max(v["logical"] for v in rows),
              max(v["calls"] for v in rows),flush=True)
        result.extend(rows)
    # For a given request, both computed roots are layout independent.
    k = len(cases)
    for i in range(k):
        for field in ('first_root','second_root'):
            assert len({r[field] for r in result[i::k]})==1
    return result


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',type=Path)
    args=p.parse_args()
    if not __debug__:
        p.error("Use Python without optimization")
    rows=run()
    if args.write:
        args.write.write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
