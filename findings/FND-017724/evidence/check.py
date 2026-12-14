"""Finite probability checks. All comparisons of roots use squared quantities."""
from fractions import Fraction as F
from itertools import product


def costs(r, delta, u):
    # The r active branches have equal weight. The last index denotes no activity.
    joint = separate = published = F(0)
    for j in range(r):
        weights = [delta/r]*r + [1-delta]
        counts = [2**a if a <= j else 0 for a in range(r)] + [0]
        masses = [F(1, 2**j) if a == j else F(1, u) for a in range(r+1)]
        q = sum(p*x for p, x in zip(weights, counts))
        m = sum(p*x for p, x in zip(weights, masses))
        assert q == delta*(2**(j+1)-1)/r
        assert m == delta/(r*2**j) + (1-delta/r)/u
        joint += sum(p*x*y for p, x, y in zip(weights, counts, masses))
        separate += q*m
        published += max(counts)*m
    return joint, separate, published


def small_case():
    # Two calls, two possible table values, four neutral points and two
    # other points. The other two points of a three-bit domain are unused.
    neutral = range(2, 6)
    total = [F(0), F(0)]
    for a, mass in enumerate((F(1, 4), F(1, 4), F(1, 2))):
        draws = [range(2**j) if j == a else neutral for j in range(2)]
        ways = 2**6 * 2**2 * len(draws[0]) * len(draws[1])
        changed_counts = [0, 0]
        for initial in product(range(2), repeat=6):
            for new in product(range(2), repeat=2):
                for points in product(*draws):
                    for mode in (0, 1):
                        current = list(initial)
                        for j in range(2):
                            if j == a:
                                earlier = tuple(current[:2**j])
                            if mode:
                                current[points[j]] = new[j]
                        if a < 2 and earlier[points[a]] != current[points[a]]:
                            changed_counts[mode] += 1
        for mode in (0, 1):
            total[mode] += mass*changed_counts[mode]/ways
    assert total == [0, F(1, 4)]
    print("two-call probability check", total)


def main():
    small_case()
    # The changed value differs for D-1 of the D possible draws.
    for r, delta, u, d in ((1, F(1, 32), 32, 2), (10, F(1), 16384, 16)):
        joint, t, hard = costs(r, delta, u)
        changed = sum(x != y for x, y in product(range(d), repeat=2))
        gap = delta*changed/d**2
        assert gap > 4*t
        if r == 10:
            assert gap**2 > 4*t
        print("r, joint, T, hard, gap, gap squared, 4T",
              r, joint, t, hard, gap, gap**2, 4*t)
    checked = 0
    for r in range(1, 33):
        for e in range(9):
            delta = F(1, 2**e)
            u = r*2**(r-1+e)  # A larger power of two can contain both disjoint sets.
            joint, t, hard = costs(r, delta, u)
            assert delta <= joint <= hard
            assert t < 4*delta**2/r
            for d in (2, 4, 8, 16):
                gap = delta*F(d-1, d)
                assert gap**2 <= 2*r*t
                checked += 1
    print("parameter checks", checked)


if __name__ == "__main__":
    main()
