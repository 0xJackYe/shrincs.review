"""A synthetic file and an ordered, atomic replacement of one page.

No I/O on any wallet. The only persistent argument to restart is 65536
bytes. Model a valid image, serialized updates, and intact page writes.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bisect import bisect_left
from dataclasses import dataclass

from mixes import color, identify, witness
from ranks import rank, unrank, lift, below, cut, choose

U, K = 2**32,19268
SIZE = 65536


def layout(p):
    """Page bytes, bits, rank pages, value pages, rank spill, witness bits."""
    assert p in (512,1024,2048,4096)
    w = 8*p
    r,h = divmod(370107,w)
    v,t = divmod(K,p)
    assert h+8*t+37==w and (1+r+v)*p==SIZE
    return p,w,r,v,h,w.bit_length()


def tag(g,m,a):
    """0..3 ordinary/pending/increment, then value and support writes."""
    _,_,r,v,_,l = g
    if m < 4:
        assert 0 <= m and 0 <= a < 2**32
        return m*2**32+a
    if m < 4+v:
        assert 0 <= a < 2**(15+l)
        return 4*2**32+(m-4)*2**(15+l)+a
    j,c = divmod(a,10)
    assert 0 <= j < U and m < 4+v+2*r
    return (16+10*(m-4-v)+c)*2**32+j


def untag(g,z):
    _,_,_,v,_,l = g
    if z < 4*2**32:
        return divmod(z,2**32)
    if z < 16*2**32:
        i,a = divmod(z-4*2**32,2**(15+l))
        return 4+i,a
    group,j = divmod(z-16*2**32,2**32)
    i,c = divmod(group,10)
    return 4+v+i,10*j+c


def dec(a):
    return int.from_bytes(a,'little')


def enc(x,n):
    return x.to_bytes(n,'little')


def digit(g,x,i):
    W=g[1]
    return x>>(W*i) & ((1<<W)-1)


def value_page(g,v,i):
    P=g[0]
    return v[P*i:P*(i+1)].ljust(P,b'\0')


def prefix(k):
    assert 0 <= k <= K
    if k >= K-2:
        d = K-k
        return (1<<(d+1))-2,d+1
    return 7*2**15+k,18


def head(g,x,v,m,a):
    P,W,R,V,H,L=g
    k = len(v)
    p,b = prefix(k)
    bits = 36 if k==K else 43
    code = tag(g,m,a)
    assert code < (1<<bits)
    control = (p<<bits) | code
    top = x>>(R*W)
    assert top < (1<<H)
    n = W-b-bits
    assert H+8*max(0,k-V*P) <= n
    return enc(control<<n | dec(v[V*P:])<<H | top, P)


def parse(g,image):
    P,W,R,V,H,L=g
    assert len(image)==SIZE
    h = dec(image[:P])
    first = h>>(W-3)
    k = K if first<4 else (K-1 if first<6 else
                            (K-2 if first==6 else (h>>(W-18))&32767))
    _,b = prefix(k)
    bits = 36 if k==K else 43
    code = (h>>(W-b-bits)) & ((1<<bits)-1)
    m,a = untag(g,code)
    x = ((h&((1<<H)-1))<<(R*W)) | dec(image[P:P*(1+R)])
    n = max(0,k-V*P)
    v = image[P*(1+R):][:k]+enc((h>>H)&((1<<(8*n))-1),n)
    return x,v,m,a


@dataclass(frozen=True)
class State:
    word: int
    values: bytes             # one less than each positive value
    marked: bool
    label: int

    @classmethod
    def make(cls,positions,values,marked,label):
        assert len(positions)==len(values)<=K
        assert all(0 <= x < U for x in positions)
        assert all(x<y for x,y in zip(positions,positions[1:]))
        assert 0 <= label < (U if marked else U//32)
        if marked:
            t = bisect_left(positions,label)
            if t<len(positions) and positions[t]==label:
                assert values[t]<256
        return cls(rank(U,positions),bytes(x-1 for x in values),marked,label)

    def control(self,g):
        return head(g,self.word,self.values,int(self.marked),self.label)

    def image(self,g):
        P,W,R,V,H,L=g
        return (self.control(g)+enc(self.word&((1<<(W*R))-1),P*R)
                +self.values[:V*P].ljust(V*P,b'\0'))

    def positions(self):
        return unrank(U,len(self.values),self.word)


def replace(g,image,write):
    P,W,R,V,H,L=g
    i,page=write
    assert len(image)==SIZE and 0<=i<(1+R+V) and len(page)==P
    return image[:i*P]+page+image[(i+1)*P:]


def relabel(g,image,marked,label):
    """One control write. Caller picks an admissible ordinary or pending label."""
    x,v,m,a = parse(g,image)
    assert m in (0,1) and 0<=label<(U if marked else U//32)
    if marked and v:
        p = unrank(U,len(v),x)
        t = bisect_left(p,label)
        assert t==len(p) or p[t]!=label or v[t]<255
    return 0,head(g,x,v,int(marked),label)


def inc(v,t):
    return v[:t]+bytes([v[t]+1])+v[t+1:]


def higher(v,t):
    return v[:t]+b'\0'+v[t:]


def value_steps(g,out,t,old,start=0):
    P,W,R,V,H,L=g
    v=out.values
    for i in range(V-1,-1,-1):
        if V-1-i < start:
            continue
        a,b = value_page(g,old,i),value_page(g,v,i)
        if a != b:
            w = witness(dec(a),dec(b))
            yield 0,head(g,out.word,v,4+i,t<<L|w)
            yield 1+R+i,b
    yield 0,out.control(g)


def steps(g,out,j,q,x,t,old,start=0):
    P,W,R,V,H,L=g
    k = len(old)
    n = choose(U-1,k)
    for l in range(start,2*R):
        e = int(l>=R)
        i = 2*R-1-l if e else l
        base = out.word if e else x
        c = color(base,q,W*i,W,n,lambda r:lift(U,k,j,e,r)[0],
                  lambda h:cut(U,k,j,e,h))
        if c is None:
            continue
        assert 0<=c<10
        yield 0,head(g,base,old,4+V+e*R+i,10*j+c)
        yield 1+i,enc(digit(g,base if e else q,i),P)
    yield from value_steps(g,out,t,old)


def resolve(g,image):
    """Iterate a transition from a pending state to the advanced vector."""
    P,W,R,V,H,L=g
    x,v,m,j = parse(g,image)
    assert m==1
    k = len(v)
    q,absent = below(U,k,j,0,x)
    if absent:
        if k>=K:
            raise ValueError("Successor exceeds capacity")
        y,t=lift(U,k,j,1,q)
        out=State(y,higher(v,t),False,j//32)
        yield from steps(g,out,j,q,x,t,v)
        return
    q,inside = below(U,k-1,j,1,x)
    assert inside
    _,t=lift(U,k-1,j,1,q)
    out=State(x,inc(v,t),False,j//32)
    if t < V*P:
        yield 0,head(g,x,v,2+(v[t]&1),j)
        yield 1+R+t//P,value_page(g,out.values,t//P)
    yield 0,out.control(g)


def restart(g,image):
    """Return logical state and the next repair write, if any."""
    P,W,R,V,H,L=g
    x,v,m,a = parse(g,image)
    k = len(v)
    if m < 2:
        return State(x,v,bool(m),a),None
    if m < 4:
        j=a
        q,present=below(U,k-1,j,1,x)
        assert present
        _,t=lift(U,k-1,j,1,q)
        before = (v[t]&1)==m-2
        out=State(x,inc(v,t) if before else v,False,j//32)
        if before:
            return out,(1+R+t//P,value_page(g,out.values,t//P))
        return out,(0,out.control(g))
    if m < 4+V:
        t,w = divmod(a,1<<L)
        i=m-4
        a0=dec(image[(1+R+i)*P:(2+R+i)*P])
        before = (a0>>(w//2))&1 == w&1
        b=min(k,(i+int(before))*P)
        v1=higher(v,t)[:b]+v[b:]
        assert len(v1)==k and v1[t]==0
        j=unrank(U,k,x)[t]
        out=State(x,v1,False,j//32)
        if before:
            return out,(1+R+i,value_page(g,v1,i))
        old=v1[:t]+v1[t+1:]
        return out,next(value_steps(g,out,t,old,V-i))
    e,i = divmod(m-4-V,R)
    j,c = divmod(a,10)
    n = choose(U-1,k)
    q,z,source = identify(x,c,W*i,W,n,lambda r:lift(U,k,j,e,r)[0],
                          lambda h:cut(U,k,j,e,h))
    y,t=lift(U,k,j,1,q)
    out=State(y,higher(v,t),False,j//32)
    if source==bool(e):
        return out,(1+i,enc(digit(g,z if e else q,i),P))
    l = 2*R-1-i if e else i
    return out,next(steps(g,out,j,q,z,t,v,l+1))
