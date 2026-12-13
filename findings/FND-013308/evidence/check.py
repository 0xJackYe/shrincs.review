"""Read public test fixtures only. Never imports a project implementation."""
from hashlib import sha1, sha256
from itertools import combinations
from pathlib import Path
from struct import pack
import json
import sys

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("python -I check.py REVIEW/crosstest/vectors")


def load(n, blob):
    path = Path(sys.argv[1]) / f"TVS-{n:06}" / "vectors.jsonl"
    data = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha1(b"blob %d\0" % len(data) + data).hexdigest() == blob
    return [json.loads(line) for line in data.splitlines()]


tw = load(3, "92be0244839e8fe48f5f683e9cc03535c1a4c325")
wc = load(4, "dacc02b04c772ab54fc143a5998397d13939f3b4")
fx = load(13, "985487d0a452a9223bff5cf57afe420a7cb45757")
assert (len(tw), len(wc), len(fx)) == (16, 15, 39)
seen = {}


def trunc(data):
    return sha256(data).digest()[:16]


def observe(data):
    # Remove just the type from the comparison key. Keep length and operand.
    body = data[:73] + data[74:]
    seen.setdefault(body, set()).add(data[73])
    return trunc(data)


def call(p, h, i, tag, data, u=0, v=0, w=0):
    address = pack(">BQBIII", h, i, tag, u, v, w)
    return observe(p + bytes(48) + address + data)


def chain(p, h, i, tag, u, v, start, stop, value):
    for j in range(start, stop):
        value = call(p, h, i, tag, value, u, v, j)
    return value


def stateless(p, x):
    h, i, u = x["layer"], x["tree_address"], x["keypair_index"]
    if "signature" in x:
        sig = bytes.fromhex(x["signature"])
        digits = [int(z, 16) for z in x["message"]]
        digits.extend(map(lambda z: int(z, 16), "%03x" % (480-sum(digits))))
        nodes = [sig[j:j+16] for j in range(0, len(sig), 16)]
    else:
        digits = [0]*35
        nodes = [call(p, h, i, 5, bytes.fromhex(x["sk_seed"]), u, j) for j in range(35)]
    ends = [chain(p, h, i, 0, u, j, digits[j], 15, nodes[j]) for j in range(35)]
    return call(p, h, i, 1, b"".join(ends), u)


def stateful(p, x):
    shape, depth = x["tree_shape"], x["tree_depth"]
    seed = bytes.fromhex(x["sk_seed"])

    def visit(h, i):
        if h + depth == 255 or (shape == 0 and i == 1):
            ends = []
            for j in range(32):
                start = call(p, h, i, 21, seed, (shape << 24) | (depth << 16), j)
                ends.append(chain(p, h, i, 16, 0, j, 0, 15, start))
            return call(p, h, i, 17, b"".join(ends))
        return call(p, h, i, 18, visit(h-1, 2*i) + visit(h-1, 2*i+1))
    return visit(x["node_height"], x["node_index"])


def replay(rows):
    used = []
    for number, row in enumerate(rows, 1):
        x, result = row["input"], row["observed"]["r1_reference"]
        if result["result"] != "bytes":
            continue
        p = bytes.fromhex(x["pk_seed"])
        if "node" in x:
            if x["start"] == x["stop"]:
                continue
            if "layer" in x:
                params = (x["layer"], x["tree_address"], 0, x["keypair_index"])
            else:
                params = (x["node_height"], x["node_index"], 16, 0)
            value = chain(p, *params, x["chain_index"], x["start"], x["stop"],
                          bytes.fromhex(x["node"]))
        elif "tree_shape" in x:
            if len(p) != 16 or not 1 <= x["tree_depth"] <= 255:
                continue
            value = stateful(p, x)
        else:
            value = stateless(p, x)
        assert value.hex() == result["hex"], row["id"]
        used.append(number)
    return used


def pairs():
    return {pair for group in seen.values() for pair in combinations(sorted(group), 2)}



for row in tw + wc + fx:
    assert {"tag", "type", "adrs", "adrs_type", "address"}.isdisjoint(row["input"])
assert replay(tw) == [7, 8, 9, 10, 11, 14, 15, 16]
assert replay(wc) == [7, 8, 9, 10, 11, 12, 13]
assert replay(fx) == [6, 7, 14, 16, 18, 19, 23, 26, 27, 29, 31, 32, 33, 34]
assert len(seen) == 141486 and pairs() == {(0, 5)}
assert set.union(*seen.values()) == {0, 1, 5, 16, 17, 18, 21}
seed = bytes(range(32, 48))
prefix = seed + bytes(48)
node = bytes(range(16))
shared = prefix + bytes(21) + node
assert [k for k, tags in seen.items() if len(tags) > 1] == [shared]
assert tw[6]["input"]["node"] == tw[15]["input"]["sk_seed"] == node.hex()
first = trunc(prefix + pack(">BQBIII", 0, 0, 21, 255 << 16, 0, 0) + node)
assert first != node and seen[prefix + bytes(21) + first] == {16}

# Verify that a constant swap would ALREADY be detected on both direct rows.
for rows, h, i, tag, j in [(tw, 0, 0, 0, 0), (wc, 250, 1, 16, 7)]:
    recorded = rows[6]["observed"]["r1_reference"]["hex"]
    for candidate in (0, 16):
        raw = prefix + pack(">BQBIII", h, i, candidate, 0, j, 0) + node
        assert (trunc(raw).hex() == recorded) == (candidate == tag)

# Independent helper operands. Each tuple gives function, class, tag,
# operand length, height, word 1, word 2. Index and word 3 are zero.
cases = [
    ("F", "WotsTwHash", 0, 16, 0, 0, 0),
    ("F", "WotsCHash", 16, 16, 0, 0, 0),
    ("F", "ForsTree", 3, 16, 0, 0, 0),
    ("PRF", "WotsTwPrf", 5, 16, 0, 0, 0),
    ("PRF", "ForsPrf", 6, 16, 0, 0, 0),
    ("PRF", "WotsCPrf", 21, 16, 0, 255 << 16, 0),
    ("H", "XmssTree", 2, 32, 0, 0, 1),
    ("H", "ForsTree", 3, 32, 0, 0, 1),
    ("H", "FxmssTree", 18, 32, 1, 0, 0),
    ("T_sl", "WotsTwPk", 1, 560, 0, 0, 0),
    ("T_sf", "WotsCPk", 17, 512, 0, 0, 0),
    ("T_k", "ForsRoots", 4, 160, 0, 0, 0),
    ("H_grind", "WotsCGrind", 22, 32, 0, 0, 0),
]
tags = sorted({case[2] for case in cases})
assert len(tags) == 12
seen.clear()
records = []
for fn, kind, tag, n, h, u, v in cases:
    addr = pack(">BQBIII", h, 0, tag, u, v, 0)
    operand = bytes(j % 256 for j in range(n))
    counter = 258 if fn == "H_grind" else None
    if counter is None:
        data = prefix + addr + operand
    else:
        data = prefix + addr[:10] + operand + bytes(8) + pack(">H", counter)
    expected = observe(data).hex()
    other = {str(t): trunc(data[:73] + bytes([t]) + data[74:]).hex()
             for t in tags if t != tag}
    assert len({expected, *other.values()}) == 12
    records.append((data, dict(primitive=fn, kind=kind, tag=tag, pk_seed=seed.hex(),
                               address=addr.hex(), operand=operand.hex(), counter=counter,
                               expected=expected, other_tag_outputs=other)))

assert pairs() == set(combinations([0, 3, 5, 6, 16], 2)) | {(2, 3)}
assert len({r["expected"] for _, r in records}) == 13
for data, r in records:
    peers = seen[data[:73] + data[74:]] - {r["tag"]}
    r["type_only_peers"] = sorted(peers)
    for t in peers:
        assert any(s["tag"] == t and s["expected"] == r["other_tag_outputs"][str(t)]
                   for _, s in records)
    print(json.dumps(r, separators=(",", ":")))
