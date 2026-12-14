"""Audit fixed public FORS test inputs. Python 3.10+, standard library only."""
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


def inputs(path):
    def suite(n, oid):
        p = DATA / f"TVS-{n:06}/vectors.jsonl"
        return [json.loads(line) for line in pinned(p, oid).splitlines()]

    guards = suite(20, "1bd510d478acc0e7636acbde8816f3dfaff5375e")
    cases = suite(25, "9adf360a9415a3d080a9d6bdbadc08eba234f492")
    nodes = suite(41, "c6ec52ad0d4c7e750fec11c7b44fd7721e21e4d3")
    assert len(nodes) == 32
    assert all(r["op"] == "fors_node" and "signature" not in r["input"] for r in nodes)
    assert Counter(r["op"] for r in guards) == {
        "shrincs_verify": 34, "fxmss_pubkey_from_sig": 3,
        "hypertree_verify": 3, "slh_dsa_verify": 1}
    helper, = [r["input"] for r in guards if r["op"] == "slh_dsa_verify"]
    assert len(bytes.fromhex(helper["ctx"])) == 256
    explicit = []
    for r in guards:
        if r["op"] == "shrincs_verify":
            fields = ("pubkey", "signature", "message", "ctx")
            args = tuple(bytes.fromhex(r["input"][k]) for k in fields)
            explicit.append((r["expected"].startswith("true"), args))

    raw = pinned(path, "29175c1f53f024838b0aced093c51f31e63813f2")
    assert cases[0]["observed"]["r1_reference"]["sha256"] == sha256(raw).hexdigest()
    valid = {}
    for i, (src, row) in enumerate(zip(json.loads(raw), cases[1:], strict=True)):
        ref = row["input"]
        assert row["op"] == "verify" and ref["case"] == f"shrincs_vectors.json[{i}]"
        assert src["valid"] is row["expected"]
        item = {k: bytes.fromhex(src[k]) for k in ("pubkey", "sig", "msg", "ctx")}
        assert {k: sha256(v).hexdigest() for k, v in item.items()} == ref["sha256"]
        args = tuple(item.values())
        explicit.append((src["valid"], args))
        if src["valid"]:
            valid[i] = args
    assert len(valid) == 29 and len(explicit) == 75
    return explicit, valid


def change(row, p, mask):
    key, sig, msg, ctx = row
    return key, sig[:p] + bytes([sig[p] ^ mask]) + sig[p + 1:], msg, ctx


def difference(base, other):
    # Return the exact single-bit difference, if any, in the full FORS range.
    key, sig, msg, ctx = base
    pk, changed, m, c = other
    if (pk, m, c) != (key, msg, ctx) or len(changed) != len(sig):
        return None
    diff = int.from_bytes(sig, "little") ^ int.from_bytes(changed, "little")
    if diff.bit_count() == 1:
        p, bit = divmod(diff.bit_length() - 1, 8)
        if 17 <= p < 2257:
            return p, bit
    return None


def audit(explicit, valid):
    bases = [r for ok, r in explicit if ok and len(r[1]) == 5777]
    negatives = [r for ok, r in explicit if not ok]
    assert len(bases) == len(set(bases)) == 8 and len(negatives) == 37
    assert all(r[1][0] == 255 and r[0] != b"\x42" * 48 for r in bases)
    assert not any(difference(b, n) for b in bases for n in negatives)
    derived = [e for r in valid.values() for e in edits(*r)]
    assert len(derived) == 5428
    observed = {b: {d for n in derived if (d := difference(b, n))} for b in bases}
    schedule = {(p, p % 8) for p in [*range(17, 32), *range(32, 2257, 97)]}
    assert sorted(map(len, observed.values())) == [0] + [38] * 7
    positives = {i: r for i, r in valid.items() if len(r[1]) == 5777}
    assert list(positives) == [6, 7, 8, 14, 21, 22, 23]
    assert all(observed[r] == schedule for r in positives.values())
    fields = {(p - 17) // 16 for p, _ in schedule}
    assert len(fields) == 23
    ends = sorted(divmod(f, 14) for f in fields if f % 14 in (0, 1, 13))
    assert ends == [(0, 0), (0, 13), (3, 1), (3, 13), (6, 1), (6, 13)]
    by_slot = {s: {(p - 17) % 16 for p, _ in schedule if (p - 17) // 16 % 14 == s}
               for s in (1, 13)}
    assert by_slot == {1: {6, 13}, 13: {1, 8, 15}}
    print("tree and slot, with preimage in slot 0:", ends)
    return positives, observed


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


def h(data):
    return sha256(data).digest()


def digits(data):
    return [int(s, 16) for s in data.hex()]


def roots(row):
    """Tree roots and final stateless root on the fixed 5777-byte fixtures."""
    key, sig, msg, ctx = row
    assert len(key) == 48 and len(sig) == 5777 and sig[0] == 255
    seed = key[:16]
    prefix = sig[1:17] + seed
    frame = bytes([0, len(ctx)]) + ctx + key[32:] + msg
    digest = h(prefix + h(prefix + key[16:32] + frame) + bytes(4))
    pos = 17

    def take(n=16):
        nonlocal pos
        pos += n
        assert pos <= len(sig)
        return sig[pos-n:pos]

    def compress(addr, data):
        return h(seed + bytes(48) + addr + data)[:16]

    def address(tag, a=0, b=0, c=0):
        return pack(">BQBIII", height, index, tag, a, b, c)

    def chains(starts, pair):
        ends = bytearray()
        for i, d in enumerate(starts):
            value = take()
            for step in range(d, 15):
                value = compress(address(0, pair, i, step), value)
            ends.extend(value)
        return compress(address(1, pair), ends)

    def up(node, right, addr):
        sibling = take()
        return compress(addr, sibling + node if right else node + sibling)

    height = 0
    index = int.from_bytes(digest[17:22], "big") % 2**36
    pair = int.from_bytes(digest[22:24], "big") % 512
    bits = int.from_bytes(digest[:17], "big")
    trees = []
    for tree in range(10):
        at = tree * 8192 + ((bits >> (123 - 13 * tree)) & 8191)
        node = compress(address(3, pair, 0, at), take())
        for level in range(1, 14):
            node = up(node, at & 1, address(3, pair, level, at >> 1))
            at >>= 1
        trees.append(node)
    node = compress(address(4, pair), b"".join(trees))
    for height in range(5):
        starts = digits(node)
        starts.extend(digits((480 - sum(starts)).to_bytes(2, "big"))[1:])
        node = chains(starts, pair)
        for level in range(1, 10):
            node = up(node, pair & 1, address(2, 0, level, pair >> 1))
            pair >>= 1
        index, pair = divmod(index, 512)
    assert pos == len(sig)
    return trees, node


def positions(tree, byte):
    first = 17 + 224 * tree + byte
    return first, first + 16, first + 208


def controls(rows, observed):
    # A single bit in a single byte, always changed in the same direction.
    choices = {}
    for byte in range(16):
        for bit in range(8):
            for old in (0, 1):
                options = [{i for i, (_, sig, _, _) in rows.items()
                            if all((sig[p] >> bit) & 1 == old for p in positions(t, byte))}
                           for t in range(10)]
                if all(options):
                    choices[byte, bit, old] = options
    assert list(choices) == [(7, 7, 1)]
    options = choices[7, 7, 1]
    selected = (22, 21, 8, 8, 21, 21, 22, 8, 21, 21)
    assert {next(iter(o)) for o in options if len(o) == 1} == set(selected)
    originals = {i: roots(row) for i, row in rows.items()}
    assert all(originals[i][1] == row[0][16:32] for i, row in rows.items())
    changed, local = [], []
    for t, i in enumerate(selected):
        assert i in options[t]
        base = rows[i]
        print(t, sorted(options[t]), i, positions(t, 7))
        for p in positions(t, 7):
            assert base[1][p] & 128
            new = change(base, p, 128)
            assert difference(base, new) == (p, 7) and (p, 7) not in observed[base]
            forest, final = roots(new)
            old, expected = originals[i]
            assert [j for j in range(10) if old[j] != forest[j]] == [t]
            assert final != expected
            local.append(forest[t])
            changed.append(final)
        print("|", t, "|", i, "|", " | ".join(x.hex() for x in local[-3:]), "|")
    assert len(set(changed)) == len(set(local)) == 30
    assert h(b"".join(local)).hex() == "946579a18ba55cd2d528d4ee6606fa06e9616a7a6fb67ea54ebeed4d033a1622"
    assert h(b"".join(changed)).hex() == "46be930c65a81a17fdbb04dc2aa1a6e08d8d412d8157f8adc1f02e023a63e84d"
    print("SHA-256 of the 30 FORS roots:", h(b"".join(local)).hex())
    print("SHA-256 of the 30 final roots:", h(b"".join(changed)).hex())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks are active.")
    controls(*audit(*inputs(Path(sys.argv[1]))))
