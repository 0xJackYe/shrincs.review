"""Independent finite checks for levels.py. These do not replace the depth proof."""
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels import Result, candidates, exact, frontier, minimum, worst
from fixture import fixtures


def plans(d):
    return [tuple(j+1 for j in range(d) if m & (1 << j)) for m in range(1 << d)]


def raw(d, rows, selected_mask):
    """Full binary subtree walk using a bit per selected leaf. No prefix counts."""
    def visit(level, bits):
        if not bits and level in rows:
            return (0, 1)
        if level == d:
            return (1, 0)
        half = 1 << (d - level - 1)
        a, b = visit(level+1, bits & ((1 << half)-1))
        c, e = visit(level+1, bits >> half)
        return a+c, b+e

    return visit(0, selected_mask)


def all_trees(upper=4):
    n = 0
    for d in range(upper+1):
        leaves = 1 << d
        subsets = [tuple(i for i in range(leaves) if x & (1 << i)) for x in range(1 << leaves)]
        for rows in plans(d):
            by_size = [(0, 0)] * (leaves+1)
            for bits in range(1, len(subsets)):
                p, h = raw(d, rows, bits)
                r = exact(d, rows, subsets[bits])
                assert (r.packets, r.digests) == (p, h)
                i = len(subsets[bits])
                a, b = by_size[i]
                by_size[i] = max(a, 4+33*p+32*h), max(b, 2*p+h-1)
                n += 1
            for i in range(1, leaves+1):
                v = worst(d, rows, i)
                assert (v.read_bytes, v.hash_calls) == by_size[i]
    return n


def all_pairs(low=5, high=6):
    n = 0
    for d in range(low, high+1):
        for rows in plans(d):
            r = worst(d, rows, 2)
            for x, y in combinations(range(1 << d), 2):
                u, v = raw(d, rows, (1 << x) + (1 << y))
                g = exact(d, rows, (y, x))
                assert (g.packets, g.digests) == (u, v)
                assert g.read_bytes <= r.read_bytes and g.hash_calls <= r.hash_calls
                n += 1
    return n


def all_caps(high=8):
    n = 0
    for d in range(high+1):
        possible = plans(d)
        for cnt in range(1, (1 << d)+1):
            best = set()
            for m, rows in enumerate(possible):
                b = worst(d, rows, cnt)
                assert b.cache_bytes == 64*m
                pair = (b.read_bytes, b.hash_calls)
                # Add this plan to every cheaper one, without using the shortlist.
                if all(x > pair[0] or y > pair[1] for x, y in best):
                    best = {(x, y) for x, y in best if x < pair[0] or y < pair[1]}
                    best.add(pair)
                got = {(v.read_bytes, v.hash_calls) for v in frontier(d, 64*m+63, cnt)}
                assert got == best
                n += 1
    return n


def every_row(high=10):
    n = 0
    for d in range(high+1):
        possible = plans(d)
        for i in range(len(possible)):
            cover = list(candidates(d, 64*i))
            assert len(cover) <= d+1 and len(set(cover)) == len(cover)
            cover_bits = [sum(1 << (v-1) for v in p) for p in cover]
            assert max(cover_bits) == i and i in cover_bits
            for m in range(i+1):
                assert any((m & j) == m for j in cover_bits)
                n += 1
    return n


def inverses(high=6):
    n = 0
    for d in range(high+1):
        possible = plans(d)
        for cnt in range(1, (1 << d)+1):
            all_costs = [worst(d, p, cnt) for p in possible]
            for k, r in enumerate(all_costs):
                v = all_costs[-k-1]
                for a, b in ((r.read_bytes, r.hash_calls), (r.read_bytes-1, v.hash_calls),
                             (v.read_bytes, r.hash_calls-1)):
                    expected = next((x for x in all_costs if x.read_bytes <= a
                                     and x.hash_calls <= b), None)
                    assert minimum(d, cnt, a, b) == expected
                    n += 1
    return n


def depth_27():
    small = minimum(27, 2, 65536)
    assert small == Result((3, 10, 18), 8421632, 1024, 770, 58436, 2817)
    assert next(frontier(27, small.cache_bytes-1)) == Result((2, 10, 18),
        8421504, 1024, 1022, 66500, 3069)
    assert minimum(27, 2, 65536, dense=True) == Result(tuple(range(1, 19)),
        16777152, 1024, 34, 34884, 2081)
    assert list(frontier(27, 8404992)) == [
        Result(tuple(range(1, 18)), 8388544, 2048, 32, 68612, 4127),
        Result((9, 18), 8404992, 1024, 1532, 82820, 3579)]
    assert minimum(27, 2, 71680, 4096) == Result((3, 9, 18), 8405248,
        1024, 1154, 70724, 3201)
    assert minimum(27, 2, 71680, 4096-28) == minimum(27, 2, 71680, 4096)
    assert minimum(27, 2, 1733) is None
    assert worst(27, (), 1).read_bytes == 4429185028
    assert exact(27, small.rows, [0, 0]) == exact(27, small.rows, [0, 1])
    v = list(fixtures())
    assert len(v) == 74
    assert v[7]["two_values_reusing_siblings"] == 2845
    assert v[37]["two_values_reusing_siblings"] == 3229
    assert max(len(r["read_lengths"]) for r in v[:10]) == 14
    for j in range(10):
        assert len({tuple(r["roots"]) for r in v[j:70:10]}) == 1
    return len(v)


def other_scale():
    # A prior example in GRV-004277. All 2**20 leaf digests must be
    # retained. Halve our cache cost for its 16-byte digests. Producing
    # 20 sibling roots from H digest terminals takes H-20 merges.
    def best(cap):
        plans = (worst(20, p, 1) for p in candidates(20, 2*cap) if 20 in p)
        return min(plans, key=lambda r: r.digests)
    hit = best(17080288)
    assert hit.digests-20 == 65 and best(17080287).digests-20 == 66
    assert hit.cache_bytes//2 == 17080288
    assert sorted(20-j for j in hit.rows) == [0, 6, 9, 12, 13, 14, 15, 16, 17, 18, 19]
    return hit.cache_bytes//2


def invalid_arguments():
    cases = [(minimum,(-1, 1, 20)), (minimum, (2, 0)), (worst, (2, (2, 2), 1)),
             (worst, (1, (2,), 1)), (worst, (2, (0,), 1)), (worst, (2, (2, 1), 1)),
             (exact, (1, (), [])), (exact, (9, (2,), [512])), (worst, (3, (), 9)),
             (minimum, (4, 2, -1)), (minimum, (4, 2, 3, -1)), (exact, (4, (), [True]))]
    for method, arguments in cases:
        try:
            method(*arguments)
        except ValueError:
            continue
        raise AssertionError(arguments)
    return len(cases)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Please enable Python assertions.")
    for c in (invalid_arguments, depth_27, other_scale, every_row, all_caps, inverses, all_pairs, all_trees):
        print(c.__name__, c(), flush=True)
