"""Count scalar work under a random label model. Python 3.10+, no dependencies.

Supply a local verifier/vectors directory to check the seven position counts.
Without an argument use the counts below. No code from the benchmark is run.
"""

import csv
import hashlib
import sys
from collections import Counter
from math import comb, prod
from pathlib import Path


# h-d-k-a-w, number of positions used once, twice, ... and pinned Git blob.
FILES = [
    ("45-5-10-13-16", [314, 3], "162ce1e3379fe9864fa9aa939796c8878a2fc80d"),
    ("40-5-10-15-32", [300, 6, 0, 2], "003e2d2219575e251087db95c23ce2a415b87e65"),
    ("42-6-9-15-64", [359, 11, 1], "a91c6a2b5b1067314cfbee577bc20bdace01b362"),
    ("40-5-9-16-64", [302, 9], "968c0b2164b0d621357edbfac67095459a72b83f"),
    ("40-4-9-16-64", [250, 3], "1d2fa05cd94636c6d7e360853c784d24d813ef22"),
    ("44-4-8-16-64", [254, 1], "60ae36287d1b00571d7c6fe12059fd96d2f8c8eb"),
    ("42-3-7-19-64", [192], "16c3bf5a1791087361a181c733179847b59dbd1c"),
]
UNIT = 1 << 96  # probability one
LABELS = 1 << 128
LIMIT = 320


def lengths(w):
    bits = w.bit_length() - 1
    digits = (127 // bits) + 1
    check = ((digits * (w - 1)).bit_length() + bits - 1) // bits
    return digits, check


def check_csv(folder, name, profile, blob):
    """Count by public path position. Cross-check by equal XMSS byte strings."""
    path = folder / ("sl-" + name + ".csv")
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode()
    assert hashlib.sha1(header + data).hexdigest() == blob
    h, d, k, a, w = map(int, name.split("-"))
    t = h // d
    skip = (k * a + 7) // 8
    tree_len = (h - t + 7) // 8
    leaf_len = (t + 7) // 8
    stride = 16 * (sum(lengths(w)) + t)
    keys, blocks, visits = set(), {}, Counter()
    for row in csv.reader(data.decode("ascii").splitlines()):
        pk, msg, ctx, sig = map(bytes.fromhex, row)
        assert not ctx and len(msg) == 32 and sig[0] == 255 and len(pk) == 48
        keys.add(pk)
        pre = sig[1:17] + pk[:16]
        inner = hashlib.sha256(pre + pk[16:32] + bytes(2) + pk[32:] + msg).digest()
        part = hashlib.sha256(pre + inner + bytes(4)).digest()[skip:]
        tree = int.from_bytes(part[:tree_len], "big") % (1 << (h - t))
        leaf = int.from_bytes(part[tree_len:tree_len + leaf_len], "big") % (1 << t)
        pos = (tree << t) + leaf
        offset = 17 + 16 * k * (a + 1)
        for layer in range(d):
            key = layer, pos
            block = layer, sig[offset:offset + stride]
            assert blocks.setdefault(key, block) == block
            visits[key] += 1
            pos >>= t
            offset += stride
        assert offset == len(sig)
    assert len(keys) == 1 and sum(visits.values()) == 64 * d
    assert len(set(blocks.values())) == len(blocks)
    assert Counter(visits.values()) == Counter(dict(enumerate(profile, 1)))


def histogram(w):
    """Inclusion-exclusion on full digits, then append the padded digit."""
    n, c = lengths(w)
    last = 128 - (n - 1) * (w.bit_length() - 1)
    counts = Counter()
    for s in range((n - 1) * (w - 1) + 1):
        ways = sum((-1)**j * comb(n - 1, j) * comb(s - j * w + n - 2, n - 2)
                   for j in range(s // w + 1))
        for digit in range(0, w, w >> last):
            checksum = n * (w - 1) - s - digit
            work = checksum
            for _ in range(c):
                checksum, r = divmod(checksum, w)
                work += w - 1 - r
            assert checksum == 0 and work % (w - 1) == 0
            counts[work // (w - 1)] += ways
    assert sum(counts.values()) == LABELS and min(counts.values()) > 0
    return counts


def add_layer(mass, counts, copies=1):
    """Round down once per output bin after convolution with exact counts."""
    out = {}
    terms = [(copies * x, freq) for x, freq in counts.items()]
    for x, value in mass.items():
        for y, freq in terms:
            out[x + y] = out.get(x + y, 0) + value * freq
    return {x: v >> 128 for x, v in out.items() if v >= LABELS}


def coverage(mass, expected, fixed, w, n):
    # expected is the exact one-row mean multiplied by LABELS.
    center = n * expected
    inside = sum(v for x, v in mass.items()
                 if 100 * abs((n * fixed + (w - 1) * x) * LABELS - center) < center)
    missing = UNIT - sum(mass.values())
    assert 0 <= missing <= UNIT // 10**18
    return inside, inside + missing


def blocks(values):
    return (22 + 16 * values + 9 + 63) // 64


def probabilities():
    """Share powers of the single-layer histogram between matching bases."""
    curves, archived = {}, {}
    for w in (16, 32, 64):
        counts = histogram(w)
        mean = (w - 1) * sum(x * v for x, v in counts.items())
        cases = []
        for name, profile, _ in FILES:
            h, d, k, a, base = map(int, name.split("-"))
            if w != base:
                continue
            fixed = 4 + k * (a + 1) + blocks(k) + h + d * blocks(sum(lengths(w)))
            assert sum(i * f for i, f in enumerate(profile, 1)) == 64 * d
            cases.append((name, profile, d, fixed, fixed * LABELS + d * mean))
            curves[name] = {}
        mass = {0: UNIT}
        for layers in range(1, LIMIT * max(x[2] for x in cases) + 1):
            mass = add_layer(mass, counts)
            for name, profile, d, fixed, expected in cases:
                if layers % d == 0 and layers <= d * LIMIT:
                    n = layers // d
                    curves[name][n] = coverage(mass, expected, fixed, w, n)
                if layers == profile[0]:
                    shared = mass
                    for copies, freq in enumerate(profile[1:], 2):
                        for _ in range(freq):
                            shared = add_layer(shared, counts, copies)
                    archived[name] = coverage(shared, expected, fixed, w, 64)
    return curves, archived


def allocate(curves, upper):
    """For each total, maximize a product of endpoints, keeping a witness."""
    best = {0: (1, ())}
    for name, _, _ in FILES:
        choices = [(n, pair[int(upper)]) for n, pair in curves[name].items()]
        if upper:
            # Relax any n > LIMIT to cost LIMIT + 1 with success probability 1.
            choices.append((LIMIT + 1, UNIT))
        new = {}
        for total, (p, sizes) in best.items():
            for n, value in choices:
                cost = total + n
                score = p * value
                if cost not in new or score > new[cost][0]:
                    new[cost] = score, sizes + (n,)
        best = new
    return best


def main():
    if len(sys.argv) > 1:
        for name, profile, blob in FILES:
            check_csv(Path(sys.argv[1]), name, profile, blob)
        print("Seven Git blobs and position profiles verified")
    curves, archived = probabilities()
    scale = UNIT ** len(FILES)

    def target(score):
        return 20 * score >= 19 * scale

    lower, upper = allocate(curves, False), allocate(curves, True)
    total = min(t for t, (p, _) in lower.items() if target(p))
    below = max(p for t, (p, _) in upper.items() if t < total)
    assert not target(below)
    score, plan = lower[total]
    print("Minimum", total, plan, score / scale)
    print("Upper bound for all smaller budgets", below / scale)

    def equal(n, side):
        return prod(c[n][side] for c in curves.values())

    common = min(n for n in range(1, LIMIT + 1) if target(equal(n, 0)))
    smaller = max(equal(n, 1) for n in range(1, common))
    assert not target(smaller)
    print("Least common size", common, equal(common, 0) / scale)
    print("Equal-size upper bound below it", smaller / scale)
    print("Set, observed sharing, independent 64, suggested n, independent at n")
    for (name, _, _), n in zip(FILES, plan):
        print(name, archived[name][0] / UNIT, curves[name][64][0] / UNIT,
              n, curves[name][n][0] / UNIT)
    shared = prod(x[0] for x in archived.values())
    print("Joint at 64 with sharing", shared / scale)
    print("Joint at 64 independent", equal(64, 0) / scale)
    assert total == 1178 and common == 181
    assert 46750 * scale < shared * 100000 < 46751 * scale
    assert 48887 * scale < equal(64, 0) * 100000 < 48888 * scale


if __name__ == "__main__":
    main()
