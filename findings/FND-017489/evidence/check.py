"""Exact finite checks for the returned-value experiment with no other queries.

All probabilities are fractions. The first check enumerates raw tables and
transcripts. A second considers all adaptive decisions for the five-call
example. The final comparison uses occupancy counts for many small caps.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import prod


def records(policy, redraw):
    # Two used labels, two first coordinates, and binary values.
    # Unused labels can be marginalized out of the fixed table.
    law = Counter()
    for tape in product(range(2), repeat=5 if redraw else 4):
        for xs in product(range(2), repeat=5):
            seen = [set(), set()]
            history = []
            for j, x in enumerate(xs):
                if j < 4:
                    d = j // 2
                elif policy == "adapt":
                    d = int(len(seen[1]) > len(seen[0]))
                else:
                    d = policy
                y = tape[j] if redraw else tape[2*d+x]
                seen[d].add(x)
                history.append((d, x, y))
            law[tuple(history)] += 1
    total = sum(law.values())
    return {h: F(n, total) for h, n in law.items()}


def distance(left, right):
    return sum(abs(left.get(h, 0) - right.get(h, 0))
               for h in left.keys() | right.keys()) / 2


def full_history(hist, m0, m1):
    # Masses in units of 1/4^5. At each common history, choose the
    # next label that minimizes the sum of terminal common masses.
    if len(hist) == 5:
        return min(m0, m1)
    previous = {(label, x): y for label, x, y in hist}
    options = []
    for d in (0, 1):
        if sum(label == d for label, _, _ in hist) == 3:
            continue
        overlap = 0
        for x, y in product(range(2), repeat=2):
            if (d, x) in previous and y != previous[d, x]:
                continue  # No common extension after a disagreement.
            first = m0//2 if (d, x) in previous else m0//4
            overlap += full_history(hist + ((d, x, y),), first, m1//4)
        options.append(overlap)
    return min(options)


def occupancy(n, draws):
    # Distribution of the number of distinct first coordinates.
    counts = Counter({0: 1})
    for _ in range(draws):
        next_counts = Counter()
        for seen, mass in counts.items():
            if seen:
                next_counts[seen] += mass*seen
            if seen < n:
                next_counts[seen+1] += mass*(n-seen)
        counts = next_counts
    return [(seen, F(mass, n**draws)) for seen, mass in counts.items()]


def formula(n, d, caps):
    adaptive = F(0)
    fixed = [F(0)]*len(caps)
    for observations in product(*(occupancy(n, t-1) for t in caps)):
        seen = [s for s, _ in observations]
        weight = prod(p for _, p in observations)
        repeats = sum(caps) - len(caps) - sum(seen)
        common = weight / d**repeats
        factors = [1 - F(s*(d-1), n*d) for s in seen]
        all_used = common*prod(factors)
        adaptive += all_used/max(factors)
        for i, f in enumerate(factors):
            fixed[i] += all_used/f
    return 1-adaptive, 1-min(fixed)


def best_by_state(n, d, caps):
    # No prescribed order or split. Each policy leaves one call unused.
    @lru_cache(maxsize=None)
    def value(left, seen):
        if sum(left) == 1:
            return F(1)
        scores = []
        for i, slots in enumerate(left):
            if not slots:
                continue
            fewer = left[:i] + (slots-1,) + left[i+1:]
            s = seen[i]
            score = F(0)
            if s:
                score += F(s, n*d) * value(fewer, seen)
            if s < n:
                fresh = seen[:i] + (s+1,) + seen[i+1:]
                score += F(n-s, n) * value(fewer, fresh)
            scores.append(score)
        return min(scores)

    result = 1-value(caps, (0,)*len(caps))
    value.cache_clear()
    return result


def main():
    for policy in (0, 1, "adapt"):
        observed = distance(records(policy, False), records(policy, True))
        assert observed == F(45 if policy == "adapt" else 43, 64)
        print("policy and distance", policy, observed)
    mass = 4**5
    unrestricted = 1-F(full_history((), mass, mass), mass)
    assert unrestricted == F(45, 64)
    print("optimum by full history", unrestricted)
    total = strict = 0
    for n, d, groups in product(range(1, 5), range(1, 5), range(1, 4)):
        for caps in product(range(1, 5), repeat=groups):
            if sum(caps) <= 1:
                continue
            adaptive, fixed = formula(n, d, caps)
            assert adaptive == best_by_state(n, d, caps)
            assert adaptive >= fixed
            assert (adaptive > fixed) == (
                n > 1 and d > 1 and groups > 1 and min(caps) >= 3
            )
            strict += adaptive > fixed
            total += 1
    print("parameter cases and strict gains", total, strict)


if __name__ == "__main__":
    main()
