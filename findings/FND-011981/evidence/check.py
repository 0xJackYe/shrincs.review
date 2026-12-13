"""Check the three published test sets and their exchanged inputs (Python 3.10+).
Only the 33 fixed positive fixtures are used for root calculations. No signing.
"""
import json
import sys
from collections import Counter
from hashlib import sha1, sha256
from pathlib import Path
from struct import pack

DATA = Path(__file__).resolve().parents[3] / "crosstest" / "vectors"


def pinned(path, oid):
    data = path.read_bytes()
    assert sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == oid
    return data


def inputs(node_file):
    def suite(n, oid):
        path = DATA / f"TVS-{n:06}/vectors.jsonl"
        return [json.loads(line) for line in pinned(path, oid).splitlines()]

    explicit = suite(8, "2622e8bf62a670ceff430173b9a4dc161e519796")
    indexed = suite(25, "9adf360a9415a3d080a9d6bdbadc08eba234f492")
    symbolic = suite(36, "66ad213da481b3b2f60fb22b9077ba3c2cb19f61")
    assert Counter(r["op"] for r in symbolic) == {"uint_be": 20, "message_budget": 25}
    assert not any({"pubkey", "sig", "signature"} & r["input"].keys() for r in symbolic)
    assert indexed[0]["op"] == "fingerprint"
    info = pinned(DATA / "TVS-000008/published-results.json",
                  "af3ebaaf88f68748c9230cdaef4d488fe0fafa62")
    report = json.loads(info)
    blob = report["corpus"]["git_blob"]
    assert blob == "29175c1f53f024838b0aced093c51f31e63813f2"
    source = json.loads(pinned(node_file, blob))
    assert len(source) == 41 and len(explicit) == 4
    valid, invalid = [], []
    names = ("pubkey", "sig", "msg", "ctx")
    for i, (src, row, saved) in enumerate(zip(source, indexed[1:], report["cases"], strict=True)):
        fields = row["input"]
        assert row["op"] == "verify" and fields["case"] == f"shrincs_vectors.json[{i}]"
        assert src["valid"] is row["expected"] and saved["row"] == i + 1
        assert saved["expected"] == ("accepted" if src["valid"] else "rejected")
        original = {k: bytes.fromhex(src[k]) for k in names}
        assert fields["sha256"] == {k: sha256(v).hexdigest() for k, v in original.items()}
        assert all(bytes.fromhex(fields[k]) == original[k] for k in ("pubkey", "msg", "ctx"))
        canonical = json.dumps({k: v.hex() for k, v in original.items()},
                               sort_keys=True, separators=(",", ":")).encode()
        assert sha256(canonical).hexdigest() == saved["inputs_sha256"]
        (valid if src["valid"] else invalid).append((i, tuple(original.values())))
    assert (len(valid), len(invalid)) == (29, 12)
    more = []
    for row in explicit:
        assert row["op"] == "verify" and row["expected"] is True
        fields = row["input"]
        keys = ("pubkey", "signature", "message", "ctx")
        more.append((row["id"], tuple(bytes.fromhex(fields[k]) for k in keys)))
    return valid, invalid, more


def edits(key, sig, msg, ctx):
    def flip(data, pos, mask):
        return data[:pos] + bytes([data[pos] ^ mask]) + data[pos + 1:]

    stride = 97 if len(sig) == 5777 else 7
    for i in [*range(32), *range(32, len(sig), stride)]:
        yield key, flip(sig, i, 1 << (i % 8)), msg, ctx
    for i in range(len(key)):
        yield flip(key, i, 128), sig, msg, ctx
    for n in (len(sig) - 1, len(sig) - 16, 1, 0):
        yield key, sig[:n], msg, ctx
    for n in (1, 16):
        yield key, sig + bytes(n), msg, ctx
    yield key, sig, msg + bytes(1), ctx
    yield key, sig, msg, ctx + bytes(1) if len(ctx) < 255 else flip(ctx, 254, 1)
    yield key[:47], sig, msg, ctx


def swap(row):
    key, sig, msg, ctx = row
    return key, sig, ctx, msg


def coverage(valid, invalid, more):
    positives = {row for _, row in valid + more}
    assert len(positives) == len({row[:2] for row in positives}) == 33
    assert all(m != c and max(len(c), len(m)) <= 255 for _, _, m, c in positives)
    wanted = {swap(row) for row in positives}
    assert wanted.isdisjoint(positives)
    negatives = [r for _, r in invalid] + [e for _, r in valid for e in edits(*r)]
    assert len(negatives) == 5440 and len(set(negatives)) == 5436
    assert wanted.isdisjoint(negatives)

    def lengths(rows):
        return Counter((len(m), len(c)) for _, _, m, c in rows)

    assert lengths(wanted).keys().isdisjoint(lengths(negatives))
    print("exchanged lengths:", sorted(lengths(wanted).items()))
    print("negative lengths:", sorted(lengths(negatives).items()))
    # Check that the comparison really does find each extra control.
    for r in wanted:
        assert wanted.intersection(negatives + [r]) == {r}
    print("negative calls, distinct, exchanges:", len(negatives), len(set(negatives)),
          len(wanted.intersection(negatives)))
    # The separate malformed_input test uses a single dummy public key.
    assert not any(key == b"\x42" * 48 for key, *_ in positives)


def h(data):
    return sha256(data).digest()


def digits(data):
    return [int(s, 16) for s in data.hex()]


def check(row, trace=False):
    """Compute expected roots for the fixed, already well-formed signature bytes."""
    key, sig, msg, ctx = row
    seed, sl, sf = key[:16], key[16:32], key[32:]
    height = sig[0]
    stateful = height < 255
    own, other = (sf, sl) if stateful else (sl, sf)
    frame = bytes([0, len(ctx)]) + ctx + other + msg
    depth = 255 - height
    end = 17 + min(8, (depth + 7) // 8)
    index = int.from_bytes(sig[17:end], "big")
    leaf = pack(">BQ", height, index) if stateful else b""
    prefix = sig[1:17] + seed
    digest = h(prefix + h(prefix + own + leaf + frame) + (leaf or bytes(4)))
    pos = end

    def take(n=16):
        nonlocal pos
        pos += n
        assert pos <= len(sig)
        return sig[pos-n:pos]

    def compress(addr, data):
        return h(seed + bytes(48) + addr + data)[:16]

    def address(tag, a=0, b=0, c=0):
        return pack(">BQBIII", height, index, tag, a, b, c)

    def chains(starts, offset, pair):
        ends = bytearray()
        for i, d in enumerate(starts):
            value = take()
            for step in range(d, 15):
                value = compress(address(offset, pair, i, step), value)
            ends.extend(value)
        return compress(address(offset + 1, pair), ends)

    def up(node, right, addr):
        sibling = take()
        return compress(addr, sibling + node if right else node + sibling)

    if stateful:
        mapped = compress(leaf + bytes([22]), digest + bytes(8) + take(2))
        if trace:
            print("case 18 mapped:", mapped.hex())
        starts = digits(mapped)
        if sum(starts) != 240:
            return False, ("sum", sum(starts))
        node = chains(starts, 16, 0)
        for _ in range(depth):
            height += 1
            right = index & 1
            index >>= 1
            node = up(node, right, address(18))
    else:
        height = 0
        index = int.from_bytes(digest[17:22], "big") % 2**36
        pair = int.from_bytes(digest[22:24], "big") % 512
        bits = int.from_bytes(digest[:17], "big")
        roots = bytearray()
        for tree in range(10):
            at = tree * 8192 + ((bits >> (123 - 13 * tree)) & 8191)
            node = compress(address(3, pair, 0, at), take())
            for level in range(1, 14):
                node = up(node, at & 1, address(3, pair, level, at >> 1))
                at >>= 1
            roots.extend(node)
        node = compress(address(4, pair), roots)
        for height in range(5):
            starts = digits(node)
            starts.extend(digits((480 - sum(starts)).to_bytes(2, "big"))[1:])
            node = chains(starts, 0, pair)
            for level in range(1, 10):
                node = up(node, pair & 1, address(2, 0, level, pair >> 1))
                pair >>= 1
            index, pair = divmod(index, 512)
    assert pos == len(sig)
    if trace:
        print("case 18 root:", node.hex())
    return node == own, ("root", node.hex())


def main():
    valid, invalid, more = inputs(Path(sys.argv[1]))
    coverage(valid, invalid, more)
    counts = Counter()
    sample = {2: ("sum", 244), 7: ("root", "351e1f9c5b27e23a70f710a682bacc35"),
              18: ("root", "54cee3807712336bf91844d464110671")}
    for label, row in valid + more:
        assert check(row, label == 18)[0], label
        ok, (stage, value) = check(swap(row), label == 18)
        assert not ok, label
        if label in sample:
            assert (stage, value) == sample[label]
        path = "stateless" if row[1][0] == 255 else "stateful"
        counts[path, stage] += 1
        print(label, path, stage, value)
    assert counts == {("stateful", "sum"): 24, ("stateful", "root"): 1,
                      ("stateless", "root"): 8}
    print("exchanges rejected:", counts)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for this check.")
    main()
