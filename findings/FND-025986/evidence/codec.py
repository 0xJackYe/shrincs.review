"""One frame per batch. Synthetic fields in a shared public traversal order.

A field is a pair (root, value). A counter value is 0..256. A root value
is the 256-bit integer relative to its known zero-subtree digest by XOR.
Zero is implicit for either kind. Raw root bytes are big endian.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sizes import MOD, MIXED, plan, pure

HALF = 1 << 31
WIDE = 2*HALF


def scale(width,lo,hi,total):
    a = width*lo//total
    b = width*hi//total
    w = b-a
    if not 0 < w <= WIDE:
        raise ValueError("Empty slice")
    s = max(0,32-w.bit_length())
    return w << s, s, a << s


def put(dst,pos,count,value):
    """Write to an initially zero byte array, most significant bit first."""
    assert 0 <= value < 1 << count
    while count:
        j,b = divmod(pos,8)
        step = min(count,8-b)
        count -= step
        dst[j] |= ((value >> count) & ((1 << step)-1)) << (8-b-step)
        pos += step


class Encoder:
    def __init__(self,n,f,i,j):
        self.extent,self.hbits,self.tag = plan(n,f,i,j)
        self.left = [n,f]
        self.set = [i,j]
        self.dense = self.hbits == 2
        self.events = []
        self.w = WIDE
        self.low = 0
        self.steps = 0

    def emit(self,s,bias):
        self.low = ((self.low << s)+bias) % HALF
        self.steps += s
        self.events.append((s,bias))

    def slice(self,a,b,n):
        self.w,s,bias = scale(self.w,a,b,n)
        self.emit(s,bias)

    def field(self,root,v):
        if not (0 <= v < ((1 << 256) if root else 257)):
            raise ValueError("Unknown value")
        if self.dense and not root:
            self.slice(v,v+1,257)
            return
        if not self.dense:
            n,r = self.left[root], self.set[root]
            if v:
                self.slice(0,r,n)
            else:
                self.slice(r,n,n)
            self.left[root] -= 1
            self.set[root] -= int(v!=0)
        if root and v:
            for b in v.to_bytes(32,"big"):
                self.emit(8,b*self.w)
        if not root and v:
            self.emit(8,(v-1)*self.w)

    def finish(self):
        """Pick the lower endpoint with a 31-bit zero tail."""
        x = (-self.low) % HALF
        assert 0 <= x < self.w
        end = self.hbits+32+self.steps
        assert self.extent*8 >= end-31
        raw = bytearray((end+7)//8)
        put(raw,0,self.hbits,self.tag)
        for s,bias in reversed(self.events):
            x,rest = divmod(x+bias,1 << s)
            end -= s
            put(raw,end,s,rest)
        assert end == self.hbits+32
        put(raw,self.hbits,32,x)
        assert not any(raw[self.extent:])
        if len(raw)<self.extent:
            raw.extend(bytes(self.extent-len(raw)))
        return bytes(raw[:self.extent])


def encode(fields):
    n = f = i = j = 0
    for root,v in fields:
        if root:
            f += 1
            j += int(v!=0)
        else:
            n += 1
            i += int(v!=0)
    if i == j == 0:
        return b""
    enc = Encoder(n,f,i,j)
    for root,v in fields:
        enc.field(root,v)
    return enc.finish()


class Reader:
    """Fields can be read in the given order, with no previous field storage."""
    def __init__(self,n,f,data):
        if not (0 <= n <= 32768 and 0 <= f <= 17408):
            raise ValueError("Out of range")
        self.n, self.f = n,f
        self.data, self.at = data,0
        self.left, self.set = [n,f], [0,0]
        self.dense = False
        self.count = 0
        self.last = 0
        if not data:
            return
        two = self.get(2)
        if two == 3:
            self.dense = True
            if len(data) != plan(n,f,n,f)[0]:
                raise ValueError("Dense length")
        else:
            tag = two*16+self.get(4)
            if tag == MIXED:
                i,j = self.get(15)+1,self.get(15)
                if i > n or j >= f or len(data) != plan(n,f,i,j)[0]:
                    raise ValueError("Mixed counts")
            else:
                i,j = pure(n,f,len(data),tag)
            self.set = [i,j]
        self.w,self.x = WIDE,self.get(32)

    def get(self,bits):
        v = 0
        while bits:
            j,b = divmod(self.at,8)
            step = min(bits,8-b)
            raw = self.data[j] if j < len(self.data) else 0
            v = (v<<step) | ((raw >> (8-b-step)) & ((1 << step)-1))
            self.at += step
            bits -= step
            self.last = ((self.last << step) | (v & ((1<<step)-1))) % HALF
        return v

    def slice(self,a,b,total):
        self.w,s,bias = scale(self.w,a,b,total)
        self.x = (self.x << s)+self.get(s)-bias
        if not 0 <= self.x < self.w:
            raise ValueError("Impossible symbol")

    def literal(self):
        v,self.x = divmod((self.x << 8)+self.get(8),self.w)
        return v

    def field(self,root):
        n = self.left[root]
        if n == 0:
            raise ValueError("Too many fields")
        self.left[root] -= 1
        if not self.data:
            return 0
        if self.dense and not root:
            v = (257*(self.x+1)-1)//self.w
            self.slice(v,v+1,257)
            self.count += int(v!=0)
            return v
        if not self.dense:
            r = self.set[root]
            if self.x >= self.w*r//n:
                self.slice(r,n,n)
                return 0
            self.slice(0,r,n)
            self.set[root] -= 1
        if not root:
            return self.literal()+1
        v = 0
        for _ in range(32):
            v = (v<<8)+self.literal()
        if not v:
            raise ValueError("Explicit default")
        return v

    def finish(self):
        if self.left != [0,0] or self.set != [0,0]:
            raise ValueError("Missing fields")
        if not self.data:
            return
        if self.dense and self.count*257 <= 256*self.n:
            raise ValueError("Not a dense frame")
        if self.x >= HALF or self.last or self.at > len(self.data)*8+31:
            raise ValueError("Closing state")
        while self.at < len(self.data)*8:
            if self.get(min(8,len(self.data)*8-self.at)):
                raise ValueError("Padding")


def decode(order,data):
    f = sum(order)
    reader = Reader(len(order)-f,f,data)
    out = [(root,reader.field(root)) for root in order]
    reader.finish()
    return out
