"""A direct support pass and one-record value shift. Active codes are new."""
import machine as original
from machine import K,U,State,dec,enc,parse,head,prefix,higher,value_page,digit
from ranks import unrank,below,lift,choose,cut
from shifts import marker,recover,replace_page
from transfer import Transfer


def transfer(k,j,w,r):
    return Transfer(lambda q:lift(U,k,j,0,q)[0],
                    lambda q:lift(U,k,j,1,q)[0],
                    lambda z:cut(U,k,j,0,z),
                    lambda z:cut(U,k,j,1,z),w,r)


def width(g,k):
    """Both old and new ranks have zero digits above the active width."""
    p,w,r,*rest=g
    bits=(max(choose(U,k),choose(U,k+1))-1).bit_length()
    return min(r,(bits+w-1)//w)


def stamp(g,word,v,m,a):
    p,w,*rest=g
    l=36 if len(v)==K else 43
    off=w-prefix(len(v))[1]-l
    field=m*U+a
    assert 0<=a<U and field<1<<l
    empty=dec(head(g,word,v,0,0))
    return enc(empty|(field<<off),p)


def inspect(g,image):
    p,w,*rest=g
    x,v,m,a=parse(g,image)
    l=36 if len(v)==K else 43
    off=w-prefix(len(v))[1]-l
    top=(dec(image[:p])>>off)&((1<<l)-1)
    kind,extra=divmod(top,U)
    return x,v,m,a,kind,extra


def moving(g,out,t):
    v=out.values
    old=v[:t]+v[t+1:]
    _,nonzero,rem=marker(old,t)
    code=(t<<16)+(nonzero<<15)+rem
    return 0,stamp(g,out.word,v,7,code)


def tail(g,out,t):
    p,w,r,v,*rest=g
    data=out.values
    old=data[:t]+data[t+1:]
    seen=False
    for i in reversed(range(v)):
        page=value_page(g,data,i)
        if page==value_page(g,old,i):
            continue
        if not seen:
            yield moving(g,out,t)
            seen=True
        yield 1+r+i,page
    yield 0,out.control(g)


def is_shift(g,pair):
    if pair is None or pair[0]!=0:
        return None
    p,w,r,v,h,l=g
    page=pair[1]
    _,_,m,a=parse(g,page+bytes(65536-p))
    if 4<=m<4+v:
        return a>>l
    return None


def plan(g,image):
    p,w,r,v,*rest=g
    x,old,m,j=parse(g,image)
    assert m==1
    k=len(old)
    q,absent=below(U,k,j,0,x)
    if not absent:
        yield from original.resolve(g,image)
        return
    if k>=K:
        raise ValueError("Successor exceeds capacity")
    y,t=lift(U,k,j,1,q)
    out=State(y,higher(old,t),False,j//32)
    used=width(g,k)
    assert 1<=used<=r
    run=transfer(k,j,w,used)
    token=run.plan(q)
    if token is not None:
        assert 0<=token<128
        yield 0,stamp(g,y,old,1816+token,j)
        for i in reversed(range(used)):
            yield 1+i,enc(digit(g,y,i),p)
        yield from tail(g,out,t)
        return
    # Keep the original two-pass support steps up to the first value shift.
    for pair in original.steps(g,out,j,q,x,t,old):
        shift=is_shift(g,pair)
        if shift is not None:
            assert shift==t
            yield from tail(g,out,t)
            return
        yield pair


def restart(g,image):
    """Read from exactly one image using only the page size as context."""
    p,w,r,v,*rest=g
    z,data,m,a,kind,extra=inspect(g,image)
    if kind==7:
        t=extra>>16
        values=recover(data,(t,(extra>>15)&1,extra&32767))
        j=unrank(U,len(values),z)[t]
        out=State(z,values,False,j//32)
        work=replace_page(data,values,p)
        if work is None:
            return out,(0,out.control(g))
        i,_=work
        assert i<v
        return out,(1+r+i,value_page(g,values,i))
    if kind>=1816:
        j=extra
        k=len(data)
        x,y,i=transfer(k,j,w,width(g,k)).read(z,kind-1816)
        q,inside=below(U,k,j,1,y)
        assert inside
        f,t=lift(U,k,j,1,q)
        assert f==y
        out=State(y,higher(data,t),False,j//32)
        if i:
            return out,(i,enc(digit(g,y,i-1),p))
        return out,next(tail(g,out,t))
    out,pair=original.restart(g,image)
    if m>=4+v:
        t=is_shift(g,pair)
        if t is not None:
            pair=moving(g,out,t)
    return out,pair
