"""Read a pinned GitHub source archive as bytes. Emit synthetic wallet test expectations."""
import hashlib
import json
import re
import sys
import tarfile

if not __debug__:
    raise SystemExit("Run with assertions enabled")

def audit(path):
    rust = {}
    with tarfile.open(path, "r:gz") as ar:
        for item in ar:
            if item.isfile() and item.name.endswith(".rs"):
                name = item.name.split("/", 1)[1]
                assert item.size < 1500000 and name not in rust and len(rust) < 65
                rust[name] = ar.extractfile(item).read()
    manifest = b""
    for name, data in sorted(rust.items()):
        obj = b"blob %d\0" % len(data) + data
        manifest += (hashlib.sha1(obj).hexdigest() + "  " + name + "\n").encode()
    assert len(rust) == 65
    assert hashlib.sha256(manifest).hexdigest() == (
        "0ea8186e01afb48a2467a3871a0b84b5da32c56c7ba1282b40aa704d70cf60cd")
    def counts(pattern, prefix=""):
        return {k: len(re.findall(pattern, v)) for k, v in sorted(rust.items())
                if k.startswith(prefix) and re.search(pattern, v)}
    assert counts(rb"\bFileStateStore\b") == {
        "examples/p2mr_signet.rs": 3, "examples/shrincs.rs": 2,
        "src/shrincs/mod.rs": 1, "src/shrincs/state.rs": 10}
    assert counts(rb"\bFileStateStoreError\b") == {
        "src/shrincs/mod.rs": 1, "src/shrincs/state.rs": 15}
    assert counts(rb"\bLocked\b") == {
        "src/shrincs/state.rs": 4, "tests/persisted_wallet.rs": 2}
    calls = counts(rb"(?:\.sign_psbt|\bsign_pqc)\s*\(", "tests/")
    assert calls == {"tests/shrincs.rs": 12, "tests/shrincs_regtest.rs": 1,
                     "tests/p2mr.rs": 16, "tests/p2mr_regtest.rs": 1,
                     "tests/p2mr_vectors.rs": 1}
    assert all(b"MemoryStateStore" in rust[k] for k in calls)
    print("Rust files", len(rust), "call sites", sum(calls.values()), file=sys.stderr)

# Integers 0..2 denote the reserved counter. S means stateless, null absent.
# Internal cursor 3 represents Exhausted, never a fourth counter.
def state(k):
    return "Exhausted" if k >= 3 else "Next(%d)" % k

def charge(k):
    return k if k < 3 else "S"

def call(k, fields, block=None, extra=False):
    fields = fields.copy()
    log, added = [], []
    for i, old in enumerate(fields):
        if old is not None:
            if extra:  # deliberately count an unnecessary reservation
                log.append(charge(k))
                k = min(k+1, 3)
            continue
        if i == block:
            log.append("Locked")
            return k, dict(result="Locked", state=state(k), fields=fields, reserve=log)
        fields[i] = charge(k)
        log.append(fields[i])
        k = min(k+1, 3)
        added.append(i)
    return k, dict(result=added, state=state(k), fields=fields, reserve=log)

def case(start, n, block):
    blank = [None]*n
    k, stop = call(start, blank, block)
    end, keep = call(k, stop["fields"])
    _, fresh = call(k, blank)
    # Direct index formulas, independent of the call loop.
    sequence = [charge(start+i) for i in range(n+block)]
    assert stop == dict(result="Locked", state=state(start+block),
                        fields=sequence[:block]+[None]*(n-block),
                        reserve=sequence[:block]+["Locked"])
    assert keep == dict(result=list(range(block, n)), state=state(start+n),
                        fields=sequence[:n], reserve=sequence[block:n])
    assert fresh == dict(result=list(range(n)), state=state(start+n+block),
                         fields=sequence[block:], reserve=sequence[block:])
    _, again = call(end, keep["fields"])
    assert again == dict(result=[], state=keep["state"], fields=keep["fields"], reserve=[])
    return dict(start=state(start), blocked_input=block, stop=stop, keep=keep, fresh=fresh)

def checks():
    for n in range(1, 7):
        for block in range(n):
            for start in range(4):
                case(start, n, block)
    rows = [case(start, 3, 1) for start in range(4)]
    for row in rows:
        assert row["keep"]["state"] == row["fresh"]["state"] == "Exhausted"
    assert rows[2]["keep"]["fields"] == [2, "S", "S"]
    assert rows[2]["fresh"]["fields"] == ["S"]*3
    assert rows[3]["keep"]["fields"] == rows[3]["fresh"]["fields"]
    assert rows[3]["keep"]["result"] != rows[3]["fresh"]["result"]
    _, wrong = call(3, rows[2]["stop"]["fields"], extra=True)
    good = rows[2]["keep"]
    assert [key for key in good if good[key] != wrong[key]] == ["reserve"]
    for row in rows:
        print(json.dumps(row, sort_keys=True, separators=(",", ":")))

if __name__ == "__main__":
    if len(sys.argv) == 2:
        audit(sys.argv[1])
    else:
        print("Model only. Supply the R1 tar.gz to check sources.", file=sys.stderr)
    checks()
