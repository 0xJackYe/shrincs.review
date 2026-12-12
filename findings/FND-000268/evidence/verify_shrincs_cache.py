"""Reproduce the two BXMSS-26 fixed-cache thresholds, without project code.

Only SHA-256 compressions are priced. Each 16-byte digest is saved at
key generation and never updated. Mean is uniform across all counters.
See SHRINCS.md and impl/meta/stateful_params.py at the R1 commit
4a01ad55578d83931ffa4b29f6a8931691725a12 of SHRINCS/shrincs-bip.
"""
from functools import lru_cache
from itertools import combinations
from fractions import Fraction

H = 26
S = 1 << 18
N = 1 << H
LEAF = 32 * 16 + 9
EXTRA = 2 + 2 + 2 + 1 + 32 + 240 + 2**16
CAP = 10**9 // 5


def path(n, depth):
    """Sibling forest has n-1 leaves and depth roots."""
    return (LEAF + 1) * (n - 1) - depth


def partition_cost(block, slots, height):
    # Full computation in the target block, merges only above the block.
    return (LEAF + 1) * (block - 1) + slots - 1 - height


def small_test(h):
    """Try arbitrary and nested placements on a small complete tree."""
    n = 2**h
    s = n // 4
    nodes = range(2, 2*n)  # heap numbering, root = 1
    for m in range(5):
        for C in combinations(nodes, m):
            @lru_cache(None)
            def build(i):
                if i in C:
                    return (0, 0)
                if i >= n:
                    return (LEAF, 1)
                a, b = build(2*i), build(2*i+1)
                return (a[0]+b[0]+1, a[1]+b[1])

            costs, sizes, count = [], [], 0
            for x in range(n, 2*n):
                work, b = 0, None
                for level in range(h):
                    v = x >> level
                    if b is None and v in C:
                        b = 1 << level
                    c, leaves = build(v ^ 1)
                    work += c
                    count += leaves
                sizes.append(n if b is None else b)
                costs.append(work)
            assert count == sum(b-1 for b in sizes)
            assert count >= n*(3*s-1)-2*m*s*s
            if m < 4:
                assert max(costs) >= path(2*s, h-1)
            if C in [(2,3), (2,6,7), (3,4,5), (4,5,6,7)]:
                assert costs == [partition_cost(b,m,h) for b in sizes]


def check_partition(split):
    """Sum over actual sibling subtrees, grouping equivalent targets.

    A heap-indexed node at depth seven has index 128 to 255. Split
    the first 'split' such nodes. For a given target block, all its
    leaves have identical cost by symmetry. Visit one path per block.
    """
    roots = set(range(128+split,256)) | set(range(256,256+2*split))

    @lru_cache(None)
    def fresh(h):
        return LEAF if h==0 else 2*fresh(h-1)+1

    @lru_cache(None)
    def sibling(i):
        if i in roots:
            return 0
        if i.bit_length()-1 >= 8:
            return fresh(H-(i.bit_length()-1))
        return 1+sibling(2*i)+sibling(2*i+1)

    total, maximum, over = 0, 0, 0
    for i in roots:
        h = H-(i.bit_length()-1)
        v = i << h
        work = 0
        for _ in range(H):
            work += sibling(v^1)
            v >>= 1
        assert work == partition_cost(2**h, len(roots), H)
        total += work*2**h
        maximum = max(maximum,work)
        if work > CAP:
            over += 2**h
    return Fraction(total,N),maximum,Fraction(over,N)


def full_check():
    assert N == 256*S and LEAF == 521 and EXTRA == 65815
    # Any fixed set, including nested caches. Bound each stored node's
    # contribution by maximizing (3S-b)q over 0 <= q <= b, dyadic b.
    assert max(max(0, 3*S-(1<<j))*(1<<j) for j in range(H+1)) == 2*S*S
    mean_lower = LEAF * (3*S-1-Fraction(2*S*S*196, N))
    # Split 69 of 128 depth-7 subtrees into two equal children.
    blocks = [2*S]*59 + [S]*138
    assert sum(blocks) == N and len(blocks) == 197
    mean_path = Fraction(sum(b*partition_cost(b,len(blocks),H) for b in blocks),N)
    worst_lower = path(2*S, 19)
    worst_path = partition_cost(S,256,H)
    assert mean_lower == 200596983 and mean_path == 199913120
    assert worst_lower == 273677795 and worst_path == 136838875
    assert mean_path+EXTRA <= CAP < mean_lower
    assert worst_path+EXTRA <= CAP < worst_lower
    assert partition_cost(2*S,197,H) > CAP
    assert check_partition(69) == (mean_path,273677984,Fraction(59,128))
    assert check_partition(128) == (worst_path,worst_path,0)
    print("Uncached path:", path(N,H), "compressions")
    print("Average: 196 slots lower bound",mean_lower,"| 197 slots upper bound",mean_path+EXTRA)
    print("Worst:   255 slots lower bound",worst_lower,"| 256 slots upper bound",worst_path+EXTRA)
    print("Min fixed payload in bytes (average, worst):",16*197,16*256)
    print("All leaves cached: bytes",16*N,"| path",N-1-H)
    print("All non-root nodes: bytes",16*(2*N-2),"| path",0)
    for d in (26,27):
        print("Hypothetical 115M leaves, depth",d,"| uncached path",path(115000000,d),
              "| leaf cache only",115000000-1-d)


if __name__ == "__main__":
    for height in (2,3,4):
        small_test(height)
    print("All placements of 0 to 4 digests checked at heights 2, 3 and 4.")
    full_check()
