"""FORS address tests. Python 3.10+, standard library, no network or imports from inputs."""
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path
from struct import pack
import json
import sys

if not __debug__:
    raise SystemExit("Enable assertions")
base = Path(sys.argv[1]) / "crosstest" / "vectors"
blobs = {
    10: "a57aab33cabbe98424e01ff0d4b31a306b4b5da1",
    16: "3365f7ae44d31c2cf3389c7c688c450f98219599",
    41: "c6ec52ad0d4c7e750fec11c7b44fd7721e21e4d3",
}
cases = {}
for n, oid in blobs.items():
    raw = (base / f"TVS-{n:06}" / "vectors.jsonl").read_bytes().replace(b"\r\n",b"\n")
    assert sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == oid
    rows = [json.loads(line) for line in raw.splitlines()]
    assert {r["op"] for r in rows} == ({"xmss_pubkey_from_sig"} if n == 10 else {"fors_node"})
    cases[n] = rows

def counts(rows):
    return Counter(r["input"]["keypair_index"] for r in rows)

assert counts(cases[10]) == {0:1, 510:1, 511:10, 512:1, 2**32-1:1, 2**32:1, -1:1}
for n, zeros in ((16,21), (41,28)):
    assert counts(cases[n]) == {0:zeros, 511:1, 2**32-1:1, 2**32:1, -1:1}

# x is the caller's nine-bit index. Low nine bits also agree on the UInt32 maximum.
assert all((x & 511) in (0,511) for x in counts(cases[16]+cases[41]) if 0 <= x < 2**32)
probes = [0,511,255,170,204,240,1,2,4,16]
# Mask bits 0..8 select input bits for XOR, bit 9 is the constant term.
def column(mask, xs):
    return tuple((mask & (512 | x)).bit_count() % 2 for x in xs)

all_masks = range(1024)
simple = [m for m in all_masks if (m & 511).bit_count() <= 1]
assert len(simple) == 20
for length, expected in [(2,(4,9,4,256)), (3,(6,1,8,128)),
                          (6,(20,1,64,16)), (10,(20,1,1024,1))]:
    xs = probes[:length]
    totals = []
    for family in (simple, all_masks):
        freq = Counter(column(m,xs) for m in family)
        totals.extend([len(freq), freq[column(256,xs)]])
    assert tuple(totals) == expected
# The size alone is insufficient. This alternative final row leaves two possibilities.
assert len({column(m,probes[:-1]+[8]) for m in all_masks}) == 512
alt = probes[:-1]+[8]
assert [m for m in all_masks if column(m,alt)==column(256,alt)] == [256,496]
assert [m for m in simple if column(m,probes[:2])==column(256,probes[:2])] == [1 << j for j in range(9)]
assert all(column(m,probes[:3])!=column(256,probes[:3]) for m in simple if m!=256)

tree = 2**36 - 1
def address(x, tag, h=0, j=0):
    a = pack(">BQBIII", 0, tree, tag, x, h, j)
    assert len(a) == 22 and a[12] == (x >> 8) and a[13] == x % 256
    return a

def block(i):
    return bytes(range(i,i+16))

def digest(a, payload, start):
    return sha256(block(start) + bytes(48) + a + payload).digest()[:16]

# Check the two existing synthetic caller-maximum answers with only positive inputs.
def check_positive(n, key, height, index, start):
    row, = [r for r in cases[n] if r["input"]["keypair_index"] == 511]
    i = row["input"]
    assert (i["layer"],i["tree_address"],i["node_height"],i["node_index"]) == (0,tree,height,index)
    assert i["sk_seed"] == block(start).hex() and i["pk_seed"] == block(start+32).hex()
    def node(h,j):
        if h:
            data = node(h-1, 2*j) + node(h-1, 2*j+1)
        else:
            data = digest(address(511,6,0,j),block(start),start+32)
        return digest(address(511,3,h,j),data,start+32)
    assert node(height,index).hex() == row["observed"][key]["hex"]

check_positive(16,"r1_reference",13,9,0)
check_positive(41,"r1_spec_model",0,0,16)

# Standalone test inputs. Hold each payload fixed across x to isolate the address.
seen = set()
pair = {}
for x in probes:
    record = {"keypair_index":x}
    for label,tag,h,payload in [("prf",6,0,block(16)), ("leaf",3,0,block(80)),
                                ("parent",3,1,block(96)+block(112))]:
        a = address(x,tag,h)
        record[label] = {"address":a.hex(), "payload":payload.hex(),
                         "expected":digest(a,payload,48).hex()}
        seen.add(record[label]["expected"])
        if x == 511:
            pair[label] = a
        if x == 255:
            assert [j for j in range(22) if a[j] != pair[label][j]] == [12]
            assert a[12] ^ pair[label][12] == 1
    print(json.dumps(record, sort_keys=True, separators=(",",":")))
assert len(seen) == 30
