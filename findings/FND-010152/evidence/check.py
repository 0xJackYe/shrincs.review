"""Static corpus check and synthetic index schedules. Standard library only."""
import json
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path


def read_suite(number, size, digest):
    # Read the published data without importing a harness.
    data = Path(f"crosstest/vectors/TVS-{number:06}/vectors.jsonl").read_bytes()
    assert sha256(data).hexdigest() == digest
    rows = [json.loads(line) for line in data.splitlines()]
    assert len(rows) == size
    return rows


def corpus():
    for number, size, digest in (
        (4, 15, "177b268d20d40ddd717156a22c36445252577f9ac5d5d0deb8a7a9f9dbb9ac01"),
        (32, 22, "0e4cecd58e34b11e68f152d367f07483f7d42b638c69f6ee8e43fa7fc030a638"),
    ):
        single = read_suite(number, size, digest)
        assert all(r["op"] == "wots_c_chain_iter" and
                   "node" in r["input"] and "signature" not in r["input"]
                   for r in single)
    rows = read_suite(20, 41, "e297eb2a6d89ea33adfe9cc447786da9c15bfb93afb4cc7ad8bf110d190a5434")
    assert [r["op"] for r in rows] == (
        ["shrincs_verify"] * 34 + ["fxmss_pubkey_from_sig"] * 3 +
        ["slh_dsa_verify"] + ["hypertree_verify"] * 3)
    assert [r["observed"]["r1_reference"]["result"] for r in rows[:34]] == (
        [True] * 9 + [False] * 25)
    sig = {i: bytes.fromhex(r["input"]["signature"]) for i, r in enumerate(rows, 1)}
    # Any change consisting of a swap preserves the count of every byte.
    counts = Counter()
    for x in range(1, 10):
        for y in range(10, 35):
            a, b = sig[x], sig[y]
            if len(a) != len(b):
                counts["length"] += 1
            elif a == b:
                counts["same"] += 1
            else:
                assert Counter(a) != Counter(b)
                counts["counts"] += 1
    assert counts == {"length": 207, "same": 7, "counts": 11}
    assert [i for i in range(1, 10) if sig[i][0] != 255] == [1, 2, 4, 5, 6, 7, 8, 9]
    assert sig[10] == sig[4] and all(sig[i] == sig[1] for i in range(11, 16))
    assert sig[34] == sig[3] and [sig[i] for i in (16, 17, 18)] == [b"", b"\0", b"\xff"]
    for i, ref in ((19, 1), (21, 2), (23, 3)):
        assert sig[i] == sig[ref][:-1]
        assert sig[i + 1][:-1] == sig[ref] and len(sig[i + 1]) == len(sig[ref]) + 1
    refs = (1, 1, 2, 3, 1, 5, 5, 1, 1)
    offsets = (0, 0, 0, 0, 17, 17, 17, 19, 547)
    for i, (ref, offset) in enumerate(zip(refs, offsets), 25):
        a, b = sig[ref], sig[i]
        assert len(a) == len(b)
        assert [j for j in range(len(a)) if a[j] != b[j]] == [offset]
    assert sig[35] == sig[37] == sig[36][:-1] == sig[1][18:]
    print("78 cases. Signature comparisons:", dict(counts))


pairs = list(combinations(range(32), 2))


def small():
    rows = []
    for group in (1, 2, 3):
        row = bytes(0 if i // 8 in (0, group) else 15 for i in range(32))
        rows.append(row)
    rows += [bytes(15 - d for d in row) for row in rows]
    assert all(sum(r) == 240 for r in rows)
    for i, j in pairs:
        assert any(r[i] == r[j] for r in rows[:3])
        assert {r[i] for r in rows if r[i] == r[j]} == {0, 15}
    print("Three rows and their complements cover", len(pairs), "pairs at both ends")


def product(a, b, polynomial):
    result = 0
    while b:
        if b & 1:
            result ^= a
        b >>= 1
        a <<= 1
        if a.bit_length() == polynomial.bit_length():
            a ^= polynomial
    return result


def project(v):
    return ((v >> 1 & 1) ^ (v >> 2 & 1) * 8 ^
            (v >> 3 & 1) * 2 ^ (v >> 4 & 1) * 12)


def schedule():
    for b in range(1, 16):
        for c in range(16):
            for a in range(1, 32):
                yield bytes(product(b, project(product(a, x, 0x25)), 0x13) ^ c
                            for x in range(32))


def balanced():
    rows = list(schedule())
    assert len(set(rows)) == len(rows) == 7440
    assert all(sorted(r) == [i // 2 for i in range(32)] for r in rows)
    for n, digest in (
        (31, "62e744736e7191e428a095e7215d61c0c3262c063caa57e8a08e5dcd66ef2d6e"),
        (496, "9a696cb935b994a26437012dcc91bca00f7136c62c063e9a4b2252ce199ed279"),
        (7440, "f99d10217b2144be09e7e02bc3d9edd3d8b0d5599e7342b56fe6da5745065c3d"),
    ):
        packed = bytes(16 * h + l for r in rows[:n] for h, l in zip(r[::2], r[1::2]))
        assert sha256(packed).hexdigest() == digest
        print(n, "rows,", len(packed), "bytes,", digest)
    for i, j in pairs:
        assert sum(r[i] == r[j] for r in rows[:31]) == 1
        assert sorted(r[i] for r in rows[:496] if r[i] == r[j]) == list(range(16))

    # Count the actual ordered values, independently of the field argument.
    columns = list(zip(*rows))
    triples = 0
    for x, y, z in combinations(columns, 3):
        hits = Counter(zip(x, y, z))
        assert len(hits) == 4080
        assert Counter(hits.values()) == {1: 2400, 3: 1680}
        for (u, v, w), count in hits.items():
            assert u != v or v != w
            if u == v or v == w or w == u:
                assert count == 1
        triples += 1
    assert triples == 4960
    print(triples, "position triples,", triples * 4080, "covered choices")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled")
    corpus()
    small()
    balanced()
