"""Audit published inputs and check the paired hash controls. Python 3.10+."""
import hashlib
import hmac
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
VECTORS = HERE.parents[2] / "crosstest" / "vectors"
TAILS = (55, 56, 63, 0)
TARGETS = {"sf": (13, 14, 21, 22, 45, 46, 53, 54),
           "sl": (22, 23, 30, 31, 54, 55, 62, 63)}


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def census():
    files = sorted(VECTORS.glob("TVS-*/vectors.jsonl"))
    total = explicit = 0
    lengths = Counter()
    for path in files:
        for record in rows(path):
            total += 1
            fields = record.get("input")
            if not isinstance(fields, dict) or "ctx" not in fields:
                continue
            field = "message" if "message" in fields else "msg"
            if field not in fields:
                continue
            explicit += 1
            if len(bytes.fromhex(fields["ctx"])) == 255:
                lengths[len(bytes.fromhex(fields[field]))] += 1
    print(len(files), "files,", total, "rows,", explicit, "explicit pairs")
    print("Maximum context, by message size:", sorted(lengths.items()))
    assert (len(files), total, explicit) == (43, 1745, 371)
    assert set(lengths).isdisjoint(TARGETS["sf"] + TARGETS["sl"])
    assert lengths == {0: 1, 5: 2, 28: 4, 32: 1, 35: 1, 36: 4, 129: 1, 200: 5}


def check_node(node_json):
    # The published table supplies fingerprints, not copies of the 41 inputs.
    report = json.loads((VECTORS / "TVS-000008/published-results.json").read_bytes())
    raw = node_json.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert blob == report["corpus"]["git_blob"] == "29175c1f53f024838b0aced093c51f31e63813f2"
    cases = json.loads(raw)
    assert len(cases) == 41
    maximum = Counter()
    for n, (case, saved) in enumerate(zip(cases, report["cases"], strict=True), 1):
        inputs = {k: bytes.fromhex(case[k]).hex() for k in ("ctx", "msg", "pubkey", "sig")}
        compact = json.dumps(inputs, separators=(",", ":"), sort_keys=True).encode()
        assert saved["row"] == n and hashlib.sha256(compact).hexdigest() == saved["inputs_sha256"]
        result = "accepted" if case["valid"] else "rejected"
        assert saved["expected"] == result
        assert saved["observed"] == dict(node=result, r1_reference=result, wallet=result)
        if len(inputs["ctx"]) == 510:
            assert case["valid"]
            maximum["sl" if inputs["sig"].startswith("ff") else "sf", len(inputs["msg"]) // 2] += 1
    assert maximum == {("sf", 200): 3, ("sl", 200): 2}
    print("Node corpus, maximum context:", maximum)


def check_suites():
    out = rows(VECTORS / "TVS-000022/published-results.jsonl")
    assert len(out) == 6 and all(all(r["observed"].values()) for r in out)
    assert {r["csv_sha256"] for r in out} == {
        "d63891b6bbc7076b8e7b2b7e8c8e6a8ed346d45f1b2f77c2d37f49a9e21c364a"}
    budgets = rows(VECTORS / "TVS-000036/vectors.jsonl")
    assert Counter(r["op"] for r in budgets) == {"message_budget": 25, "uint_be": 20}
    symbolic = [int(r["input"]["message_bytes"]) for r in budgets
                if r["input"].get("ctx_bytes") == 255]
    assert len(symbolic) == 12 and [m for m in symbolic if m <= 64] == [0]
    maximum = Counter()
    for suite, count in (("TVS-000008", 4), ("TVS-000022", 19)):
        controls = rows(VECTORS / suite / "vectors.jsonl")
        assert len(controls) == count
        for row in controls:
            assert row["expected"] is True and all(row["observed"].values())
            assert len(row["observed"]) == (3 if suite == "TVS-000008" else 6)
            fields = row["input"]
            sig = bytes.fromhex(fields["signature"])
            c = len(bytes.fromhex(fields["ctx"]))
            m = len(bytes.fromhex(fields["message"]))
            if c == 255:
                maximum[suite, "sl" if sig[0] == 255 else "sf", m] += 1
    assert maximum == {("TVS-000022", "sf", 129): 1, ("TVS-000022", "sf", 5): 2,
                       ("TVS-000022", "sl", 0): 1}
    print("Project controls, maximum context:", maximum)


def sha(data):
    return hashlib.sha256(data).digest()


def frames(key, seed, own, other, leaf, ctx, msg, fixed_r, rand=None):
    """Use public test inputs only. No tree, key pair or signature generation."""
    body = bytes([0, len(ctx)]) + ctx + other + msg
    k = key + (b"\xff" if leaf else b"\x00") * 48
    data = (seed if rand is None else rand) + leaf + body
    inner_prf = bytes(x ^ 0x36 for x in k) + data
    r = sha(bytes(x ^ 0x5C for x in k) + sha(inner_prf))[:16]
    assert r == hmac.digest(k if leaf else key, data, "sha256")[:16]
    inner_h = fixed_r + seed + own + leaf + body
    digest = sha(fixed_r + seed + sha(inner_h) + (leaf or bytes(4)))
    return inner_prf, inner_h, r, digest


def replay_randomizers():
    # The 19 test records name two public seed labels. Take roots from each
    # published public key. Compare with the randomizer in the signature.
    def fixture(label, n):
        return hashlib.shake_256(("TVS-000022/" + label).encode()).digest(n)

    for row in rows(VECTORS / "TVS-000022/vectors.jsonl"):
        fields = row["input"]
        pk, sig, c, m = (bytes.fromhex(fields[k]) for k in ("pubkey", "signature", "ctx", "message"))
        seed, sl, sf = pk[:16], pk[16:32], pk[32:]
        label = "compact" if "/compact-" in row["id"] else "balanced"
        material = fixture(label + "-test-seed", 48)
        assert seed == material[32:]
        if sig[0] == 255:
            leaf, own, other = b"", sl, sf
            rand = fixture("stateless-test-randomness", 16)
        else:
            width = (min(255 - sig[0], 64) + 7) // 8
            leaf = sig[:1] + sig[17:17+width].rjust(8, b"\0")
            own, other, rand = sf, sl, None
        r = frames(material[16:32], seed, own, other, leaf, c, m, sig[1:17], rand)[2]
        assert r == sig[1:17], row["id"]
    print("Matched all 19 TVS-000022 randomizers")


def controls():
    key, seed = bytes(range(16)), bytes(range(16, 32))
    own, other = bytes(range(32, 48)), b"\xfe" * 16
    fixed_r = bytes(range(48, 64))
    for mode, targets in TARGETS.items():
        hits = {}
        for n in range(65):
            leaf = b"\xf6" + (256 + n).to_bytes(8, "big") if mode == "sf" else b""
            args = key, seed, own, other, leaf
            msg = bytes(range(128, 128 + n))
            full = frames(*args, bytes(range(255)), msg, fixed_r)
            short = frames(*args, bytes(range(254)), b"\xfe" + msg, fixed_r)
            for i, fn in enumerate(("PRF_msg", "H_msg")):
                a, b = full[i], short[i]
                length = len(a)
                assert length == len(b)
                diff = [(j, x ^ y) for j, (x, y) in enumerate(zip(a, b)) if x != y]
                assert diff == [(length - n - 272, 1)]
                assert full[i + 2] != short[i + 2]
                if length % 64 in TAILS:
                    assert n not in hits
                    hits[n] = (fn, length)
            if n in hits:
                fn, length = hits[n]
                for c, result in ((255, full), (254, short)):
                    yield dict(mode=mode, n=n, ctx_bytes=c, msg_bytes=n + 255 - c,
                               at=fn, inner_bytes=length, R=result[2].hex(),
                               digest_with_fixed_R=result[3].hex())
        assert tuple(hits) == targets
        for fn in ("PRF_msg", "H_msg"):
            assert [size for name, size in hits.values() if name == fn] == [375, 376, 383, 384]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    census()
    check_suites()
    replay_randomizers()
    if len(sys.argv) == 2:
        check_node(Path(sys.argv[1]))
    elif len(sys.argv) == 1:
        print("Node corpus omitted. Pass the pinned shrincs_vectors.json to include it.")
    else:
        raise SystemExit("usage: check.py [shrincs_vectors.json]")
    assert list(controls()) == rows(HERE / "controls.jsonl")
    print("Matched 16 pairs of hash controls")
