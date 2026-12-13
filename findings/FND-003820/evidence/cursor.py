"""A bounded restart path using an untrusted durable hint and derived hashes.

The full scan in wallet_model.recover remains the independent reference. This
module never enumerates packets during a normal read, restart or reservation.
Writes model independent atomic replacements followed by a persistence barrier.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache

from wallet_model import (DEPTH, N, Store, Tree, advance, branch, check_bytes,
                          check_index, fold, intent, leaf, plain, recover, require,
                          resolve)


def materialize(tree):
    return {(level, index): digest
            for level, (layer, _) in enumerate(tree.levels)
            for index, digest in layer.items()}


@dataclass
class Indexed(Store):
    cursor: bytes = bytes(4)
    cache: dict | None = None

    @classmethod
    def provision(cls, ranks, depth=DEPTH):
        # Trusted initialization with synthetic public data, never a reset.
        tree = Tree(ranks, depth)
        cache = materialize(tree)
        return cls({i: plain(x) for i, x in ranks.items()}, tree.root, depth,
                   bytes(4), cache)

    @classmethod
    def rebuild(cls, store):
        """Verified scan from trusted root and intact packets, with no index.

        Return a replacement index in memory. Publication and persistence of
        the replacement are outside this read-only fallback. No counter, word
        or protected root is written, even if the scan fails.
        """
        tree, pending = recover(store)
        cache = materialize(tree)
        selected = 0 if pending is None else pending
        return cls(dict(store.host), store.device, store.depth,
                   selected.to_bytes(4, "big"), cache)

    def cache_write(self, address, digest):
        self.cache[address] = digest

    def cursor_write(self, packet):
        self.cursor = packet.to_bytes(4, "big")


@lru_cache(None)
def zeros(depth):
    check_index(depth, DEPTH + 1)
    result = [leaf(0, depth)]
    for _ in range(depth):
        result.append(branch(result[-1], result[-1], depth))
    return tuple(result)


def siblings(store, packet, overlay):
    empty = zeros(store.depth)
    path = []
    for level in range(store.depth):
        address = level, (packet >> level) ^ 1
        if address in overlay:
            path.append(overlay[address])
        else:
            path.append(store.cache.get(address, empty[level]))
    return tuple(path)


def repair_plan(store):
    """Authenticate the last selected packet without reading its own path nodes."""
    check_index(store.depth, DEPTH + 1)
    check_bytes(store.cursor, 4)
    require(isinstance(store.cache, Mapping) and isinstance(store.host, Mapping))
    old = int.from_bytes(store.cursor, "big")
    check_index(old, 1 << store.depth)
    word = store.host.get(old, plain(0))
    path = siblings(store, old, {})
    rank = resolve(store.device, old, word, path, store.depth)
    overlay = {}
    node = leaf(rank, store.depth)
    for level, other in enumerate(path):
        pos = old >> level
        overlay[level, pos] = node
        node = (branch(other, node, store.depth) if pos & 1
                else branch(node, other, store.depth))
    require(node == store.device)
    return old, word, rank, path, overlay


def inspect(store, packet):
    check_index(store.depth, DEPTH + 1)
    check_index(packet, 1 << store.depth)
    old, word, prior, old_path, overlay = repair_plan(store)
    if packet == old:
        return prior, old_path, old, word, prior, overlay
    path = siblings(store, packet, overlay)
    current = store.host.get(packet, plain(0))
    x = resolve(store.device, packet, current, path, store.depth)
    # Under the single-cursor write protocol, an off-cursor packet is plain.
    require(current == plain(x))
    return x, path, old, word, prior, overlay


def fast_open(store, packet):
    return inspect(store, packet)[0]


def reserve_indexed(store, key):
    check_index(store.depth, DEPTH + 1)
    check_index(key, N << store.depth)
    packet, digit = divmod(key, N)
    x, path, old, word, prior, overlay = inspect(store, packet)
    slot, y = advance(x, digit)
    updated = fold(y, packet, path, store.depth)
    require(updated != store.device)

    # Cache entries on the current path can be stale indefinitely, even
    # across many updates. Only a switch needs to repair them on disk.
    if old != packet:
        for address, digest in overlay.items():
            if store.cache.get(address, zeros(store.depth)[address[0]]) != digest:
                store.cache_write(address, digest)
                store.event("repair")
        if word != plain(prior):
            store.packet_write(old, plain(prior), "normalize")
            store.event("normalized")
        # Persist all repairs and cleanup BEFORE publishing a new cursor.
        store.cursor_write(packet)
        store.event("cursor")

    # No index nodes need to change after this point. Only the cursor
    # packet's own nodes can diverge from the committed canonical tree.
    store.event("before_prepare")
    store.packet_write(packet, intent(x, digit), "prepare")
    store.event("prepared")
    store.root_write(updated)
    store.event("acknowledged")
    store.event("invoked", (key, slot))
    store.event("delivered")
