"""One-input P2MR digest checks on inert bytes. Python 3.9+, no dependencies."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys


def h(data):
    return sha256(data).digest()


def tagged(tag, data):
    return h(h(tag) * 2 + data)


def le(n, width):
    return n.to_bytes(width, "little")


def leaf(ver, script):
    assert len(script) < 253
    return tagged(b"TapLeaf", bytes([ver, len(script)]) + script)


def message(version, point, spent_script, output, tapleaf, keyver, ht,
            amount, lock, seq):
    # Index zero, one input, one output, no annex, no code separator.
    assert ht in (0, 1, 0x81, 0x83)
    a, s = le(amount, 8), le(seq, 4)
    msg = bytes([0, ht]) + version + le(lock, 4)
    if not ht & 128:
        msg += h(point) + h(a) + h(spent_script) + h(s)
    if ht != 0x83:
        msg += h(output)
    msg += b"\x02"
    if ht & 128:
        msg += point + a + spent_script + s
    else:
        msg += bytes(4)
    if ht == 0x83:
        msg += h(output)
    return msg + tapleaf + bytes([keyver]) + b"\xff" * 4


def digest(msg):
    return tagged(b"TapSighash", msg).hex()


def decode(row, prev):
    # Only the fixed shapes in these two Git blobs. Consume every witness item.
    tx, spent = bytes.fromhex(row["tx"]), bytes.fromhex(prev)
    assert tx[4:7] == bytes([0, 1, 1]) and tx[43] == 0 and tx[48] == 1
    assert spent[8] == len(spent) - 9 == 34 and tx[57] in (22, 34)
    end = 58 + tx[57]
    count = tx[end]
    assert 0 < count < 253
    pos = end + 1
    for _ in range(count):
        size = tx[pos]
        pos += 1
        if size >= 253:
            width = 1 << (size - 252)
            size = int.from_bytes(tx[pos:pos + width], "little")
            pos += width
        pos += size
    assert pos + 4 == len(tx)
    fields = tuple(int.from_bytes(v, "little")
                   for v in (spent[:8], tx[pos:], tx[44:48]))
    return (tx[:4], tx[7:43], spent[8:], tx[49:end]), fields


def fixture(root, name, oid):
    raw = (root / ("p2mr_" + name + "_vectors.json")).read_bytes()
    raw = raw.replace(b"\r\n", b"\n")
    from hashlib import sha1
    assert sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == oid
    return json.loads(raw)


BASE = (100000, 0, 0xfffffffd)
ALTS = (0x01020304050607, 0x01020304, 0x89abcdef)


def orders(values):
    # Count permutations of positions that preserve the serialized field bytes.
    from itertools import permutations
    counts = []
    for value, width in zip(values, (8, 4, 4)):
        raw = le(value, width)
        counts.append(sum(bytes(p) == raw for p in permutations(raw)))
    return counts


def inventory(root):
    rows = fixture(root, "script", "4e357b50574dc2e5c053ace195c1c0aa7d616b5c")
    hybrids = fixture(root, "hybrid_secp256k1",
                      "8edc966210718e40727c6b632dbd650adea97970")["vectors"]
    counts = Counter()
    for row in rows:
        _, fields = decode(row, row["prevout"])
        assert fields == BASE
        counts[row["error"] is None, row["standard_error"] is None] += 1
    assert counts == {(True, True): 35, (True, False): 11, (False, False): 106}
    print("script", len(rows), BASE, counts)
    for row in hybrids:
        assert len(row["prevouts"]) == 1 and row["input_index"] == 0
        args, fields = decode(row, row["prevouts"][0])
        assert fields == BASE
        tl = leaf(row["leaf_version"], bytes.fromhex(row["leaf_script"]))
        assert tl.hex() == row["leaf_hash"]
        msg = message(*args, tl, row["key_version"], row["hash_type"], *fields)
        assert digest(msg) == row["sighash"]
    print("hybrid rows matched", len(hybrids), BASE)


def synth():
    # Artificial byte strings only. No key generation, signing or script evaluation.
    for ver, kv in ((0xc2, 1), (0xc4, 0)):
        tl = leaf(ver, b"\x51")
        args = (le(2, 4), bytes(range(36)), b"\x22\x52\x20" + tl,
                le(80000, 8) + b"\x01\x51", tl, kv)
        for ht in (1, 0x81):
            ref = message(*args, ht, *BASE)
            for i, name in [(0, "base"), (1, "plus_one"), (1, "amount"),
                            (2, "lock"), (3, "sequence")]:
                fields = list(BASE)
                if i:
                    fields[i - 1] = 100001 if name == "plus_one" else ALTS[i - 1]
                msg = message(*args, ht, *fields)
                assert len(msg) == len(ref)
                if i:
                    lo, hi = ([(42, 74), (6, 10), (106, 138)] if ht == 1 else
                              [(79, 87), (6, 10), (122, 126)])[i - 1]
                    assert ref[:lo] == msg[:lo] and ref[hi:] == msg[hi:]
                    assert ref[lo:hi] != msg[lo:hi] and digest(ref) != digest(msg)
                yield dict(leaf_version=ver, key_version=kv, hash_type=ht,
                           change=name, amount=fields[0], lock=fields[1],
                           sequence=fields[2], sighash=digest(msg))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    if len(sys.argv) == 2:
        inventory(Path(sys.argv[1]))
    assert orders(BASE) == [120, 24, 6]
    assert orders(ALTS) == [1, 1, 1]
    expected = Path(__file__).with_name("cases.jsonl").read_text(encoding="utf8")
    cases = list(synth())
    assert cases == list(map(json.loads, expected.splitlines()))
    assert len(set(case["sighash"] for case in cases)) == len(cases) == 20
    print("synthetic: 4 baselines, 16 one-field comparisons passed")
