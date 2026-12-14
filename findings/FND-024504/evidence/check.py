"""Inventory a pinned public KAT as data and check five synthetic leaf positions.
Python 3.9+, standard library. No upstream code, signing or key generation.
Args: wots_c.kat [cases.jsonl] [--kat]. Without a second file emit JSONL.
With --kat emit only the five proposed PRF blocks in fixture syntax.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from struct import pack

if not __debug__:
    raise SystemExit("Assertions required")

raw = Path(sys.argv[1]).read_bytes()
assert hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == (
    "b082d3a07d192cf5344adde03c5fe049c37ab0ed")
lines = raw.decode("ascii").splitlines()
assert "86cfca6ddcf79da87cd9a6d0ddc388cf43176b95" in lines[2]


def records():
    fields = {}
    for n, line in enumerate(lines + [""], 1):
        if line.startswith("#"):
            continue
        if not line:
            if fields:
                yield first, fields
                fields = {}
            continue
        key, value = line.split(" = ", 1)
        if not fields:
            assert key == "function"
            first = n
        assert key not in fields
        fields[key] = value


def select(b, depth, counter):
    # Common usable domain only. Depth zero supplies no stateful position.
    if not 1 <= depth <= (64 if b else 255) or not 0 <= counter < 2**64:
        return None
    if b:
        return (255-depth, counter) if counter < 2**depth else None
    if counter < depth:
        return 254-counter, 1
    if counter == depth:
        return 255-depth, 0
    return None


def possible(h, i, b, depth):
    # Invert the leaf rules without enumerating a balanced tree.
    if not 0 <= h < 255 or not 0 <= i < 2**min(64, 255-h):
        return False
    if not 1 <= depth <= (64 if b else 255):
        return False
    if b:
        return h == 255-depth
    return (i == 0 and h == 255-depth) or (i == 1 and h >= 255-depth)


def prf(h, i, b, depth, pk, sk):
    addr = pack(">BQBIII", h, i, 21, (b << 24) + (depth << 16), 17, 0)
    assert len(addr) == 22 and len(pk) == len(sk) == 16
    return addr, hashlib.sha256(pk + bytes(48) + addr + sk).digest()[:16]


def field(row, a, b):
    assert a not in row or b not in row
    return int(row[a]) if a in row else int(row[b]) if b in row else None


def leaves(b, depth):
    # Rebuild only positions, left child before right child. No cryptography.
    pending = [(255, 0)]
    while pending:
        h, i = pending.pop()
        if h == 255-depth or (not b and i == 1):
            yield h, i
        else:
            pending.extend([(h-1, i*2+1), (h-1, i*2)])


for b, max_depth in [(0, 255), (1, 10)]:
    for depth in range(1, max_depth+1):
        actual = list(leaves(b, depth))
        if not b:
            actual.reverse()
        assert len(actual) == (2**depth if b else depth+1)
        assert all(select(b, depth, c) == pos and possible(*pos, b, depth)
                   for c, pos in enumerate(actual))
        assert select(b, depth, len(actual)) is None

out = []
counts = Counter()
full = []
for no, (line, row) in enumerate(records(), 1):
    name = row["function"]
    h = field(row, "height", "node_height")
    i = field(row, "index", "node_index")
    b, depth = [int(row[k]) if k in row else None for k in ("tree_balanced", "tree_depth")]
    assert (h is None) == (i is None) and (b is None) == (depth is None)
    if h is None:
        assert name == "base_2b" and b is None
        status = "no_position"
    elif b is None:
        matches = [(shape, d) for shape in (0, 1) for d in range(1, 65 if shape else 256)
                   if possible(h, i, shape, d)]
        assert matches == ([(0, 255)] if h == 0 else [])
        status = "compatible_pair" if matches else "impossible_pair"
    else:
        full.append(no)
        assert not possible(h, i, b, depth)
        status = "impossible_tuple"
    if name == "PRF":
        assert int(row["chain_index"]) == 17
        # Published fixture values are deterministic test data only.
        _, result = prf(h, i, b, depth, bytes.fromhex(row["pk_seed"]), bytes.fromhex(row["sk_seed"]))
        assert result.hex() == row["output"]
    counts[status] += 1
    out.append(dict(case=no, line=line, function=name, height=h, index=i,
                    tree_balanced=b, tree_depth=depth, status=status))

assert full == [7, 18, 19, 23, 34, 35]
assert counts == dict(no_position=5, compatible_pair=13, impossible_pair=13, impossible_tuple=6)
assert select(0, 255, 255) == (0, 0)
assert len(out) == 37
print(dict(counts), file=sys.stderr)

# One coordinate changes per edge. All seeds here are fixed public test bytes.
coords = [(245, 1, 0, 10), (246, 1, 0, 10), (245, 1, 0, 11),
          (245, 1, 1, 10), (245, 258, 1, 10)]
pk, sk = bytes(range(16)), bytes(range(16, 32))
for num, ((h, i, b, depth), c) in enumerate(zip(coords, (9, 8, 9, 1, 258)), 38):
    assert possible(h, i, b, depth) and select(b, depth, c) == (h, i)
    addr, value = prf(h, i, b, depth, pk, sk)
    out.append(dict(case=num, function="PRF", height=h, index=i, tree_balanced=b,
                    tree_depth=depth, counter=c, chain_index=17, pk_seed=pk.hex(),
                    sk_seed=sk.hex(), address=addr.hex(), output=value.hex(), status="proposed"))
for left, right, axis in [(0, 1, 0), (0, 2, 3), (0, 3, 2), (3, 4, 1)]:
    assert [k for k in range(4) if coords[left][k] != coords[right][k]] == [axis]
assert len({x["output"] for x in out[37:]}) == 5

if len(sys.argv) > 2 and sys.argv[2] != "--kat":
    assert out == [json.loads(s) for s in Path(sys.argv[2]).read_bytes().splitlines()]
    print("37 inventory rows and 5 controls matched", file=sys.stderr)
if sys.argv[-1] == "--kat":
    for rec in out[37:]:
        for key in ("function", "pk_seed", "sk_seed", "height", "index",
                    "tree_balanced", "tree_depth", "chain_index", "output"):
            print(key, "=", rec[key])
        print()
elif len(sys.argv) == 2:
    for rec in out:
        print(json.dumps(rec, separators=(",", ":")))
