"""Fixed node caches. Exact worst-case FXMSS sibling costs, Python 3.

Run without arguments for a check, or use --csv for the 256-leaf table.
Counts only. No hashing, keys, network, or third-party modules.
"""
import csv
import sys


def prune(candidates):
    # For a fixed allocation, lower cost in BOTH coordinates is always safe.
    best = None
    kept = []
    for root, path in sorted(candidates):
        if best is None or path < best:
            kept.append((root, path))
            best = path
    return kept


def parent(left, right, cap, merge):
    # Entry i lists nondominated pairs with exactly i cached digests.
    # root = cost to supply this entire subtree to an outside target.
    # path = worst sibling cost for a target in this subtree.
    out = [set() for _ in range(min(cap + 1, len(left) + len(right)))]
    for a, left_pairs in enumerate(left):
        for b, right_pairs in enumerate(right):
            k = a + b
            if k > cap:
                break
            for x, u in left_pairs:
                for y, v in right_pairs:
                    path = max(u + y, v + x)
                    out[k].add((x + y + merge, path))
                    # Saving the parent cannot help a target below it.
                    if k < cap:
                        out[k + 1].add((0, path))
    return [prune(pairs) for pairs in out]


def optimum(tree):
    # Extra slots can be left empty.
    best = []
    for pairs in tree:
        value = min(w for _, w in pairs)
        best.append(min(best[-1], value) if best else value)
    return best


def solve(n, leaf, merge):
    assert n >= 2 and n & (n - 1) == 0
    singleton = [[(leaf, 0)], [(0, 0)]]
    balanced = comb = singleton
    for _ in range(n.bit_length() - 1):
        balanced = parent(balanced, balanced, n, merge)
    for _ in range(n - 1):
        comb = parent(comb, singleton, n, merge)
    return optimum(balanced), optimum(comb)


def check(n):
    b, u = solve(n, 1, 0)
    bw, uw = solve(n, 521, 1)
    h = n.bit_length() - 1
    assert b[0] == u[0] == n - 1
    assert bw[0] == 521 * (n - 1) + n - 1 - h
    assert uw[0] == 521 * (n - 1) + n - 2
    for k in range(1, n + 1):
        d = k.bit_length() - 1
        p = 1 << d
        m = n // p
        assert b[k] == m - 1 and u[k] == n - k
        if k < n:
            assert uw[k] == 521 * (n - k)
        if k == p:
            assert bw[k] == 521 * (m - 1) + m - 1 - (h - d) + p - 1 - d
    return b, u, bw, uw


if __name__ == "__main__":
    for height in range(1, 9):
        B, U, BW, UW = check(1 << height)
    assert (B[16], U[16], BW[16], UW[16]) == (15, 240, 7837, 125040)
    assert 2 * BW[2] < BW[0] <= 2 * BW[1]
    assert 2 * UW[129] < 521 * 255 <= UW[0] <= 2 * UW[128]
    if sys.argv[1:] == ["--csv"]:
        w = csv.writer(sys.stdout)
        w.writerow(["digests", "payload_bytes", "B8_leaves", "U255_leaves",
                    "B8_compressions", "U255_compressions"])
        for k in range(257):
            w.writerow([k, 16 * k, B[k], U[k], BW[k], UW[k]])
    else:
        print("Checked 2 through 256 leaves at every power of two")
        print("digests, bytes, B8 leaves, U255 leaves, B8 and U255 compressions")
        for k in (0, 1, 2, 16, 128, 129, 255, 256):
            print(k, 16 * k, B[k], U[k], BW[k], UW[k])
