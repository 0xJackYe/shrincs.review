"""Finite restart graph for the untrusted cursor, with independent rank and root checks."""
from collections import Counter, deque
from functools import lru_cache
from hashlib import sha256
from typing import NamedTuple
from unittest import TestCase, main

from cursor import Indexed, fast_open, reserve_indexed
from wallet_model import Exhausted, Store, Unavailable, current, recover

# Exercise sibling switches, distant switches, distinct digits and empty subtrees.
DEPTH = 3
KEYS = (0, 32 + 31, 6*32 + 11)
R = 257**32


@lru_cache(None)
def oracle(slots):
    """Dense tree from the external counters. No implementation tree or codec."""
    ranks = [0] * (1 << DEPTH)
    for key, slot in zip(KEYS, slots):
        ranks[key // 32] = R - 1 - (256 - slot) * 257**(key % 32)
    prefix = b"counter-lab/old-rank-intent/32x257/v1\0" + bytes([DEPTH])
    layer = [sha256(prefix + b"\0" + x.to_bytes(33, "big")).digest() for x in ranks]
    nodes = {}
    for level in range(DEPTH):
        nodes.update({(level, j): digest for j, digest in enumerate(layer)})
        layer = [sha256(prefix + b"\1" + a + b).digest()
                 for a, b in zip(layer[::2], layer[1::2])]
    return tuple(ranks), layer[0], nodes


class Image(NamedTuple):
    words: tuple
    device: bytes
    cursor: bytes
    nodes: tuple

    @classmethod
    def freeze(cls, store):
        return cls(tuple(sorted(store.host.items())), store.device,
                   store.cursor, tuple(sorted(store.cache.items())))

    def restart(self, depth=DEPTH):
        return Indexed(dict(self.words), self.device, depth, self.cursor, dict(self.nodes))


def provision():
    ranks, _, _ = oracle((254,) * len(KEYS))
    return Indexed.provision({i: x for i, x in enumerate(ranks) if x}, DEPTH)


def check(ok, context):
    if not ok:
        raise AssertionError(context)


@lru_cache(None)
def examine(image):
    """Every distinct persistent image is reopened cold through both readers."""
    store = image.restart()
    events = []
    store.event = lambda *event: events.append(event)
    full = Store(store.host.copy(), store.device, DEPTH)
    tree, pending = recover(full)
    expected = tuple(current(full, tree, j)[0] for j in range(1 << DEPTH))
    actual = tuple(fast_open(store, j) for j in range(1 << DEPTH))
    check(actual == expected, ("read disagreement", actual, expected))
    check(not events and Image.freeze(store) == image, "read had side effects")
    pointer = int.from_bytes(image.cursor, "big")
    check(pending in (None, pointer), ("off-cursor tag", pending, pointer))
    return actual, pending


def explore():
    initial = (Image.freeze(provision()), (254,) * len(KEYS), 0)
    seen, todo = {initial}, deque([initial])
    totals = Counter()
    while todo:
        image, slots, used = todo.popleft()
        ranks, root, nodes = oracle(slots)
        actual, pending = examine(image)
        check((actual, image.device) == (ranks, root), "counter oracle disagreement")
        old = int.from_bytes(image.cursor, "big")
        path = {(level, old >> level) for level in range(DEPTH)}
        cache = dict(image.nodes)
        stale = {k for k in path if cache.get(k) != nodes[k]}
        for i, key in enumerate(KEYS):
            packet, digit = divmod(key, 32)
            store = image.restart()
            cuts = []

            def record(event, pair=None):
                cuts.append((event, pair, Image.freeze(store)))

            store.event = record
            try:
                reserve_indexed(store, key)
            except Exhausted:
                check(slots[i] == 256 and not cuts and Image.freeze(store) == image,
                      ("writes on exhaustion", key))
                totals["exhausted"] += 1
                continue

            check(slots[i] < 256, "accepted exhausted counter")
            bit = 1 << (2*i + slots[i] - 254)
            check(not (used & bit), "invoked slot reserved again")
            schedule = []
            if old != packet:
                schedule.extend(["repair"] * len(stale))
                if pending is not None:
                    schedule.append("normalized")
                schedule.append("cursor")
            schedule.extend(("before_prepare", "prepared", "acknowledged", "invoked", "delivered"))
            check([c[0] for c in cuts] == schedule, ("event order", key, schedule))

            # Every cut has a fully specified physical image, including partial
            # repairs. Only the order of independent repair writes is flexible.
            words, hashes = dict(image.words), cache.copy()
            cursor, current_slots, mask = image.cursor, slots, used
            for event, pair, snap in cuts:
                totals[event] += 1
                persisted = dict(snap.nodes)
                if event == "repair":
                    changed = [k for k in stale if persisted[k] != hashes[k]]
                    check(len(changed) == 1, ("repair changed multiple nodes", changed))
                    hashes[changed[0]] = nodes[changed[0]]
                elif event == "normalized":
                    words[old] = ranks[old].to_bytes(33, "big")
                elif event == "cursor":
                    cursor = packet.to_bytes(4, "big")
                elif event == "prepared":
                    words[packet] = (ranks[packet] + (digit + 1)*R).to_bytes(33, "big")
                elif event == "acknowledged":
                    current_slots = slots[:i] + (slots[i] + 1,) + slots[i+1:]
                elif event == "invoked":
                    mask |= bit
                check(pair == ((key, slots[i]) if event == "invoked" else None),
                      ("wrong invocation", event, pair))
                expected, digest, _ = oracle(current_slots)
                check((snap.cursor, snap.device) == (cursor, digest)
                      and dict(snap.words) == words and persisted == hashes,
                      ("unexpected persistent change", event))
                check(examine(snap)[0] == expected, ("read after cut", key, event))
                child = (snap, current_slots, mask)
                if child not in seen:
                    seen.add(child)
                    todo.append(child)

    check(len({(s, m) for _, s, m in seen}) == 7**len(KEYS), "missing use histories")
    cuts = sum(totals.values()) - totals["exhausted"]
    print(f"{len(seen):,} cursor restart states, {len({a for a, _, _ in seen}):,} images, "
          f"{cuts:,} event cuts, {totals['repair']:,} single-node repair cuts, "
          f"{totals['exhausted']:,} exhaustion refusals")


class CursorTests(TestCase):
    def test_restart_graph(self):
        explore()

    def test_sparse_full_depth(self):
        depth = 27
        last = (1 << depth) - 1
        store = Indexed.provision({}, depth)
        expected = {0: 0, last: 0}
        for key, repairs in ((0, 0), (31, 0), (2**32 - 1, 27), (0, 27)):
            cuts = []
            store.event = lambda name, pair=None: cuts.append((name, Image.freeze(store)))
            reserve_indexed(store, key)
            self.assertEqual(sum(name == "repair" for name, _ in cuts), repairs)
            for name, snap in cuts:
                if name == "acknowledged":
                    expected[key // 32] += 257**(key % 32)
                cold = snap.restart(depth)
                tree, _ = recover(cold)
                for packet in (0, 1, 1 << 26, last - 1, last):
                    rank = expected.get(packet, 0)
                    self.assertEqual(current(cold, tree, packet)[0], rank)
                    self.assertEqual(fast_open(cold, packet), rank)

    def assert_refusal(self, store, packet):
        before = Image.freeze(store)
        events = []
        store.event = lambda *e: events.append(e)
        with self.assertRaises(Unavailable):
            fast_open(store, packet)
        with self.assertRaises(Unavailable):
            reserve_indexed(store, next(k for k in KEYS if k // 32 == packet))
        self.assertEqual((Image.freeze(store), events), (before, []))

    def test_bad_or_stale_cursor(self):
        for cursor in (None, b"", bytes(3), bytes(5), (1 << DEPTH).to_bytes(4, "big")):
            store = provision()
            store.cursor = cursor
            self.assert_refusal(store, 0)
        store = provision()
        reserve_indexed(store, 0)
        store.cursor = (1).to_bytes(4, "big")
        self.assert_refusal(store, 1)  # stale sibling under displaced cursor

    def test_wrong_hint_can_still_authenticate(self):
        # The root still commits to the old state after preparation. A displaced
        # cursor can open a plain packet, but the off-cursor tag is rejected.
        store = provision()
        cuts = {}
        store.event = lambda name, pair=None: cuts.update({name: Image.freeze(store)})
        reserve_indexed(store, 0)
        store = cuts["prepared"].restart()
        store.cursor = (1).to_bytes(4, "big")
        self.assertEqual(fast_open(store, 6), oracle((254, 254, 254))[0][6])
        self.assert_refusal(store, 0)

    def test_missing_or_invalid_sibling(self):
        for value in (None, bytes(31), bytes(32), bytes(33)):
            store = provision()
            if value is None:
                del store.cache[0, 1]
            else:
                store.cache[0, 1] = value
            self.assert_refusal(store, 0)

        store = provision()
        reserve_indexed(store, 0)
        store.cache[0, 7] = bytes(32)  # bad only on the requested path
        self.assertEqual(fast_open(store, 0), oracle((255, 254, 254))[0][0])
        self.assert_refusal(store, 6)  # target preflight precedes all repairs


if __name__ == "__main__":
    main(verbosity=2)
