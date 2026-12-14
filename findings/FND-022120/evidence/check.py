"""Block budgets for independent repeated subset sampling.

All probabilities used in decisions are fractions or integer enclosures.
Only the standard library is used. No input files are needed.
"""
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb


def acceptance(t, k, upper):
    # Expand the leftmost t - 2**h leaves of a perfect tree of height h.
    @lru_cache(None)
    def tree(h, expanded):
        if h == 0 and not expanded:
            return ({0: 1}, {0: 1})
        if h == 0:
            left = right = tree(0, 0)
        else:
            half = 1 << (h-1)
            left = tree(h-1, min(expanded, half))
            right = tree(h-1, max(0, expanded-half))
        rows = [{} for _ in range(1+min(k, (1 << h)+expanded))]
        for i, a in enumerate(left):
            for j, b in enumerate(right):
                if i+j > k:
                    break
                layer = rows[i+j]
                extra = int(bool(i) != bool(j))
                for x, cx in a.items():
                    for y, cy in b.items():
                        need = x+y+extra
                        layer[need] = layer.get(need, 0)+cx*cy
        for amount, row in enumerate(rows):
            assert sum(row.values()) == comb((1 << h)+expanded, amount)
        return rows

    h = t.bit_length()-1
    counts = tree(h, t-(1 << h))[k]
    good = sum(v for j, v in counts.items() if j <= upper)
    return F(good, comb(t, k))


def unfinished(t, k, b, per_block):
    # Row i, column j counts unfinished transitions, divided by
    # the number of equally probable sequences of per_block candidate words.
    states = []
    symbols = 1 << b
    for i in range(k):
        counts = [int(j == i) for j in range(k)]
        for _ in range(per_block):
            out = [0]*k
            for j, count in enumerate(counts):
                out[j] += count*(symbols-t+j)
                if j+1 < k:
                    out[j+1] += count*(t-j)
            counts = out
        states.append([F(x, symbols**per_block) for x in counts])
    return states


def total_chain(q, p):
    # Last state records success.
    k = len(q)
    result = []
    for a in q:
        finish = 1-sum(a)
        row = list(a)
        row[0] += finish*(1-p)
        result.append(row+[finish*p])
    return result + [[F(0)]*k + [F(1)]]


def hazards(q, p, target):
    k = len(q)
    state = [F(1)] + [F(0)]*(k-1)
    rates = []
    current = F(1)
    while True:
        state = [sum(v*c for v,c in zip(state, col)) for col in zip(*q)]
        old, current = current, sum(state)
        rates.append(1-current/old)
        pr = p*(1-current)/(p+(1-p)*current)
        if pr >= target:
            return rates, pr


def joint_chain(rates, p):
    h = len(rates)
    matrix = [[F(0)]*(h+1) for _ in range(h+1)]
    for j, finish in enumerate(rates):
        matrix[j][0] = finish*(1-p)
        matrix[j][-1] = finish*p
        if j+1 < h:
            matrix[j][j+1] = 1-finish
    matrix[h][h] = F(1)
    return matrix


def threshold(matrix, target, bits=160):
    # Square with outward rounding and search for the last failing integer.
    scale = 1 << bits

    def multiply(a, b, up):
        bias = scale-1 if up else 0
        cols = list(zip(*b))
        return [[(sum(x*y for x,y in zip(row,col))+bias)//scale
                 for col in cols] for row in a]

    def side(x, up):
        return (x.numerator*scale+(x.denominator-1 if up else 0))//x.denominator

    def advance(x, y):
        return tuple(multiply(x[j], y[j], j) for j in range(2))

    def succeeds(state):
        lo, hi = interval(state)
        if lo >= target:
            return True
        if hi < target:
            return False
        raise ArithmeticError("Increase precision")

    def interval(state):
        return tuple(F(t[0][-1], scale) for t in state)

    assert all(all(x >= 0 for x in row) and sum(row) <= 1 for row in matrix)
    powers = [tuple([[side(x, up) for x in row] for row in matrix] for up in range(2))]
    while not succeeds(powers[-1]):
        powers.append(advance(powers[-1], powers[-1]))
    pos = 0
    v = ([[scale]+[0]*(len(matrix)-1)],)*2
    for j in reversed(range(len(powers))):
        trial = advance(v, powers[j])
        if not succeeds(trial):
            v = trial
            pos += 1 << j
    after = advance(v, powers[0])
    assert not succeeds(v) and succeeds(after)
    return pos+1, interval(v), interval(after)


def trial_mass(t, k, b, c, h):
    # Expose c*j candidates in a single trial. Count sequences with exactly
    # i different in-range symbols, by excluding omissions in a fixed set.
    excess = (1 << b)-t
    def tail(j):
        n = c*j
        count = sum(comb(t,i)*sum((-1)**(i-a)*comb(i,a)*(excess+a)**n
                    for a in range(i+1)) for i in range(k))
        return F(count, (1 << b)**n)

    return [tail(i)-tail(i+1) for i in range(h)]


def all_fit(mass, p):
    q = sum(mass)
    return p*q/(1-(1-p)*q)


def renewal(mass, p, budget):
    # Condition on the number of blocks consumed by the first trial.
    h = len(mass)
    if budget < 0:
        return F(0), F(0)
    values = [F(0)]
    for i in range(1, h):
        v = sum(mass[j-1]*(p + (1-p)*values[i-j]) for j in range(1,i+1))
        values.append(v)
    if budget < h:
        return values[budget], values[budget]
    # For the remaining steps only a constant and the previous h results
    # are needed, so propagate the affine recurrence by squaring.
    mat = [[(1-p)*x for x in mass] + [p*sum(mass)]]
    mat += [[F(j == i-1) for j in range(h+1)] for i in range(1,h)]
    mat += [[F(0)]*h+[F(1)]]

    def multiply(a,b):
        cols = list(zip(*b))
        return [[sum(x*y for x,y in zip(row,col)) for col in cols] for row in a]

    def endpoint(mode):
        with localcontext() as ctx:
            ctx.prec = 50
            ctx.rounding = mode
            def convert(x):
                return Decimal(x.numerator)/Decimal(x.denominator)
            v = [[convert(x)] for x in reversed(values)]+[[Decimal(1)]]
            a = [[convert(x) for x in row] for row in mat]
            power = budget-h+1
            while power:
                if power & 1:
                    v = multiply(a,v)
                a = multiply(a,a)
                power //= 2
            return F(v[0][0])

    return endpoint(ROUND_FLOOR), endpoint(ROUND_CEILING)


def profile(t, k, cap):
    b = (t-1).bit_length()
    c = 256//b
    goal = F(99,100)
    p = acceptance(t,k,cap)
    q = unfinished(t,k,b,c)
    rates, peak_prob = hazards(q,p,goal)
    h = len(rates)
    limit, below, at = threshold(total_chain(q,p), goal)
    joint, before, after = threshold(joint_chain(rates,p), goal)
    assert max(at[1]-at[0], below[1]-below[0], before[1]-before[0],
               after[1]-after[0]) < F(1, 10**25)
    print("leaves", t, "passing sets", p*comb(t,k), "mean trials", float(1/p), "peak", h)
    mass = trial_mass(t,k,b,c,h)
    assert all_fit(mass[:-1],p)<goal<=all_fit(mass,p)==peak_prob
    print("peak coverage", float(all_fit(mass[:-1],p)), float(peak_prob))
    print("total", limit, float(below[1]), float(at[0]))
    print("joint", joint, float(before[1]), float(after[0]))
    assert joint > limit
    short = renewal(mass,p,limit)
    print("coverage with both marginal limits", float(short[0]), float(short[1]))
    assert short[1] < goal
    for amount, interval in [(joint-1,before), (joint,after)]:
        low,high = renewal(mass,p,amount)
        assert max(low,interval[0]) <= min(high,interval[1])
        assert (high < goal if amount < joint else low >= goal)

    # Larger single-trial caps can only increase joint coverage.
    # Once the unrestricted minimum is reached, no larger cap improves it.
    pairs = [(h, joint)]
    while pairs[-1][1] > limit:
        h += 1
        mass = trial_mass(t,k,b,c,h)
        leftover = F(1)
        rates = []
        for x in mass:
            rates.append(x/leftover)
            leftover -= x
        n, pre, final = threshold(joint_chain(rates,p),goal)
        assert limit <= n < pairs[-1][1]
        assert renewal(mass,p,n-1)[1] < goal <= renewal(mass,p,n)[0]
        pairs.append((h,n))
    print("minimum pairs",pairs)
    assert pairs == ([(5,17463692), (6,17439866), (7,17439846)]
                     if t == 9245141 else [(2,372647), (3,372019)])

    # Ignoring histories with a trial exceeding 12 blocks gives a lower
    # bound. The exact probability of any such history bounds the error.
    longer = trial_mass(t,k,b,c,12)
    loss = 1-all_fit(longer,p)
    print("truncation error bound (rounded for display)", float(loss))
    assert loss < F(3, 10**27)
    assert renewal(longer,p,limit-1)[1] + loss < goal
    assert renewal(longer,p,limit)[0] >= goal


def tiny():
    # With four leaves, accept only siblings. Each word fills one toy block.
    assert acceptance(4,2,1) == F(1,3)
    both = total = 0
    for tape in product(range(4), repeat=4):
        start = None
        count = peak = 0
        for word in tape:
            count += 1
            if start is None:
                start = word
            elif start != word:
                peak = max(peak,count)
                if start//2 == word//2:
                    total += 1
                    both += int(peak <= 2)
                    break
                start, count = None, 0
    assert F(both,256) == F(3,8)
    assert F(total,256) == F(29,64)
    mass = trial_mass(4,2,2,1,2)
    assert all_fit(mass,F(1,3)) == F(1,2)
    low, high = renewal(mass,F(1,3),4)
    assert low <= F(3,8) <= high
    print("toy, completing and passing both limits", total, both, "of 256")


if __name__ == "__main__":
    tiny()
    profile(9245141,6,91)
    profile(109571,11,111)
