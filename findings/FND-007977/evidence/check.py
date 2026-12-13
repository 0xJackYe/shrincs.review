"""Read pinned test data, then emit synthetic WOTS+C component checks (Python 3.11)."""
from collections import Counter
from hashlib import sha1, sha256
from itertools import combinations, permutations
from pathlib import Path
import json
import sys

if not __debug__:
    raise RuntimeError("enable assertions")


def rows(number, oid):
    file = Path("crosstest/vectors") / f"TVS-{number:06d}" / "vectors.jsonl"
    data = file.read_bytes().replace(b"\r\n", b"\n")
    assert sha1(b"blob %d\0" % len(data) + data).hexdigest() == oid
    return [json.loads(x) for x in data.splitlines()]


def h(x):
    return sha256(x).digest()


def be(x, n):
    return x.to_bytes(n, "big")


def digits(data):
    return [int(x, 16) for x in data.hex()]


def walk(base, i, start, x):
    for j in range(start, 15):
        x = h(base + bytes([16]) + bytes(4) + be(i, 4) + be(j, 4) + x)[:16]
    return x


def compress(base, tips):
    return h(base + bytes([17]) + bytes(12) + b"".join(tips))[:16]


def census():
    a = rows(4, "dacc02b04c772ab54fc143a5998397d13939f3b4")
    b = rows(20, "1bd510d478acc0e7636acbde8816f3dfaff5375e")
    c = rows(32, "bf86a70f0ba297bd8ccec6a08e48acd957d46fdb")
    assert (len(a), len(b), len(c)) == (15, 41, 22)
    for group in (a, c):
        assert all(r["op"] == "wots_c_chain_iter" for r in group)
        assert all("signature" not in r["input"] for r in group)
        bounds = {(r["input"]["start"], r["input"]["stop"]) for r in group}
        assert {(0, 0), (15, 15), (0, 15)} <= bounds
    assert Counter(r["op"] for r in b) == {
        "shrincs_verify": 34, "fxmss_pubkey_from_sig": 3,
        "slh_dsa_verify": 1, "hypertree_verify": 3}
    mapped = []
    anchors = []
    for line, r in enumerate(b, 1):
        u = r["input"]
        sig = bytes.fromhex(u["signature"])
        if r["op"] == "shrincs_verify":
            key, ctx, msg = (bytes.fromhex(u[k]) for k in ("pubkey", "ctx", "message"))
            if len(ctx) > 255 or len(key) != 48 or not 548 <= len(sig) <= 4619:
                continue
            height = sig[0]
            if height == 255:
                continue
            depth = 255 - height
            end = 17 + (min(depth, 64) + 7) // 8
            index = int.from_bytes(sig[17:end], "big")
            if index >= 2**depth:
                continue
            seed = key[:16]
            leaf = be(height, 1) + be(index, 8)
            prefix = sig[1:17] + seed
            bound = bytes([0, len(ctx)]) + ctx + key[16:32] + msg
            digest = h(prefix + h(prefix + key[32:] + leaf + bound) + leaf)
            sig = sig[end:]
        elif r["op"] == "fxmss_pubkey_from_sig":
            height = u["leaf_height"]
            leaf = be(height, 1) + be(u["leaf_index"], 8)
            seed = bytes.fromhex(u["pk_seed"])
            digest = bytes.fromhex(u["message_digest"])
        else:
            continue
        if len(sig) != 514 + 16 * (255 - height):
            continue
        raw = h(seed + bytes(48) + leaf + bytes([22]) + digest + bytes(8) + sig[:2])[:16]
        d = digits(raw)
        print(line, r["id"], raw.hex(), sum(d), d.count(15), d.count(0), file=sys.stderr)
        mapped.append((line, d))
        assert set(d) != {0, 15} or sum(d) != 240
        if line in (1, 35):
            # Synthetic public depth-one example, right leaf, same data via both paths.
            assert leaf == bytes([254]) + be(1, 8)
            base = seed + bytes(48) + leaf
            tips = [walk(base, i, v, sig[2+16*i:18+16*i]) for i, v in enumerate(d)]
            parent = bytes([255]) + bytes(8) + bytes([18]) + bytes(12)
            root = h(seed + bytes(48) + parent + sig[514:] + compress(base, tips))[:16]
            assert root.hex() == b[34]["observed"]["r1_reference"]["hex"]
            anchors.append((seed, digest, sig, raw))
    assert len(anchors) == 2 and anchors[0] == anchors[1]
    assert [n for n, d in mapped] == [1, 2, 4, 5, 6, 7, 8, 9, 31, 32, 33, 35]
    assert [(n, sum(d)) for n, d in mapped if sum(d) != 240] == [(31, 247), (32, 219)]
    valid = [tuple(d) for n, d in mapped if sum(d) == 240]
    assert len(set(valid)) == 8 and max(d.count(0) + d.count(15) for d in valid) == 7
    assert sum(0 in d and 15 in d for d in set(valid)) == 7


def check_bound():
    # Disjointness of triples on seven points. Verify the matrix identity in the note.
    triples = list(map(set, combinations(range(7), 3)))
    A = [[int(t.isdisjoint(u)) for u in triples] for t in triples]
    assert len(A) == 35 and all(sum(row) == 4 for row in A)
    for i, row in enumerate(A):
        square = [sum(x*y for x, y in zip(row, col)) for col in A]
        for j, col in enumerate(A):
            cube = sum(x*y for x, y in zip(square, col))
            assert cube + 2*square[j] - 5*row[j] - 6*(i == j) == 2
    for a in range(8, 25):
        b = 32 - a
        assert 16*a*b > 9*(35-a)*(35-b)


def patterns():
    # Each chain is assigned four of eight rows where its digit is 15.
    half = [{0, *t} for t in list(combinations(range(1, 8), 3))[:16]]
    columns = half + [set(range(8)) - t for t in half]
    assert len({tuple(sorted(t)) for t in columns}) == 32
    for k in range(8):
        d = [15 if k in t else 0 for t in columns]
        assert d.count(15) == d.count(0) == 16
        yield bytes(16 * a + b for a, b in zip(d[::2], d[1::2]))


def component():
    # Injected *after* grinding. All nodes are synthetic public test data.
    base = bytes(range(16)) + bytes(48) + bytes([254]) + be(1, 8)

    positions = range(32)
    starts = [be(i, 16) for i in positions]
    ends = [walk(base, i, 0, starts[i]) for i in positions]
    control = compress(base, ends)
    cases = list(patterns())
    assert cases[0] == bytes([255]) * 8 + bytes(8)
    masks = [digits(row) for row in cases]
    inputs = [[ends[i] if d[i] else starts[i] for i in positions] for d in masks]
    for k, row in enumerate(cases):
        print(json.dumps(dict(row=k, packed=row.hex(), nodes=b"".join(inputs[k]).hex()),
                         separators=(",", ":")))

    outputs = set()

    def emit(k, changed):
        d = masks[k]
        nodes = inputs[k].copy()
        for i in changed:
            nodes[i] = bytes([nodes[i][0] ^ 1]) + nodes[i][1:]
        tips = [walk(base, i, d[i], nodes[i]) for i in positions]
        assert [i for i in positions if tips[i] != ends[i]] == sorted(changed)
        out = compress(base, tips)
        assert (out == control) == (not changed)
        outputs.add(out)
        print(json.dumps(dict(row=k, flip=changed, expected=out.hex()), separators=(",", ":")))

    for k in range(8):
        emit(k, [])
    for v in (15, 0):
        for i in positions:
            emit(next(k for k, d in enumerate(masks) if d[i] == v), [i])
    for i, j in permutations(positions, 2):
        emit(next(k for k, d in enumerate(masks) if (d[i], d[j]) == (15, 0)), [i, j])
    assert len(outputs) == 1 + 64 + 32 * 31


if __name__ == "__main__":
    census()
    check_bound()
    component()
