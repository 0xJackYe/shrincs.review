"""Single-pass scan from a snapshot to two ordered paths and test roots.

Purely synthetic leaf and branch functions. The demonstration never signs,
does not implement persistence and does not accept untrusted records.
"""
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from snapshot import decode, Mark


def leaf(rank):
    return sha256(b'p'+rank.to_bytes(33,"big")).digest()


def branch(l, r):
    return sha256(b'n'+l+r).digest()


def defaults(height):
    z = [leaf(0)]
    for _ in range(height):
        z.append(branch(z[-1],z[-1]))
    return z


def lift(i, value, siblings):
    x = leaf(value)
    for s in siblings:
        x = branch(s,x) if i%2 else branch(x,s)
        i //= 2
    return x


class Fold:
    """Fold aligned ranges in order. Keep one partial root per height."""
    def __init__(self, height, mark, other):
        assert 0 <= mark.packet < 1<<height and 0 <= other < 1<<height
        self.mark = mark
        self.other = other
        self.h = height
        self.z = defaults(height)
        self.stack = [None]*(height+1)
        self.paths = {j:self.z[:-1] for j in {mark.packet,other}}
        self.saved = {j:0 for j in self.paths}
        self.pos = 0
        self.packet = None
        self.rank = 0
        self.calls = height+1
        self.last = -1

    def push(self, h, x, live):
        assert self.pos % (1<<h) == 0
        self.pos += 1<<h
        while self.stack[h] is not None:
            y, left_live = self.stack[h]
            self.stack[h] = None
            half = 1<<h
            assert self.pos % (2*half) == 0
            for j, path in self.paths.items():
                if self.pos-2*half <= j < self.pos:
                    path[h] = x if j < self.pos-half else y
            live = live or left_live
            x = branch(y,x) if live else self.z[h+1]
            self.calls += int(live)
            h += 1
        self.stack[h] = (x,live)

    def skip(self, target):
        assert self.pos <= target
        while self.pos < target:
            size = (target-self.pos).bit_length()-1
            if self.pos:
                size = min(size, (self.pos & -self.pos).bit_length()-1)
            self.push(size, self.z[size], False)

    def flush(self):
        if self.packet is not None:
            self.skip(self.packet)
            if self.packet in self.saved:
                self.saved[self.packet] = self.rank
            self.push(0,leaf(self.rank),True)
            self.calls += 1
            self.packet = None
            self.rank = 0

    def take(self, i, value):
        assert self.last < i < 32*(1<<self.h) and 1 <= value <= 256
        self.last = i
        j,d = divmod(i,32)
        if j != self.packet:
            self.flush()
            self.packet = j
        self.rank += value * 257**d

    def finish(self):
        self.flush()
        self.skip(1<<self.h)
        assert self.pos == 1<<self.h and not any(self.stack[:-1])
        root = self.stack[-1][0]
        result = [(root, self.saved, self.paths)]
        d = self.mark.digit
        if d is None:
            return result
        j = self.mark.packet
        assert self.saved[j] // 257**d % 257 < 256
        values = self.saved.copy()
        values[j] += 257**d
        paths = self.paths.copy()
        if self.other != j:
            paths[self.other] = self.paths[self.other].copy()
        x = leaf(values[j])
        for h, sib in enumerate(self.paths[j]):
            if (self.other >> h) == ((j >> h)^1):
                paths[self.other][h] = x
            x = branch(sib,x) if (j >> h)%2 else branch(x,sib)
        self.calls += self.h+1
        result.append((x,values,paths))
        return result


def scan(data, other):
    state = None

    def start(mark):
        nonlocal state
        state = Fold(27, mark, other)

    mark,used = decode(data,lambda i,v: state.take(i,v),begin=start)
    assert state.mark == mark
    roots = state.finish()
    return roots, state.calls, used


def cap(k, height=27):
    return 2*(height+1)+sum(min(1<<d,k) for d in range(height+1))
