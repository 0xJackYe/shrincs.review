"""Symbolic StateStore observations. No Rust, signing or filesystem store."""
import json
import sys
from pathlib import Path


def observe(steps, limits, mode):
    state = {}
    for op, key, expected in steps:
        old = state.get(key)
        if op == "register":
            if key in state:
                got = "error"
            else:
                if mode == "one":
                    state.clear()
                if mode == "one_live":
                    state = {k: v for k, v in state.items() if v == "exhausted"}
                state[key] = 0
                got = "ok"
        elif op == "state":
            got = f"next:{old}" if isinstance(old, int) else old
        elif op == "reserve":
            got = None
            if isinstance(old, int):
                if old < limits[key]:
                    got = old
                state[key] = old + 1 if old + 1 < limits[key] else "exhausted"
        elif op == "mark_exhausted":
            assert key in state
            for k in state:
                if k == key or mode == "all":
                    state[k] = "exhausted"
            got = "ok"
        else:
            raise ValueError(op)
        yield got, expected


def first_difference(steps, limits, mode):
    for i, (actual, expected) in enumerate(observe(steps, limits, mode), 1):
        if actual != expected or type(actual) != type(expected):
            return i
    return 0


# Manual observation ledger for state.rs:363-396. Loop at 374 expanded.
shared = [
    ("state", 1, None), ("reserve", 1, None), ("state", 1, None),
    ("register", 1, "ok"), ("register", 1, "error"), ("state", 1, "next:0"),
    *(("reserve", 1, n) for n in range(3)),
    ("state", 1, "exhausted"), ("reserve", 1, None), ("register", 1, "error"),
    ("register", 2, "ok"), ("reserve", 2, None), ("state", 2, "exhausted"),
    ("register", 3, "ok"), ("reserve", 3, 0),
    ("mark_exhausted", 3, "ok"), ("reserve", 3, None),
]
limits = {1: 3, 2: 0, 3: 8}
markers = shared + [("state", k, "exhausted") for k in (1, 2, 3)]


def check(name, steps, sizes, want):
    modes = ("per_key", "one", "one_live", "all")
    result = tuple(first_difference(steps, sizes, mode) for mode in modes)
    print(name, len(steps), result)
    if result != want:
        raise ValueError(name)



def check_source(root):
    """Optional read-only inventory on an unpacked wallet source tree."""
    import hashlib
    import re

    files = sorted(p for part in ("src", "tests")
                   for p in (root / part).rglob("*.rs"))
    pattern = rb"ShrincsSigner|StateStore|KeyState|\.(register|reserve|state|mark_exhausted)\s*\("
    matches = [p.relative_to(root).as_posix() for p in files
               if re.search(pattern, p.read_bytes())]
    print("inventory", len(files), len(matches), *matches, sep="\n")
    data = (root / "src/shrincs/state.rs").read_bytes().replace(b"\r\n", b"\n")
    digest = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    if digest != "f9e0144abb497ceb82b04d9596745247731502e6":
        raise ValueError("unexpected state.rs Git blob")
    lines = data.decode().splitlines()
    expanded = lines[362:374] + 3 * lines[374:375] + lines[375:396]
    calls = re.findall(r"store\.(\w+)\(&key\((\d+)\)", "\n".join(expanded))
    if calls != [(op, str(key)) for op, key, _ in shared]:
        raise ValueError("call order")
    print("matched calls", len(calls))


check("shared", shared, limits, (0, 0, 0, 0))
check("markers", markers, limits, (0, 20, 0, 0))
cases = Path(__file__).with_name("cases.jsonl").read_text(encoding="utf8")
rows = [json.loads(line) for line in cases.splitlines()]
assert [r["name"] for r in rows] == ["A_then_B", "B_then_A"]
for row in rows:
    assert row["balanced_depth"] == 3
    sizes = dict.fromkeys(("A", "B"), 2 ** row["balanced_depth"])
    check(row["name"], row["steps"], sizes, (0, 4, 4, 12))

swapped = [[op, {"A": "B", "B": "A"}[k], value]
           for op, k, value in rows[0]["steps"]]
assert rows[1]["steps"] == swapped
if len(sys.argv) == 2:
    check_source(Path(sys.argv[1]))
