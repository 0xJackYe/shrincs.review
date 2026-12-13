"""Offline R1 helper checks. Reads only pinned public test data, never signs."""
import json
import sys
from decimal import Decimal, getcontext
from hashlib import sha1
from math import comb
from pathlib import Path
from hashlib import sha256
import hmac

def H(b):
    return sha256(b).digest()

def be(x, width):
    return x.to_bytes(width, "big")

prf, seed, sl, sf = [bytes(range(i,i+16)) for i in (0,16,32,48)]
ctx = b"R1"
def frame(root, m):
    return bytes([0,len(ctx)]) + ctx + root + m

def stateful(index, m):
    leaf = bytes([191]) + be(index,8)
    data = frame(sl,m)
    r = hmac.digest(prf + b"\xff"*48, seed + leaf + data, "sha256")[:16]
    d = H(r + seed + H(r + seed + sf + leaf + data) + leaf)
    return seed + bytes(48) + leaf + bytes([22]) + d + bytes(8)

def trial(prefix, j):
    return H(prefix + be(j,2))[:16]

def score(b):
    return sum((v >> 4) + (v & 15) for v in b)

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("python -I check.py REVIEW/crosstest/vectors")

blobs = {
    5: "f2dfc1a93063b793156720a1c9d041a8ed58bd2c",
    18: "e94165808e86af148c0a7ff9f288e76c92a114c7",
    19: "78c927e124bd6b1d160698e3169f7ea43e781719",
    29: "441e8599b81cf353f88ec91dcd6abb75c6a88e21",
    37: "02244c6373a5c9ced9c148f6ce40e5d038ce564d",
    43: "e2a08d0600854a4cfae0ec9af9087a5ab1dcc580",
}

def read(n):
    file = Path(sys.argv[1]) / ("TVS-%06d" % n) / "vectors.jsonl"
    raw = file.read_bytes().replace(b"\r\n",b"\n")
    assert sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == blobs[n]
    return [json.loads(line) for line in raw.splitlines()]

def first(prefix, omit=()):
    for j in range(65536):
        if j not in omit and score(trial(prefix,j)) == 240:
            return j
    return None

def audit(prefix, expected):
    assert first(prefix) == expected
    assert first(prefix, (255,256)) == expected

hexbytes = bytes.fromhex
for n in (5,29):
    seen = []
    for r in read(n):
        x = r["input"]
        key, dig = hexbytes(x["pk_seed"]), hexbytes(x["message_digest"])
        h, i = x["node_height"], x["node_index"]
        if len(key)!=16 or len(dig)!=32 or not (0<=h<256 and 0<=i<2**64):
            continue
        if any("CONSTANT_SUM" in k for k in x):
            continue
        ref = r["observed"]["r1_reference"]
        prefix = key + bytes(48) + bytes([h]) + be(i,8) + b"\x16" + dig + bytes(8)
        c = ref["counter"]
        audit(prefix,c)
        assert [int(a,16) for a in trial(prefix,c).hex()] == ref["indexes"]
        seen.append(c)
    assert len(seen)==6
    print(n,seen,file=sys.stderr)

for n in (19,43):
    seen = []
    for r in read(n):
        x, ref = r["input"], r["observed"]["r1_reference"]
        if r["op"]!="shrincs_sign" or ref.get("indicator",255)==255:
            continue
        sk = hexbytes(x.get("seckey",x.get("shrincs_seckey","")))
        if len(sk)!=82:
            continue
        sig = hexbytes(ref.get("hex",ref.get("signature","")))
        h = sig[0]
        end = 17 + (min(255-h,64)+7)//8
        leaf = bytes([h])+sig[17:end].rjust(8,b"\0")
        c = int.from_bytes(sig[end:end+2],"big")
        context = hexbytes(x["ctx"])
        data = bytes([0,len(context)]) + context + sk[48:64] + hexbytes(x["message"])
        key, rand = sk[32:48], sig[1:17]
        assert rand == hmac.digest(sk[16:32]+b"\xff"*48,key+leaf+data,"sha256")[:16]
        d = H(rand + key + H(rand + key + sk[66:82] + leaf + data) + leaf)
        audit(key + bytes(48) + leaf + b"\x16" + d + bytes(8),c)
        seen.append(c)
    assert len(seen)=={19:9,43:5}[n]
    print(n,seen,file=sys.stderr)

pairs = set()
for r in read(18)+read(37):
    x = r["input"]
    b = hexbytes(x["sf_structure"])
    if len(b)!=2 or b[0]!=1 or not 1<=b[1]<=64:
        continue
    a = x["state_ctr"]
    for v in a if isinstance(a,list) else [a]:
        if v is not None and 0<=int(v)<2**b[1]:
            pairs.add((b[1],int(v)))
for k in range(1,8):
    edge = 256**k
    assert not any({(depth,edge-1),(depth,edge)} <= pairs for depth in range(8*k+1,65))

# The paired deterministic stateful outputs match. Independently recover
# the randomizer in a successful stateless example with explicit entropy.
a, b = [next(r for r in read(19) if r["id"].endswith("/449-u3-c0"+name))
        for name in ("","-optrand")]
assert {k for k,v in a["input"].items() if v!=b["input"][k]} == {"opt_rand"}
assert a["observed"]["r1_reference"]["hex"] == b["observed"]["r1_reference"]["hex"]
slcase = next(r for r in read(43) if r["id"].endswith("/pos-stateless-opt-rand-16"))
x = slcase["input"]
key = hexbytes(x["shrincs_seckey"])
salt = hexbytes(x["opt_rand"])
context = hexbytes(x["ctx"])
framed = bytes([0,len(context)]) + context + key[66:82] + hexbytes(x["message"])
def r_sl(value):
    return hmac.digest(key[16:32],value+framed,"sha256")[:16]

assert len(salt)==16 and r_sl(salt)!=r_sl(key[32:48])
assert hexbytes(slcase["observed"]["r1_reference"]["signature"])[:17] == b"\xff"+r_sl(salt)

# The message numbers select the first example in each cell, in increasing
# order starting at zero. Only the pinned results need to be regenerated.
cases = {255: (160,1311,85963,2822), 256: (471,2382,39288,7029)}
for i, ids in cases.items():
    for number, mask in zip(ids, ("10","01","11","00")):
        m = be(number,4)
        b = stateful(i,m)
        sums = [score(trial(b,j)) for j in (255,256,257)]
        assert "".join(str(int(x==240)) for x in sums[:2]) == mask
        c = first(b)
        assert c == {"10":255, "01":256, "11":255, "00":257}[mask]
        assert (first(b,(255,))!=c) == (c==255)
        assert (first(b,(256,))!=c) == (c==256)
        print(json.dumps(dict(state_ctr=i, leaf_height=191, message=m.hex(),
            pk_seed=b[:16].hex(), message_digest=b[74:106].hex(),
            sums_255_256_257=sums, counter=c, counter_be=be(c,2).hex(),
            packed_digits=trial(b,c).hex()),separators=(",",":")))

# Hold the message fixed across every byte transition of a 64-bit leaf index.
transcript = bytearray()
for k in range(1,8):
    for i in (256**k-1,256**k):
        b = stateful(i,bytes(4))
        c = first(b)
        transcript.extend(b+be(c,2)+trial(b,c))
assert H(transcript).hex() == "037e29a259452906a3b0feecef20b3ef6c29d47f96506666d053c14a88c03f98"
print("carry fingerprint",H(transcript).hex(),file=sys.stderr)

# Coefficient of z^240 in (1+z+...+z^15)^32.
ways = sum((-1)**j * comb(32,j)*comb(271-16*j,31) for j in range(16))
getcontext().prec = 65
p = Decimal(ways) / 2**128
q = 1-p
print("ways",ways,"p",p,"log2 exhaustion",65536*q.ln()/Decimal(2).ln(),file=sys.stderr)
for event in (q**256, q**255*p, q**256*p, q**255*p*p):
    n = int(Decimal("0.05").ln()/(1-event).ln())+1
    assert (1-event)**n <= Decimal("0.05") < (1-event)**(n-1)
    print(event,n,file=sys.stderr)
