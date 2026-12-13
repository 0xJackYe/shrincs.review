"""Check the WOTS-TW recovery examples using public component inputs only."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from struct import pack

DATA = Path(__file__).resolve().parents[3] / "crosstest" / "vectors"
PAIRS = set(combinations(range(35), 2))
DESCENDING = "fe" * 8 + "ed" * 7 + "ec"
MINIMUM = "ff" * 8 + "ee" * 7 + "ed"


def suite(number):
    path = DATA / f"TVS-{number:06}/vectors.jsonl"
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def check_splits(records):
    changed = []
    unchanged = []
    for row in records:
        x = row["input"]
        if row["op"] != "base_2b" or x["b"] != 4 or x["out_len"] <= 0:
            continue
        n = x["out_len"]
        digits = bytes.fromhex(x["x"]).hex().ljust(n + n % 2, "0")
        normal = [int(d, 16) for d in digits[:n]]
        reverse = [int(digits[i ^ 1], 16) for i in range(n)]
        seen = row["observed"]
        assert normal == (seen.get("r1_reference") or seen["r1_reference_model"])["result"]
        (changed if normal != reverse else unchanged).append(row["id"])
    print("Different with low digit first:", *changed)
    print("Unchanged:", *unchanged)
    assert (len(changed), len(unchanged)) == (6, 3)


def starts(message):
    digits = [int(d, 16) for d in message]
    assert len(digits) == 32
    return digits + [int(d, 16) for d in f"{480 - sum(digits):03x}"]


def steps(digits):
    return sum(15 - d for d in digits)


def key(fields, digits):
    # Reconstruct the public output of the fixed test fixture. Keep each
    # input block and its address in place when comparing chain starts.
    blocks = bytes.fromhex(fields["signature"])
    assert len(blocks) == 560
    prefix = bytes.fromhex(fields["pk_seed"]) + bytes(48)
    where = pack(">BQ", fields["layer"], fields["tree_address"])

    def compress(tag, i, j, data):
        tail = pack(">BIII", tag, fields["keypair_index"], i, j)
        return sha256(prefix + where + tail + data).digest()[:16]

    tips = bytearray()
    for i, d in enumerate(digits):
        tip = blocks[16*i:16*(i+1)]
        for j in range(d, 15):
            tip = compress(0, i, j, tip)
        tips.extend(tip)
    return compress(1, 0, 0, tips).hex()


def invisible(fields, message, expected):
    digits = starts(message)
    assert key(fields, digits) == expected
    same = set()
    for i, j in PAIRS:
        other = digits.copy()
        other[i], other[j] = digits[j], digits[i]
        if key(fields, other) == expected:
            same.add((i, j))
    # Check this on each fixture, without assuming an injective hash.
    assert same == {(i, j) for i, j in PAIRS if digits[i] == digits[j]}
    reversed_msg = [digits[i ^ 1] for i in range(32)] + digits[32:]
    low_first = key(fields, reversed_msg)
    assert (low_first == expected) == (digits == reversed_msg)
    print(message, steps(digits), expected, "low first", low_first)
    return same


def minimum(descending):
    # At byte offsets k and k+8, both high digits must differ and both
    # low digits must differ. Enumerate all allowed two-byte contributions.
    allowed = [divmod(x, 16) for x in range(256) if not descending or x // 16 > x % 16]
    costs = {60 - a - b - c - d for a, b in allowed for c, d in allowed if a != c and b != d}
    totals = {0}
    for _ in range(8):
        totals = {s + x for x in costs for s in totals}
    # The high and low checksum digits must also differ.
    return min(s + steps([int(d, 16) for d in f"{s:03x}"])
               for s in totals if s // 256 != s % 16)


def main():
    split = suite(2) + suite(27)
    assert Counter(r["op"] for r in split) == {"base_2b": 35, "constant": 4}
    check_splits(split)
    rows = suite(28)
    assert Counter(r["op"] for r in rows) == {
        "wots_tw_chain_iter": 24, "wots_tw_pubkey_from_sig": 2}
    callers = [r for r in rows if r["op"] == "wots_tw_pubkey_from_sig"]
    inputs = [r["input"] for r in callers]
    baseline = [starts(x["message"]) for x in inputs]
    missed = PAIRS.copy()
    for row, fields in zip(callers, inputs):
        missed &= invisible(fields, fields["message"], row["observed"]["r1_reference"]["hex"])
    assert missed == {(i, i + 16) for i in range(16)} | {(32, 34)}
    print("Missed by the two rows:", sorted(missed))

    # Additional direct recovery cases elsewhere, excluding higher-level operations.
    direct = [json.loads(line) for path in sorted(DATA.glob("TVS-*/vectors.jsonl"))
              for line in path.read_bytes().splitlines()]
    direct = [r for r in direct if r.get("op") == "wots_tw_pubkey_from_sig"]
    assert {r["id"] for r in direct} == {r["id"] for r in callers} | {
        "TVS-000003/435-verify-ff", "TVS-000003/435-verify-00"}
    all_missed = missed.copy()
    for row in direct:
        if row["id"].startswith("TVS-000003/"):
            fields = row["input"]
            all_missed &= invisible(fields, fields["message"], row["observed"]["r1_reference"]["hex"])
    assert all_missed == missed - {(32, 34)}
    print("Missed across all four direct cases:", len(all_missed))

    assert all(x < y for x, y in zip(baseline[0][0:32:2], baseline[0][1:32:2]))
    assert all(x > y for x, y in zip(DESCENDING[::2], DESCENDING[1::2]))
    for message, expected, descending in (
        (MINIMUM, "e38f8ba898cf0c3312bc386011c5dcf5", False),
        (DESCENDING, "7dd3d20c65410b58c5c45c49cb1b67dd", True),
    ):
        added = starts(message)
        assert len(set(zip(*baseline, added))) == 35
        assert len(set(zip(baseline[0], added))) == 35
        assert not missed.intersection(invisible(inputs[1], message, expected))
        assert minimum(descending) == steps(added)
    print("All 595 single swaps covered with either addition")
    print("Minimum chain steps:", minimum(False), "or", minimum(True), "with high > low throughout")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
