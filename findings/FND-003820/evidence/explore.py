"""Exhaustive restart graph for four active keys, with two slots left per key."""
from collections import Counter, deque
from functools import lru_cache
from hashlib import sha256
from typing import NamedTuple

from test_model import oracle_root, pack, raw
from wallet_model import Store, Exhausted, recover, current, reserve_and_observe

KEYS = (0, 31, 32, 63)


class State(NamedTuple):
    host: tuple[bytes, bytes]
    root: bytes
    next_slots: tuple[int, ...]  # independent observations, never read by Store
    invoked: int


@lru_cache(None)
def oracle(slots):
    a, b, c, d = slots
    xs = (pack([a] + [256]*30 + [b]), pack([c] + [256]*30 + [d]))
    # Use the same full layout depth for leaves, even in a reduced tree.
    leaf1 = sha256(b"counter-lab/old-rank-intent/32x257/v1\0\1\0" + raw(xs[1])).digest()
    return xs, oracle_root(xs[0], 0, (leaf1,))


def check(condition, detail):
    if not condition:
        raise AssertionError(detail)


@lru_cache(None)
def readback(host, root):
    store = Store(dict(enumerate(host)), root, 1)
    tree, pending = recover(store)
    return tuple(current(store, tree, i)[0] for i in (0, 1)), pending


def explore():
    initial = (254,) * 4
    ranks, root = oracle(initial)
    start = State(tuple(map(raw, ranks)), root, initial, 0)
    seen = {start}
    todo = deque([start])
    counts = Counter()
    while todo:
        state = todo.popleft()
        restored, pending = readback(state.host, state.root)
        check((restored, state.root) == oracle(state.next_slots), state)
        for i, key in enumerate(KEYS):
            slot = state.next_slots[i]
            store = Store(dict(enumerate(state.host)), state.root, 1)
            snapshots = []

            def snapshot(event, pair=None):
                snapshots.append((event, pair, (store.host[0], store.host[1]), store.device))

            store.event = snapshot
            try:
                reserve_and_observe(store, key)
            except Exhausted:
                check(slot == 256 and not snapshots, (state, key))
                check(store.host == dict(enumerate(state.host)) and store.device == state.root, state)
                counts["refused"] += 1
                continue

            check(slot < 256, state)
            expected = ["before_prepare", "prepared", "acknowledged", "invoked", "delivered"]
            if pending is not None and pending != key // 32:
                expected.insert(0, "normalized")
            check([s[0] for s in snapshots] == expected, (key, snapshots))
            advanced = list(state.next_slots)
            advanced[i] += 1
            used = state.invoked
            bit = 1 << (2*i + slot - 254)
            check(not (used & bit), (key, slot, state))
            for event, pair, host, device in snapshots:
                counts[event] += 1
                before = event in ("normalized", "before_prepare", "prepared")
                slots = state.next_slots if before else tuple(advanced)
                check(device == oracle(slots)[1], (state, key, event))
                if event == "invoked":
                    check(pair == (key, slot) and not (used & bit), (key, event, pair))
                    used |= bit
                else:
                    check(pair is None, pair)
                # A crash after the root changes but before the reply reaches
                # the caller has the same cold state as "acknowledged".
                child = State(host, device, slots, used)
                if child not in seen:
                    seen.add(child)
                    todo.append(child)

    # All 3^4 independent counters and all 7^4 combinations of counters
    # and invocation subsets must be attainable, even with burned slots.
    check(len({s.next_slots for s in seen}) == 3**4, "missing counter history")
    check(len({(s.next_slots, s.invoked) for s in seen}) == 7**4, "missing use history")
    print(f"{len(seen):,} restart states, {sum(counts.values())-counts['refused']:,} event cuts,"
          f" {counts['refused']:,} exhaustion refusals")
    print(" ".join(f"{name}={n}" for name, n in sorted(counts.items())))


if __name__ == "__main__":
    explore()
