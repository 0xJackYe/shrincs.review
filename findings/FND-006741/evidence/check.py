"""Two inputs, k distinct signers per input. Run with standard Python 3."""
from itertools import combinations, combinations_with_replacement


def formula(rows, k, first):
    # The least available cost for each signer after the first requests.
    price = sorted(b if i in first else a for i, (a, b) in enumerate(rows))[:k]
    outside = sorted(b for i, (a, b) in enumerate(rows) if i not in first)
    total = sum(rows[i][0] for i in first) + sum(price)
    best = [total]
    for expensive, extra in zip(reversed(price), outside):
        total -= max(0, expensive - extra)
        best.append(total)
    return best


def check(rows, k):
    n = len(rows)
    choices = [frozenset(c) for c in combinations(range(n), k)]
    first_cost = {s: sum(rows[i][0] for i in s) for s in choices}
    cheapest = min(first_cost.values())
    # Independent reference. Try every ordered pair of signer subsets.
    plan = {}
    for s in choices:
        plan[s] = first_cost[s] + min(
            sum(rows[i][1 if i in s else 0] for i in t) for t in choices)
    tie_rule = frozenset(sorted(range(n), key=rows.__getitem__)[:k])
    assert plan[tie_rule] == min(plan[s] for s in choices if first_cost[s] == cheapest)
    count = 0
    for first in choices:
        if first_cost[first] != cheapest:
            continue
        count += 1
        exact = [min(plan[s] for s in choices if len(s - first) <= d)
                 for d in range(min(k, n-k) + 1)]
        assert formula(rows, k, first) == exact
        assert exact[-1] == sum(sorted(x for row in rows for x in row)[:2*k])
        h = min(n-k, k//2)
        assert exact[h] == exact[-1]
        assert exact[0] - exact[-1] <= 5229 * h
        if first == tie_rule:
            assert exact[0] - exact[-1] <= 5213 * h
    return len(choices)**2, count


# Every multiset of nondecreasing pairs over three sizes, every threshold,
# every way to settle first-input ties, every allowed number of changes.
types = list(combinations_with_replacement([548, 564, 5777], 2))
cases = pairs = starts = 0
for n in range(1, 7):
    for rows in combinations_with_replacement(types, n):
        for k in range(1, n+1):
            p, s = check(rows, k)
            pairs += p
            starts += s
            cases += 1
print("cases", cases, "ordered plans", pairs, "cheapest starts", starts)

# Realizable extremal rows. Ties use the displayed order for the first k.
last = (548, 5777)
spent = (5777, 5777)
for n in range(1, 31):
    for k in range(1, n+1):
        h = min(n-k, k//2)
        for size in (548, 564):
            rows = [last]*k + [(size, size)]*h + [spent]*(n-k-h)
            costs = formula(rows, k, set(range(k)))
            assert costs[0] - costs[-1] == (5777-size)*h
            assert costs[-1] == sum(sorted(x for row in rows for x in row)[:2*k])

assert formula([last, last, (564, 564)], 2, {0, 1}) == [7437, 2224]
example = [last]*4 + [(564, 564), (596, 596)]
assert formula(example, 4, set(range(4))) == [14906, 9693, 4512]
print("four of six", formula(example, 4, set(range(4))))
