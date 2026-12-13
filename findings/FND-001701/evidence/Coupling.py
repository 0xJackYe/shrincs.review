"""Small exact checks in the Hadamard basis. Python 3, standard library only.
Four oracle addresses (two messages, two randomizers each), one output bit.
Amplitudes are Gaussian integers with one omitted common normalization.
"""
from itertools import product

def norm(s):
    return sum(a*a+b*b for a,b in s.values())

def overlap(s, t):
    return sum(a*c+b*d for k,(a,b) in s.items() for c,d in [t.get(k,(0,0))])

def add(s, k, z):
    a,b=s.get(k,(0,0))
    s[k]=(a+z[0],b+z[1])

def weights(history, r):
    # T is a set of complete addresses. Multiplicities count every call.
    return [0 if any(x==j for x,_,_ in history) else
            r-sum(x//2==j//2 for x,_,_ in history) for j in range(4)]

def phi(s, r):
    return sum((a*a+b*b)*sum(w for j,w in enumerate(weights(h,r)) if d>>j&1)
               for (h,d,env,i),(a,b) in s.items())

def query(s, pattern):
    # Phase query, address-dependent phase, then H tensor H on the address.
    t={}
    for (h,d,env,i),(a,b) in s.items():
        if pattern>>i&1:
            a,b=-b,a
        for j in range(4):
            sign=(-1)**((i&j).bit_count())
            add(t,(h,d^(1<<i),env,j),(sign*a,sign*b))
    assert norm(t)==4*norm(s)
    return {k:v for k,v in t.items() if v!=(0,0)}

def column(h, i, r, policy):
    # Measure the top address bit. Its copy stays in the history.
    m=(i>>1) ^ (h[-1][1] if h and policy&1 else 0)
    if policy&2:
        m=0
    if sum(x//2==m for x,_,_ in h)==r:
        m^=1
    assert sum(x//2==m for x,_,_ in h)<r
    return m

def challenge(s, r, policy, programmed):
    t={}
    for (h,d,env,i),(a,b) in s.items():
        m=column(h,i,r,policy)
        for x in (2*m,2*m+1):
            swap=programmed and all(k!=x for k,_,_ in h)
            f=env+(int(swap and d>>x&1),)
            g=d&~(1<<x) if swap else d
            # In this basis projection on the recorded bit y is (I+(-1)^y X)/2.
            for y in (0,1):
                hist=h+((x,y,i>>1),)
                add(t,(hist,g,f,i),(a,b))
                add(t,(hist,g^(1<<x),f,i),((-1)**y*a,(-1)**y*b))
    assert norm(t)==8*norm(s)
    t={k:v for k,v in t.items() if v!=(0,0)}
    for h,_,_,_ in t:
        assert len({x for x,y,_ in h})==len({(x,y) for x,y,_ in h})
    return t

def check(r, policy, pattern, schedule):
    s=t={((),0,(),i):(1,0) for i in range(4)}
    q=0
    for step in schedule:
        z=norm(s)
        before=phi(s,r)+phi(t,r)
        inner=overlap(s,t)
        if step=='Q':
            q+=1
            s,t=(query(w,pattern) for w in (s,t))
            assert overlap(s,t)==4*inner
            assert phi(s,r)+phi(t,r)<=4*(before+2*r*z)
        else:
            # Real part of cross overlap lost, summed over both possible seeds.
            lost=0
            for k,(a,b) in s.items():
                h,d,env,i=k
                c,e=t.get(k,(0,0))
                m=column(h,i,r,policy)
                lost+=(a*c+b*e)*sum(d>>x&1 for x in (2*m,2*m+1)
                                     if all(j!=x for j,_,_ in h))
            s,t=challenge(s,r,policy,False),challenge(t,r,policy,True)
            assert overlap(s,t)==8*inner-4*lost
            assert phi(s,r)+phi(t,r)+16*lost<=8*before
        assert norm(s)==norm(t)
        dist2=2*(norm(s)-overlap(s,t))
        assert 2*dist2+phi(s,r)+phi(t,r)<=2*r*q*norm(s)
    assert (dist2>0) == (q>0)
    return dist2>0

if __name__=='__main__':
    cases=list(product((1,2),range(3),range(16),('CC','QCQC','CQQC','QQCC')))
    print(len(cases),'circuits,',sum(check(*c) for c in cases),'with nonzero distance')
