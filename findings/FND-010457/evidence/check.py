"""Audit public verification test inputs and count context bit patterns."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path


def load(number, digest):
    data = Path(f"crosstest/vectors/TVS-{number:06}/vectors.jsonl").read_bytes()
    assert sha256(data).hexdigest() == digest
    return [json.loads(line) for line in data.splitlines()]


def census():
    original = load(8, "0ddb999adebea2247e635eafcbe89ce696f438adb91c1107cbe5ada216b59d89")
    guards = load(20, "e297eb2a6d89ea33adfe9cc447786da9c15bfb93afb4cc7ad8bf110d190a5434")
    shared = load(25, "1da57a03d01201a46d4600bcdbcfe5f841285a1e94e5edd2afa7031cd810bc16")
    assert [len(original), len(guards), len(shared)] == [4, 41, 42]
    assert shared[0]["op"] == "fingerprint"
    node = shared[1:]  # The same 41 published cases occur in TVS-000008.
    assert sum(r["expected"] for r in node) == 29

    contexts = []
    one_byte = []
    for r in original + guards:
        if r["op"] not in ("verify", "shrincs_verify"):
            continue
        inp = r["input"]
        ctx = bytes.fromhex(inp["ctx"])
        contexts.append(ctx)
        size = len(bytes.fromhex(inp["message"]))
        if len(ctx) == 1:
            one_byte.append((r["id"], ctx, size))
    assert len(contexts) == 38
    assert one_byte == [("stateful-msg65-one-byte-ctx", b"\0", 65)]
    assert original[2]["expected"] and original[2]["input"]["signature"][:2] != "ff"
    assert all(r["expected"] for r in original)
    assert all(len(bytes.fromhex(r["input"]["message"])) != 65
               for r in guards if r["op"] == "shrincs_verify")

    # Count the derived cases from field lengths. Only 29 change the context.
    changes = Counter()
    total = 0
    for i, record in enumerate(node):
        inp = record["input"]
        ctx = bytes.fromhex(inp["ctx"])
        contexts.append(ctx)
        assert len(ctx) == inp["lengths"]["ctx"]
        size = len(bytes.fromhex(inp["msg"]))
        assert size in (0, 32, 33, 200)
        assert (len(ctx) == 1) == (i in (29, 33))
        if len(ctx) == 1:
            assert not record["expected"] and ctx == b"x" and size == 32
        if not record["expected"]:
            continue
        kind = "stateless" if inp["indicator"] == 255 else "stateful"
        n = inp["lengths"]["sig"]
        stride = 97 if kind == "stateless" else 7
        # First 32 offsets, then every stride starting at offset 32.
        sampled = 32 + len(range(32, n, stride))
        total += sampled + 48 + 4 + 2 + 1 + 1 + 1
        assert size in (0, 32, 200) and size + 1 != 65
        assert inp["lengths"]["pubkey"] == 48 and n >= 32
        assert len(ctx) in (0, 10, 255)
        changes[kind, len(ctx)] += 1
        changed = ctx + bytes(1) if len(ctx) < 255 else ctx[:254] + bytes([ctx[254] ^ 1])
        contexts.append(changed)

    assert total == 5428
    assert changes == {("stateful", 0): 16, ("stateless", 0): 3,
                       ("stateful", 10): 3, ("stateless", 10): 2,
                       ("stateful", 255): 3, ("stateless", 255): 2}
    for control, negative in ((18, 29), (6, 33)):
        a, b = (node[i]["input"] for i in (control, negative))
        assert not a["ctx"] and b["ctx"] == "78"
        assert all(a["sha256"][k] == b["sha256"][k] for k in ("sig", "msg", "pubkey"))
    print(total, "derived inputs, context changes by path and starting length:", changes)
    return {c[0] for c in contexts if c}


def check_bits(first):
    assert first == {0, 0x62, 0x78, 0xa5}
    assert min(bin(x ^ y).count("1") for x, y in combinations(first, 2)) == 3
    # Compare the first byte as a byte, independently of any signature verdict.
    def fixed(p):
        return all(all((x >> i & 1) == (x >> j & 1) for i, j in enumerate(p)) for x in first)

    assert sum(fixed(p) for p in permutations(range(8))) == 12
    cases = (0, 1, 0xaa, 0xcc, 0xf0)
    labels = [tuple(x >> i & 1 for x in cases) for i in range(8)]
    # For every output bit, compare both constants, all copies and all inversions.
    candidates = [(0,) * 5, (1,) * 5] + labels + [tuple(1 - b for b in col) for col in labels]
    assert all(candidates.count(col) == 1 for col in labels)
    print("12 permutations including identity. Five one-byte controls distinguish all sources.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check_bits(census())
