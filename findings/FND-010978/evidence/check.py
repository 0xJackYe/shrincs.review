"""Check with Python 3.10+, assertions on. See finding.md for inputs."""
from pathlib import Path
import sys
import json
from hashlib import sha1
from hashlib import sha256
from itertools import combinations
from functools import reduce
from operator import or_
import hmac

def digest(pk, rand, ctx, msg):
    frame = bytes((0, len(ctx))) + ctx + pk[32:] + msg
    inner = sha256(rand + pk[:32] + frame).digest()
    return sha256(rand + pk[:16] + inner + bytes(4)).digest()

def indices(d):
    return int.from_bytes(d[17:22], "big") % 2**36, int.from_bytes(d[22:24], "big") % 512

def walk(t, leaf):
    result = []
    for _ in range(5):
        result.append([t, leaf])
        t, leaf = divmod(t, 512)
    return result

def fixture(i):
    # Numeric fixture parameters from GRV-000162, lines 179-189.
    material = bytes(96 + j for j in range(48))
    pk = material[-16:] + bytes.fromhex("be7acb5dc4016c6eb30c2f8abe6044d60c5f01cf14735386cca178b00864f055")
    msg = bytes([i])*32
    mac = hmac.new(material[16:32], digestmod=sha256)
    for part in (pk[:16], bytes(2), pk[-16:], msg):
        mac.update(part)
    d = digest(pk, mac.digest()[:16], b"", msg)
    return d

def missing(xs):
    return {(a,b,u,v) for a,b in combinations(range(9),2)
            for u in range(2) for v in range(2)
            if not any((x>>a)&1 == u and (x>>b)&1 == v for x in xs)}

def blob(path, oid):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == oid
    return raw

def direct(rows):
    inside = []
    for v in rows:
        x = v["input"]
        assert v["op"] == "hypertree_verify"
        if (0 <= x["tree_index"] < 2**36 and 0 <= x["leaf_index"] < 512
                and all(len(bytes.fromhex(x[name])) == size for name,size in
                        [("signature",3520),("message",16),("sl_root",16),("pk_seed",16)])):
            inside.append((x,v["expected"].lower().split()[0]))
    good = [x for x,label in inside if label == "true"]
    assert sorted((x["tree_index"],x["leaf_index"]) for x in good) == [(0,0),(2**36-1,511)]
    flips = []
    for x,label in inside:
        assert label in ("true","false")
        if label == "false":
            for y in good:
                if all(x[f] == y[f] for f in x if f != "tree_index"):
                    flips.append(x["tree_index"] ^ y["tree_index"])
    return len(inside),flips

def flip(s,i,mask):
    return s[:i] + bytes([s[i]^mask]) + s[i+1:]

def changes(pk, sig, ctx, msg):
    step = 97 if len(sig)==5777 else 7
    for i in [*range(32), *range(32,len(sig),step)]:
        yield pk, flip(sig,i,1<<(i%8)), ctx, msg
    for i in range(48):
        yield flip(pk,i,128), sig, ctx, msg
    for part in [sig[:-1],sig[:-16],sig[:1],b"",sig+bytes(1),sig+bytes(16)]:
        yield pk, part, ctx, msg
    yield pk, sig, ctx, msg+bytes(1)
    yield pk, sig, ctx+bytes(1) if len(ctx)<255 else flip(ctx,254,1), msg
    yield pk[:47], sig, ctx, msg

def projection(pk, sig, ctx, msg):
    if len(pk)==48 and len(ctx)<=255 and len(sig)==5777 and sig[:1]==b"\xff":
        d = digest(pk,sig[1:17],ctx,msg)
        t,l = indices(d)
        # Independent bit-string reading of the two kept fields.
        s = format(int.from_bytes(d,"big"),"0256b")
        assert (t,l)==(int(s[140:176],2),int(s[183:192],2))
        return t

def supplements(xs, sample):
    # Encode the missing combinations reached by each available example.
    need = sorted(missing(xs))
    masks = [sum(1<<j for j,(a,b,u,v) in enumerate(need)
                 if (x>>a)&1 == u and (x>>b)&1 == v) for x in sample]
    for k in range(1,len(sample)+1):
        good = [ix for ix in combinations(range(len(sample)),k)
                if reduce(or_,(masks[i] for i in ix)) == (1<<len(need))-1]
        if good:
            return k,len(good),good

def main(folder, node):
    sets = {}
    for n,oid in [(12,"a495a1c17d12c70fe595775e5d534bd699e6d56e"),
                  (25,"9adf360a9415a3d080a9d6bdbadc08eba234f492"),
                  (33,"cd8f18970e43c8f232fe5b534303c14744d198f4")]:
        raw = blob(folder / f"TVS-{n:06}" / "vectors.jsonl",oid)
        sets[n] = [json.loads(row) for row in raw.splitlines()]
    assert [len(sets[n]) for n in (12,25,33)] == [22,42,21]
    assert direct(sets[12]) == (4,[1]) and direct(sets[33]) == (3,[])
    raw = blob(node,"29175c1f53f024838b0aced093c51f31e63813f2")
    assert sha256(raw).hexdigest() == sets[25][0]["observed"]["r1_reference"]["sha256"]
    rows = json.loads(raw)
    positives, negatives = {}, []
    count = 0
    for j,(case,record) in enumerate(zip(rows,sets[25][1:],strict=True)):
        x = record["input"]
        assert x["case"] == f"shrincs_vectors.json[{j}]" and record["expected"] == case["valid"]
        fields = ("pubkey","sig","ctx","msg")
        args = [bytes.fromhex(case[f]) for f in fields]
        for name,data in zip(fields,args):
            assert sha256(data).hexdigest() == x["sha256"][name]
        t = projection(*args)
        if case["valid"]:
            if t is not None:
                positives[j] = t
            for changed in changes(*args):
                count += 1
                alt = projection(*changed)
                if alt is not None:
                    negatives.append(alt)
        elif t is not None:
            negatives.append(t)
    assert count == 5428 and list(positives)==[6,7,8,14,21,22,23]
    high = [t>>27 for t in positives.values()]
    assert high == [373,236,148,259,504,37,376]
    base = high + [0,511]
    assert len(missing(high)) == 14
    assert missing(base)=={(0,1,0,1),(1,8,1,0),(3,5,1,0),(3,6,1,0),(5,6,0,1)}
    assert (len(negatives),len(set(negatives))) == (991,472)
    assert not missing([y>>27 for y in negatives])
    assert not any((y^x)==1<<b for x in positives.values()
                   for y in negatives for b in range(27,36))
    freq = [sum((y>>(a+27))&1==u and (y>>(b+27))&1==v for y in negatives)
            for a,b,u,v in sorted(missing(base))]
    assert freq == [105,107,111,120,111]
    digests = [fixture(i) for i in range(24)]
    assert sha256(b"".join(digests)).hexdigest() == "0c1d2b0637b94641488e9c64815cb6c5a5ee491ee3f213fa6acfb9768dc68346"
    sample = [indices(d)[0]>>27 for d in digests]

    def fixed(xs):
        return [a for a in range(1,512) if len({(a&v).bit_count()%2 for v in xs})==1]

    assert fixed(base) == [43]
    for xs,expected in ((base,(2,3,2)),(high,(3,16,4)),([],(8,6,0))):
        k,n,groups = supplements(xs,sample)
        both = []
        for ix in groups:
            plus = xs + [sample[i] for i in ix]
            assert not missing(plus)
            if not fixed(plus):
                both.append(ix)
        assert (k,n,len(both)) == expected
        print("starting values",len(xs),"minimum extra",k,"choices",n,
              "also separate every affine rule",both,file=sys.stderr)
        if xs == base:
            assert groups == [(8,13),(12,21),(19,21)]
            assert both == [(12,21),(19,21)]
        if xs == high:
            assert (0,1,5) in both

    def emit(name,t,l):
        steps = walk(t,l)
        bits = f"{t:036b}" + f"{l:09b}"
        for j,(tree,leaf) in enumerate(steps):
            cut = 36 - 9*j
            assert tree == int("0"+bits[:cut],2) and leaf == int(bits[cut:cut+9],2)
        print(json.dumps(dict(source=name,tree_index=t,leaf_index=l,
                              tree_leaf_by_layer=steps),separators=(",",":")))

    for i in (0,1,5,12,21):
        emit(f"GRV-000162/{i}",*indices(digests[i]))
    for r in sets[12][:2]:
        x = r["input"]
        for bit in (27,35):
            emit(r["id"]+f" xor bit {bit}",x["tree_index"]^(1<<bit),x["leaf_index"])

if __name__ == "__main__":
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit("Run with assertions enabled and two paths per finding.md")
    main(Path(sys.argv[1]),Path(sys.argv[2]))
