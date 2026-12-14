"""Read-only fixture audit. Python 3.9+ with assertions enabled. No signatures generated."""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions required")
rs, cpp = map(Path, sys.argv[1:])
wanted = [json.loads(line) for line in
          Path(__file__).with_name("cases.jsonl").read_text("ascii").splitlines()]
blobs = {
    "cpp": {
        "kat/kat_gen_pass.cpp": "99e8a706d6ae7a745db1e5a03f1897bc3fed2346",
        "include/constants.h": "1c095a51a8d1c67543d1efd0e556e5d46e09fe47",
        "src/shrincs.cpp": "c7a29587d03321172acc410640461ac279ca0491",
        "src/hash.cpp": "968058760bd7b02c110a51fa2bf57a21ad84caca",
        "src/pors_fp.cpp": "e897cbb084656790b20d0d54ccffb70899de8ed9"
    },
    "rs": {
        "kat/kat_gen_pass.cpp": "347e98155b4963c4f7ca6d68e35cef278b64eb7e",
        "Makefile": "2f6445e8191056df7bb47042c6e8a92747d15101",
        "tests/cpp-kat.rs": "a32c31b4cf64308e68e207a2971f1b8f4bc24074",
        "tests/kat.rs": "b8a40588ea238b88b688a4609bf3b75ff6cc22a6",
        "tests/tests.rs": "fa80da785c420b32550b4b980dcd1a52b12d8f0b",
        "src/constants.rs": "2ae89f1212c2d569e8ba92a1b6f7bc797f4efdce",
        "src/shrincs.rs": "79496c42547da4db2ba8b43e64b22e9fed0b9fe5",
        "src/hash.rs": "17dba815b454e9a309ffdf239796301c86c1a479",
        "src/pors_fp.rs": "2f9c43768a1f59f6e47c5cffa20bef579d17a8d3",
        "Cargo.toml": "7e925bd60826a37e0a3d07d0b1a78c69d8efd597",
        ".github/workflows/ci.yml": "4a73c269567d7a7e6efd48ca3b3cdf96d691c7c8",
        "tests/SHRINCS-B_pass.rsp": "080717a4ad7c960522bca7a2bd3a11490f4ebeaa",
        "tests/SHRINCS-B_fail.rsp": "515f07fefab4e57b13a21f45850ee7b77f0bc3ef",
        "tests/SHRINCS-L_pass.rsp": "b98a9054782e43c4a1d7a3f63614677654105034",
        "tests/SHRINCS-L_fail.rsp": "6c70c67ca156709b4b749f6d44a7f21fb6f9efef"
    }
}

def source(repo, path):
    data = ({"cpp": cpp, "rs": rs}[repo] / path).read_bytes()
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blobs[repo][path], path
    return data.decode("utf-8")

for repo in blobs:
    for path in blobs[repo]:
        source(repo, path)

def records(text):
    out = []
    for section in text.strip().split("\n\n"):
        if not section.startswith("count "):
            continue
        pairs = [tuple(map(str.strip, line.split("=", 1))) for line in section.splitlines()]
        row = dict(pairs)
        assert len(pairs) == len(row) and int(row["count"]) == len(out)
        if row["sig"] != "N/A":
            assert len(bytes.fromhex(row["sig"])) == int(row["siglen"])
        out.append(row)
    assert text.strip().endswith("# Total records: %d" % len(out))
    return out

def schedule(repo, height):
    gen = source(repo, "kat/kat_gen_pass.cpp")
    n = int(re.search(r"int N_MSG = (\d+);", gen)[1])
    tokens = re.search(r"SF_QS\[\] = \{([^}]+)\}", gen)[1].split(",")
    special = {"HSF": height, "HSF / 4": height // 4, "HSF / 2": height // 2,
               "HSF - 1": height-1, "HSF - 2": height-2, "HSF + 1": height+1}
    qs = [int(t) if t.isdecimal() else special[t] for t in map(str.strip, tokens)]
    assert "33*(i*i+1)" in gen
    return [(33*(i*i+1), q) for i in range(n) for q in [None] + qs]

# Compare executable text outside the two schedule declarations at these pins.
def common(repo):
    s = source(repo, "kat/kat_gen_pass.cpp")
    s = re.sub(r"//[^\n]*", "", s)
    s = re.sub(r"int N_MSG = \d+;", "", s)
    s = re.sub(r"SF_QS\[\] = \{[^}]+\}", "", s)
    return [line for line in s.splitlines() if line.strip()]

assert common("cpp") == common("rs")
result = []
for v, height, chains, sl in [("B", 141, 16, 2568), ("L", 189, 64, 4104)]:
    def size(q):
        return sl if q is None else 16 + 32 + 4 + 16*chains + 16*min(q, height)
    full, reduced = [schedule(k, height) for k in ("cpp", "rs")]
    assert len(full) == len(set(full)) == 375 and reduced == full[:2]
    last = [i for i, (_, q) in enumerate(full) if q in (height, height+1)]
    assert last == [15*i+j for i in range(25) for j in (13, 14)]
    assert all(size(full[i][1]) == sl-4 for i in last)
    # A length-only join loses one of the last two positions per message.
    assert len(set((m, size(q)) for m, q in full)) == 350
    positive, negative = [records(source("rs", f"tests/SHRINCS-{v}_{k}.rsp"))
                          for k in ("pass", "fail")]
    assert (len(positive), len(negative)) == (2, 9)
    for key in ("msg", "pk", "seed"):
        assert positive[0][key] == positive[1][key]
    for row, (m, q) in zip(positive, reduced):
        kind = "stateless" if q is None else f"stateful q={q}"
        assert row["label"] == f"SHRINCS-{v} {kind} mlen={m}"
        assert row["result"] == "Pass" and int(row["siglen"]) == size(q)
        assert int(row["mlen"]) == len(bytes.fromhex(row["msg"])) == m
    assert Counter(row["siglen"] for row in negative) == {
        str(size(1)): 3, str(sl): 4, "N/A": 2}
    truncated = [(row, bytes.fromhex(value)) for row in negative
                 for key, value in row.items() if key.startswith("sig corrupted (truncated")]
    assert len(truncated) == 1
    row, cut = truncated[0]
    assert row["result"] == "Fail" and len(cut) == size(height)
    assert cut == bytes.fromhex(row["sig"])[:-4]
    for i in (0, 1, 13, 14):
        m, q = full[i]
        result.append(dict(variant=v, count=i, mlen=m, q=q, siglen=size(q),
                           result="Pass", in_reduced=(m,q) in reduced))
    print(v, "scheduled", len(full), "terminal", len(last), "in pass file", len(positive),
          "truncated negative", len(cut))
assert result == wanted
print("OK: two existing controls and two proposed cases per variant")
