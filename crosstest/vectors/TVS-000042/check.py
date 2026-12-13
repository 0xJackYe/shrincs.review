"""Independent size table using changes at byte boundaries. No cryptographic code."""
import json
from pathlib import Path


def table():
    # Start at the specified minimum. The index field widens seven times.
    result = {255: (None, 0, 5777)}
    size, width = 548, 1
    for depth in range(1, 256):
        if depth > 1:
            size += 16
        if depth in (9, 17, 25, 33, 41, 49, 57):
            size += 1
            width += 1
        result[255 - depth] = (depth, width, size)
    return result


def verify(rows):
    expected = table()
    reverse = {v[2]: i for i, v in expected.items()}
    if len(reverse) != 256 or expected[0] != (255, 8, 4619):
        raise ValueError("inconsistent size table")
    seen = set()
    for row in rows:
        i = row["input"]["indicator"]
        if type(i) is not int or i not in expected or i in seen:
            raise ValueError(i)
        seen.add(i)
        if (row["id"], row["op"], row["format"]) != (f"042-{i:02x}", "verify_length", "shrincs-vector/1"):
            raise ValueError(i)
        depth, width, size = expected[i]
        lengths = row["input"]["total_bytes"]
        if lengths != [size - 1, size, size + 1, expected[(i + 1) % 256][2]]:
            raise ValueError(i)
        answer = {"depth": depth, "index_bytes": width, "required_bytes": size,
                  "length_matches": [reverse.get(n) == i for n in lengths]}
        if answer != row["expected"]:
            raise ValueError(i)
    if seen != set(expected):
        raise ValueError("incomplete indicator coverage")
    print("256 indicators, 1024 length comparisons passed")


if __name__ == "__main__":
    with Path(__file__).with_name("vectors.jsonl").open(encoding="utf-8") as stream:
        verify(json.loads(line) for line in stream)
