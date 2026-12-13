"""Independent check of selector batches using equal intervals and successive bisection."""
from pathlib import Path
import json


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def split_left(depth):
    # Model the root as [0, 2**255). Visit the right half, then split the left.
    right = 2**255
    spans = []
    for _ in range(depth):
        spans.append((right // 2, right))
        right //= 2
    spans.append((0, right))
    return spans


def position(left, right):
    size = right - left
    height = size.bit_length() - 1
    check(size == 2**height and left % size == 0, (left, right))
    return [str(left // size), height]


def verify(batch):
    inputs = batch["input"]
    code = inputs["sf_structure"]
    shape, depth = bytes.fromhex(code)
    check(batch["id"] == "037-" + code and batch["format"] == "shrincs-vector/1", code)
    check(batch["op"] == "shrincs_sf_leaf_select_batch", code)
    counters = inputs["state_ctr"]
    output = batch["expected"]
    check(len(counters) == len(output), code)
    invalid = {"a507": "reserved-shape", "0141": "balanced-depth",
               "0000": "zero-depth", "0100": "zero-depth"}
    if code in invalid:
        check(counters == [None, str(2**64 - 1)], code)
        check(output == [invalid[code]] * 2, code)
        return

    spans = split_left(depth) if shape == 0 else None
    count = len(spans) if spans else 2**depth
    required = {0, (count - 1) // 2, count - 2, count - 1, 2**64 - 1}
    if count < 2**64:
        required.add(count)
    check(counters == [None] + list(map(str, sorted(required))), code)
    for raw, actual in zip(counters, output):
        if raw is None or int(raw) >= count:
            check(actual is None, (code, raw))
            continue
        k = int(raw)
        if spans:
            left, right = spans[k]
        else:
            width = (2**255) // count
            left, right = k * width, (k + 1) * width
        check(actual == position(left, right), (code, raw, actual))


def verify_file(rows):
    keys = {bytes([0, d]).hex() for d in range(1, 256)}
    keys.update(bytes([1, d]).hex() for d in range(1, 65))
    keys.update(["a507", "0141", "0000", "0100"])
    total = 0
    for batch in rows:
        key = batch["input"]["sf_structure"]
        check(key in keys, key)
        keys.remove(key)
        verify(batch)
        total += len(batch["expected"])
    check(not keys, sorted(keys))
    print(f"Verified {total} scalar cases.")


if __name__ == "__main__":
    with Path(__file__).with_name("vectors.jsonl").open(encoding="utf-8") as stream:
        verify_file(json.loads(line) for line in stream)
