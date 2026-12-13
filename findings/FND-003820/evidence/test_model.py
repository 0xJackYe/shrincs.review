"""Cross-checks with a separate base conversion and independent root computation."""
from hashlib import sha256
from unittest import TestCase, main
from unittest.mock import patch

import wallet_model as w


def pack(digits):
    result = 0
    for digit in reversed(digits):
        result = 257 * result + digit
    return result


def raw(x):
    return x.to_bytes(33, "big")


def oracle_root(x, packet, path):
    context = b"counter-lab/old-rank-intent/32x257/v1\0" + bytes([len(path)])
    h = sha256(context + b"\0" + raw(x)).digest()
    for index, sibling in enumerate(path):
        block = sibling + h if packet & (1 << index) else h + sibling
        h = sha256(context + b"\1" + block).digest()
    return h


class Protocol(TestCase):
    def test_every_slot_both_outcomes(self):
        # Alternate left and right branches. Set a nonempty sibling at each level.
        address = 0x5555555
        others = {address ^ (1 << level): 257**32 - 1 - level for level in range(27)}
        path = w.Tree(others, 27).path(address)
        self.assertEqual(len(set(path)), 27)
        self.assertEqual(33 + sum(map(len, path)), 897)
        for pos in range(32):
            digits = [0, 1, 255, 256] * 8
            for slot in range(256):
                digits[pos] = slot
                x = pack(digits)
                word = w.intent(x, pos)
                self.assertEqual(word, raw(pack(digits + [pos + 1])))
                digits[pos] += 1
                y = pack(digits)
                self.assertEqual(w.advance(x, pos), (slot, y))
                self.assertEqual(w.candidates(word), (x, y))
                for expected in (x, y):
                    root = oracle_root(expected, address, path)
                    self.assertEqual(w.resolve(root, address, word, path, 27), expected)
                if slot == 255:
                    with self.assertRaises(w.Exhausted):
                        w.advance(y, pos)
        self.assertLess(33 * 257**32 - 1, 256**33)

    def test_refuse_malformed_and_ambiguous(self):
        x = pack([256] * 32)
        for word in (b"", b"\0"*32, b"\0"*34, raw(33 * 257**32), b"\xff"*33,
                     raw(x + 257**32), raw(x + 32 * 257**32), None):
            with self.assertRaises(w.Unavailable):
                w.candidates(word)
        path = w.Tree({1: 5, 2: 9}, 2).path(0)
        root = oracle_root(10, 0, path)
        self.assertEqual(w.resolve(root, 0, w.intent(9, 0), path, 2), 10)
        for bad in (path[1:], path + (path[0],), path[::-1],
                    (path[0][1:], path[1]), (bytes(32), path[1])):
            with self.assertRaises(w.Unavailable):
                w.resolve(root, 0, raw(10), bad, 2)
        for bad_address in (-1, 1, 2, 4, True):
            with self.assertRaises(w.Unavailable):
                w.resolve(root, bad_address, raw(10), path, 2)
        for bad_root in (None, b"", bytes(31), root + b"\0", bytes(32)):
            with self.assertRaises(w.Unavailable):
                w.resolve(bad_root, 0, raw(10), path, 2)
        with self.assertRaises(w.Unavailable):
            w.resolve(root, 0, raw(10), path[:1], 1)
        with patch.object(w, "fold", return_value=root):
            with self.assertRaises(w.Unavailable):
                w.resolve(root, 0, w.intent(9, 0), path, 2)

    def test_recovery_never_invokes(self):
        root = w.Tree({0: 42, 1: 7}, 1).root
        for word in (raw(42), w.intent(41, 0), w.intent(42, 0), w.intent(42, 7)):
            store = w.Store({0: word, 1: raw(7)}, root, 1)
            events = []
            store.event = lambda *args: events.append(args)
            for _ in range(3):
                tree, _ = w.recover(store)
                self.assertEqual(w.current(store, tree, 0)[0], 42)
            self.assertEqual(events, [])
            self.assertEqual(store.host[0], word)
            w.reserve_and_observe(store, 0)
            self.assertEqual([x for x in events if x[0] == "invoked"], [("invoked", (0, 42))])

    def test_refuse_unavailable_or_stale_without_writes(self):
        root = w.Tree({0: 42, 1: 7}, 1).root
        for bad in (None, {}, {0: raw(42)}, {0: raw(41), 1: raw(7)},
                    {0: w.intent(40, 0), 1: raw(7)}, {0: raw(7), 1: raw(42)},
                    {0: w.intent(42, 0), 1: w.intent(7, 0)},
                    {0: raw(42), 1: raw(7), 2: raw(0)}):
            store = w.Store(bad, root, 1)
            before = None if bad is None else bad.copy()
            with self.assertRaises(w.Unavailable):
                w.reserve_and_observe(store, 0)
            self.assertEqual((store.host, store.device), (before, root))
        for key in (-1, 1 << 32, False):
            with self.assertRaises(w.Unavailable):
                w.reserve_and_observe(w.Store({}, w.Tree({}, 27).root), key)

    def test_switch_and_rebuild_extreme_packets(self):
        store = w.Store({}, w.Tree({}, 27).root)
        high = 2**32 - 1
        used = []
        store.event = lambda event, pair=None: used.append(pair) if pair else None
        for key in (0, high, high, 0, 31):
            w.reserve_and_observe(store, key)
        self.assertEqual(used, [(0, 0), (high, 0), (high, 1), (0, 1), (31, 0)])
        self.assertEqual(store.host[high // 32], raw(pack([0]*31 + [2])))
        self.assertEqual(w.recover(store)[1], 0)


if __name__ == "__main__":
    main(verbosity=2)
