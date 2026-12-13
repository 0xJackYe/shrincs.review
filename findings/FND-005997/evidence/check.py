"""Check the joint byte bounds using just counts of leaves and nodes."""

N = 256


def width(d):
    return 1 + 16 + (min(d, 64) + 7) // 8 + 2 + 32 * 16 + 16 * d


def benchmarks():
    # Minimum depth sum and minimum height over n used leaves with (spare)
    # or without (plain) one additional leaf of zero weight.
    plain = [None, (0, 0)]
    spare = [(0, 0)]

    def combine(n, choices):
        pairs = list(choices)
        return (n + min(a[0] + b[0] for a, b in pairs),
                1 + min(max(a[1], b[1]) for a, b in pairs))

    for n in range(1, N + 1):
        if n > 1:
            plain.append(combine(n, ((plain[j], plain[n - j]) for j in range(1, n))))
        if n < N:
            spare.append(combine(n, ((spare[j], plain[n - j]) for j in range(n))))
    answer = spare + [plain[N]]
    return ([532 * n + 16 * pair[0] for n, pair in enumerate(answer)],
            [0] + [width(pair[1]) for pair in answer[1:]])


def feasible(peak_limit, total_limit, best, peak):
    # For each (leaves assigned, nodes at this depth), retain the cheapest prefix.
    states = {(0, 2): 0}
    d = 0
    while states:
        d += 1
        cost = width(d)
        next_states = {}
        for (used, available), prefix in states.items():
            # Even a split would put the next leaf too deep.
            if cost > peak[used + 1] + peak_limit:
                continue
            for take in range(available + 1):
                n = used + take
                spent = prefix + take * cost
                # Larger takes contain this same prefix.
                if spent > best[n] + total_limit:
                    break
                children = 2 * (available - take)
                if not children:
                    if n == N:
                        return True
                    continue
                if children > N - n:
                    continue
                key = (n, children)
                if spent < next_states.get(key, 1 << 60):
                    next_states[key] = spent
        states = next_states
    return False


def construct(counts):
    # At each depth use the leftmost nodes, splitting all others.
    nodes = [0]
    leaves = []
    for d, take in enumerate((0, 0, 0) + counts, 1):
        nodes = [2 * i + bit for i in nodes for bit in (0, 1)]
        assert take <= len(nodes) and max(nodes) < 2**32
        leaves.extend((d, i) for i in nodes[:take])
        nodes = nodes[take:]
    assert not nodes and len(leaves) == len(set(leaves)) == N
    assert max(i for d, i in leaves) == 511
    return [d for d, i in leaves]


def measure(depths, best, peak):
    total = largest = extra = gap = 0
    for n, depth in enumerate(depths, 1):
        size = width(depth)
        total += size
        largest = max(largest, size)
        extra = max(extra, total - best[n])
        gap = max(gap, largest - peak[n])
    assert largest == 677
    return gap, extra


def check_orders(counts, cap, limit, best, peak):
    # Merge prefixes with the same counts and the same two pass/fail flags.
    # A mismatch matters only if one test still passes after all 256 uses.
    sizes = [width(d) for d in range(4, 10)]
    states = {((0,) * 6, True, True)}
    for n in range(1, N + 1):
        layer = set()
        for row, direct, rules in states:
            for j, size in enumerate(sizes):
                if row[j] == counts[j] or size > peak[n] + cap:
                    continue
                new = row[:j] + (row[j] + 1,) + row[j + 1:]
                spent = sum(c * w for c, w in zip(new, sizes))
                fits = direct and spent <= best[n] + limit
                allowed = rules and (n < 64 or new[:4] == counts[:4])
                if n <= 128:
                    allowed = allowed and new[5] == 0
                elif n < N:
                    allowed = allowed and 17 * new[5] <= 16 * n - 2040
                if fits or allowed:
                    layer.add((new, fits, allowed))
        states = layer
    assert states == {(counts, True, True)}


def check():
    best, peak = benchmarks()
    for n in range(1, N):
        a = n.bit_length() - 1
        assert peak[n] == width(min(8, a + 1))
        assert best[n] == 532 * n + 16 * (a * n + 2 * (n - 2**a) + 1)
    assert (peak[N], best[N]) == (660, 168960)
    assert not feasible(47, N * width(255), best, peak)

    # Limits on the peak gap, least total excess, leaf counts at depths 4..9.
    rows = [
        (48, 63, 1448, (1, 2, 4, 19, 110, 120)),
        (64, 79, 1176, (0, 1, 2, 47, 86, 120)),
        (80, 95, 1096, (0, 0, 1, 57, 78, 120)),
        (96, width(255), 1080, (0, 0, 0, 60, 76, 120)),
    ]
    for low, high, limit, counts in rows:
        assert feasible(low, limit, best, peak)
        assert not feasible(high, limit - 1, best, peak)
        for cap in (low, high):
            check_orders(counts, cap, limit, best, peak)
        depths = construct(counts)
        assert measure(depths, best, peak) == (low, limit)
        # Interleave the last two sizes, using each 677 as soon as possible.
        early = depths[:128] + [8] * 128
        for j in range(1, 121):
            n = (17 * j + 2040 + 15) // 16
            assert early[n - 1] == 8
            early[n - 1] = 9
        assert sorted(early) == depths
        assert measure(early, best, peak) == (low, limit)
        # Move the first 677 from use 129 to 128, keeping the counts.
        early[127], early[128] = early[128], early[127]
        assert measure(early, best, peak) == (low, limit + 9)
        print(low, limit, counts)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    check()
