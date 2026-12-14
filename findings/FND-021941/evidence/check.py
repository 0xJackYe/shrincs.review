"""Whole-word XOR cache reads for a balanced tree. Python 3.10+, no packages."""
from argparse import ArgumentParser
from itertools import combinations, combinations_with_replacement
from functools import reduce
from operator import or_


def optimum(h, t):
    """h levels of sibling XORs and 2**t extra words."""
    return (1 << (h - t)) + t - 1


def bound(h, checks, reads):
    """Maximum number of data coordinates the proof can cover."""
    paths = sum(min(checks, 1 << j) for j in range(h))
    return paths + checks * (reads - h)


def requests(h):
    # Heap positions: root 1, internal positions 1 through 2**h - 1.
    # Bit i - 1 stands for the word kept at internal position i.
    n = 1 << h
    return [sum(1 << ((leaf >> j) - 1) for j in range(1, h + 1))
            for leaf in range(n, 2 * n)]


def layout(paths, r):
    # OR forms a set union. Every distinct word enters its parity once.
    width = len(paths) // r
    return [reduce(or_, paths[a:a + width]) for a in range(0, len(paths), width)]


def units(bits):
    while bits:
        bit = bits & -bits
        yield bit
        bits ^= bit


def check_repair(h):
    paths = requests(h)
    count = 0
    for t in range(h):
        r = 1 << t
        groups = layout(paths, r)
        for i, path in enumerate(paths):
            group = groups[i >> (h - t)]
            assert path.bit_count() == h and path & group == path
            # Losing an extra word or an unrelated raw word needs just the path.
            for lost in units(path):
                reads = group ^ lost
                assert reads.bit_count() + 1 == optimum(h, t)
                # Read group parity and each other group member once.
                assert group ^ reads == lost and path & ~reads == lost
                count += 1
    return count


def can_serve(paths, m, checks, cap):
    """Independent small search over actual reads, with no layout restriction."""
    if cap < paths[0].bit_count():
        return False
    # Cover each request separately for a loss of each word in that request.
    covered = dict.fromkeys(paths, 0)
    # Smaller sets can be padded to cap without reading a particular lost word.
    for chosen in combinations(range(m + len(checks)), cap):
        direct = sum(1 << j for j in chosen if j < m)
        # Work modulo directly available words. Enumerate every combination
        # of the other reads, including XORs of multiple parity words.
        space = [0]
        for j in chosen:
            if j >= m:
                v = checks[j - m] & ~direct
                space += [u ^ v for u in space]
        known = direct
        for v in space:
            if v.bit_count() == 1:
                known |= v
        for path in covered:
            if path & ~known == 0:
                covered[path] |= path & ~direct
    return all(covered[path] == path for path in covered)


def small(h, t):
    paths = requests(h)
    m = (1 << h) - 1
    r = 1 << t
    limit = optimum(h, t)
    target = tuple(sorted(layout(paths, r)))
    tried = found = 0
    for checks in combinations_with_replacement(range(1 << m), r):
        tried += 1
        if can_serve(paths, m, checks, limit):
            found += 1
            assert checks == target
            assert not can_serve(paths, m, checks, limit - 1)
    assert found == 1
    print("levels, extras, layouts, optimal, reads:", h, r, tried, found, limit)


def check_bounds():
    pairs = 0
    for h in range(1, 65):
        m = (1 << h) - 1
        for t in range(h):
            r = 1 << t
            limit = optimum(h, t)
            assert limit >= h and bound(h, r, limit) == m
            assert bound(h, r - 1, limit) < m
            assert bound(h, r, limit - 1) < m
            pairs += 1
    print("Bound checks for (h, t) pairs:", pairs)


def report(h, t):
    r = 1 << t
    print(r, 16 * ((1 << h) - 1 + r), h, optimum(h, t))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=int, nargs=2, metavar=("LEVELS", "LOG2_EXTRAS"))
    args = parser.parse_args()
    if args.plan is not None:
        h, t = args.plan
        if not 0 <= t < h <= 64:
            parser.error("require 0 <= LOG2_EXTRAS < LEVELS <= 64")
        print("extra slots, payload bytes, normal reads, worst reads")
        report(h, t)
        return
    for h in (1, 2, 3):
        for t in range(min(2, h)):
            small(h, t)
    check_bounds()
    print("Required-word loss cases at h=10:", check_repair(10))
    print("extra slots, payload bytes, normal reads, worst reads")
    for t in range(10):
        report(10, t)


if __name__ == "__main__":
    main()
