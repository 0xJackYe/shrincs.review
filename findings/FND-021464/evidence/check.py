"""Synthetic successful reservations. Standard library only. No Rust execution."""
import hashlib
import json
import sys
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions required")
HERE = Path(__file__).resolve().parent
MAX = (1 << 64) - 1
X = "Exhausted"
SHAPES = {(b, d) for b in (0, 1) for d in range(1, 65 if b else 256)}


def pos(b, d, c):
    # Model the wallet leaf_position with its explicit index-width guard.
    if c is None:
        return None
    assert 0 <= c <= MAX
    if b:
        if d == 64 or c < (1 << d):
            return [str(c), 255 - d]
    elif c == d:
        return ["0", 255 - d]
    elif c < d:
        return ["1", 254 - c]
    return None


def reserve(b, d, state, defer=False):
    # One successful operation on a registered key. X is distinct from no key.
    if state == X or pos(b, d, state) is None:
        return None, X
    if state == MAX:
        return state, X
    nxt = state + 1
    return state, nxt if defer or pos(b, d, nxt) is not None else X


def size(b, d):
    return 2 ** d if b else d + 1


def reference(b, d, c):
    # Independent arithmetic. A balanced index must fit d bits.
    if c is None:
        return None
    if b:
        return [str(c), 255 - d] if c.bit_length() <= d else None
    # Right siblings down the spine, followed by the bottom left leaf.
    leaves = [["1", h] for h in range(254, 254 - d, -1)] + [["0", 255 - d]]
    return leaves[c] if c < len(leaves) else None


def trace(b, d, start):
    n = size(b, d)
    actual = alternate = start
    for i in range(start, n + 2):
        out, actual = reserve(b, d, actual)
        other, alternate = reserve(b, d, alternate, defer=bool(b))
        assert out == other == (i if i < n else None)
        assert actual == (i + 1 if i + 1 < n else X)
        assert (actual != alternate) == (bool(b) and i == n - 1 and n <= MAX)
        assert pos(b, d, out) == reference(b, d, out)
        yield out, actual


def controls():
    # Model successful reservations in the two balanced store tests.
    # Explicit exhaustion after 0 and lock/corruption errors add no increments.
    for d, stop in [(3, 1), (4, 4)]:
        state = 0
        for i in range(stop):
            normal = reserve(1, d, state)
            assert normal == reserve(1, d, state, defer=True) == (i, i + 1)
            state = normal[1]
    # The full-width helper boundary also agrees.
    for c in (MAX - 1, MAX):
        assert reserve(1, 64, c) == reserve(1, 64, c, defer=True)
    # One observation separates the two policies at balanced depth two.
    assert reserve(1, 2, 3) == (3, X)
    assert reserve(1, 2, 3, defer=True) == (3, 4)
    assert reserve(1, 2, X) == reserve(1, 2, 4, defer=True) == (None, X)


def synthetic():
    controls()
    complete = calls = distinct = 0
    for b, d in sorted(SHAPES):
        n = size(b, d)
        start = 0 if n <= 65536 else n - 2
        complete += start == 0
        calls += sum(1 for _ in trace(b, d, start))
        distinct += bool(b) and n <= MAX
        for c in (0, n - 1, n, n + 1, None):
            if c is None or c <= MAX:
                assert pos(b, d, c) == reference(b, d, c)
    print("complete, suffix, reserve steps, differing final markers:",
          complete, len(SHAPES) - complete, calls, distinct)
    cases = (HERE / "cases.jsonl").read_text(encoding="utf8").splitlines()
    assert len(cases) == 9
    for line in cases:
        case = json.loads(line)
        b, d = bytes.fromhex(case["sf_structure"])
        assert (b, d) in SHAPES
        start = int(case["initial"][5:-1])
        assert 0 <= start < size(b, d) <= start + 8
        rows = list(trace(b, d, start))
        assert case["reserved"] == [str(c) if c is not None else None for c, s in rows]
        assert case["after"] == [X if s == X else f"Next({s})" for c, s in rows]
    print("matched case rows:", len(cases))


def blob(path, expected):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == expected
    return raw.decode().splitlines()


def vectors(review):
    def rows(i, h):
        path = review / f"crosstest/vectors/TVS-{i:06}/vectors.jsonl"
        return [json.loads(line) for line in blob(path, h)]

    a = rows(23, "1e17fc9f7d3016f8d0b26c240b96170fc29c7192")
    v = rows(37, "02244c6373a5c9ced9c148f6ce40e5d038ce564d")
    z = rows(43, "e2a08d0600854a4cfae0ec9af9087a5ab1dcc580")
    assert [len(a), len(v), len(z)] == [85, 323, 32]
    for r in a + v + z:
        assert not ({"state_after", "reserved", "KeyState", "FileStateStore"} & r.keys())
        assert not ({"state_after", "reserved", "KeyState", "FileStateStore"} & r["input"].keys())
    first = [r for r in a if r["op"] == "sign+verify"]
    assert len(first) == 18
    for shape, d in [("uxmss", 5), ("uxmss", 6), ("uxmss", 8),
                     ("uxmss", 255), ("bxmss", 5), ("bxmss", 8)]:
        group = [r for r in first if f"431-{shape}-{d}-" in r["id"]]
        assert [r["input"]["state_ctr"] for r in group] == [0, size(shape == "bxmss", d) - 1, None]
    assert all(r["op"] == "shrincs_sign" for r in z)
    for shape in ["uxmss", "bxmss"]:
        group = [r for r in z if f"/pos-{shape}-d1-ctr" in r["id"]]
        assert [r["input"]["state_ctr"] for r in group] == [0, 1, 2]
        assert [r["expected"]["indicator"] for r in group] == [254, 254, 255]
    seen = set()
    count = 0
    for row in v:
        assert row["op"] == "shrincs_sf_leaf_select_batch"
        b, d = bytes.fromhex(row["input"]["sf_structure"])
        if (b, d) not in SHAPES:
            continue
        assert (b, d) not in seen
        seen.add((b, d))
        values = [None if c is None else int(c) for c in row["input"]["state_ctr"]]
        assert [pos(b, d, c) for c in values] == row["expected"]
        assert [reference(b, d, c) for c in values] == row["expected"]
        count += len(values)
    assert seen == SHAPES
    print("sign+verify, scalar comparisons, sign:", len(first), count, len(z))


def wallet(src):
    lines = blob(src / "src/shrincs/state.rs", "f9e0144abb497ceb82b04d9596745247731502e6")
    # Print the complete pinned test module for manual coverage review.
    for i, line in enumerate(lines[354:], 355):
        print(i, line)


if __name__ == "__main__":
    synthetic()
    if len(sys.argv) > 1:
        vectors(Path(sys.argv[1]))
    if len(sys.argv) > 2:
        wallet(Path(sys.argv[2]))
