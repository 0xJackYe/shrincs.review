"""Check both extensions of the published WOTS-TW map examples."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import sys


def messages(text):
    return [bytes.fromhex(line) for line in text.split()]


# Public intermediate messages in FND-004647, in layer order.
BASE = messages("""
20ff03b0137142d51e0f69c78478b64b
a565a0cfa971dfb512e369b1a3ab48cb
7d3492d15c8406786336030a63500543
549bdb1a5248a50aca0b4766f7fd1c98
940f0d223a9ca8ad409ab7eb13670def
""")
# Optional four component tests from the same record.
PRIOR = [bytes([v]) * 16 for v in (0xEE, 0x89, 0x12)]
PRIOR.append(bytes([0xFF]) * 6 + bytes([0xF0]) + bytes(9))

ADD26 = messages("""
90845d6eb2932133c404771a3f82258f
08853e6f6286fe6a78d226986ec36415
861cedf15160cfe1075bf3a2213dc0b9
3c70083571325104735801a010972816
721b44537e6041642b1669d4a995185d
95e33b382985a409b280a63d450a5570
80461402001033940761202365411115
17d87273e2ab1d23f3a61e4dc26f0de8
24b9317bb69fb74a610f39d41d35456d
2b2f5563145e564d6d672e8b13e5d628
31198346dc68e4b8d81b05e5f74009ea
4ac24719f002a7818e9cbf7696295e92
5f3a6827fbb39bf0e27b8a2add368b00
e8492fe6b5faee429f4cc479a7beddea
b3d5244ccc3ecb6b56bbc581741f8330
cc0ed0dc8eeeedae7aceecb0fbbdd6df
4f8a7c97bfc949bb7fae59a3deffb88c
9eafc98d997a74534bb1cdfa5f6c964e
8d2d57a1278cac0e3bc6c8bec7c5ba12
acf5fce67dce881fe9fddeefbcf8aff9
578fbd37d79d99507cf5f26b0bf4ebaa
d9c3ca5a4f919ebcf22dd0ad069075b4
6a77f454752cdad35cf69a59ba6cf8e1
fc5ad2a8d13c82c6daa24eaae0dbe787
52a1010cd9d762e7a5895b2c1834f925
884426c13843e0b4370c0366d3c03293
""")
ADD25 = messages("""
e4209fb83dbdf15885d477e29328662b
4f91f8fea4dcc13e1e355d1ab8e78a7a
8ab3c07fccc5b6e998a2f1daba62e6d2
d7c85acdcb6dcc9ffbbfd8b7ce4f6efc
af3c7e978fc5c9dc79fccfeaef085fd4
082a45f67c91e15bd3253ddf676260c8
a74ded4edece58f6b3c97a9e3ab46fb5
8baf6ffbf2bbadbebad3abf98efe731f
b2d22d53a987f4b4399c88eabbcd2ae8
976460509ba13ff948e8294ced9d446e
2d8111de7bfaaa72be3c069d1c135be0
818e0b69a153f321904e55b94a7cf55c
2485071ba0faebf54d3902ae23e54cf2
231764a6a82c74e31f75f88df31887e0
0765b27595c0400c21806c3f3b571133
70c2467b90a6ec61045a83b1e595449a
09022679551017801561140d86637201
c4313b382c04104505221651246a4a37
6c6b2e0e1b019682a7d0c6189238c2f0
96d959bc68312b57ecf786737476dd36
2ee770e447196a7d26d95e0c561d8827
30e9682f0932c4ca5e6b46d5d13e9977
d7761d54b041d62834829914495135da
4b598c2f035fa4d0d6d83727e2dbaca2
520e7ec3562541ac42bd6de63078bc5d
""")


def contribution(v):
    return 30 - (v >> 4) - (v & 15)


def indexes(row):
    assert len(row) == 16
    digits = [int(c, 16) for c in row.hex()]
    total = 480 - sum(digits)
    assert total == sum(map(contribution, row))
    suffix = [int(c, 16) for c in f"{total:03x}"]
    assert suffix == [total >> 8, (total >> 4) & 15, total & 15]
    return digits + suffix, total


def misses(counts):
    # Count pairs by matching opposite checksum differences. Query before
    # inserting a byte's changes, so each pair involves two different bytes.
    prior = Counter()
    two = 0
    for v, column in enumerate(counts):
        changes = []
        for new in range(31):
            delta = new - contribution(v)
            if delta:
                change = tuple(c * delta for c in column)
                two += prior[tuple(-x for x in change)]
                changes.append(change)
        prior.update(changes)
    assert sum(prior.values()) == 7680
    return prior[(0,) * len(counts[0])], two, len(prior)


def inspect(rows):
    assert len(set(rows)) == len(rows)
    columns = [tuple(row.count(v) for row in rows) for v in range(256)]
    seen = [v for v in range(256) if any(columns[v])]
    tied = [(a, b) for a, b in combinations(seen, 2) if columns[a] == columns[b]]
    swaps = sum(contribution(a) != contribution(b) for a, b in tied)
    kinds = len({columns[v] for v in seen})
    coverage = set()
    states = set()
    for row in rows:
        digits, total = indexes(row)
        coverage.update(enumerate(digits))
        for i, j in combinations(range(9), 2):
            states.add((i, j, (total >> i) & 1, (total >> j) & 1))
    if len(rows) >= 31:
        # Distinct nonempty sets of row numbers rule out cancellation
        # even if the two changes have different magnitudes.
        supports = {tuple(i for i, c in enumerate(col) if c) for col in columns}
        assert len(supports) == 256 and () not in supports
        assert coverage == {(i, d) for i in range(35)
                            for d in range(2 if i == 32 else 16)}
    result = (len(seen), kinds, len(tied), swaps, len(coverage), len(states), *misses(columns))
    print(len(rows), result)
    return result


def check():
    assert [indexes(row)[1] for row in BASE] == [275, 230, 321, 236, 235]
    assert [indexes(row)[1] for row in PRIOR] == [32, 208, 432, 285]
    assert all(r.count(0x03) == r.count(0x78) for r in BASE + PRIOR)
    assert contribution(0x03) == 27 and contribution(0x78) == 15
    assert inspect(BASE) == (68, 12, 297, 285, 152, 111, 5640, 15826925, 461)
    assert inspect(BASE + PRIOR) == (72, 18, 278, 266, 257, 144, 5520, 15158761, 622)
    for start, extra, old_values, old_patterns in (
            (BASE, ADD26, 68, 12), (BASE + PRIOR, ADD25, 72, 18)):
        required = 2 * (256 - old_values) + old_values - old_patterns
        assert len(extra) == (required + 16) // 17
        assert all(len(set(row)) == 16 for row in extra)
        assert inspect(start + extra) == (256, 256, 0, 0, 546, 144, 0, 0, 7680)
        print("SHA-256", sha256(b"".join(start + extra)).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    if len(sys.argv) == 1:
        check()
    elif sys.argv[1:] in (["--31"], ["--34"]):
        rows = BASE + (ADD26 if sys.argv[1] == "--31" else PRIOR + ADD25)
        print("message_hex,checksum," + ",".join(f"index{i}" for i in range(35)))
        for row in rows:
            digits, total = indexes(row)
            print(row.hex(), total, *digits, sep=",")
    else:
        raise SystemExit("Usage: check.py [--31 | --34]")
