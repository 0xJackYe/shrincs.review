"""Verify the WOTS+C inputs and every labelled pair count. Python 3.10+."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

MAPS = """
0705e 0f47f
810b4 80f92 86e27 82be8 84255 855fb 83c4e
bd006 eb1d6 d989a fc8d4 cef59 98b65 aa6be
1e0f1 2dc83 3ca10 4b9cc 5a757 693ad 78d3e
""".split()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def images(word):
    # Appending an XOR-shifted copy doubles the list at each new position bit.
    require(len(word) == 5, word)
    values = [0]
    digits = [int(c, 16) for c in reversed(word)]
    require(all(any(d & bit for d in digits) for bit in (1, 2, 4, 8)), word)
    for mask in digits:
        values += [v ^ mask for v in values]
    return values


def verify():
    maps = [images(w) for w in MAPS]
    generated = [bytes((m[i] ^ k) * 16 + (m[i+1] ^ k) for i in range(0, 32, 2))
                 for m in maps for k in range(16)]
    data = Path(__file__).with_name("inputs.txt").read_bytes()
    require(data == b"".join(r.hex().encode("ascii") + b"\n" for r in generated),
            "input table differs from generator")
    rows = [bytes.fromhex(s) for s in data.decode("ascii").splitlines()]
    require(len(rows) == len(set(rows)) == 368, "row count or duplicate")
    packed = b"".join(rows)
    digest = sha256(packed).hexdigest()
    require(digest == "63d9ebdc4fda0df9f5bccae271bba65b83596f72bda7a9738799f5ded1765ae0",
            "unexpected packed digest")
    print("rows", len(rows), "bytes", len(packed), "sha256", digest)

    # Decode the literal inputs independently, high nibble first.
    digits = [[x for octet in r for x in divmod(octet, 16)] for r in rows]
    require(all(len(r) == 32 and sum(r) == 240 for r in digits), "split or sum")
    differences = [[sum(m[d] == v for m in maps) for v in range(16)]
                   for d in range(32)]
    require(all(min(c) >= 1 and sum(c) == 23 for c in differences[1:]),
            "missing difference")
    for d in range(1, 32):
        print(f"{d:02d}", "".join(map(str, differences[d])))

    # Exhaustive direct count. The count of each choice fits in one byte.
    counts = bytearray()
    unique = [0] * len(rows)
    for i, j in combinations(range(32), 2):
        pair = [16*r[i] + r[j] for r in digits]
        bucket = [0] * 256
        for key in pair:
            bucket[key] += 1
        require(min(bucket) > 0 and sum(bucket) == 368, (i, j))
        for key, count in enumerate(bucket):
            a, b = divmod(key, 16)
            require(count == differences[i ^ j][a ^ b], (i, j, a, b))
        for r, key in enumerate(pair):
            unique[r] += bucket[key] == 1
        counts.extend(bucket)
    require(len(counts) == 126976 and sum(counts) == 496 * 368, "totals")
    require(min(unique) > 0, "a removable input")
    print("choices", len(counts), "observations", sum(counts))
    print("multiplicity", sorted(Counter(counts).items()))
    print("counts sha256", sha256(counts).hexdigest())
    print("choices lost on one deletion, rows", sorted(Counter(unique).items()))
    if sys.argv[1:] == ["--counts"]:
        for k, (i, j) in enumerate(combinations(range(32), 2)):
            print(i, j, *counts[256*k:256*k+256])


if __name__ == "__main__":
    verify()
