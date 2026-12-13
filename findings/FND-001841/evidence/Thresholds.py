"""Exact upper certificates. Python >=3.8 using rational arithmetic."""
from fractions import Fraction as F
from math import isqrt

N = 2**128
p = 2**40

# For q >= 2^20, 10 + 2/sqrt(q) <= 10 + 1/512.
def collection(q, stateless):
    assert q >= 2**20
    ud = 16*F(5121,512)*q*q
    tcr = (8 if stateless else 5)*(2*q+1)**2
    pre = 2*(2*q+1)**2
    dspr = 24*q*q if stateless else 0
    return (ud+tcr+pre+dspr)/N

# A rational upper bound on Gamma from Lemma F.1 using the tenth moment.
s=[1]+[0]*10
for _ in range(10):
    s=[0]+[s[j-1]+j*s[j] for j in range(1,11)]
assert sum(F(s[j],32**j) for j in range(11))<1
Gamma=F(1,2**130)

def S(k,q):
    return k*q+k*(k-1)//2+1

def stateless(x):
    prfs=F(8*x*x,N)
    itsr=F(32*S(p,x+1),N)+16*(x+2)**2*Gamma
    return prfs+collection(x+2741,True)+itsr

def full(x,L):
    rtcr=F(32*S(L,x+1),N)+F(16*(x+2)**2,N*N)
    # Round 4 sqrt(S/N) upwards, keeping the shared hop additive.
    hop=F(4*(isqrt(S(L,x)-1)+1),2**64)
    return stateless(x)+collection(x+497,False)+rtcr+hop+F(1,N)+F(10,N*N)

def first(f):
    l,h=2**58,2**61
    assert f(l)<1<=f(h)
    while h-l>1:
        m=(l+h)//2
        if f(m)<1:
            l=m
        else:
            h=m
    return h

for name,f,x in [('stateless',stateless,2**60),
                 ('full depth 20',lambda x:full(x,2**20),isqrt(2**119)+1),
                 ('full UXMSS',lambda x:full(x,2**8),isqrt(2**119)+1)]:
    b=f(x)
    assert b<1
    n=first(f)
    assert f(n-1)<1<=f(n)
    exponent=next(j for j in range(5800,6101) if n**100<2**(j+1))
    assert n**100>2**exponent
    print(name,'bound at',x,'in millionths',int(10**6*b),int(10**6*b)+1)
    print('first integer reaching 1:',n,'log2 between',exponent,'and',exponent+1,'hundredths')
