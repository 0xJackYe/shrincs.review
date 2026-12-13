"""Rational upper bounds for the paper argument. Python 3.8+, no external modules."""
from fractions import Fraction as F
from math import isqrt

N, p = 2**128, 2**40

# E[G^10] <= sum S(10,j) (1/32)^j. Gamma <= E[G^10] / 8192^10.
s = [1]+[0]*10
for n in range(10):
    s = [0]+[s[j-1]+j*s[j] for j in range(1,11)]
assert sum(F(s[j],32**j) for j in range(11)) < 1
gamma = F(1,2**130)

def sqrt_up(n):
    u = isqrt(n)
    return u if u*u == n else u+1

def itsr(q, pre):
    # sqrt(Gamma) <= 2^-65 and sqrt(2 p pre / N) <= sqrt_up(2 p pre)/2^64
    return F((2*q+1+2*sqrt_up(2*p*pre))**2,4*N)

def rest(x):
    return F(36*x,2**64)+F(364*x*x+1996048*x+2736406384,N)

def stateless(x):
    return rest(x)+itsr(x+1,x+1)

def full(x):
    # Keep two redundant units of 32/N in the constant from (11).
    rest_full = F(54*x,2**64)+F(576*x*x+2207072*x+2788919617,N)
    shared = F(sqrt_up(2*x),2**64)
    inner = F(4*(x+1),N)+F(16*(x+2)**2,N**2)
    return rest_full + itsr(x+1,x+1) + shared + inner + F(10,N**2)

assert (stateless(0)*2**87)**100 < 2
assert (rest(0)+itsr(1,0))**100 * 2**9665 < 1
# Exponent of the first integer where this monotone certificate reaches one.
lo, hi = 0, 2**59
while hi-lo>1:
    m = (lo+hi)//2
    if stateless(m)<1:
        lo=m
    else:
        hi=m
assert stateless(lo)<1<=stateless(hi)
assert 2**5853 < lo**100 < hi**100 < 2**5854
assert rest(hi) < 1 and rest(417066394562522831) >= 1
assert 417066394562522831**100 < 2**5854
print("First integer reaching one for the rounded stateless bound:",hi)
f = full(2**58)
print("Full scheme at 2^58 queries:",f)
print("Enclosure in millionths:",int(f*10**6),int(f*10**6)+1)
assert F(984620,10**6)<f<F(984621,10**6)
