"""Exact finite check of the lifted insertion identity, including an adaptive reveal.
An omitted normalization is common to both modes of a fixed circuit.
Two seeds, two tweaks, two messages per tweak, a one-bit range.
"""
from itertools import product

def norm(a):
    return sum(v*v for v in a.values())

def difference(a,b):
    return {k:v for k in a.keys()|b.keys() if (v:=a.get(k,0)-b.get(k,0))}

def put(a,k,v):
    a[k]=a.get(k,0)+v

def run(g, policy, real, world, slot=0):
    # world u or v uses a uniform seed. In + or - the seed is generated at slot.
    lift=world in '+-'
    a={(seed,j,y,m,None,x):1 for seed,j,y,m,x in
       product([-1] if lift else [0,1],range(16),range(2),range(2),range(8))}
    for step in range(1,4):
        c={}
        for (seed,j,y,m,h,x),v in a.items():
            key=x>>2
            known=h is not None and step>h[0]
            if lift and step==slot:
                if known:
                    continue
                seed=key
            use=known or world=='u' or (lift and (step>slot or step==slot and world=='+'))
            val=g>>x&1
            if use and key==seed:
                pos=x&3
                val=j>>pos&1
                if real and h is not None and pos==2*h[1]+m:
                    val=y
            # Phase query and unnormalized Walsh transform.
            for z in range(8):
                sign=(-1)**(val+bin(x&z).count('1'))
                put(c,(seed,j,y,m,h,z),sign*v)
        a={k:v for k,v in c.items() if v}
        if step==1:
            a={}
            for (seed,j,y,m,_,x),v in c.items():
                if not v:
                    continue
                # Measure part of the address. Read one entire tweak for free,
                # reserve the other and obtain the challenge. Reveal either
                # now or after one more direct query, according to the reply.
                t=x>>1&1
                disclosed=j>>(2*(1-t))&3
                i=2*t+m
                if real and (j>>i&1)!=y:
                    j^=1<<i
                    y^=1
                when=1+((y^disclosed^policy)&1)
                h=(when,t,disclosed,y)
                put(a,(seed,j,y,m,h,x),v)
    return {k:v for k,v in a.items() if v}

def check(g,policy):
    # Omitting the initial 1/sqrt(2) on u,v cancels the factor in the
    # insertion identity. A unit initial lifted vector has scale Z.
    Z=16*2*2*8*8**3
    aux={}
    for real in (False,True):
        u,v=[run(g,policy,real,w) for w in 'uv']
        assert norm(u)==norm(v)==2*Z
        rhs={}
        for i in range(1,4):
            for w,sgn in [('+',1),('-',-1)]:
                a=run(g,policy,real,w,i)
                assert norm(a)<=Z
                aux[real,i,w]=a
                for k,value in a.items():
                    put(rhs,k,sgn*value)
        assert difference(u,v)=={k:v for k,v in rhs.items() if v}
    for i,w in product(range(1,4),'+-'):
        s=3-i+int(w=='+')
        d=norm(difference(aux[True,i,w],aux[False,i,w]))
        assert 2*d<=(4*s)**2*Z
        if not s:
            assert d==0

if __name__=='__main__':
    cases=list(product((0,1,17,42,105,170,214,255),range(2)))
    for case in cases:
        check(*case)
    print(len(cases)*2,'exact vector identities,',len(cases)*6,'auxiliary comparisons')
