"""BXMSS model regression, Python 3.10+, standard library only.
Exact expectation uses the same geometric model as the source.
"""
from fractions import Fraction
from math import comb, log2

SPACE = 1 << 128

def count_by_convolution():
    # Count 32 digits in [0,15] summing to 240, truncating higher terms.
    coeff = [1]+[0]*240
    for _ in range(32):
        coeff = [sum(coeff[max(0,i-15):i+1]) for i in range(241)]
    return coeff[240]

def count_by_inclusion():
    return sum((-1)**j * comb(32,j) * comb(271-16*j,31) for j in range(16))

def as_published(depth, valid):
    # Preserve the source's evaluation order, including the final two subtractions.
    failure = (SPACE-valid)/SPACE
    attempts = 1/(1-2**log2(failure))
    n = 1 << depth
    return round(2+2+2+1+attempts+240+32+(n-1)*521+n-1-depth)

def corrected(depth, valid):
    n = 1 << depth
    fixed = 7+240+32+(n-1)*521+(n-1-depth)
    return round(Fraction(fixed*valid+SPACE,valid))

def independent(depth, valid):
    # Each sibling subtree of height h contains 2**h leaves and 2**h-1 parents.
    tree = sum(521*(1 << h)+(1 << h)-1 for h in range(depth))
    integer, remainder = divmod(SPACE,valid)
    assert 2*remainder != valid
    return tree + 279 + integer + int(2*remainder > valid)

def check():
    valid = count_by_convolution()
    assert valid == count_by_inclusion()
    wrong, reversed_order = [], []
    for d in range(1,65):
        keygen = 522*(1 << d)-1
        estimate = as_published(d,valid)
        expected = independent(d,valid)
        assert corrected(d,valid) == expected == keygen-(176+d)
        if estimate != expected:
            wrong.append(d)
        if estimate > keygen:
            reversed_order.append(d)
        if d in (8,42,52,64):
            print(d,estimate,expected,keygen)
    assert wrong == [42,44,45,46]+list(range(48,65))
    assert reversed_order == [52]+list(range(54,65))
    print('valid',valid,'errors',len(wrong),'reversals',len(reversed_order))

if __name__ == '__main__':
    check()
