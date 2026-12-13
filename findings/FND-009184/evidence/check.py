"""Run from the review root. --emit writes synthetic JSON lines to stdout."""
from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import Path
import sys

BLOBS = {
    7:  "17e26e3c0c4c4ce49e59e0e0fb7540d8b231a605",
    8:  "2622e8bf62a670ceff430173b9a4dc161e519796",
    20: "1bd510d478acc0e7636acbde8816f3dfaff5375e",
    22: "3344856a1a383a86fc72d43fa54cb023f24d1de8",
    24: "2cc4723a766ad5a472aa6fa579fffc9fb59e3670",
    25: "9adf360a9415a3d080a9d6bdbadc08eba234f492",
}

def census():
    rows = []
    for i, blob in BLOBS.items():
        path = Path(f"crosstest/vectors/TVS-{i:06d}/vectors.jsonl")
        data = path.read_bytes().replace(b"\r\n", b"\n")
        header = b"blob %d\0" % len(data)
        if sha1(header+data).hexdigest() != blob:
            raise ValueError(f"unexpected revision of {path}")
        for j, line in enumerate(data.splitlines(), 1):
            r = json.loads(line)
            if r.get("op") in ("verify", "shrincs_verify") and "ctx" in r["input"]:
                rows.append((i,j,bytes.fromhex(r["input"]["ctx"])))
    return rows

# Low four bits select the left end, next four the right, bit 8 folds CRLF.
W = bytes([9,10,13,32])
def convert(x, mask, first):
    def fold(y):
        return y.replace(b"\r\n", b"\n") if mask & 256 else y
    if first:
        x = fold(x)
    for shift in (0,4):
        chars = bytes(v for j,v in enumerate(W) if mask & (1 << (j+shift)))
        if chars:
            x = x.lstrip(chars) if shift == 0 else x.rstrip(chars)
    return x if first else fold(x)

base = b"A\nB"
combined = [b"\tA\r\nB\n", b"\rA\nB\r", b" A\nB ", b"\nA\nB\t"]
single = [bytes([b])+base for b in W] + [base+bytes([b]) for b in W] + [b"A\r\nB"]

def check(rows):
    counts = Counter(i for i,j,x in rows)
    assert list(counts.values()) == [61,4,34,19,6,41]
    assert sum(len(x)>255 for i,j,x in rows) == 2
    # Additional control outside the explicit row count. See TVS-000025.
    extra = [x+b"\0" if len(x)<255 else x[:-1]+bytes([x[-1]^1])
             for i,j,x in rows if i==25]
    for first in (False, True):
        old, exact, binary, stand = Counter(), set(), set(), set()
        for mask in range(512):
            def mapped(x):
                return convert(x, mask, first)
            changed = tuple((i,j) for i,j,x in rows if mapped(x) != x)
            assert changed == tuple(k for k,bit in [((22,2),16),((22,3),2)] if mask & bit)
            assert all(mapped(x)==x for x in extra)
            old[changed] += 1
            four = tuple(map(mapped,combined))
            stand.add(four)
            exact.add((changed, four[:3]))
            flags = tuple(mapped(x)!=x for x in single)
            assert sum(int(v)<<j for j,v in enumerate(flags)) == mask
            assert all(mapped(x) in (x,base) for x in single)
            binary.add((changed, flags[0], *flags[2:4], *flags[5:]))
            assert bool(changed or four[:3]!=tuple(combined[:3])) == bool(mask)
        assert sorted(old.values()) == [128]*4
        assert len(exact)==len(binary)==len(stand)==512
    print(dict(counts), len(rows), len(set(x for i,j,x in rows)), file=sys.stderr)
    print(sorted(old.values()), len(exact),len(binary),len(stand),file=sys.stderr)

def H(x):
    return sha256(x).digest()

def vector(name,ctx):
    # Public labels only. No signing or verification.
    R,P,L,S = (bytes(range(i,i+16)) for i in (0,16,32,48))
    leaf = bytes([254])+int(1).to_bytes(8,"big")
    msg = bytes(range(64,96))
    frame = bytes([0,len(ctx)])+ctx
    inner_sl = H(R+P+L+frame+S+msg)
    inner_sf = H(R+P+S+leaf+frame+L+msg)
    return dict(name=name,ctx=ctx.hex(),frame=frame.hex(),
                inner_sl=inner_sl.hex(),inner_sf=inner_sf.hex(),
                H_msg_sl=H(R+P+inner_sl+bytes(4)).hex(),
                H_msg_sf=H(R+P+inner_sf+leaf).hex())

def main():
    check(census())
    vectors = [vector("base",base)]
    vectors += [vector(f"C{i}",x) for i,x in enumerate(combined,1)]
    vectors += [vector(f"B{i}",x) for i,x in enumerate(single)]
    for key in ("frame","inner_sl","inner_sf","H_msg_sl","H_msg_sf"):
        assert len({v[key] for v in vectors}) == 14
    text = "".join(json.dumps(v,sort_keys=True)+"\n" for v in vectors)
    if "--emit" in sys.argv:
        sys.stdout.write(text)
    else:
        saved = Path(__file__).with_name("contexts.jsonl").read_text(encoding="ascii")
        assert saved == text
    print("JSONL SHA256 (LF)",sha256(text.encode()).hexdigest(),file=sys.stderr)

if __name__ == "__main__":
    main()
