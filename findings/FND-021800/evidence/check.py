"""Offline P2MR commitment checks. Supply the R1 src/test/data directory."""
from collections import Counter
from hashlib import sha1, sha256
from io import BytesIO
from itertools import permutations
import json
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def tagged(tag, message):
    h = sha256(tag).digest()
    return sha256(h + h + message).digest()


def prefix(n):
    if n < 253:
        return bytes([n])
    if n <= 65535:
        return b"\xfd" + n.to_bytes(2, "little")
    return b"\xfe" + n.to_bytes(4, "little")


def leaf(version, script):
    return tagged(b"TapLeaf", bytes([version]) + prefix(len(script)) + script)


def fold(h, path):
    assert len(path) % 32 == 0
    for off in range(0, len(path), 32):
        other = path[off:off+32]
        h = tagged(b"TapBranch", min(h, other) + max(h, other))
    return h


def read_rows(name, oid):
    raw = (Path(sys.argv[1]) / name).read_bytes()
    assert sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == oid, name
    return json.loads(raw)


def witness(tx, index):
    # Decode the pinned rows only. No script execution.
    f = BytesIO(bytes.fromhex(tx))

    def take(n):
        data = f.read(n)
        assert len(data) == n
        return data

    def size():
        b = take(1)[0]
        return b if b < 253 else int.from_bytes(take(1 << (b - 252)), "little")

    def item():
        return take(size())

    take(4)
    assert take(2) == b"\x00\x01"
    count = size()
    for _ in range(count):
        take(36)
        item()
        take(4)
    for _ in range(size()):
        take(8)
        item()
    stacks = [[item() for _ in range(size())] for _ in range(count)]
    take(4)
    assert not f.read()
    return stacks[index]


def inventory():
    rows = read_rows("p2mr_script_vectors.json",
                     "4e357b50574dc2e5c053ace195c1c0aa7d616b5c")
    hybrid = read_rows("p2mr_hybrid_secp256k1_vectors.json",
                       "8edc966210718e40727c6b632dbd650adea97970")["vectors"]
    assert (len(rows), len(hybrid)) == (152, 8)
    stats, lengths = Counter(), Counter()
    for source, group in [("script", rows), ("hybrid", hybrid)]:
        for v in group:
            i = v.get("input_index", 0)
            stack = witness(v["tx"], i)
            if len(stack) >= 2 and stack[-1][:1] == b"\x50":
                stack.pop()
            if len(stack) < 2:
                stats[source, "short"] += 1
                continue
            script, ctrl = stack[-2:]
            stats[source, "observed"] += 1
            stats[source, "max"] = max(stats[source, "max"], len(script))
            if not 1 <= len(ctrl) <= 1 + 32 * 128 or len(ctrl) % 32 != 1:
                stats[source, "shape"] += 1
                continue
            version = ctrl[0] & 254
            h = leaf(version, script)
            root = fold(h, ctrl[1:])
            if source == "hybrid":
                assert script.hex() == v["leaf_script"] and ctrl.hex() == v["control_block"]
                assert h.hex() == v["leaf_hash"] and root.hex() == v["merkle_root"]
                out = v["prevouts"][i]
            else:
                out = v["prevout"]
            prev = bytes.fromhex(out)
            assert len(prev) == 43 and prev[8:11] == b"\x22\x52\x20"
            match = prev[11:] == root
            stats[source, "equal" if match else "unequal"] += 1
            if version == 194 and ctrl[0] == 195 and match:
                lengths[len(script)] += 1
    print(sorted(stats.items()))
    print("c3 with matching root", sorted(lengths.items()))
    assert (stats["script", "observed"], stats["hybrid", "observed"]) == (152, 8)
    assert (stats["script", "max"], stats["hybrid", "max"]) == (6006, 150)
    assert (stats["script", "shape"], stats["script", "unequal"]) == (3, 6)
    assert (stats["script", "equal"], stats["hybrid", "equal"]) == (143, 8)
    assert (sum(lengths.values()), len(lengths)) == (95, 17)
    return set(lengths)


def order_count(lengths):
    fields = [prefix(n)[1:] for n in lengths if n >= 65536]
    return sum(all(bytes(b[i] for i in order) == b for b in fields)
               for order in permutations(range(4)))


def lower_limit_range(lengths, correct):
    # Inclusive range for the first n assigned to the wider encoding.
    lo = max(n for n in lengths if n < correct) + 1
    hi = min((n for n in lengths if n >= correct), default=None)
    return lo, hi


def cases():
    rows = Path(__file__).with_name("cases.jsonl").read_text(encoding="ascii").splitlines()
    lengths = []
    sibling = leaf(194, b"\x51")
    for line in rows:
        case = json.loads(line)
        n = case["length"]
        lengths.append(n)
        script = b"\x61" * (n - 1) + b"\x51"
        h = leaf(194, script)
        assert case["compact_size"] == prefix(n).hex()
        assert case["leaf"] == h.hex()
        assert case["control"] == "c3" + sibling.hex()
        assert case["root"] == fold(h, sibling).hex()
        assert fold(sibling, h) == fold(h, sibling)
        if n >= 65536:
            fields = set(permutations(prefix(n)[1:]))
            leaves = {tagged(b"TapLeaf", b"\xc2\xfe" + bytes(p) + script) for p in fields}
            roots = {fold(x, sibling) for x in leaves}
            assert len(fields) == len(leaves) == len(roots)
            print(n, "distinct prefixes, leaves and roots", len(roots))
    assert lengths == [252, 253, 65535, 65536, 66051]
    assert next(n for n in range(65536, 66052) if len(set(prefix(n)[1:])) == 4) == 66051
    return lengths


if __name__ == "__main__":
    new = cases()
    if len(sys.argv) == 2:
        old = inventory()
        assert old.isdisjoint(new)
        assert lower_limit_range(old, 253) == (223, 321)
        assert lower_limit_range(old, 65536) == (6007, None)
        for t in [253, 65536]:
            assert lower_limit_range(old.union(new), t) == (t, t)
            for n in [t-1, t]:
                assert lower_limit_range(old.union(new) - {n}, t) != (t, t)
        print("old, old plus four edges, old plus five",
              *(order_count(old.union(new[:k])) for k in (0, 4, 5)))
    assert [order_count(new[:k]) for k in (0, 4, 5)] == [24, 6, 1]
    print("PASS")
