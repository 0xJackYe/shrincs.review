"""Positive FXMSS path coverage. Python 3.9+, no packages, no signer or VM.
Run with -I -S and the pinned vectors.json path. A second argument checks JSONL.
No arguments other than file paths. The only input from upstream is public data.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions required")

raw = Path(sys.argv[1]).read_bytes()
oid = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
assert oid == "ed0fa64d75150f0d154487e83f60f2bb66d1f3e1"
data = json.loads(raw)
assert data["upstream_commit"] == "a5891ec5b360a732c097e1d6af1ae59515a2560a"
assert len(data["vectors"]) == 18 and len(data["rejected_vectors"]) == 2


def sha(b):
    return hashlib.sha256(b).digest()


def be(n, width):
    return n.to_bytes(width, "big")


def blocks(buf):
    assert len(buf) % 16 == 0
    return [buf[i:i+16] for i in range(0, len(buf), 16)]


def th(seed, height, index, kind, payload, chain=0, step=0):
    prefix = bytes([height]) + be(index, 8) + bytes([kind])
    suffix = bytes(4) + be(chain, 4) + be(step, 4)
    return sha(seed + bytes(48) + prefix + suffix + payload)[:16]


def public_leaf(seed, sl, sf, msg, sig, index, start):
    # Only this port's historical draft. The four zeros are intentional.
    h = sig[0]
    tag = bytes([h]) + be(index, 8)
    rs = sig[1:17] + seed
    inner = sha(rs + sf + tag + bytes(2) + sl + msg)
    digest = sha(rs + inner + tag)
    packed = sha(seed + bytes(48) + tag + b"\x16" + digest +
                 bytes(4) + sig[start:start+2])[:16]
    digits = [int(x, 16) for x in packed.hex()]
    assert sum(digits) == 240
    tips = []
    for j, value in enumerate(blocks(sig[start+2:start+514])):
        for step in range(digits[j], 15):
            value = th(seed, h, index, 16, value, j, step)
        tips.append(value)
    assert len(tips) == 32
    return th(seed, h, index, 17, b"".join(tips))


def walk(seed, h, i, value, siblings):
    # Ordered children determined by the interval containing this position.
    assert h + len(siblings) == 255
    path = [value]
    for k, other in enumerate(siblings):
        half = 2**k
        parent, offset = divmod(i, 2*half)
        left = offset < half
        assert left == (((i >> k) & 1) == 0)
        pair = value + other if left else other + value
        value = th(seed, h+k+1, parent, 18, pair)
        path.append(value)
    return path


def gaps(depth, i):
    return [k for k in range(depth) if (i >> k) > 0 and (i >> k) % 2 == 0]


observed = []
counts = Counter()
balanced = {}
for v in data["vectors"]:
    s = bytes.fromhex(v["signature"])
    if s[0] == 255:
        assert len(s) == 5777
        continue
    d = 255 - s[0]
    start = 17 + min(8, (d+7)//8)
    assert len(s) == start + 514 + 16*d
    i = int.from_bytes(s[17:start], "big")
    assert i < 2**min(d, 64)
    observed.append((d, i))
    assert not gaps(d, i)
    for k in range(d):
        j = i >> k
        counts["zero" if j == 0 else "odd" if j % 2 else "positive_even"] += 1
    seed, sl, root = blocks(bytes.fromhex(v["public_key"]))
    msg = bytes.fromhex(v["message_hash"])
    leaf = public_leaf(seed, sl, root, msg, s, i, start)
    auth = blocks(s[start+514:])
    path = walk(seed, s[0], i, leaf, auth)
    assert path[-1] == root
    if d == 3:
        balanced[i] = (seed, root, path, auth)

expected = [(n+1, 1) for n in (0, 7, 8, 63, 64, 254)] + [(255, 0), (3, 0), (3, 7)]
expected += [(n, 2**min(n, 64)-1) for n in (8, 9, 63, 64, 65, 255)]
assert observed == expected and sum(counts.values()) == 1127
print("15 stateful roots reproduced", dict(counts), file=sys.stderr)
for d in range(1, 13):
    assert [i for i in range(2**d) if not gaps(d, i)] == [2**t-1 for t in range(d+1)]
assert [i for i in range(8) if gaps(3, i) == [0, 1]] == [4]

# The public path for 7 discloses the left child covering positions 4 and 5.
# Its first computed parent covers 6 and 7. Walk independently from both.
seed, root, p7, a7 = balanced[7]
seed0, root0, p0, a0 = balanced[0]
assert (seed, root) == (seed0, root0)
assert p7[2] == a0[2] and p0[2] == a7[2]
assert a7[1] != p7[1]
# Sensitivity check for the two distinct input orders at the same address.
swapped = th(seed, 254, 1, 18, p7[1] + a7[1])
assert swapped != a0[2] and th(seed, 255, 0, 18, a7[2] + swapped) != root
cases = []
for i, value, sibling in [(2, a7[1], p7[1]), (3, p7[1], a7[1])]:
    auth = [sibling, a7[2]]
    path = walk(seed, 253, i, value, auth)
    assert path[1:] == [a0[2], root]
    cases.append(dict(seed=seed.hex(), height=253, index=i, node=value.hex(),
                      siblings=[x.hex() for x in auth], offset=0,
                      parents=[x.hex() for x in path[1:]]))
if len(sys.argv) == 3:
    assert cases == [json.loads(x) for x in Path(sys.argv[2]).read_bytes().splitlines()]
    print("Both public subtree paths matched", file=sys.stderr)
else:
    for case in cases:
        print(json.dumps(case, separators=(",", ":")))
