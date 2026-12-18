"""Independent integer certificate for the half-range P-521 Euler question."""
from decimal import Decimal, getcontext
from math import comb, sqrt
import hashlib

P = (1 << 521) - 1
M = 1 << 520
N = M - 1
assert all(521 % q for q in range(2, int(sqrt(521)) + 1))
s = 4
for _ in range(519):
    s = (s*s - 2) % P
assert s == 0  # Lucas-Lehmer certificate, given prime exponent 521.
assert P % 8 == 7 and P % 3 == 1
chi = lambda a,p: (1 if pow(a % p, (p-1)//2, p) == 1 else -1)
assert chi(2,P) == chi(-27,P) == 1
singular = (-27 * pow(4,-1,P)) % P
assert singular == M//2 - 7 and chi(singular,P) == 1
for q in (7,23,31,47,127,8191):
    L=(q-1)//2
    cs=[chi(c,q) for c in range(1,L+1)]
    S=sum(cs)
    T=sum(c*chi(c,q) for c in range(1,q))
    assert -T == q*S
    assert sum(x==1 for x in cs) == (L+S)//2
    print('toy',q,'S',S,'h',-T//q,'QR',(L+S)//2)

x=((871002724 << 16) | 0x330e) & ((1<<48)-1)
stream=bytearray()
for _ in range(1136*20):
    x=(0x5deece66d*x+0xb)&((1<<48)-1)
    stream.append(x>>40)
assert stream[-20:].hex() == 'd09e8800291cb85396cc6717393284aaa0da64ba'
passed=0
for k in range(1136):
    seed=int.from_bytes(stream[20*k:20*k+20],'big')
    h=[int.from_bytes(hashlib.sha1(((seed+i)%(1<<160)).to_bytes(20,'big')).digest(),'big') for i in range(4)]
    c=((h[0]&((1<<40)-1))<<480)|(h[1]<<320)|(h[2]<<160)|h[3]
    assert 0 <= c < M
    if c and pow((-27*pow(c,-1,P))%P,(P-1)//2,P)==1:passed+=1
assert passed==584
getcontext().prec=45
n=1136
ideal_tail=Decimal(2*sum(comb(n,k) for k in range(passed,n+1)))/Decimal(2**n)
print('P521', 'p_bits',P.bit_length(),'M',M,'N',N,'singular=M/2-7',True)
print('S_0..S_1135 Euler',passed,'/',n,'=',Decimal(passed)/n)
print('iid-half two-sided tail P(|X-568|>=16)',ideal_tail)
print('ideal expected',n//2,'sigma',Decimal(n).sqrt()/2)
print('exact probability under uniform C: 1/2 + h(-p)/(p-1), with h(-p)>0')
print('standard non-singular count subtracts one Euler-positive c')
