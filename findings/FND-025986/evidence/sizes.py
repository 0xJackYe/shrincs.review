"""Wire sizes for a known batch. All arithmetic in the reader fits in uint64_t."""
PACKETS = 1024
DEPTH = 27
SCALE = 1 << 30
MOD = 47
DENSE = 48
MIXED = 47


def frontier(r, depth=DEPTH):
    """Largest number of missing children in a depth-d union of r paths."""
    assert 1 <= r <= 1 << depth
    return 1-r+sum(min(1 << level, r) for level in range(depth))


def norm(m, e, a, b):
    """Round a nondecreasing product upward once after renormalizing."""
    assert 0 < b <= a <= 32768 and SCALE <= m < 2*SCALE
    x = m*a
    while x >= 2*SCALE*b:
        b <<= 1
        e += 1
    y = (x+b-1)//b
    if y == 2*SCALE:
        return SCALE, e+1
    return y, e


def row(n):
    """Ceil of the log of our upper estimate for the first half of the row."""
    m, e = SCALE, 0
    yield 0
    for i in range(1, n//2+1):
        m, e = norm(m,e,n-i+1,i)
        yield e+int(m>SCALE)


def bits(n, k):
    assert 0 <= k <= n <= 32768
    k = min(k,n-k)
    for i, v in enumerate(row(n)):
        if i == k:
            return v
    raise AssertionError("Missing coefficient")


def allbits(n):
    m, e = SCALE, 0
    for _ in range(n):
        m, e = norm(m,e,257,1)
    return e+int(m>SCALE)


def octets(bits):
    return (bits+7)//8


def plan(n, f, i, j):
    """Return the frame length, number of header bits and header value."""
    assert 0 <= i <= n <= 32768 and 0 <= j <= f <= 17408
    if i == j == 0:
        return 0,0,0
    if j == f:
        if 257*i > 256*n:
            return 32*f+octets(3+allbits(n)), 2, 3
        return 32*f+i+octets(7+bits(n,i)), 6, i % MOD
    if i == 0:
        return 32*j+octets(7+bits(f,j)), 6, j % MOD
    # i-1 and j both fit in 15 bits.
    value = (MIXED << 30) + ((i-1) << 15) + j
    return 32*j+i+octets(37+bits(n,i)+bits(f,j)), 36, value


def pure(n, f, size, tag):
    """Invert the two pure size schedules without a large table."""
    assert 0 <= tag < MOD
    roots = size < 32*f
    t = f if roots else n
    for k,h in enumerate(row(t)):
        for c in (k,t-k):
            if c % MOD != tag:
                continue
            if roots:
                if 0 < c < f and size == 32*c+octets(7+h):
                    return 0,c
            elif 257*c <= 256*n and size == 32*f+c+octets(7+h):
                return c,f
    raise ValueError("No count matches the length and tag")
