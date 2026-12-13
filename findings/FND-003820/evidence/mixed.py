"""Bounded mixed-restart model. Only synthetic data, no real filesystem calls.

Each replacement writes and syncs a temporary file (inert to recovery), then
atomically renames it. The new name is immediately visible. A successful sync
of a directory persists all its visible names. Before sync a power cut can
select the old or new value for each changed name independently. A process
death keeps visible names. No delayed writers, torn renames or lying barriers.

This is a stated persistence contract for testing, not a claim about any OS.
The two active keys have two remaining slots each. External observations are
used to check the model and never to authorize a reservation.
"""
from collections import Counter, deque
from functools import lru_cache
from hashlib import sha256
from itertools import product
from typing import NamedTuple

from wallet_model import Exhausted, Store, Unavailable, current, recover, reserve_and_observe

KEYS = (0, 32)
STARTUP = ("startup.host", "startup.device")
BARRIERS = STARTUP + ("normalize", "prepare", "root")


def check(ok, context):
    if not ok:
        raise AssertionError(context)


def rank(slot):
    # Digit zero is active, the other 31 digits are exhausted.
    return 257**32 - 257 + slot


def word(slot):
    return rank(slot).to_bytes(33, "big")


def oracle(slots):
    prefix = b"counter-lab/old-rank-intent/32x257/v1\0\1"
    leaves = [sha256(prefix + b"\0" + word(v)).digest() for v in slots]
    return sha256(prefix + b"\1" + b"".join(leaves)).digest()


COUNTERS = {oracle(s): s for s in product(range(254, 257), repeat=2)}


class Image(NamedTuple):
    packets: tuple[bytes, bytes]
    root: bytes


class State(NamedTuple):
    disk: Image
    visible: Image
    used: int


INITIAL = Image((word(254), word(254)), oracle((254, 254)))
START = State(INITIAL, INITIAL, 0)


def bit(i, slot):
    return 1 << (2*i + slot - 254)


@lru_cache(None)
def inspect(image):
    store = Store(dict(enumerate(image.packets)), image.root, 1)
    tree, _ = recover(store)
    observed = tuple(current(store, tree, i)[0] for i in (0, 1))
    slots = COUNTERS[image.root]
    check(observed == tuple(map(rank, slots)), (observed, slots))
    return slots


@lru_cache(None)
def power_images(disk, visible):
    # Independent choices also cover completion of an unsynced rename.
    choices = [dict.fromkeys(pair) for pair in zip((*disk.packets, disk.root),
                                                   (*visible.packets, visible.root))]
    return tuple(Image((a, b), r) for a, b, r in product(*choices))


class SyncFailure(OSError):
    """A directory sync returned an error before or after persistence."""


class Attempt(Store):
    def __init__(self, state, key, *, fail=None, omit=None):
        super().__init__(dict(enumerate(state.visible.packets)), state.visible.root, 1)
        self.disk = state.disk
        self.used = state.used
        self.key = key
        self.fail = fail
        self.omit = omit
        self.trace = []
        self.exhausted = False

    def mark(self, name):
        visible = Image((self.host[0], self.host[1]), self.device)
        self.trace.append((name, State(self.disk, visible, self.used)))
        if name == self.fail:
            raise SyncFailure(name)

    def sync(self, label):
        self.mark(label + ".before_sync")
        if label in ("startup.device", "root"):
            self.disk = self.disk._replace(root=self.device)
        else:
            self.disk = self.disk._replace(packets=(self.host[0], self.host[1]))
        self.mark(label + ".after_sync")

    def packet_write(self, packet, data, operation):
        super().packet_write(packet, data, operation)
        self.mark(operation + ".renamed")
        self.sync(operation)

    def root_write(self, data):
        super().root_write(data)
        self.mark("root.renamed")
        self.sync("root")

    def event(self, name, pair=None):
        if name == "invoked":
            key, slot = pair
            check(key == self.key and slot in (254, 255), ("unexpected use", pair))
            i = KEYS.index(key)
            mask = bit(i, slot)
            check(not (self.used & mask), ("duplicate", pair))
            check(self.disk.root == self.device, ("premature use", pair))
            self.used |= mask
        else:
            check(pair is None, ("unexpected observation", name, pair))
        self.mark(name)

    def run(self):
        for label in STARTUP:
            if self.omit != label:
                self.sync(label)
        self.mark("ready")
        try:
            reserve_and_observe(self, self.key)
        except Exhausted:
            self.exhausted = True
        return self


def validate(state, attempt):
    i = KEYS.index(attempt.key)
    slots = inspect(state.visible)
    slot = slots[i]
    check(attempt.exhausted == (slot == 256), ("exhaustion", slots, i))
    new = list(slots)
    new[i] += 1
    disk, visible, used = state.disk.root, state.visible.root, state.used
    for name, snapshot in attempt.trace:
        if name == "startup.device.after_sync":
            disk = visible
        if name in ("ready", "normalized", "prepared", "acknowledged", "invoked"):
            check(snapshot.disk == snapshot.visible, ("unstable at boundary", name))
        if name == "root.renamed":
            check(snapshot.disk.packets == snapshot.visible.packets, "host still volatile")
            visible = oracle(new)
        if name == "root.after_sync":
            disk = visible
        if name == "invoked":
            check(disk == oracle(new), "use before durable advance")
            used |= bit(i, slot)
        check((snapshot.disk.root, snapshot.visible.root, snapshot.used) == (disk, visible, used),
              ("unexpected transition", name))
    if attempt.exhausted:
        check(attempt.trace[-1][0] == "ready", "write on exhaustion")
    else:
        check(attempt.trace[-1][0] == "delivered" and used == state.used | bit(i, slot),
              "missing invocation")


def explore():
    seen, todo = {START}, deque([START])
    counts, failures = Counter(), Counter()

    def enqueue(s):
        if s not in seen:
            seen.add(s)
            todo.append(s)

    while todo:
        state = todo.popleft()
        for image in set((state.disk, state.visible)):
            for i, slot in enumerate(inspect(image)):
                for future in range(slot, 256):
                    check(not (state.used & bit(i, future)), "used slot became available")

        for key in KEYS:
            attempt = Attempt(state, key).run()
            validate(state, attempt)
            counts["exhausted" if attempt.exhausted else "live"] += 1
            for n, (name, snap) in enumerate(attempt.trace):
                if name.endswith("_sync"):
                    # Actually raise the error, confirm that the operation
                    # stopped at the same prefix. All its restarts are below.
                    trial = Attempt(state, key, fail=name)
                    try:
                        trial.run()
                    except SyncFailure as error:
                        check(error.args == (name,) and trial.trace == attempt.trace[:n+1],
                              ("error did not stop the operation", name))
                        check(trial.used == state.used, ("used despite error", name))
                        failures[name] += 1
                    else:
                        raise AssertionError(("ignored error", name))

                # Restart at every boundary, including the recovery syncs.
                enqueue(snap)
                counts["process"] += 1
                for image in power_images(snap.disk, snap.visible):
                    enqueue(State(image, image, snap.used))
                    counts["power"] += 1

    check(len({(inspect(s.disk), s.used) for s in seen}) == 7**2, "missing use histories")
    check(all(len(power_images(s.disk, s.visible)) <= 2 for s in seen),
          "more than one unresolved rename in the stabilized model")
    check(set(failures) == {b + "." + when + "_sync" for b in BARRIERS
                            for when in ("before", "after")}, "missing sync tests")
    print(f"{len(seen):,} mixed restart states, {counts['process']:,} process cuts, "
          f"{counts['power']:,} power outcomes, {sum(failures.values()):,} sync errors")
    print(f"{counts['live']:,} live requests, {counts['exhausted']:,} exhaustion refusals, "
          "49 durable counter and invocation combinations")
    print("Sync error checks by barrier (before + after)")
    for label in BARRIERS:
        print(label, failures[label + ".before_sync"], "+", failures[label + ".after_sync"])


def at(attempt, marker):
    return dict(attempt.trace)[marker]


def refusal(image):
    try:
        inspect(image)
    except Unavailable:
        return
    raise AssertionError("expected refusal without the recovery barrier")


def controls():
    # A process sees a newly renamed device root. Preparing another
    # update durably can discard the only word that opened the old root.
    interrupted = at(Attempt(START, 0).run(), "root.renamed")
    for key in KEYS:
        unsafe = at(Attempt(interrupted, key, omit="startup.device").run(), "prepared")
        refusal(unsafe.disk)
        safe = at(Attempt(interrupted, key).run(), "prepared")
        check(inspect(safe.disk) == (255, 254), "device sync control")

    # A process sees cleanup of packet 0. Power loss during the next
    # rename could preserve both tags if cleanup was never stabilized.
    tagged = at(Attempt(START, 0).run(), "delivered")
    interrupted = at(Attempt(tagged, 32).run(), "normalize.renamed")
    unsafe = at(Attempt(interrupted, 32, omit="startup.host").run(), "prepare.renamed")
    both = Image((unsafe.disk.packets[0], unsafe.visible.packets[1]), unsafe.disk.root)
    check(both in power_images(unsafe.disk, unsafe.visible), "control outside model")
    refusal(both)
    safe = at(Attempt(interrupted, 32).run(), "prepare.renamed")
    for image in power_images(safe.disk, safe.visible):
        check(inspect(image) == (255, 254), "host sync control")
    print("Three omitted-barrier controls confirmed refusal. Stabilized retries recovered.")


if __name__ == "__main__":
    controls()
    explore()
