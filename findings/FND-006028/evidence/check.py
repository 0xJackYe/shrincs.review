"""Exact integer checks for the 256-leaf FXMSS comparison. Python 3.10+."""

from functools import cache


def size(d):
    return 1 + 16 + (min(d, 64) + 7) // 8 + 2 + 32 * 16 + 16 * d


def weights(p, b, n=256):
    # All probabilities scaled by b**(n-1).
    return [p**i * b**(n-1-i) for i in range(n)]


def total(w, depths):
    return sum(weight * size(d) for weight, d in zip(w, depths, strict=True))


def optimum(w):
    """Minimize by enumerating full trees level by level, with sorted leaves."""
    n = len(w)
    tail = [0] * (n + 1)
    for i in reversed(range(n)):
        tail[i] = tail[i + 1] + w[i]

    # At depth h, s = earlier leaves + current nodes. Charge each
    # unfinished signature through depth h. Start with two root children.
    front = [[] for _ in range(n + 1)]
    front[2].append((2, tail[0] * size(1)))
    answer = None
    for h in range(1, n):
        if front[n]:
            candidate = min(cost for width, cost in front[n])
            answer = candidate if answer is None else min(answer, candidate)
        following = [[] for _ in range(n + 1)]
        step = size(h + 1) - size(h)
        for s, options in enumerate(front[:n]):
            if not options:
                continue
            # Branching t nodes leaves s-t finished signatures and 2t
            # children. Among widths >= t only the cheapest prefix matters.
            options.sort()
            best = None
            for t in range(min(n - s, options[-1][0]), 0, -1):
                while options and options[-1][0] >= t:
                    _, cost = options.pop()
                    best = cost if best is None else min(cost, best)
                following[s + t].append((2 * t, best + step * tail[s - t]))
        front = following
    return answer


@cache
def shapes(n):
    # Independent exhaustive check on small leaf counts by root splits.
    if n == 1:
        return {(0,)}
    return {tuple(sorted(d + 1 for d in a + b))
            for k in range(1, n // 2 + 1)
            for a in shapes(k) for b in shapes(n - k)}


def depths(internals):
    # The list starts at the root and ends at the last internal level.
    assert internals[0] == 1 and sum(internals) == 255
    leaves = []
    for h, width in enumerate(internals):
        branches = internals[h + 1] if h + 1 < len(internals) else 0
        assert 0 <= branches <= 2 * width <= 2**32
        leaves.extend([h + 1] * (2 * width - branches))
    assert len(leaves) == 256 and leaves[-1] <= 255
    return leaves


def worst_pair(w):
    # Evaluate A(d,m) from successive signature sizes at every depth pair.
    # A running sum covers all increases except the last repeated one.
    best = None
    checked = 0
    for d in range(1, 254):
        partial = 0
        for m in range(d + 1, 255):
            step = size(m + 1) - size(m)
            partial += step * w[m - d + 1]
            cost = partial + step * w[m - d + 2]
            if best is None or cost > best[0]:
                best = (cost, d, m)
                ties = 1
            elif cost == best[0]:
                ties += 1
            checked += 1
    assert checked == 32131 and ties == 1
    return best


def check():
    for n in range(2, 14):
        for p, b in [(1, 2), (123, 200), (1, 1)]:
            w = weights(p, b, n)
            assert optimum(w) == min(total(w, seq) for seq in shapes(n))

    ux = depths([1] * 255)
    assert ux == list(range(1, 256)) + [255]
    alternative = depths([1] * 7 + [2] + [1] * 246)
    assert alternative == list(range(1, 7)) + [8] * 3 + list(range(9, 255)) + [254]
    assert [k for k in range(1, 255) if size(k+1) - size(k) == 17] == list(range(8, 57, 8))

    # Integer test of the polynomial after multiplication by b**249.
    # Check every possible location of a single extra branch independently.
    for p, below in [(6138754634074345, True), (6138754634074346, False)]:
        b = 10**16
        w = weights(p, b)
        base = total(w, ux)
        alt = total(w, alternative)
        unit = weights(p, b, 250)
        delta = 16 * (unit[0] - sum(unit[2:])) - sum(unit[2:51:8])
        assert alt - base == p**6 * delta
        assert (delta > 0) if below else (delta < 0)
        peak, d, m = worst_pair(w)
        assert (d, m) == (7, 254) and 16 * w[0] - peak == b**6 * delta
        wins = []
        for d in range(1, 254):
            branches = [1] * 254
            branches[d] = 2
            if total(w, depths(branches)) < base:
                wins.append(d)
        assert wins == ([] if below else [7])
        assert optimum(w) == (base if below else alt)
        print(p, "/", b, "single changes beating UXMSS:", wins)

    w = weights(123, 200)
    base = total(w, ux)
    gain = base - total(w, alternative)
    full_gain = base - optimum(w)
    assert 5657 * w[0] < gain * 10**6 < 5658 * w[0]
    assert 5729 * w[0] < full_gain * 10**6 < 5730 * w[0]
    assert 123**2 < (200 - 123) * 200
    print("0.615 savings in bytes (example, optimum):", gain / w[0], full_gain / w[0])


if __name__ == "__main__":
    check()
