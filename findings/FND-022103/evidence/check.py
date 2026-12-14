"""Check R1 coverage and synthetic record transitions. No wallet code imported."""
import hashlib
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def load(number, digest):
    path = Path(sys.argv[1]) / f"TVS-{number:06d}" / "vectors.jsonl"
    data = path.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(data).hexdigest() == digest
    return list(map(json.loads, data.splitlines()))


def audit():
    wallet = load(23, "3595f8a186fd2031a74bcd3dbedd5149c1c04582014ee2644ac9dcdf79660980")
    assert Counter(row["op"] for row in wallet) == {
        "keygen": 6, "sign+verify": 18, "verify": 48,
        "p2mr-0xc2-spend": 12, "fingerprint": 1,
    }
    ctrs = [int(row["input"]["state_ctr"]) for row in wallet
            if row["input"].get("state_ctr") is not None]
    assert max(ctrs) == 255 and ctrs.count(255) == 2
    batches = load(37, "8b199a7db63c037dd6379f8475f4d8a3800610c19a0a030dd2b556ceab14d69f")
    probes = []
    for row in batches:
        assert row["op"] == "shrincs_sf_leaf_select_batch"
        data = row["input"]
        for c, result in zip(data["state_ctr"], row["expected"], strict=True):
            probes.append((data["sf_structure"], c, result))
    assert len(batches) == 323 and len(probes) == 2234
    for e in range(8, 64):
        b = 2**e
        d = e + 1
        assert (f"01{d:02x}", str(b - 1), [str(b - 1), 255 - d]) in probes
        hits = [(s, out) for s, c, out in probes if c == str(b)]
        expected = [(f"01{e:02x}", None)]
        if e == 8:
            expected.append(("00ff", None))
        assert sorted(hits) == sorted(expected), (e, hits)
    print("23: 85 rows, maximum explicit counter 255 (twice)")
    print("37: 323 batches, 2234 probes, 56 valid predecessors, 57 null boundary hits")


def advance(record):
    # Carry in ASCII without parsing the counter as a machine integer.
    assert record.startswith(b"next=") and record.endswith(b"\n")
    digits = bytearray(record[5:-1])
    assert digits.isdigit() and not digits.startswith(b"0")
    for i in reversed(range(len(digits))):
        if digits[i] != ord("9"):
            digits[i] += 1
            break
        digits[i] = ord("0")
    else:
        digits.insert(0, ord("1"))
    return b"next=" + bytes(digits) + b"\n"


def replay(path, case, b):
    depth = int(case["sf_structure"], 16) - 256
    assert 1 <= depth <= 64 and 2**(depth - 1) <= b + 1 < 2**depth
    assert case["sf_structure"] == f"01{depth:02x}"
    records = [s.encode("ascii") for s in case["records"]]
    assert records == [f"next={n}\n".encode() for n in (b - 1, b, b + 1)]
    assert case["returned"] == [str(b - 1), str(b)]
    path.write_bytes(records[0])
    for i, value in enumerate(case["returned"]):
        old = path.read_bytes()
        assert old[5:-1].decode("ascii") == value
        path.write_bytes(advance(old))
        assert path.read_bytes() == records[i + 1]


if __name__ == "__main__":
    audit()
    cases = Path(__file__).with_name("cases.jsonl").read_bytes().splitlines()
    binary = [2**e for e in range(8, 64)]
    decimal = [10**e for e in range(1, 20)]
    with tempfile.TemporaryDirectory() as scratch:
        for raw, b in zip(cases, binary + decimal, strict=True):
            assert (len(str(b)) != len(str(b - 1))) == (b in decimal)
            assert (b.bit_length() != (b - 1).bit_length()) == (b in binary)
            replay(Path(scratch) / "synthetic.txt", json.loads(raw), b)
    print("75 synthetic cases, 150 record checks, 56 binary and 19 decimal changes")
