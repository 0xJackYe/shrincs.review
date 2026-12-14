"""Check byte counts only. No execution of a node, signer or fixture code."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


def pinned(path, oid):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    header = b"blob %d\0" % len(data)
    assert hashlib.sha1(header + data).hexdigest() == oid, path
    return data


def widths(row):
    # Read only lengths in this fixture format. Skip all item contents.
    buf = memoryview(bytes.fromhex(row["tx"]))
    pos = 0
    def take(n):
        nonlocal pos
        assert 0 <= n <= len(buf) - pos
        pos += n
        return buf[pos-n:pos]
    def count():
        n = take(1)[0]
        return n if n < 253 else int.from_bytes(take(2 ** (n-252)), "little")
    def field():
        n = count()
        take(n)
        return n
    take(4)
    assert take(2) == bytes([0, 1]) and count() == 1
    take(36)
    field()
    take(4)
    for _ in range(count()):
        take(8)
        field()
    sizes = [field() for _ in range(count())]
    assert len(buf) - pos == 4
    return sizes


def check(fixtures, vectors):
    scripts = json.loads(pinned(fixtures, "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"))
    sizes = [widths(s) for s in scripts]
    assert (len(sizes), sum(map(len, sizes))) == (152, 474)
    assert [sizes[i-1][0] for i in (1, 3, 13, 14, 17)] == [549, 5778, 693, 5777, 548]
    for i in (1, 3, 13, 14, 17):
        s = scripts[i-1]
        assert s["error"] == s["standard_error"]
        assert (s["error"] is None) == (i in (1, 3))

    def records(n, oid):
        path = vectors / ("TVS-%06d" % n) / "vectors.jsonl"
        return [json.loads(s) for s in pinned(path, oid).splitlines()]

    counts = Counter()
    for n, oid, start, end in [
        (23, "1e17fc9f7d3016f8d0b26c240b96170fc29c7192", 74, 85),
        (24, "2cc4723a766ad5a472aa6fa579fffc9fb59e3670", 26, 31),
    ]:
        rows = records(n, oid)
        ids = [i for i, r in enumerate(rows, 1) if r["op"] == "p2mr-0xc2-spend"]
        assert ids == list(range(start, end+1))
        for i in ids:
            obs = rows[i-1]["observed"]
            ref, node = obs["r1_reference"], obs["node"]
            assert ref["verify"] and node["testmempoolaccept_allowed"]
            assert node["mined_by_generateblock"]
            raw = ref["signature_len"]
            changed = node["signature_one_byte_changed"]
            assert changed["byte"].startswith("byte %d " % (1 if raw == 5777 else 17 if raw <= 660 else 24))
            assert all(changed[k].startswith("rejected:") for k in ("sendrawtransaction", "generateblock"))
            counts[raw] += 1
    assert (sum(counts.values()), counts[548], counts[5777]) == (18, 5, 7)

    lengths = {}
    for r in records(42, "9b7fbd82b8b6ade0bfb4de53b6afebc2bcc7f6be"):
        assert r["op"] == "verify_length"
        ind = r["input"]["indicator"]
        depth = 255 - ind
        raw = 5777 if not depth else 531 + 16*depth + (min(depth, 64)+7)//8
        assert ind not in lengths and r["expected"]["required_bytes"] == raw
        assert r["input"]["total_bytes"][:3] == [raw-1, raw, raw+1]
        assert r["expected"]["length_matches"][:3] == [False, True, False]
        lengths[ind] = raw
    assert set(lengths) == set(range(256))

    table = Path(__file__).with_name("sizes.jsonl")
    actual = [json.loads(s) for s in table.read_text("ascii").splitlines()]
    expected = []
    for ind in (254, 255):
        raw = lengths[ind]
        for item in (raw, raw+1, raw+2):
            # Conditional on a nonzero final byte, with no other signature parts.
            n = item - 1
            matches = [i for i, group in enumerate(sizes, 1) if item in group]
            expected.append(dict(indicator=ind, raw=raw, item=item,
                                 size_range=(548 <= n <= 4619 or n == 5777),
                                 exact=(n == raw), fixture_rows=matches))
    assert actual == expected
    print("152 scripts, 474 items, 18 spends, 256 indicators, 6 rows OK")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Use python -I -S check.py PATH_TO_SCRIPT_JSON PATH_TO_VECTORS_DIR")
    check(Path(sys.argv[1]), Path(sys.argv[2]))
