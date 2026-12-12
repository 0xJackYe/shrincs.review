"""Integer check of the stand-alone classical FXMSS allowance in Section 6.8.

Source: Mikhail Kudinov, SHRINCS security analysis, 18 Nov 2026 draft.
https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf
Only arithmetic on the published upper bounds. No cryptographic routines.
"""
from fractions import Fraction

K = 287_743  # Table 4, also Section 6.8
DEN = 2**128
WEIGHTS = (4, 18, 4, 4, 4, 2)


def budgets(leaves, grind, keygen):
    """Theorem 4.2 in the order of collection budget subscripts 0 to 5."""
    internal = leaves - 1
    chains = 32 * leaves
    b = 16 * chains + leaves + internal
    extra = grind + keygen
    challenge = (leaves, chains, 16 * chains, internal, leaves, leaves + internal)
    collection = (b + keygen, b + extra, leaves + internal + extra,
                  16 * chains + leaves + extra, 16 * chains + internal + extra,
                  16 * chains + extra)
    return challenge, collection


def classical_rows(c, first, verification):
    """Sum seven affine collection terms, scaled by 2^128, from Table 6.

    'first' excludes verification in the public-parameter summands.
    The other work is held fixed when differencing two sets of ceilings.
    """
    both = first + verification
    def tcr(q):
        return 2 * (both + q) + 1 + 2 * (first + q)
    def pre(q):
        return 2 * (both + q + 1)
    def ud(q):
        return both + q
    def excl(q):
        return both + q + 1 + first + q
    return (tcr(c[0]) + 16*ud(c[1]) + pre(c[1]) + tcr(c[2]) +
            tcr(c[3]) + tcr(c[4]) + excl(c[5]))


def check(leaves, grind, keygen):
    p, c = budgets(leaves, grind, keygen)
    assert max(c) == c[1]
    assert all(p[i] + c[i] == c[1] for i in range(2, 6))
    common = 36 * c[1]
    separate = sum(w * x for w, x in zip(WEIGHTS, c))
    assert separate == 16_444*leaves - 30 + 32*grind + 36*keygen
    assert common - separate == 4*grind + 2_060*leaves - 6
    for first, verification in [(0, 0), (0, 497), (1 << 64, 242), (131, 43)]:
        initial = classical_rows((0,)*6, first, verification)
        assert initial == 36*first + 27*verification + 7
        assert classical_rows(c, first, verification) - initial == separate
        assert classical_rows((c[1],)*6, first, verification) - initial == common
    assert 0 < separate < common
    return common, separate


def main():
    assert classical_rows((0,)*6, 0, 497) == 13_426
    capacities = list(range(2, 257)) + [2**depth for depth in range(1, 65)]
    assert len(capacities) == 319
    for leaves in capacities:
        for keygen in K, 2**19:
            # Algebraic endpoint tests and the paper's counter cap.
            for g in 0, 128 * leaves, 65536 * leaves:
                check(leaves, g, keygen)
        old, new = check(leaves, 65536 * leaves, K)
        assert new == 2_113_596 * leaves - 30 + 36*K
        assert old - new == 264_204 * leaves - 6
        assert old < DEN
    print("Verified all 319 prescribed depth and shape combinations.")
    print("L | common numerator | separate numerator | decrease in the added term")
    for leaves in 2, 17, 256, 2**20:
        old, new = check(leaves, 65_536 * leaves, K)
        fraction = Fraction(old-new, old)
        print(leaves, old, new, f"{float(fraction):.6%}", sep=" | ")


if __name__ == "__main__":
    main()
