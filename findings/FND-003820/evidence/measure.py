"""Fixture-only measurement of host payload with one pread per touched block."""
from collections import Counter
import os
from tempfile import TemporaryFile

from blocks import Addressed, lookup, project, sizes
from cursor import Indexed, fast_open, reserve_indexed, zeros
from wallet_model import DEPTH, plain


class Fixture:
    def __init__(self, fd):
        self.fd = fd
        self.calls = []

    def read(self, size, offset):
        data = os.pread(self.fd, size, offset)
        if len(data) != size:
            raise OSError("truncated test fixture")
        self.calls.append(size)
        return data


class Packets(Addressed):
    def __init__(self, disk, offset, k):
        self.disk, self.offset, self.k = disk, offset, k
        self.loaded = {}

    def __getitem__(self, index):
        block, j = divmod(index, 1 << self.k)
        if block not in self.offset:
            raise AssertionError("read outside the two fixture blocks")
        if block not in self.loaded:
            self.loaded[block] = self.disk.read(33 << self.k, self.offset[block])
        return self.loaded[block][33*j:33*(j+1)]


class Digests(Addressed):
    def __init__(self, disk, offsets):
        self.disk, self.offsets = disk, offsets

    def __getitem__(self, address):
        if address not in self.offsets:
            raise AssertionError("unexpected hash read")
        return self.disk.read(32, self.offsets[address])


def put(file, data):
    pos = file.tell()
    file.write(data)
    return pos


def measure(k, old, target):
    depth = DEPTH
    full = Indexed.provision({old: 254, target: 42}, depth)
    reserve_indexed(full, old*32)
    pool = project(full, k)
    # The fixture holds just the two possible blocks and the needed upper
    # siblings. Its address map lives in memory outside the byte count.
    with TemporaryFile("w+b") as f:
        cursor = put(f, pool.cursor)
        offsets = {}
        for group in sorted({old >> k, target >> k}):
            offsets[group] = f.tell()
            for j in range(1 << k):
                f.write(pool.host.get((group << k) + j, plain(0)))
        nodes = {}
        for packet in (old, target):
            for level in range(k, depth):
                address = level, (packet >> level) ^ 1
                if address not in nodes:
                    digest = pool.cache.get(address, zeros(depth)[level])
                    nodes[address] = put(f, digest)
        f.flush()
        disk = Fixture(f.fileno())
        cold = Indexed(Packets(disk, offsets, k), pool.device, depth,
                       disk.read(4, cursor), Digests(disk, nodes))
        result, cost = lookup(cold, k, target)
        if result[0] != fast_open(full, target):
            raise AssertionError("rank mismatch")
        if sum(disk.calls) != cost.payload:
            raise AssertionError("file and memoized read counts differ")
        return disk.calls


def main():
    for k in (0, 4, 8, 10, 12):
        _, same, worst = sizes(DEPTH, k)
        for old in (0, (1 << DEPTH) - 1):
            for xor in (0, (1 << k)-1, 1 << k, (1 << DEPTH)-1):
                calls = measure(k, old, old ^ xor)
                fork = (xor >> k).bit_length()
                expected = same if not fork else same + (33 << k) + 32*(fork-1)
                if sum(calls) != expected or expected > worst:
                    raise AssertionError((k, xor, calls, expected))
                if old == 0 and k == 10:
                    print(f"Packet {old ^ xor:>9}  {len(calls):2} reads  "
                          f"{sum(calls):,} bytes  {dict(Counter(calls))}")
    print("Verified 40 full-depth reads at five cutoffs")


if __name__ == "__main__":
    main()
