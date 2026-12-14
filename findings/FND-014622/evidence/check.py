"""Exact schedule checks for FND-014622. Python 3.10+, assertions enabled."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations


def schedules(prefix=()):
    """Fill fixed-end rows. A column must contain precisely its five labels."""
    r = len(prefix)
    if r == 5:
        yield prefix
        return
    inside = [(r + j) % 6 for j in range(1, 5)]
    for middle in permutations(inside):
        row = (r,) + middle + ((r - 1) % 6,)
        if all(v != (p - 1) % 6 and all(old[p] != v for old in prefix)
               for p, v in enumerate(row)):
            yield from schedules(prefix + (row,))


def label(rows):
    return " ".join("".join(map(str, row)) for row in rows)


def pairs(rows):
    return len({(a, b) for row in rows for a, b in zip(row, row[1:])})


def matrix(rows):
    """Subtract position zero in each round, then the first retained round.

    The columns are previous effects H1..H5 followed by direct D1..D5.
    All arithmetic until inversion is integral.
    """
    def within(row, p):
        prev = [int(row[p - 1] == j) for j in range(1, 6)]
        direct = [(row[p] == j) - (row[0] == j) for j in range(1, 6)]
        return prev + direct

    return [[x - y for x, y in zip(within(row, p), within(rows[0], p))]
            for row in rows[1:] for p in range(1, 6)]


def reduce_matrix(a):
    """Return pivot columns and the accumulated row operations."""
    n = len(a)
    m = [list(map(Fraction, row)) + [Fraction(j == i) for j in range(n)]
         for i, row in enumerate(a)]
    pivots = []
    for c in range(10):
        p = len(pivots)
        q = next((i for i in range(p, n) if m[i][c]), None)
        if q is None:
            continue
        m[p], m[q] = m[q], m[p]
        m[p] = [x / m[p][c] for x in m[p]]
        for i, row in enumerate(m):
            if i != p and row[c]:
                m[i] = [x - row[c] * y for x, y in zip(row, m[p])]
        pivots.append(c)
    return pivots, [row[10:] for row in m]


def expand(v):
    """Undo both subtractions to obtain weights on the 18 original ratios."""
    b, c = v[:5], v[5:]
    a = [-x - y for x, y in zip(b, c)]
    return [x for row in (a, b, c) for x in [-sum(row)] + row]


def check_weights(rows, coeff, a, b):
    """Check the weights directly against the untransformed model."""
    effects = Counter()
    for r, row in enumerate(rows):
        for p, v in enumerate(row):
            x = coeff[6 * r + p]
            effects["round", r] += x
            effects["position", p] += x
            effects["direct", v] += x
            if p:
                effects["previous", row[p - 1]] += x
    effects["direct", a] -= 1
    effects["direct", b] += 1
    assert not any(effects.values())


def worst(rows):
    result = []
    for ids in combinations(range(5), 3):
        triple = [rows[i] for i in ids]
        pivots, inverse = reduce_matrix(matrix(triple))
        if len(pivots) < 10:
            # At least one direct column is dependent, even allowing
            # possible dependencies among the previous-effect columns.
            assert sum(j >= 5 for j in pivots) < 5
            return None
        direct = [[0] * 10] + inverse[5:]
        for a, b in combinations(range(6), 2):
            v = [x - y for x, y in zip(direct[a], direct[b])]
            coeff = expand(v)
            check_weights(triple, coeff, a, b)
            result.append((sum(map(abs, coeff)), ids, a, b, coeff))
    return max(result)


def check_singular_example():
    """Two assignments on the first 22-pair order agree in rounds 1,3,4."""
    shifts = (0, -11, 0, -10, -15)
    pos = (0, 19, 25, -1, 18, 5)
    previous = (0, -18, 6, -24, -15, -3)
    direct = (0, 11, 8, 10, 15, 10)
    for r, line in enumerate("024315 135420 253041 340152 412503".split()):
        row = list(map(int, line))
        diff = [shifts[r] + pos[p] + direct[v] + (previous[row[p - 1]] if p else 0)
                for p, v in enumerate(row)]
        assert any(diff) == (r in (0, 2))


def check_attainment(order, ids, a, b, coeff, score):
    """Two fits at error one, each discarding a different whole round."""
    rows = [list(map(int, row)) for row in order.split()]
    _, inverse = reduce_matrix(matrix([rows[r] for r in ids]))
    # A model prediction equal to the signs of the weights on the triple.
    signs = [int(x > 0) - int(x < 0) for x in coeff]
    effects = [sum(x * y for x, y in zip(expand(row), signs)) for row in inverse]
    prev = [0] + effects[:5]
    direct = [0] + effects[5:]
    assert direct[a] - direct[b] == score

    def offset(r, p):
        v = rows[r]
        return direct[v[p]] + (prev[v[p - 1]] if p else 0)

    shifts = {r: signs[6 * i] - offset(r, 0) for i, r in enumerate(ids)}
    pos = [signs[p] - shifts[ids[0]] - offset(ids[0], p) for p in range(6)]
    fit = [[shifts.get(r, 0) + pos[p] + offset(r, p) for p in range(6)]
           for r in range(5)]
    assert [x for r in ids for x in fit[r]] == signs
    left, right = sorted(set(range(5)) - set(ids))
    # Center at zero. Adding a common positive constant is immaterial.
    data = [[0] * 6 for _ in rows]
    data[left] = fit[left]
    data[right] = [-x for x in fit[right]]
    for sign, omit in [(1, right), (-1, left)]:
        assert all(abs(data[r][p] - sign * fit[r][p]) <= 1
                   for r in range(5) if r != omit for p in range(6))
    assert 2 * (direct[a] - direct[b]) == Fraction(764, 7)


def main():
    check_singular_example()
    count = exact = 0
    finite = []
    max_pairs = []
    for rows in schedules():
        count += 1
        pivots, _ = reduce_matrix(matrix(rows))
        exact += sum(j >= 5 for j in pivots) == 5
        score = worst(rows)
        if score is not None:
            finite.append((score[0], label(rows), pairs(rows), score[1:]))
        if pairs(rows) == 22:
            max_pairs.append((label(rows), score and score[0]))
    assert (count, exact, len(finite)) == (168, 164, 14)
    assert len(max_pairs) == 2 and [s for _, s in max_pairs] == [None, 230]
    finite.sort()
    top, order, coverage, (ids, a, b, coeff) = finite[0]
    assert top == Fraction(382, 7) and finite[1][0] == Fraction(119, 2)
    assert order == "023145 132450 254301 340512 415023" and coverage == 21
    assert (ids, a, b) == ((0, 2, 4), 0, 3)
    check_attainment(order, ids, a, b, coeff, top)
    assert all((7 * x).denominator == 1 for x in coeff)
    print("Schedules, exact on all five, exact with one bad round:", count, exact, len(finite))
    print("22 pairs:", [(name, str(s)) for name, s in max_pairs])
    print("Best:", order, "triple", ids, "contrast", (a, b))
    print("Weights multiplied by seven:", [int(7 * x) for x in coeff])
    print("All finite factors:", [str(item[0]) for item in finite])


if __name__ == "__main__":
    main()
