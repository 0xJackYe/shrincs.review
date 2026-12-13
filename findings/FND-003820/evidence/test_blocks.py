"""Compare every reduced-cache transition to the submitted complete cache."""
from collections import Counter, deque
from unittest import TestCase, main

from blocks import lookup, project, reserve_blocks, sizes
from cursor import Indexed, fast_open, reserve_indexed
from wallet_model import Exhausted, Unavailable, plain


def freeze(store):
    return (tuple(sorted(store.host.items())), store.device, store.depth,
            store.cursor, tuple(sorted(store.cache.items())))


def thaw(image):
    host, root, depth, cursor, hashes = image
    return Indexed(dict(host), root, depth, cursor, dict(hashes))


def run(image, key, k=None):
    store = thaw(image)
    trace = []
    store.event = lambda name, pair=None: trace.append((name, pair, freeze(store)))
    try:
        if k is None:
            reserve_indexed(store, key)
        else:
            reserve_blocks(store, k, key)
    except Exhausted:
        if trace or freeze(store) != image:
            raise AssertionError("state changed despite exhaustion")
        return []
    return trace


def project_trace(image, events, k, reduced):
    prev = reduced(image, k)
    for name, pair, snap in events:
        nxt = reduced(snap, k)
        if name != "repair" or prev != nxt:
            yield name, pair, nxt
        prev = nxt


class Blocks(TestCase):
    def test_complete_transition_graph(self):
        from functools import lru_cache

        @lru_cache(None)
        def reduced(image, k):
            return freeze(project(thaw(image), k))

        depth = 3
        active = (0, 63, 6*32 + 11)
        initial = Indexed.provision({key//32: 257**32 - 1 - 2*257**(key%32)
                                     for key in active}, depth)
        todo = deque([freeze(initial)])
        seen = set(todo)
        total = Counter()
        while todo:
            image = todo.popleft()
            for key in active:
                steps = run(image, key)
                for k in range(depth+1):
                    observed = run(reduced(image, k), key, k)
                    expected = list(project_trace(image, steps, k, reduced))
                    self.assertEqual(observed, expected, (key, k))
                    total["transitions"] += 1
                    total["events"] += len(expected)
                    total["omitted"] += len(steps) - len(expected)
                for _, _, snap in steps:
                    if snap not in seen:
                        seen.add(snap)
                        todo.append(snap)

        self.assertEqual(len(seen), 552)
        print("Projection across all 552 original restart images", dict(total))

    def test_read_profile(self):
        for depth in range(6):
            limit = 1 << depth
            for old in range(limit):
                full = Indexed.provision({i: 42+i for i in range(limit)}, depth)
                reserve_indexed(full, 32*old)
                for k in range(depth+1):
                    pool = project(full, k)
                    space, small, large = sizes(depth, k)
                    self.assertEqual(len(pool.cache)*32, space)
                    for packet in range(limit):
                        (rank, *_), cost = lookup(pool, k, packet)
                        self.assertEqual(rank, 42+packet+int(packet == old))
                        fork = ((old ^ packet) >> k).bit_length()
                        self.assertEqual(cost.packets, (1 << k) * (1 + int(fork > 0)))
                        self.assertEqual(cost.digests, depth - k + max(0, fork - 1))
                        self.assertLessEqual(cost.payload, large)
                        if not fork:
                            self.assertEqual(cost.payload, small)

    def test_full_depth_replay(self):
        depth = 27
        far = (1 << depth)-1
        k = 10
        full = Indexed.provision({0: 254, 1: 5, 1023: 9, far: 255}, depth)
        shots = {}
        full.event = lambda name, pair=None: shots.update({name: freeze(full)})
        reserve_indexed(full, 0)
        for cut in ("prepared", "acknowledged"):
            disk = thaw(shots[cut])
            pool = project(disk, k)
            for target in (0, 1, 1023, 1024, far):
                (rank, *_), cost = lookup(pool, k, target)
                self.assertEqual(rank, fast_open(disk, target))
                if target < 1024:
                    self.assertEqual(cost.payload, 34340)
                elif target == far:
                    self.assertEqual(cost.payload, 68644)
            # Exhaustion is recorded even if no completion is returned.
            after = []
            pool.event = lambda name, pair=None: after.append((name, freeze(pool)))
            reserve_blocks(pool, k, 32*far)
            for name, snap in after:
                copy = thaw(snap)
                self.assertEqual(lookup(copy, k, 0)[0][0], 254 + int(cut != "prepared"))
                self.assertEqual(lookup(copy, k, far)[0][0],
                                 255 + int(name in ("acknowledged", "invoked", "delivered")))
            with self.assertRaises(Exhausted):
                reserve_blocks(pool, k, 32*far)
        self.assertEqual(sizes(depth, k), (8388544, 34340, 68644))

    def test_refuse_missing_or_wrong_inputs(self):
        # Cutoff 2 retains digests for blocks of four packets.
        pool = project(Indexed.provision({1: 100, 6: 91}, 4), 2)
        reserve_blocks(pool, 2, 0)
        for kind in ("lower", "upper", "short"):
            trial = thaw(freeze(pool))
            if kind == "lower":
                trial.host[1] = plain(99)
            elif kind == "upper":
                trial.cache[2, 1] = bytes(32)
            else:
                trial.host[1] = bytes(32)
            before = freeze(trial)
            with self.assertRaises(Unavailable):
                reserve_blocks(trial, 2, 6*32)
            self.assertEqual(freeze(trial), before)


if __name__ == "__main__":
    main(verbosity=2)
