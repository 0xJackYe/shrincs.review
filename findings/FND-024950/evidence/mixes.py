"""One-page transitions between two lossless mixes of an increasing map."""


def mix(x,q,d):
    """Keep high bits of x and the lowest d bits of q."""
    return ((x >> d) << d) | (q & ((1<<d)-1))


def recover(z,d,n,image,below):
    """Invert a valid mix, or return None. below(t) counts F values < t."""
    h = z >> d << d
    first = below(h)
    q = first+((z-first) & ((1<<d)-1))
    if q < n:
        x = image(q)
        if x >= h and x-h < (1<<d):
            return q,x
    return None


def witness(x,y):
    """Index and old bit at a difference."""
    assert x != y
    i = (x^y).bit_length()-1
    return 2*i+((x>>i)&1)


def two(x,q,d,b,n,image,below):
    """Color an edge from mix at d+b to mix at d, in either scan.

    Supply x=image(q). Use a b-bit page starting at bit d.
    """
    mask = (1<<b)-1
    i, j = (q>>d)&mask, (x>>d)&mask
    if i == j:
        return None
    first = witness(i,j)
    # Look for a second edge starting at this destination.
    nxt = recover(mix(x,q,d),d+b,n,image,below)
    if nxt is None:
        after = first^1
    else:
        _, y = nxt
        after = witness(j,(y>>d)&mask)
    return witness(first,after),nxt

def color(x,q,d,b,n,image,below):
    """Use three reductions, requiring at most two look-ahead edges."""
    pair = two(x,q,d,b,n,image,below)
    if pair is None:
        return None
    small,nxt = pair
    if nxt is None:
        other = small^1
    else:
        r,y = nxt
        other,_ = two(y,r,d,b,n,image,below)
    return witness(small,other)


def identify(z,t,d,b,n,image,below):
    """Return dense rank, full rank, and whether the d+b mix is stored."""
    assert t is not None
    found = None
    for source in (False,True):
        trial = recover(z,d+b if source else d,n,image,below)
        if trial is not None:
            q,x = trial
            if color(x,q,d,b,n,image,below)==t:
                assert found is None
                found = q,x,source
    assert found is not None
    return found
