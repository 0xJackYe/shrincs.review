"""Audit public fixture data only. No imports from either source tree."""
import json
import sys
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path

if not __debug__:
    raise RuntimeError("enable assertions")

def checked(path, oid):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    header = b"blob " + str(len(raw)).encode() + bytes(1)
    assert sha1(header + raw).hexdigest() == oid, path
    return raw

def rows(i, oid):
    p = Path("crosstest/vectors") / ("TVS-%06d" % i) / "vectors.jsonl"
    return [json.loads(line) for line in checked(p,oid).splitlines()]

small = rows(8, "2622e8bf62a670ceff430173b9a4dc161e519796")
ref = rows(25, "9adf360a9415a3d080a9d6bdbadc08eba234f492")
budget = rows(36, "66ad213da481b3b2f60fb22b9077ba3c2cb19f61")
node = json.loads(checked(Path(sys.argv[1]),"29175c1f53f024838b0aced093c51f31e63813f2"))
assert len(node) == 41 and len(ref) == 42 and ref[0]["op"] == "fingerprint"
assert len(small) == 4 and all(r["expected"] is True for r in small)
assert Counter(r["op"] for r in budget) == {"uint_be":20, "message_budget":25}
assert all("signature" not in r["input"] and "sig" not in r["input"] for r in budget)

def H(data):
    return sha256(data).digest()

def case(key, sig, ctx, msg):
    return tuple(map(bytes.fromhex,(key,sig,ctx,msg)))

pos, neg = {}, []
for i,r in enumerate(node):
    fields = ("pubkey","sig","ctx","msg")
    z = case(*(r[k] for k in fields))
    rr = ref[i+1]
    assert rr["id"].endswith("case%02d" % i)
    assert rr["expected"] == r["valid"]
    assert rr["input"]["sha256"] == {k:H(x).hex() for k,x in zip(fields,z)}
    if r["valid"]:
        pos[i] = z
    else:
        neg.append(z)
assert (len(pos),len(neg)) == (29,12)
for r in small:
    u = r["input"]
    pos[r["id"]] = case(u["pubkey"],u["signature"],u["ctx"],u["message"])

def flip(x,j,mask=1):
    return x[:j]+bytes([x[j]^mask])+x[j+1:]

# Rebuild just the inputs of shrincs_tests.cpp lines 40-72.
def changes(p,s,c,m):
    step = 97 if len(s)==5777 else 7
    for j in (*range(32),*range(32,len(s),step)):
        yield p,flip(s,j,1<<(j%8)),c,m
    for j in range(48):
        yield flip(p,j,128),s,c,m
    for k in [1,16,len(s)-1,len(s)]:
        yield p,s[:-k],c,m
    for k in [1,16]:
        yield p,s+bytes(k),c,m
    yield p,s,c,m+bytes(1)
    yield p,s,c+bytes(1) if len(c)<255 else flip(c,254),m
    yield p[:47],s,c,m

extra = [z for i in range(41) if i in pos for z in changes(*pos[i])]
assert len(extra) == 5428

# Field spans of the inner SHA-256 input. Return start offsets with the bytes.
def layout(z):
    p,s,c,m = z
    sf = s[0] != 255
    start = 59 if sf else 50
    return start,start+len(c)+16

def change_index(x,y):
    if len(x)!=len(y):
        return None
    delta = int.from_bytes(x,"big") ^ int.from_bytes(y,"big")
    if delta.bit_count()!=1:
        return None
    return len(x)-1-(delta.bit_length()-1)//8

hits = []
root_pairs = 0
for i,z in pos.items():
    p,s,c,m = z
    cs,ms = layout(z)
    for pp,ss,cc,mm in neg+extra:
        if (pp,ss) != (p,s):
            continue
        for name,x,y,fixed,start in (("ctx",c,cc,m==mm,cs),("msg",m,mm,c==cc,ms)):
            j = change_index(x,y)
            if fixed and j is not None:
                hits.append((i,name,j,start+j))
    # Where a changed public-key byte would affect the opposite root only.
    if isinstance(i,int) and cs+len(c)<=63 and ms>64:
        key_start = 16 if s[0]!=255 else 32
        for off in (63,64):
            j = key_start+off-(cs+len(c))
            assert (flip(p,j,128),s,c,m) in extra
        root_pairs += 1
print("hits",hits,file=sys.stderr)
print("root pairs",root_pairs,file=sys.stderr)
assert len(hits)==7 and {h[3] for h in hits} == {66,75,304,313}
assert root_pairs == 21
assert not any((len(c),len(m))==(255,1) for p,s,c,m in [*pos.values(),*neg,*extra])

def digest(z):
    p,s,c,m = z
    sf = s[0] != 255
    if sf:
        size = (min(255-s[0],64)+7)//8
        leaf = s[:1]+s[17:17+size].rjust(8,bytes(1))
        root,bound,tail = p[32:],p[16:32],leaf
    else:
        leaf = b""
        root,bound,tail = p[16:32],p[32:],bytes(4)
    prefix = s[1:17]+p[:16]
    data = prefix+root+leaf+bytes([0,len(c)])+c+bound+m
    return data,H(data),H(prefix+H(data)+tail)

def emit(i,z,field,j,offset):
    before = pos[i]
    a,_,b = digest(before)
    x,y,h = digest(z)
    if offset is not None:
        assert change_index(a,x) == offset
        assert a[offset]^x[offset] == 1 and h != b
        if z[1][0]==255:
            assert h[:16] != b[:16]  # already different within the FORS prefix
    print(json.dumps(dict(row=i,field=field,index=j,offset=offset,
                          inner=y.hex(),digest=h.hex()),sort_keys=True,separators=(",",":")))

# Output one unchanged control and fourteen deltas per path.
for i in (2,8):
    z = pos[i]
    assert (len(z[2]),len(z[3])) == (255,200)
    emit(i,z,"control",None,None)
    for k,name,start in ((2,"ctx",layout(z)[0]),(3,"msg",layout(z)[1])):
        edges = [j for j in range(1,len(z[k])) if (start+j)%64==0]
        assert len(edges)==(4 if k==2 else 3)
        for j in edges:
            for idx in (j-1,j):
                q = list(z)
                q[k] = flip(q[k],idx)
                assert tuple(q) not in neg+extra
                emit(i,tuple(q),name,idx,start+idx)
