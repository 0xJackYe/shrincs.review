"""Generate and check 17 batches of WOTS+C split inputs. Python 3, no dependencies."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from sys import argv

POSITIONS = range(32)
DIGITS = range(16)
STARTS = (1, 3, 6, 8, 10, 12, 14, 16, 19, 21, 23, 25, 27, 29)
SPECIAL = ((0, 3), (5, 4), (18, 7))


def step(x):
    return ((x << 1) & 31) | (((x >> 4) ^ (x >> 1)) & 1)


def masks():
    # A_i at 0 <= i < 31, then the three B_m, all indexed by position.
    state = list(POSITIONS)
    a = []
    for _ in range(31):
        a.append([x & 15 for x in state])
        state = [step(x) for x in state]
    assert state == list(POSITIONS)
    cycle = [15]
    for _ in range(30):
        cycle.append(step(cycle[-1]))
    assert sorted(cycle) == list(range(1, 32)) and step(cycle[-1]) == 15
    b = {m: [15 * (bin(x & m).count("1") % 2) for x in POSITIONS] for _, m in SPECIAL}
    return a, b


def check_bounds():
    # Condition on one position having a given value, twice covering all others.
    lower = []
    for v in DIGITS:
        for n in range(32, 35):
            left = n * (240 - v) - 31 * 2 * sum(DIGITS)
            if 0 <= left <= 15 * 31 * (n - 32):
                lower.append(n)
                break
    assert lower == [34] + [33] * 14 + [34]
    assert sum(lower) == 530 and 16 * 32 < sum(lower) <= 17 * 32


def check_differences(a, b, groups):
    # At zero the 34 masks vanish, so positions (0,z) also give the XOR differences.
    assert sorted([i for start in STARTS for i in (start, start + 1)]
                  + [i for i, _ in SPECIAL]) == list(range(31))
    lost_two = Counter()
    for z in range(1, 32):
        assert Counter(mask[z] for mask in a) == Counter([0] + list(range(1, 16)) * 2)
        assert sorted(mask[z] for mask in b.values()) in ([0, 0, 0], [0, 15, 15])
        for x in POSITIONS:
            assert all(mask[x] ^ mask[x ^ z] == mask[z] for pair in groups for mask in pair)
        for d in DIGITS:
            present = tuple(i for i, (left, right) in enumerate(groups) if d in (left[z], right[z]))
            assert len(present) >= 2
            if len(present) == 2:
                # 16 pairs of positions at this difference, each with 16 value choices.
                lost_two[present] += 256
    assert len(lost_two) == 136
    assert Counter(lost_two.values()) == {256: 3, 512: 24, 768: 22, 1024: 87}
    total = 496 * 256
    twice_only = 3 * total - 544 * 496
    assert twice_only == 111104 and 136 * 816 < twice_only <= 136 * 817
    return lost_two


def make_batch(left, right):
    packed = []
    for mask in (left, right):
        for k in DIGITS:
            expected = tuple(v ^ k for v in mask)
            raw = bytes(16 * hi + lo for hi, lo in zip(expected[::2], expected[1::2]))
            unpacked = tuple(int(ch, 16) for ch in raw.hex())
            assert expected == unpacked and sum(unpacked) == 240
            packed.append(raw)
    return packed


def read_rows(raws):
    return [tuple(n for byte in raw for n in divmod(byte, 16)) for raw in raws]


def missing(rows):
    for x, y in combinations(POSITIONS, 2):
        seen = {(row[x], row[y]) for row in rows}
        if len(seen) < 256:
            for u in DIGITS:
                for v in DIGITS:
                    if (u, v) not in seen:
                        yield x, y, u, v


def verify():
    check_bounds()
    a, b = masks()
    groups = [(a[i], a[i + 1]) for i in STARTS] + [(a[i], b[m]) for i, m in SPECIAL]
    loss_by_difference = check_differences(a, b, groups)
    batches = [make_batch(*group) for group in groups]
    raw = [entry for batch in batches for entry in batch]
    assert len(raw) == len(set(raw)) == 544 and all(len(entry) == 16 for entry in raw)
    digest = sha256(b"".join(raw)).hexdigest()
    assert digest == "18c21581785f19bde873d98320b1ba690730badf84cc004f69711ad5acd198aa"
    for batch in batches:
        assert all(Counter(col) == {v: 2 for v in DIGITS} for col in zip(*read_rows(batch)))

    # Count actual ordered choices from the packed bytes, with no XOR shortcut.
    rows = read_rows(raw)
    counts = Counter()
    loss_by_rows = Counter()
    for x, y in combinations(POSITIONS, 2):
        freq = Counter((row[x], row[y]) for row in rows)
        assert len(freq) == 256
        counts.update(freq.values())
        locations = {choice: set() for choice in freq}
        for index, row in enumerate(rows):
            locations[row[x], row[y]].add(index // 32)
        for present in locations.values():
            assert len(present) >= 2
            if len(present) == 2:
                loss_by_rows[tuple(sorted(present))] += 1
    assert loss_by_rows == loss_by_difference
    assert counts == {2: 119040, 4: 7936}
    for lost in range(17):
        kept = rows[:32 * lost] + rows[32 * (lost + 1):]
        assert len(kept) == 512 and not list(missing(kept))

    # Same 544 rows, different grouping. Losing A4 and A5 together is now possible.
    wrong = make_batch(a[4], a[5])
    assert len(set(wrong)) == 32 and set(wrong) <= set(raw)
    retained = read_rows(sorted(set(raw) - set(wrong)))
    holes = set(missing(retained))
    assert len(holes) == 256
    assert holes == {(x, y, v, 15 - v) for x, y in combinations(POSITIONS, 2)
                     if x ^ y == 24 for v in DIGITS}
    return batches


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    data = verify()
    if len(argv) == 1:
        print("17 batches of 32 distinct inputs, each sum 240")
        print("All 126,976 choices remain after each of 17 single batch losses")
        print("Losing two batches misses 256 to 1,024 choices over 136 pairs of batches")
        print("Pairing A4 and A5 instead loses 256 choices when that batch is dropped")
        print("SHA-256:", sha256(b"".join(row for batch in data for row in batch)).hexdigest())
    elif len(argv) == 3 and argv[1] == "--batch" and argv[2] in map(str, range(1, 18)):
        for row in data[int(argv[2]) - 1]:
            print(row.hex(), ",".join(map(str, read_rows([row])[0])), sep="\t")
    else:
        raise SystemExit("Usage: python3 -I evidence/check.py [--batch 1..17]")
