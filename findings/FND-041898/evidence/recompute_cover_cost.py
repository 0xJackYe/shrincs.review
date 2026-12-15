# Stdlib recomputation of the fixed-instance cover cost behind GRV-020323 (R1 parameters).
# Parameters: 2^45 FORS instances, 10 trees, 2^13 leaves per tree, 18-byte delimiter,
# 66-byte fixed prefix, message cap 2^61-384 bytes, q_s = 2^40 signing queries.
from math import log2, log, lgamma, exp
B=18; PRE=66; INST=2**45; K=10; T=2**13; QS=2**40; NMAX=(2**61-384)//B
def suffix_cost(q1,N): return q1*B/128*N*N       # ~ sum of ceil((66+18 i)/64), i=1..N, per query
def cover(r): return 1-(1-1/T)**r
def total(q1,N,c=1):
    r=q1*N/INST
    f=cover(r)
    return suffix_cost(q1,N)+c*INST/f**K, r, f
# 1. The record's heaviest-bin row: Q=2^56.60 candidates over 2^45 bins.
Q=2**56.60; mu=Q/INST
print("mean bin load: 2^%.2f = %.0f"%(log2(mu),mu))
def log2_poisson_tail(mu,m):   # P[X>=m] ~ pmf(m)*1/(1-mu/m)  (m>mu)
    lp=m*log(mu)-mu-lgamma(m+1)
    return (lp-log(1-mu/m))/log(2)
print("log2 P[one bin has >= 8192] = %.0f ; expected such bins over 2^45: 2^%.0f"%(log2_poisson_tail(mu,8192),log2_poisson_tail(mu,8192)+45))
# heaviest bin: smallest m with expected bins >=1
m=int(mu)+2
while log2_poisson_tail(mu,m)+45>0: m+=1
print("heaviest bin about %d (2^%.2f)"%(m,log2(m)))
# 2. Record's own cost row (q1=2^40-8192, N=2^16.6).
N=2**16.60; q1=QS-8192
print("record row: suffix cost 2^%.2f"%log2(suffix_cost(q1,N)))
# 3. Fixed-instance cover, r=2287, q1+r=2^40
r0=2287; N0=r0*2**5; q10=QS-r0
print("N=%d (%d bytes) <= cap %d: %s"%(N0,B*N0,NMAX,N0<=NMAX))
for c in (1,4):
    tot,r,f=total(q10,N0,c)
    print("c=%d: hits E=%.4f f=%.6f suffix 2^%.3f short 2^%.3f total 2^%.3f"%(c,r,f,log2(suffix_cost(q10,N0)),log2(c*INST/f**K),log2(tot)))
# 4. Search for the best (q1,N) with q1+r<=QS
best=None
import itertools
for lq in [x/4 for x in range(60,161)]:
    q1=2**lq
    for lN in [x/8 for x in range(80,456)]:
        N=2**lN
        if N>NMAX: continue
        r=q1*N/INST
        if q1+r>QS or r<1: continue
        t,_,f=total(q1,N,1)
        if best is None or t<best[0]: best=(t,lq,lN,r,f)
print("grid optimum (c=1): total 2^%.2f at q1=2^%.2f N=2^%.2f r=%.0f f=%.3f"%(log2(best[0]),best[1],best[2],best[3],best[4]))
print("record's 2^70.37 is above both: %s"%(log2(best[0])<70.37))
