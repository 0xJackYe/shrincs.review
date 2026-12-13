"""Trade derived hash storage for bounded packet reads in the FND-003820 model."""
from collections.abc import Mapping
from dataclasses import dataclass

from cursor import Indexed, inspect, zeros
from wallet_model import (DEPTH, N, advance, branch, candidates, check_index, fold,
                          intent, leaf, plain, require)


def sizes(depth, k):
    """Dense logical bytes, excluding metadata, root and all maintenance."""
    check_index(depth, DEPTH+1)
    check_index(k, depth+1)
    upper = depth - k
    space = 32 * (2**(upper+1) - 2)
    one = 4 + (1 << k)*33 + 32*upper
    two = 4 + 2*(1 << k)*33 + 32*(2*upper-1) if upper else one
    return space, one, two


def project(full, k):
    """For fixtures only. Retain the packet map, cursor, root and upper hashes."""
    check_index(k, full.depth+1)
    cache = {pos: h for pos, h in full.cache.items() if pos[0] >= k}
    return Indexed(full.host.copy(), full.device, full.depth, full.cursor, cache)


@dataclass(frozen=True)
class Cost:
    packets: int
    digests: int

    @property
    def payload(self):
        return 4 + self.packets*33 + self.digests*32


class Addressed(Mapping):
    def __iter__(self):
        raise AssertionError("scan during indexed lookup")

    def __len__(self):
        raise AssertionError("unexpected collection length request")


class Words(Addressed):
    def __init__(self, store):
        self.host = store.host
        self.seen = {}

    def __getitem__(self, index):
        if index not in self.seen:
            self.seen[index] = self.host.get(index, plain(0))
        return self.seen[index]


class Reduced(Addressed):
    """Compute only off-cursor subtrees. Ignore all lower cached entries."""
    def __init__(self, store, k, words):
        self.store, self.k, self.words = store, k, words
        self.seen = {}

    def __getitem__(self, address):
        level, index = address
        depth = self.store.depth
        if level >= self.k:
            if address not in self.seen:
                self.seen[address] = self.store.cache.get(address, zeros(depth)[level])
            return self.seen[address]

        # Old or new rank at the tagged position would be ambiguous here.
        # The unchanged cursor reader always supplies that node in its overlay.
        selected = int.from_bytes(self.store.cursor, "big")
        require(selected >> level != index)
        if level == 0:
            options = candidates(self.words[index])
            require(len(options) == 1)
            return leaf(options[0], depth)
        left = self[level-1, 2*index]
        right = self[level-1, 2*index+1]
        return branch(left, right, depth)


def lookup(store, k, packet):
    """Fresh per-request memoization. No persistent changes."""
    check_index(store.depth, DEPTH+1)
    check_index(k, store.depth+1)
    require(isinstance(store.cache, Mapping) and isinstance(store.host, Mapping))
    words = Words(store)
    digests = Reduced(store, k, words)
    view = Indexed(words, store.device, store.depth, store.cursor, digests)
    result = inspect(view, packet)
    return result, Cost(len(words.seen), len(digests.seen))


def reserve_blocks(store, k, key):
    """Independent atomic events as in cursor.py, skipping uncached repairs."""
    check_index(store.depth, DEPTH+1)
    check_index(key, N << store.depth)
    packet, digit = divmod(key, N)
    result, cost = lookup(store, k, packet)
    x, path, old, word, prior, overlay = result
    slot, y = advance(x, digit)
    updated = fold(y, packet, path, store.depth)
    require(updated != store.device)
    if old != packet:
        for address, digest in overlay.items():
            level = address[0]
            if level >= k and store.cache.get(address, zeros(store.depth)[level]) != digest:
                store.cache_write(address, digest)
                store.event("repair")
        if word != plain(prior):
            store.packet_write(old, plain(prior), "normalize")
            store.event("normalized")
        store.cursor_write(packet)
        store.event("cursor")
    store.event("before_prepare")
    store.packet_write(packet, intent(x, digit), "prepare")
    store.event("prepared")
    store.root_write(updated)
    store.event("acknowledged")
    store.event("invoked", (key, slot))
    store.event("delivered")
    return cost


if __name__ == "__main__":
    print("omitted_levels,packets_per_block,dense_cache_bytes,one_block_bytes,worst_read_bytes")
    for k in range(DEPTH+1):
        print(k, 1 << k, *sizes(DEPTH, k), sep=",")
