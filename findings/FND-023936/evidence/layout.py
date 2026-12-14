"""Four page layouts for a fixed 33-byte record array. Python 3.10+."""
from itertools import combinations_with_replacement

PAGE = 4096
N = 1 << 27
LOW = 1 << 11
RUN = 1 << 16
BLOCK = 512


def groups(name):
    """Disjoint intervals of lower page indices. The tuple gives the
    starting page, span in pages, middle page number (zero means direct)
    and width in lower pages of one middle record.
    """
    if name == 'regular':
        for i in range(16):
            yield i*128, 128, i+1, 1
    elif name == 'tight':
        for i in range(112):
            yield i*2, 2, 0, 2
        yield 224, 32, 1, 1
        for i in range(2, 16):
            yield 128*i, 128, i, 1
    elif name == 'mixed':
        yield 0, 256, 1, 2
        for i in range(128, 240):
            yield 2*i, 2, 0, 2
        yield 480, 32, 2, 1
        for i in range(4, 16):
            yield 128*i, 128, i-1, 1
    elif name == 'small':
        for i in range(8):
            yield 256*i, 256, i+1, 2
    else:
        raise ValueError(name)


PLANS = {
    # header hashes, directory pages, peak cold pages
    'regular': (16, 16, 15),
    'tight': (127, 15, 15),
    'mixed': (126, 14, 16),
    'small': (8, 8, 17),
}


def node(i, n):
    assert n > 0 and n & (n-1) == 0 and i % n == 0
    return 11 - (n.bit_length()-1), i // n


class Layout:
    def __init__(self, name):
        self.name = name
        self.upper = {}
        root = list(groups(name))
        self.middle = max(p for _, _, p, _ in root)
        self.base = 1+self.middle+LOW
        seen = 0
        for h, (first, span, p, width) in enumerate(root, 1):
            assert seen == first and 1 <= h < 128
            seen += span
            self.upper[node(first, span)] = h*32
            if p:
                assert span % width == 0 and 2 < span // width <= 128
                for j in range(span // width):
                    self.upper[node(first+j*width, width)] = p*PAGE+32*j
        assert seen == LOW
        assert (len(root), self.middle) == PLANS[name][:2]
        assert {v//PAGE for v in self.upper.values()} == set(range(self.middle+1))
        assert len(set(self.upper.values())) == len(self.upper)
        assert sum(n//PAGE == 0 for n in self.upper.values()) == len(root)
        assert all(32 <= v < (self.middle+1)*PAGE and v%32 == 0
                   for v in self.upper.values())

    def digest(self, d, i):
        if d == 18:
            return (1+self.middle)*PAGE + 32*i
        return self.upper.get((d,i))

    def packet(self, i):
        return self.base*PAGE + 33*i

    def pages_at(self, i):
        for lower, span, p, width in groups(self.name):
            if lower <= i < lower+span:
                start = (i//width)*width
                pages = set(range(1+self.middle+start, 1+self.middle+start+width))
                if p:
                    pages.add(p)
                return pages
        raise ValueError(i)

    def directly(self, i):
        # Walk the saved roots in their real tree coordinates. At depth
        # 11 a selected subtree reads the one aligned page of 128 hashes.
        pages = set()
        todo = [(0,0)]
        while todo:
            d,j = todo.pop()
            pos = self.upper.get((d,j))
            if i >> (11-d) != j and pos is not None:
                pages.add(pos//PAGE)
            elif d == 11:
                pages.add(1+self.middle+j)
            else:
                todo.extend(((d+1,2*j), (d+1,2*j+1)))
        pages.discard(0)
        return pages


def audit(layout):
    single = [layout.pages_at(i) for i in range(LOW)]
    assert all(layout.directly(i) == row for i, row in enumerate(single))
    peak = 0
    multiplicity = 0
    count = 0
    for l,r in combinations_with_replacement(single, 2):
        cost = 1+10+len(l|r)
        if cost > peak:
            peak, multiplicity = cost, 0
        multiplicity += cost == peak
        count += 1
    assert peak == PLANS[layout.name][2]
    assert count == LOW*(LOW+1)//2
    print(layout.name, layout.base, layout.base*PAGE, peak, count, multiplicity)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run Python without optimization')
    for b in range(1 << 18):
        start = 33*BLOCK*b
        assert (start+33*BLOCK-1)//PAGE - start//PAGE + 1 == 5
    for label in PLANS:
        audit(Layout(label))
