"""Measure host payload with positioned file reads, including every fork level."""
from collections import Counter
from collections.abc import Mapping
import os
from tempfile import TemporaryFile
from unittest import TestCase, main

from cursor import Indexed, fast_open, reserve_indexed
from wallet_model import DEPTH, Store, Unavailable, current, recover


class Reader(Mapping):
    """Only individual addressed reads. Fixture offsets are held in memory."""
    def __init__(self, file, table, calls):
        self.fd = file.fileno()
        self.offsets = {}
        self.calls = calls
        for key, value in table.items():
            self.offsets[key] = file.tell(), len(value)
            file.write(value)

    def __getitem__(self, key):
        offset, size = self.offsets[key]
        data = os.pread(self.fd, size, offset)
        self.calls.append(len(data))
        if len(data) != size:
            raise Unavailable("short read")
        return data

    def __iter__(self):
        raise AssertionError("cold read attempted a scan")

    def __len__(self):
        raise AssertionError("cold read attempted to size a collection")


def meter(store, target):
    calls = []
    with TemporaryFile("w+b") as file:
        marker = Reader(file, {0: store.cursor}, calls)
        packets = Reader(file, store.host, calls)
        nodes = Reader(file, store.cache, calls)
        file.flush()
        cold = Indexed(packets, store.device, store.depth, marker[0], nodes)
        value = fast_open(cold, target)
    return value, Counter(calls), sum(calls)


class ColdReads(TestCase):
    def test_exact_lookup_payload(self):
        for depth in (1, 2, 8, 16, 27):
            top = (1 << depth) - 1
            for selected in (0, top):
                # Populate every sibling so no zero-subtree shortcut
                # can reduce the measured byte count. Keep all data synthetic.
                queries = [selected] + [selected ^ (1 << b) for b in range(depth)]
                packets = set(queries)
                packets.update(q ^ (1 << b) for q in queries for b in range(depth))
                store = Indexed.provision({i: 13 for i in packets}, depth)
                reserve_indexed(store, 32*selected)
                tree, pending = recover(store)
                self.assertEqual(pending, selected)
                for target in queries:
                    rank, counts, size = meter(store, target)
                    self.assertEqual(rank, current(store, tree, target)[0])
                    same = target == selected
                    self.assertEqual(counts, Counter({4: 1, 33: 1 if same else 2,
                                                      32: depth if same else 2*depth - 1}))
                    self.assertEqual(size, 37 + 32*depth if same else 70 + 32*(2*depth-1))
                    if depth == 27 and selected == 0 and target in (0, 1 << 26):
                        print(f"Packet {target} at depth 27 read {size:,} host bytes"
                              f" using {sum(counts.values())} pread calls")

    def test_index_loss_and_rebuild(self):
        for cut in ("prepared", "acknowledged", "delivered"):
            store = Indexed.provision({0: 254, 1: 253, (1 << DEPTH)-1: 255})
            frozen = {}

            def snapshot(event, pair=None):
                if event == cut:
                    frozen["disk"] = Store(store.host.copy(), store.device, store.depth)

            store.event = snapshot
            reserve_indexed(store, 2**32 - 32)
            disk = frozen["disk"]
            before = disk.host.copy(), disk.device
            # Drop *all* cache data and the cursor. The full authenticated
            # scan has to find the sole tag and resolve the correct outcome.
            fixed = Indexed.rebuild(disk)
            self.assertEqual((disk.host, disk.device), before)
            self.assertEqual((fixed.host, fixed.device), before)
            self.assertEqual(fast_open(fixed, 0), 254)
            self.assertEqual(fast_open(fixed, 1), 253)
            self.assertEqual(fast_open(fixed, (1 << DEPTH)-1), 255 + int(cut != "prepared"))
            reserve_indexed(fixed, 0)
            self.assertEqual(fast_open(fixed, 0), 255)
            # Losing required packets or the independent root must never
            # bootstrap a fresh wallet.
            for missing in (Store({}, disk.device), Store(disk.host.copy(), None)):
                with self.assertRaises(Unavailable):
                    Indexed.rebuild(missing)


if __name__ == "__main__":
    main(verbosity=2)
