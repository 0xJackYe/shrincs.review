"""Exact statistical checks for the seven fixed benchmark parameter sets.

The inputs are model dimensions, not measured work or signature bytes.
Only the Python standard library is needed.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product


def baseline(m, d):
    return sum(F(1, m**j) for j in range(1, d+1))


@lru_cache(maxsize=None)
def subtree(m, height, n):
    """Capacity of one branch including its own label and height more layers."""
    if not n:
        return F(0)
    if height == 0:
        assert n == 1
        return F(1)
    c = forest(m, height, n)
    return c / (1+c)


def forest(m, d, n):
    q, r = divmod(n, m)
    c = (m-r)*subtree(m, d-1, q)
    if r:
        c += r*subtree(m, d-1, q+1)
    return c


def layers(m, d, n):
    return sum(F(min(n, m**j), m**(2*j)) for j in range(1, d+1))/baseline(m, d)


def totals(m, d, n):
    return baseline(m, d)*forest(m, d, n)


def half(score, m, d):
    low, high = 0, m**d
    while high-low > 1:
        mid = (low+high)//2
        if 2*score(m, d, mid) >= 1:
            high = mid
        else:
            low = mid
    assert 2*score(m, d, high-1) < 1 <= 2*score(m, d, high)
    return high


def table():
    for h, d in [(45, 5), (40, 5), (42, 6), (40, 5), (40, 4), (44, 4), (42, 3)]:
        m = 1 << (h//d)
        assert m**d == 2**h
        a, b = layers(m, d, 64), totals(m, d, 64)
        assert b < a < F(1, 2) and b == 64*baseline(m, d)/d
        assert layers(m, d, m**d) == totals(m, d, m**d) == 1
        assert half(layers, m, d) == m//2+1
        threshold = (d-1)*m-2*d+4
        assert half(totals, m, d) == threshold
        assert 1-2*totals(m, d, threshold-1) == F(1, m**d)
        assert 2*totals(m, d, threshold) > 1
        print(h, d, m, "saved %", round(100*float(a), 6), round(100*float(b), 6),
              "rows for half", half(layers, m, d), half(totals, m, d),
              "average risk ratio", round(float(1/b-1), 6))


def paths(m, d):
    for p in product(range(m), repeat=d):
        yield frozenset(p[:j] for j in range(1, d+1))


def summed_precision(chosen):
    # Solve G x = 1 by rational row operations. G(i,j) is the overlap count.
    a = [[F(len(x & y)) for y in chosen]+[F(1)] for x in chosen]
    for i, pivot in enumerate(a):
        c = pivot[i]
        assert c > 0
        a[i] = [x/c for x in pivot]
        for j, row in enumerate(a):
            if i != j and row[i]:
                a[j] = [x-row[i]*y for x, y in zip(row, a[i])]
    return sum(row[-1] for row in a)


def enumerated_designs(m, d):
    universe = list(paths(m, d))
    b = baseline(m, d)
    count = 0
    for n in range(1, len(universe)+1):
        best_parts = best_rows = F(0)
        for chosen in combinations(universe, n):
            visited = set().union(*chosen)
            parts = sum(F(1, m**(2*len(p))) for p in visited)/b
            rows = b * summed_precision(chosen)
            assert rows <= parts
            best_parts, best_rows = max(best_parts, parts), max(best_rows, rows)
            count += 1
        assert best_parts == layers(m, d, n)
        assert best_rows == totals(m, d, n)
    print("branching", m, "levels", d, "nonempty designs", count)


def conditional_test():
    # Enumerate all 2^6 sign assignments on two levels with two children.
    # See 00 first and use its bottom sign to choose 01 or 10 second.
    addresses = list(paths(2, 2))
    nodes = sorted(set().union(*addresses))
    grouped = {}
    for tape in product((-1, 1), repeat=len(nodes)):
        labels = dict(zip(nodes, tape))
        target = sum(F(labels[x], 2**len(x)) for x in nodes)
        second = 1 if labels[(0, 0)] == 1 else 2
        observations = tuple((x, labels[x]) for x in sorted(addresses[0] | addresses[second]))
        grouped.setdefault(observations, []).append(target)
    risk = F(0)
    for seen, values in grouped.items():
        prediction = sum(F(v, 2**len(x)) for x, v in seen)
        assert sum(values)/len(values) == prediction
        errors = sum((t-prediction)**2 for t in values)
        assert errors/len(values) == baseline(2, 2)-sum(F(1, 4**len(x)) for x, _ in seen)
        risk += errors/64
    assert risk > baseline(2, 2)*(1-layers(2, 2, 2))
    print("adaptive check", len(grouped), "histories, risk", risk)


if __name__ == "__main__":
    table()
    enumerated_designs(2, 3)
    enumerated_designs(3, 2)
    conditional_test()
