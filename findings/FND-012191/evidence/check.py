"""Check the published tests and four direct digest-map inputs. Python 3.10+."""
import json
from collections import Counter, defaultdict
from itertools import permutations, product
from hashlib import sha1, sha256
from pathlib import Path
from struct import pack

DATA = Path(__file__).resolve().parents[3] / "crosstest" / "vectors"
BLOBS = {5: "f2dfc1a93063b793156720a1c9d041a8ed58bd2c",
         7: "17e26e3c0c4c4ce49e59e0e0fb7540d8b231a605",
         26: "9009a68ed22fb109b6e21bbb3101ff7318fe9cf8",
         29: "441e8599b81cf353f88ec91dcd6abb75c6a88e21"}
EDGES = (0, 1, 65534, 65535)


def rows(n):
    raw = (DATA / f"TVS-{n:06}/vectors.jsonl").read_bytes()
    assert sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == BLOBS[n]
    return [json.loads(line) for line in raw.splitlines()]


def h(data):
    return sha256(data).digest()


def prefix(seed, height, index, digest):
    assert len(seed) == 16 and len(digest) == 32
    return seed + bytes(48) + pack(">BQB", height, index, 22) + digest + bytes(8)


def digits(p, c):
    assert len(p) == 114
    x = h(p + c.to_bytes(2, "big"))[:16]
    return [int(n, 16) for n in x.hex()]


def sums(p):
    return tuple(sum(digits(p, c)) for c in EDGES)


def searches(n):
    counts = Counter()
    found = []
    examples = {}
    for row in rows(n):
        assert row["op"] == "wots_c_grind_to_constant_sum"
        f, result = row["input"], row["observed"]["r1_reference"]
        key = bytes.fromhex(f["pk_seed"])
        digest = bytes.fromhex(f["message_digest"])
        height, index = int(f["node_height"]), int(f["node_index"])
        if not (0 <= height < 256 and 0 <= index < 2**64):
            counts["range"] += 1
        elif len(key) != 16 or len(digest) != 32:
            counts["width"] += 1
        elif 481 in (f.get("WOTS_C_CONSTANT_SUM"), f.get("override_WOTS_C_CONSTANT_SUM")):
            counts["forced"] += 1
        else:
            p = prefix(key, height, index, digest)
            first = next(c for c in range(65536) if sum(digits(p, c)) == 240)
            assert first == result["counter"] and digits(p, first) == result["indexes"]
            found.append(first)
            examples[row["id"].split("/")[-1]] = p
            print(row["id"], first, sums(p))
    assert counts == {"range": 2 if n == 5 else 4, "width": 2 if n == 5 else 6, "forced": 1}
    if n == 5:
        assert found == [17, 1, 71, 161, 0, 266]
        assert sums(examples["437-ok-h254-i1"])[:2] == (235, 240)
        assert sums(examples["437-counter0"])[:2] == (240, 231)
    else:
        assert found == [36, 0, 264, 156, 54, 25]
        assert sums(examples["pos-counter-zero"])[:2] == (240, 216)
        p = examples["pos-max-signer-height-254"]
        assert sums(p)[2:] == (240, 240)
        assert digits(p, 65534) != digits(p, 65535)
    return set(examples.values())


def unpack(f):
    sig, pk, msg, ctx = (bytes.fromhex(f[k]) for k in ("signature", "pubkey", "message", "ctx"))
    assert len(pk) == 48 and len(ctx) <= 255
    depth = 255 - sig[0]
    end = 17 + min(8, (depth + 7) // 8)
    if not depth or len(sig) != end + 514 + 16 * depth:
        return "length or dispatch"
    index = int.from_bytes(sig[17:end], "big")
    if index >= 2**depth:
        return "index"
    leaf = pack(">BQ", sig[0], index)
    start = sig[1:17] + pk[:16]
    bound = bytes([0, len(ctx)]) + ctx + pk[16:32] + msg
    md = h(start + h(start + pk[32:] + leaf + bound) + leaf)
    return prefix(pk[:16], sig[0], index, md), int.from_bytes(sig[end:end+2], "big")


def calls():
    entries = rows(7)
    keys = {r["key"]: r["pubkey"] for r in entries if r.get("kind") == "key"}
    assert len(keys) == 42 and len(entries) == 103
    counts, edges = Counter(), Counter()
    seen = defaultdict(set)
    by_line = {}
    for line, row in enumerate(entries, 1):
        if row.get("kind") == "key":
            continue
        assert row["op"] == "verify"
        f = row["input"]
        assert f["pubkey"] == keys[f["key"]]
        result = unpack(f)
        if isinstance(result, str):
            assert row["expected"] is False
            counts[result] += 1
            continue
        p, c = result
        by_line[line] = p
        total = sum(digits(p, c))
        seen[p].add(c)
        counts[row["expected"], total == 240] += 1
        if c in EDGES:
            edges[c, row["expected"]] += 1
        if c in EDGES or "ctr-" in row["id"]:
            print(row["id"], "encoded", c, "sum", total, "four sums", sums(p))
    assert counts == {"length or dispatch": 11, "index": 14,
                      (True, True): 30, (False, False): 5, (False, True): 1}
    assert edges == {(0, True): 1, (0, False): 1, (1, True): 2}
    assert len(seen) == 32
    assert [sorted(s) for s in seen.values() if len(s) > 1] == [[0, 31, 93, 65514]]
    assert sums(by_line[57])[:2] == (240, 240)
    assert sums(by_line[65])[2:] == (227, 240)
    p = by_line[95]
    assert all(by_line[i] == p for i in range(96, 100))
    passing = [i for i in range(65536) if sum(digits(p, i)) == 240]
    assert (len(passing), passing[:2], passing[-1]) == (972, [31, 93], 65514)
    print("verification calls", counts, "at the edges", edges)
    return set(seen)


def related():
    # Two positive sum checks outside the three assigned sets. One signature
    # fails later. No inference about the root from the sum alone.
    for row, s in zip(rows(26)[18:20], [235, 209], strict=True):
        p, c = unpack(row["input"])
        assert c == 65535 and sums(p)[2:] == (s, 240)
        print(row["id"], sums(p))


def controls():
    vectors = {
        4893665:  (239, 240, 239, 240),
        5462859:  (240, 241, 240, 239),
        14710656: (241, 240, 240, 241),
        15867400: (240, 239, 241, 240),
    }
    for n, expected in vectors.items():
        p = prefix(bytes(range(16)), 254, 1, n.to_bytes(32, "big"))
        row = sums(p)
        assert row == expected
        assert (row[0] == 240) != (row[1] == 240)
        assert (row[2] == 240) != (row[3] == 240)
        print(n, row, [h(p + pack(">H", c))[:16].hex() for c in EDGES])
    cols = list(zip(*vectors.values()))
    assert all(sorted(col) == [239, 240, 240, 241] for col in cols)
    decisions = [tuple(x == 240 for x in col) for col in cols]
    assert len(set(decisions)) == 4
    for omit in range(4):
        assert len({d[:omit] + d[omit+1:] for d in decisions}) == 4
    # In a three-row table each column containing all three sums has only
    # one pass. Check all 6**4 choices, even without the pair constraints.
    best = max(len({col.index(240) for col in table})
               for table in product(permutations((239, 240, 241)), repeat=4))
    assert best == 3
    print("different pass patterns with three rows, then four:", best, len(set(decisions)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    inputs = searches(5) | searches(29) | calls()
    # Additional direct calls on the published inputs, not recorded verdicts.
    patterns = Counter("".join("1" if v == 240 else "0" for v in sums(p)) for p in inputs)
    assert patterns == {"0000": 36, "0100": 3, "1000": 2, "1100": 1, "0001": 1, "0011": 1}
    print("four counter decisions on", len(inputs), "different inputs:", patterns)
    related()
    controls()
