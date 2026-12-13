"""Recompute the attainable raw SHRINCS byte totals. Run with python3 -I."""
if not __debug__:
    raise RuntimeError("Run with assertions enabled")


def stateful(d):
    index = (min(d, 64) + 7) // 8
    return 1 + 16 + index + 2 + 32 * 16 + 16 * d


stateless = 1 + 16 + 16 * (10 * (13 + 1) + 5 * (35 + 9))
lengths = [stateful(d) for d in range(1, 256)]
assert (min(lengths), max(lengths), stateless) == (548, 4619, 5777)
assert len(set(lengths + [stateless])) == 256


def least(p):
    return 129 * p + 3056 * ((p + 6) // 7)


def fits(m, y):
    """Can m stateful signatures save y bytes from m times 4619?"""
    if not 0 <= y <= 4071 * m:
        return False
    low = max(0, (y - 3168 * m + 128) // 129)
    p = low + (y - low) % 16
    return p <= 7 * m and least(p) <= y


def count_ranges(n, t):
    """For n >= 1, yield inclusive ranges of possible stateless counts."""
    first = max(0, (t - 4619 * n + 1157) // 1158)
    last = min(n, (t - 548 * n) // 5229)
    if first > last:
        return
    for k in range(first, min(first + 10, last)):
        if fits(n - k, 4619 * n + 1158 * k - t):
            yield k, k
    if first + 10 < last:
        yield first + 10, last - 1
    if fits(n - last, 4619 * n + 1158 * last - t):
        yield last, last


# Independent reference. Bit t means total t can be made from exactly m
# stateful signatures. The empty list has only total 0.
totals = [1]
for m in range(1, 101):
    bits = 0
    for length in lengths:
        bits |= totals[-1] << length
    totals.append(bits)


def attainable(n, k):
    return totals[n - k] << (stateless * k)


def counts(n, t):
    return [k for k in range(n + 1) if attainable(n, k) >> t & 1]


def example(n, t, k, depths):
    assert len(depths) + k == n and all(1 <= d <= 255 for d in depths)
    assert sum(stateful(d) for d in depths) + k * stateless == t


checked = 0
for m, bits in enumerate(totals[:33]):
    buf = bits.to_bytes((bits.bit_length() + 7) // 8, "little")
    assert not fits(m, -1) and not fits(m, 4071 * m + 1)
    for t in range(m * 548, m * 4619 + 1):
        possible = bool(buf[t // 8] >> (t % 8) & 1)
        y = 4619 * m - t
        assert fits(m, y) == possible, (m, t)
        if t - 548 * m >= 5229:
            assert (least(y % 16) <= y) == possible, (m, t)
        checked += 1
print("Stateful totals checked including gaps", checked)

# For each k, check every total simultaneously. If k+1 or higher works
# and either k-3 or any count up to k-6 works, then k must work.
for n in range(1, 101):
    choices = [attainable(n, k) for k in range(n + 1)]
    prefix = []
    seen = 0
    for bits in choices:
        seen |= bits
        prefix.append(seen)
    above = 0
    for k in range(n, -1, -1):
        below = choices[k - 3] if k >= 3 else 0
        if k >= 6:
            below |= prefix[k - 6]
        assert not (below & above & ~choices[k]), (n, k)
        above |= choices[k]
print("Missing-count rule verified for all totals with 1 to 100 signatures")

example(4, 12650, 0, [41, 105, 255, 255])
example(4, 12650, 2, [1, 1])
example(9, 41571, 0, [255] * 9)
example(9, 41571, 3, [48, 245] + [255] * 4)
example(9, 41571, 6, [32, 57, 242])
example(100, 461900, 0, [255] * 100)
example(100, 461900, 77, [183, 57, 41] + [1] * 20)
for n, t, expected in [(4, 12650, [0, 2]), (9, 41571, [0, 3, 6]),
                       (100, 461900, [0, 3] + list(range(6, 78)))]:
    result = counts(n, t)
    assert result == expected
    assert result == [k for k in range(n + 1)
                      if fits(n - k, 4619 * n + 1158 * k - t)]
    assert result == [k for a, b in count_ranges(n, t) for k in range(a, b + 1)]
    print(n, t, result)
