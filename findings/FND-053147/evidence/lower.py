from fractions import Fraction as F
from math import comb
from pathlib import Path
import hashlib,re
raw=Path(__file__).with_name('Sup.lean').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='026ec599eafcdb531b977f563550284636b05fe0da5a3870c28420d0067fb0c7'
def rat(c):
    v,w=re.search('def '+c+'q : ℚ := (\\d+) / (\\d+)',raw.decode()).groups()
    return F(int(v),int(w))
a,b,x,y=map(rat,'abxy')
N=10**9
assert a+N*b==x+y==F(1,32)
assert a*a+N*b*b==x*x+y*y
assert all(0<t<1 for t in (a,b,x,y))
def g(j):return (8192*(1-F(8191,8192)**j))**10
L=(x+y-2*x*y)*g(1)+x*y*g(2)
def lower(r):
    return sum(comb(r,k)*(-b)**k for k in range(10))
U=sum(comb(N,j)*b**j*lower(N-j)*((1-a)*g(j)+a*g(j+1)) for j in range(13))
assert U/L>F(1219083934732,10**12)
print('Exact lower bound on excess, rounded down to 12 places',int((U/L-1)*10**12))
