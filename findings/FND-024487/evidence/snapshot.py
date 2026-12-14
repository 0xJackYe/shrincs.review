"""Reference arithmetic code for static counter snapshots, Python 3.10+.

Only models valid synthetic snapshots and the image of encode. No storage,
signature, authorization or untrusted-input protocol is specified here.
"""

from bisect import bisect_left
from dataclasses import dataclass

U = 1 << 32
K = 19268
SIZE = 65536
BITS = 8 * SIZE
Q = 1 << 30
HALF = 2 * Q
FULL = 4 * Q
PACKETS = U // 32


@dataclass(frozen=True)
class Mark:
    packet: int
    digit: int | None = None

    def label(self):
        assert 0 <= self.packet < PACKETS
        if self.digit is None:
            return self.packet
        assert 0 <= self.digit < 32
        return PACKETS + 32 * self.packet + self.digit

    @staticmethod
    def read(x):
        assert 0 <= x < PACKETS + U
        return Mark(x) if x < PACKETS else Mark(*divmod(x - PACKETS, 32))


class Sink:
    def __init__(self):
        self.buf = bytearray(SIZE)
        self.used = 0

    def push(self, value, n=1):
        assert 0 <= value < (1 << n) and self.used + n <= BITS
        for j in range(n-1, -1, -1):
            self.buf[self.used // 8] |= ((value >> j) & 1) << (7 - self.used % 8)
            self.used += 1


class Source:
    def __init__(self, data):
        assert len(data) == SIZE
        self.data = data
        self.pos = 0

    def read(self, n=1):
        # Fixed zero extension for the last 32-bit lookahead.
        assert self.pos + n <= BITS + 32
        v = 0
        for _ in range(n):
            v *= 2
            if self.pos < BITS:
                v += (self.data[self.pos//8] >> (7 - self.pos%8)) & 1
            self.pos += 1
        return v


def step(h, t, i, previous):
    """One forward step. Both divisions round the intended ratio upward."""
    mult = 2 if 2*i == t else 1
    a = t-i+1
    u = (previous * mult * i + a - 1) // a
    return Q + u - u * (t-2*i+1) // (h-i+1)


def descending(h, t):
    """Enumerate T[floor(t/2)] down to T[1], with four arrays of ten
    checkpoints. The bound counts integer slots, not Python objects."""
    assert 0 <= t <= h and t <= K
    end = t//2
    if not end:
        return
    stride = 1
    while stride*10 <= end:
        stride *= 10
    slots = [0]*40

    def reverse(lo, hi, seed, span, base):
        last = (hi-lo)//span
        assert 0 <= last <= 9 and base <= 30
        slots[base] = seed
        x = seed
        for j in range(1, last+1):
            for i in range(lo+(j-1)*span+1, lo+j*span+1):
                x = step(h, t, i, x)
            slots[base+j] = x
        for j in range(last, -1, -1):
            start = lo + span*j
            if span == 1:
                if start:
                    yield start, slots[base+j]
            else:
                yield from reverse(start, min(hi,start+span-1), slots[base+j],
                                   span//10, base+10)

    yield from reverse(0, end, Q, stride, 0)


class Emitter:
    def __init__(self, sink):
        self.out = sink
        self.pending = 0
        self.lo, self.hi = 0, FULL
        self.shifts = 0

    def emit(self, bit):
        self.out.push(bit)
        for _ in range(self.pending):
            self.out.push(1-bit)
        self.pending = 0

    def narrow(self, a, b):
        assert 0 <= a < b <= self.hi-self.lo
        self.hi = self.lo+b
        self.lo += a
        while True:
            if self.hi <= HALF:
                self.emit(0)
                sub = 0
            elif self.lo >= HALF:
                self.emit(1)
                sub = HALF
            elif self.lo >= Q and self.hi <= 3*Q:
                self.pending += 1
                sub = Q
            else:
                assert Q < self.hi-self.lo <= FULL
                return
            self.lo = 2*(self.lo-sub)
            self.hi = 2*(self.hi-sub)
            self.shifts += 1

    def split(self, h, n, left):
        t = min(n, 2*h-n)
        x = left if n <= h else h-left
        j = min(x, t-x)
        assert j >= 0
        for i, scale in descending(h,t):
            width = self.hi-self.lo
            yes = width * Q // scale
            assert 0 < yes < width
            if i == j:
                self.narrow(0, yes)
                break
            self.narrow(yes, width)
        if 2*j != t:
            width = self.hi-self.lo
            if x == j:
                self.narrow(0, width//2)
            else:
                self.narrow(width//2, width)

    def value(self, v):
        width = self.hi-self.lo
        self.narrow(width*(v-1)//256, width*v//256)

    def finish(self):
        self.pending += 1
        self.emit(int(self.lo >= Q))


class Reader:
    def __init__(self, source):
        self.src = source
        self.lo, self.hi = 0, FULL
        self.code = source.read(32)

    def keep(self, lo, hi):
        assert self.lo <= lo <= self.code < hi <= self.hi
        while hi <= HALF or lo >= HALF or (lo >= Q and hi <= 3*Q):
            mid = 0 if hi <= HALF else HALF if lo >= HALF else Q
            lo, hi = (lo-mid)*2, (hi-mid)*2
            self.code = 2*(self.code-mid) + self.src.read()
        assert lo <= self.code < hi and Q < hi-lo <= FULL
        self.lo, self.hi = lo, hi

    def choose(self, numerator, denominator):
        mid = self.lo + ((self.hi-self.lo)*numerator // denominator)
        assert self.lo < mid < self.hi
        yes = self.code < mid
        self.keep(self.lo, mid) if yes else self.keep(mid, self.hi)
        return yes

    def split(self, h, n):
        t = min(n, 2*h-n)
        j = 0
        for i, scale in descending(h,t):
            if self.choose(Q, scale):
                j = i
                break
        x = j if 2*j == t or self.choose(1, 2) else t-j
        return x if n <= h else h-x

    def value(self):
        w = self.hi-self.lo
        v = ((self.code-self.lo+1)*256 - 1)//w
        self.keep(self.lo + w*v//256, self.lo + w*(v+1)//256)
        return v+1


def encode(items, mark):
    """Sorted pairs of index and nonzero count, plus an ordinary or pending label."""
    k = len(items)
    assert 0 <= k <= K
    idx = [x for x, _ in items]
    assert all(0 <= x < U and (i == 0 or x > idx[i-1]) for i, x in enumerate(idx))
    assert all(1 <= v <= 256 for x, v in items)
    if mark.digit is not None:
        assert dict(items).get(mark.packet*32 + mark.digit, 0) < 256
    buf = Sink()
    buf.push(int(k != K))
    if k != K:
        buf.push(k, 15)
    buf.push(mark.label(), 33)
    start = buf.used
    coder = Emitter(buf)

    def visit(base, size, a, b):
        if a == b:
            return
        if size == 1:
            assert b == a+1 and idx[a] == base
            coder.value(items[a][1])
            return
        h = size//2
        j = bisect_left(idx, base+h, a, b)
        coder.split(h, b-a, j-a)
        visit(base, h, a, j)
        visit(base+h, h, j, b)

    visit(0, U, 0, k)
    coder.finish()
    assert buf.used == start + coder.shifts + 2
    return bytes(buf.buf), buf.used


def decode(data, visit, begin=None):
    """Visit positions once in increasing order. Input must be an encoder image."""
    src = Source(data)
    k = src.read(15) if src.read() else K
    assert 0 <= k <= K
    mark = Mark.read(src.read(33))
    if begin is not None:
        begin(mark)
    coder = Reader(src)

    def stream(base, size, n):
        if not n:
            return
        if size == 1:
            assert n == 1
            visit(base, coder.value())
            return
        h = size//2
        left = coder.split(h, n)
        assert max(0, n-h) <= left <= min(n, h)
        stream(base, h, left)
        stream(base+h, h, n-left)

    stream(0, U, k)
    return mark, src.pos-30


def unpack(data):
    result = []
    mark, used = decode(data, lambda i, v: result.append((i,v)))
    return result, mark, used
