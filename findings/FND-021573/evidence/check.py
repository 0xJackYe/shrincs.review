"""Reproduce the two sample-selection bounds from pinned block counts only."""
import argparse
import hashlib
import json
from fractions import Fraction as F
from math import comb
from pathlib import Path

FIRST = 972944
N = 1000
BLOBS = {"a79e882ce8831cde4b2b2a90f170ced74c72cfac",
         "b6605d43082ea76ab6026980d5607f5becbcbeef"}


def read_counts(path):
    raw = path.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if blob not in BLOBS:
        raise ValueError(f"{path} does not match either pinned archive")
    data = json.loads(raw)
    assert (data["first"], data["last"]) == (FIRST, FIRST + N - 1)
    stats = sorted(data["stats"], key=lambda x: x["height"])
    assert [r["height"] for r in stats] == list(range(FIRST, FIRST + N))
    rows = [(r["txs"], r["ins"], r["outs"]) for r in stats]
    assert all(o >= t >= 1 and i >= t - 1 for t, i, o in rows)
    return rows


def cutoffs():
    # 32 bounded digits with sum <= 224, by inclusion and exclusion.
    low = sum((-1)**j * comb(32, j) * comb(256 - 16*j, 32) for j in range(15))
    chain = 15 * (3 + F(465, 32) + F(low, 16**32))
    verify = 242 + 5 * chain
    return tuple(5801 * 127 / (verify + 3 + 127 * (tweak - 1)) - 230
                 for tweak in (F(73, 100), F(0)))


TR, MR = cutoffs()


def classify(num, den):
    # Compare S - 230 with both cutoffs by integer cross products.
    return ((num * TR.denominator > den * TR.numerator)
            + (num * MR.denominator > den * MR.numerator))


def printed(t, i, o, m):
    # Match the calibration program's formatting of the two quotients.
    return (int(f"{i / (t - m):.2f}".replace(".", "")),
            int(f"{o / t:.2f}".replace(".", "")))


def scan(rows):
    # States 0, 1, 2 mean both meet the criterion, only P2MR, neither.
    counts = [[0] * 3 for _ in range(2)]
    longest = [[(0, 0)] * 3 for _ in range(2)]
    changes = [0, 0]
    skipped = []
    for start in range(N):
        t = i = o = 0
        for m, (tx, ins, outs) in enumerate(rows[start:], 1):
            t += tx
            i += ins
            o += outs
            if t == m:
                assert i == 0 and m == 1
                skipped.append(FIRST + start)
                continue
            raw = classify((42*t + 172*o) * (t - m), t*i)
            u, v = printed(t, i, o, m)
            shown = classify(4200 + 172*v, u)
            changes[0] += (raw == 0) != (shown == 0)
            changes[1] += (raw == 2) != (shown == 2)
            for mode, decision in enumerate((raw, shown)):
                counts[mode][decision] += 1
                if m > longest[mode][decision][0]:
                    longest[mode][decision] = m, FIRST + start
    assert skipped == [973394, 973820]
    assert counts == [[142906, 291890, 65702], [143876, 288206, 68416]]
    assert changes == [1814, 6130]
    assert longest == [[(789, 973090), (1000, FIRST), (446, 972956)],
                       [(811, 973070), (1000, FIRST), (451, 972948)]]
    print("counts and longest (length, first height) by state")
    for mode, label in enumerate(("exact", "printed")):
        print(label, counts[mode], longest[mode])
    print("decisions changed by printing (P2TR, P2MR)", changes)


def totals(rows):
    return tuple(map(sum, zip(*rows)))


def witness(rows, scores, k, goal, show, expected=None):
    # Discard k lowest scores, resolving ties by height.
    order = sorted(range(N), key=scores.__getitem__)
    t, i, o = totals(rows[x] for x in order[k:])
    m = N - k
    if expected is None:
        weight = 230 + F((42*t + 172*o) * (t - m), t*i)
    else:
        u, v = printed(t, i, o, m)
        assert (u, v) == expected
        weight = 230 + F(4200 + 172*v, u)
    assert int(weight > 230 + TR) + int(weight > 230 + MR) == goal
    print("omitted", k, "remaining T I O", t, i, o, "weight", f"{float(weight):.6f}")
    if show:
        print("omitted heights", sorted(FIRST + j for j in order[:k]))


def smallest_total(values, r):
    # Minimum sum left after removing at most r entries.
    return sum(values) - sum(x for x in sorted(values, reverse=True)[:r] if x > 0)


def exact(rows, show):
    _, _, o = totals(rows)
    for d, r, sign, goal in ((TR, 50, 1, 0), (MR, 107, -1, 2)):
        values = [sign * (42*tx + 172*outs - d*ins) for tx, ins, outs in rows]
        bound = smallest_total(values, r)
        if sign == 1:
            tmin = smallest_total([tx for tx, _, _ in rows], r)
            correction = N * (42 + F(172*o, tmin))
            assert bound > correction
        else:
            correction = (N-r) * (42 + 172)  # outputs >= transactions
            assert -bound < correction
        print("exact limit", r, "score", float(sign * bound), "correction", float(correction))
        witness(rows, [-x for x in values], r+1, goal, show)


def upper(values, r):
    return -smallest_total([-x for x in values], r)


def rounded(rows, show):
    tx, inputs, _ = totals(rows)
    assert tx < 5_000_000
    # Extra weights for a bound and for a witnessing set can differ.
    cases = ((TR, 43, 1, 0, (3, 2), 177, (11, 7)),
             (MR, 103, -1, 2, (1, 1), 156, (1, 0)))
    for d, r, s, goal, (a, b), target, (x, y) in cases:
        tmin = smallest_total([t for t, _, _ in rows], r)
        assert F(100*inputs, tmin - N) < 210
        margins = []
        for u in range(100, 211):
            v = (d*u - 4200) // 172 + (s < 0)
            left = [s * (200*i - (2*u-s)*(t-1)) for t, i, o in rows]
            right = [s * ((2*v+s)*t - 200*o) for t, i, o in rows]
            mixed = [a*j + b*k for j, k in zip(left, right)]
            margins.append(min(upper(c, r) for c in (left, right, mixed)))
            if u == target:
                scores = [x*j + y*k for j, k in zip(left, right)]
                witness(rows, scores, r+1, goal, show, (u, v))
        print("printed limit", r, "largest upper bound", max(margins))
        assert max(margins) == (-655879 if s == 1 else -27379)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="+")
    parser.add_argument("--heights", action="store_true", help="list each omission set")
    args = parser.parse_args()
    if not __debug__:
        parser.error("run with assertions enabled")
    data = read_counts(args.archive[0])
    for other in args.archive[1:]:
        assert data == read_counts(other)
    assert totals(data) == (4594198, 7862437, 10457834)
    print("Schnorr weight at equality", float(230 + TR), float(230 + MR))
    scan(data)
    exact(data, args.heights)
    rounded(data, args.heights)
