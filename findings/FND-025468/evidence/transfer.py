"""One guarded downward sweep between two increasing rank lists.

The old and new callbacks are defined on 0 through n-1. The two count
callbacks give the number of list elements strictly below their argument.
Page i contains bits width*i through width*(i+1)-1. All bits above the
chosen page range are already final. Only the initial progress number
is stored, along with the public parameters of the two lists.
"""
from dataclasses import dataclass
from fractions import Fraction


def projected(x, change, width):
    """Try a multiplier that takes the nominal change near a half turn.

    The actual step may differ by a carry. The writer explicitly compares
    both endpoint bits. Even a poor approximation leaves decoding exact.
    """
    scale = 1 << width
    delta = change % scale
    if delta == 0 or delta == scale-1:
        return x & 1
    # A nearby fraction a/c lets us choose m*a = floor(c/2) mod c.
    # Use a bounded denominator and retain at most 96 input bits.
    shift = max(0, width-96)
    f = Fraction(delta >> shift, scale >> shift).limit_denominator(1 << 32)
    a, c = f.numerator, f.denominator
    if c <= 1:
        return x & 1
    m = (c//2*pow(a,-1,c)) % c
    return (m*x >> (width-1)) & 1


def checksum(word, diff, width, h):
    out = 0
    mask = (1 << width)-1
    for i in range(h):
        if projected(word & mask, diff & mask, width):
            out ^= i ^ (i+1)
        word >>= width
        diff >>= width
    return out


def token(old, new, width, h):
    x, y, diff = old, new, new-old
    mask = (1 << width)-1
    for _ in range(h):
        if projected(x & mask, diff & mask, width) == projected(y & mask, diff & mask, width):
            return None
        x >>= width
        y >>= width
        diff >>= width
    return checksum(old,new-old,width,h) ^ h


@dataclass(frozen=True)
class Row:
    """An aligned interval of new ranks and the span of the possible old ranks."""
    start: int
    size: int
    bottom: int
    top: int
    count: int

    def flat(self):
        return self.size == self.count and self.top-self.bottom+1 == self.size

    def possible(self, z, width):
        # size is base**i for some positive i. Check digit i-1.
        unit = self.size >> width
        lo = self.bottom // unit
        hi = self.top // unit
        return lo + ((z//unit - lo) % (1 << width)) <= hi


class Transfer:
    def __init__(self, old, new, before_old, before_new, width, pages):
        assert width>0 and pages>=0
        self.old, self.new = old, new
        self.before_old, self.before_new = before_old, before_new
        self.width, self.pages = width,pages

    def row(self, z, i):
        size = 1 << (self.width*i)
        start = z - z % size
        a = self.before_new(start)
        b = self.before_new(start+size)
        assert a < b
        return Row(start,size,self.old(a),self.old(b-1),b-a)

    def plan(self, q):
        """Return the fixed progress number or None to request the fallback."""
        x,y,w = self.old(q),self.new(q),self.width
        for i in range(self.pages,-1,-1):
            r = self.row(y,i)
            if r.flat():
                return token(x,y,w,i)
            if r.top-r.bottom >= r.size or r.possible(y,w):
                return None
        raise AssertionError("Singleton rank interval")

    def read(self, z, tag):
        """Decode from the partial rank and progress number at any certified cut."""
        w = self.width
        for i in range(self.pages,-1,-1):
            r = self.row(z,i)
            if r.flat():
                shift = r.start-r.bottom
                j = checksum(z,shift,w,i) ^ tag
                assert j <= i
                d = 1 << (w*j)
                y = z - z%d + (z+shift)%d
                return y-shift,y,j
            if r.possible(z,w):
                x = r.bottom+(z-r.bottom)%r.size
                q = self.before_old(x)
                assert self.old(q)==x
                return x,self.new(q),i
        raise AssertionError("Unexpected input")
