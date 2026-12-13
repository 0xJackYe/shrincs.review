"""Integer checks for FND-014431. Run with Python 3.10+ and assertions on."""

from functools import lru_cache


def enumerate_levels(width, height, sizes, budget):
    """Bit b marks a possible total sizes * width - b, for 0 <= b <= budget.

    At each depth with leaves there must be at least width - budget
    leaves, since the other depths can each contribute at most width.
    Track actual populations and missing leaves, without the bit-count rule.
    """
    assert 0 <= budget < width
    low = width - budget
    mask = (1 << (budget + 1)) - 1
    # Until the first leaves, every node branches.
    states = {(d, 1 << d): 1 for d in range(1, height + 1)
              if low <= 1 << d <= width}
    # All descendants up to the next listed depth are present. Continuing
    # with the leftmost parents realizes each permitted population.
    options = []
    for gap in range(1, height):
        least = ((low - 1) >> gap) + 1
        most = min(budget, width >> gap)
        for parents in range(least, most + 1):
            options.append((gap, parents, parents << gap))
    for _ in range(sizes - 1):
        after = {}
        for (depth, count), bits in states.items():
            for gap, parents, new_count in options:
                if parents >= count or depth + gap > height:
                    continue
                leaves = count - parents
                if leaves < low:
                    continue
                shifted = (bits << (width - leaves)) & mask
                if shifted:
                    key = depth + gap, new_count
                    after[key] = after.get(key, 0) | shifted
        states = after
    answer = 0
    for (_, count), bits in states.items():
        answer |= bits << (width - count)
    return answer & mask


def enumerate_positions(width, height):
    """All (leaf depth sets, totals) by branching at actual small positions."""
    @lru_cache(None)
    def visit(d, index):
        out = {(1 << d, 1)} if d else set()
        if d < height and 2 * index + 1 < width:
            left = visit(d + 1, 2 * index)
            right = visit(d + 1, 2 * index + 1)
            out.update((a | b, m + n) for a, m in left for b, n in right)
        return out

    return visit(0, 0)


def small_cases():
    tested = 0
    for w in range(1, 5):
        width = 1 << w
        for height in range(1, 9):
            trees = enumerate_positions(width, height)
            for k in range(1, height + 1):
                bits = 0
                for levels, n in trees:
                    missing = k * width - n
                    if levels.bit_count() == k and 0 <= missing < width:
                        bits |= 1 << missing
                assert enumerate_levels(width, height, k, width - 1) == bits
                tested += 1
    print("Small (width, height, size count) comparisons:", tested)


def witness(w, steps, total, size_count):
    """Expand leftmost blocks, starting with all positions at depth w."""
    count, depth = 1 << w, w
    levels = []
    for gap, parents in steps:
        assert gap > 0 and 0 < parents < count
        levels.append((depth, count - parents))
        count = parents << gap
        depth += gap
        assert count - 1 < 1 << w and depth <= 255
    levels.append((depth, count))
    assert sum(n << (255 - d) for d, n in levels) == 1 << 255
    assert sum(n for d, n in levels) == total <= 1 << 64
    lengths = {531 + 16 * d + (min(d, 64) + 7) // 8 for d, n in levels}
    assert len(lengths) == len(levels) == size_count
    return [d for d, n in levels]


TOP = 1 << 35


def construct(w, k, b):
    """Split binary terms until there is one for each gap."""
    pieces = [1 << i for i in range(b.bit_length()) if b & (1 << i)]
    while len(pieces) < k - 1:
        largest = max(pieces)
        assert largest > 1
        pieces.remove(largest)
        pieces.extend([largest // 2] * 2)
    steps = [(w - (p.bit_length() - 1), p) for p in pieces]
    witness(w, steps, TOP - b, k)


def check_width(w, limit, exceptional_steps):
    k = 1 << (35 - w)
    bits = enumerate_levels(1 << w, 255, k, limit)
    raw = bits.to_bytes(limit // 8 + 1, "little")
    errors = []
    minimum = 8 if w == 32 else k - 1
    for b in range(limit + 1):
        possible = bool(raw[b // 8] & (1 << (b % 8)))
        predicted = b >= minimum and b.bit_count() <= k - 1
        if possible != predicted:
            errors.append(b)
        if predicted:
            construct(w, k, b)
    assert errors == [limit] and bits & (1 << limit)
    print(w, "bits. First exception:", limit, "at depths",
          witness(w, exceptional_steps, TOP - limit, k))
    print("Below it:", bits.bit_count() - 1, "attainable out of", limit)
    if w == 32:
        assert next(b for b in range(8, limit) if not (bits >> b) & 1) == 255
    # One additional size covers every target in this interval. Verify
    # both endpoints and the missing count from the worked example.
    base = [(w, 1)] * (k - 2) + [(w - 18, 1 << 18)]
    for b in (0, 255, limit):
        extra = (1 << 18) + k - 2 - b
        depths = witness(w, base + [(1, extra)], TOP - b, k + 1)
        if b == 255:
            assert not (bits >> b) & 1
            print(TOP - b, "leaves at depths", depths)


def main():
    small_cases()
    check_width(32, 131199, [(27, 32)] * 2 + [(28, 16)] * 4 + [(16, 65535)])
    check_width(33, 196611, [(32, 2)] * 2 + [(16, 131071)])
    check_width(34, 262143, [(17, 131071)])
    for b, exponents in [(8, [1] + [0] * 6), (254, [7, 6, 5, 4, 3, 2, 1]),
                         (256, [7, 6, 5, 4, 3, 2, 2])]:
        steps = [(32 - e, 1 << e) for e in exponents]
        print(TOP - b, "leaves at depths", witness(32, steps, TOP - b, 8))
    # With the wider addressing rule, two sizes suffice for TOP - 255.
    assert 2 * ((1 << 34) - 255) - 1 < 1 << 35
    assert 255 + 2 * ((1 << 34) - 255) == TOP - 255


if __name__ == "__main__":
    main()
