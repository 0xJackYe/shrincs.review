#!/usr/bin/env python3
"""Own model of the counter handling in bdk-dev's SHRINCS PSBT signers.

Written for shrincs.review (TASK-022328). Standard library only. It imports and
runs no bdk-dev code: it restates, line by line, the control flow of

  shrincsnet/bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab
    src/p2mr/mod.rs        sign_pqc                    L400-474
    src/shrincs/signer.rs  ShrincsSigner::sign_message L242-269
    src/shrincs/state.rs   KeyState, reserve           L36-51, L326-346
    crates/shrincs/src/lib.rs  Structure::leaf_position L226-249

and then counts, for a multi-input PSBT signed by a first signer ("A") that
stops partway and finished by a second signer ("B") whose state store is a copy
of A's store, how many WOTS+C leaves end up signing two different messages.

Cryptography is abstracted: a signature is the triple (leaf position, message,
key), which is all the counter logic looks at. `verify` is "the message is the
one the signature was made for", which is what bdk_shrincs::verify decides for
an honest signature. Real signatures are in reference_run.py.

Run: python3 alignment_model.py
"""
import copy
import hashlib
import itertools

FXMSS_HEIGHT = 255


class Structure:
    """crates/shrincs/src/lib.rs L226-249 (leaf_position)."""

    def __init__(self, shape, depth):
        self.shape, self.depth = shape, depth

    def leaf_position(self, ctr):
        if self.depth == 0:
            return None
        if self.shape == "unbalanced":
            if ctr == self.depth:
                return (0, FXMSS_HEIGHT - self.depth)
            if ctr < self.depth:
                return (1, FXMSS_HEIGHT - 1 - ctr)
            return None
        if self.depth >= 64 or ctr < (1 << self.depth):
            return (ctr, FXMSS_HEIGHT - self.depth)
        return None

    def capacity(self):
        if self.depth == 0:
            return 0
        return self.depth + 1 if self.shape == "unbalanced" else 1 << self.depth

    def counter_of(self, position):
        """Inverse of leaf_position; what a signer can read back from a signature header."""
        index, height = position
        if self.shape == "unbalanced":
            return self.depth if index == 0 else FXMSS_HEIGHT - 1 - height
        return index


class StoreError(Exception):
    pass


class SighashError(Exception):
    pass


class Store:
    """FileStateStore for one key: the file holds `next=N` or `exhausted` (state.rs L275-346)."""

    def __init__(self, next_counter=0):
        self.state = ("next", next_counter)
        self.reservations = 0  # counters handed out
        self.calls = 0  # calls to reserve, stateless answers included
        self.fail_at_call = None  # inject a store error at the n-th call to reserve
        self.on_reserve = None  # hook, used to take a snapshot mid-job
        self.guard_trips = 0

    def reserve(self, structure):
        if self.fail_at_call is not None and self.calls == self.fail_at_call:
            # state.rs L331 (Locked) or L340-344 (the write failed and the lock file stays):
            # no counter is returned.
            raise StoreError("store error; no counter returned")
        self.calls += 1
        if self.state == "exhausted":
            return None
        counter = self.state[1]
        if structure.leaf_position(counter) is None:
            self.state = "exhausted"
            return None
        nxt = counter + 1
        self.state = ("next", nxt) if structure.leaf_position(nxt) is not None else "exhausted"
        self.reservations += 1
        if self.on_reserve:
            self.on_reserve(self)
        return counter

    def mark_exhausted(self):
        self.state = "exhausted"

    def copy(self):
        c = copy.copy(self)
        c.on_reserve = None
        c.fail_at_call = None
        return c


class Signer:
    """ShrincsSigner with a store (signer.rs L242-269): reserve first, then sign."""

    def __init__(self, name, structure, store, released):
        self.name, self.structure, self.store, self.released = name, structure, store, released

    def sign_message(self, message):
        counter = self.store.reserve(self.structure)
        position = None if counter is None else self.structure.leaf_position(counter)
        sig = {"position": position, "message": message, "by": self.name}
        self.released.append(sig)  # the signature leaves the signer inside the PSBT
        return sig


def verify(sig, message):
    return sig["message"] == message


class Psbt:
    """k inputs that spend the same one-address wallet; `slots` PQC keys of ours per input."""

    def __init__(self, tx, k, slots=1):
        self.tx, self.k, self.slots = tx, k, slots
        self.sigs = {}
        self.bad_sighash_input = None  # per-input sighash error (psbt_sighash_type / p2mr_sighash)

    def message(self, i, slot):
        # Stands for p2mr_sighash: BIP 341 commits to the input (index or outpoint) and the
        # extension commits to the leaf hash and key_version, so every (input, slot) differs.
        return hashlib.sha256(f"{self.tx}|{i}|{slot}".encode()).hexdigest()


def sign_pqc(psbt, signer, guard=False):
    """src/p2mr/mod.rs L413-473. With guard=True, the check proposed in the finding runs first."""
    if guard:
        for (i, slot), sig in psbt.sigs.items():
            if sig["position"] is None or not verify(sig, psbt.message(i, slot)):
                continue
            used = signer.structure.counter_of(sig["position"])
            st = signer.store.state
            if st != "exhausted" and used >= st[1]:
                # A valid signature of this key already used a counter the store has not issued:
                # the store is not the key's correct state. Stop using the stateful path.
                signer.store.mark_exhausted()
                signer.store.guard_trips += 1
    signed = []
    for i in range(psbt.k):
        if psbt.bad_sighash_input == i:
            raise SighashError(i)  # L418 / L432-439, before any reservation for this input
        for slot in range(psbt.slots):
            message = psbt.message(i, slot)
            existing = psbt.sigs.get((i, slot))
            if existing is not None and verify(existing, message):
                continue  # L443-451: "Never sign the same message twice"
            sig = signer.sign_message(message)  # L456
            psbt.sigs[(i, slot)] = sig  # L467-469
            signed.append((i, slot))
    return signed


def reused(sigs):
    """Leaf positions that signed two or more different messages."""
    by_pos = {}
    for s in sigs:
        if s["position"] is not None:
            by_pos.setdefault(s["position"], set()).add(s["message"])
    return {p for p, msgs in by_pos.items() if len(msgs) > 1}


def run(k, slots, structure, c0, j, fail, t, handoff, guard=False):
    """A signs until it fails at input j (j == k: no failure). B's store is a copy of A's store
    taken after t of A's reservations in this job. `handoff` says what B is given:
      carried  - A's PSBT as A left it (the signatures added so far remain in the PSBT)
      unsigned - the original unsigned PSBT again
      rebuilt  - a different transaction for the same spend (fee bump, new input order, ...)
    Returns (leaves reused over everything released, leaves reused inside B's final PSBT,
             times the proposed check fired, A's reservations in this job)."""
    released = []
    store_a = Store(c0)
    snapshot = []
    if t == 0:
        snapshot.append(store_a.copy())
    else:
        store_a.on_reserve = lambda s: snapshot.append(s.copy()) if s.reservations == t else None
    a = Signer("A", structure, store_a, released)
    psbt_a = Psbt("tx1", k, slots)
    if j < k:
        if fail == "sighash":
            psbt_a.bad_sighash_input = j
        else:
            store_a.fail_at_call = j * slots
    try:
        sign_pqc(psbt_a, a)
    except (SighashError, StoreError):
        pass
    if not snapshot:
        return None  # A never made t reservations: no such snapshot exists
    b = Signer("B", structure, snapshot[0], released)
    if handoff == "carried":
        psbt_b = copy.deepcopy(psbt_a)
        psbt_b.bad_sighash_input = None  # the coordinator fixed the field, or B's copy never had it
    elif handoff == "unsigned":
        psbt_b = Psbt("tx1", k, slots)
    else:
        psbt_b = Psbt("tx2", k, slots)
    sign_pqc(psbt_b, b, guard=guard)
    return (len(reused(released)), len(reused(psbt_b.sigs.values())), b.store.guard_trips,
            store_a.reservations)


def closed_form(k, slots, structure, c0, j, t, handoff):
    """Leaves reused over everything released, without the proposed check.

    A signed slots 0..a-1 at counters c0..c0+a-1. B keeps s signatures and signs slots s..n-1 at
    counters c0+t, c0+t+1, ... So counter c0+t+i meets slot t+i at A and slot s+i at B: the same
    message only if s == t and the transaction is unchanged."""
    n = k * slots  # signatures the whole PSBT needs
    cap = structure.capacity()
    a = min(j * slots, max(0, cap - c0))  # stateful signatures A released
    s = j * slots if handoff == "carried" else 0  # signatures B keeps
    overlap = max(0, min(n - s, a - t))
    same_message = handoff != "rebuilt" and s == t
    return 0 if same_message else overlap


def several_copies(k, j, copies, structure=None, c0=0):
    """A signs inputs 0..j-1 of a k-input PSBT (one key of ours per input) and stops. Each entry
    of `copies` is (t, handoff): a further signer on a copy of A's store taken after t of A's
    reservations, given the PSBT as in run(). A rebuilt transaction differs for every copy.
    Returns (leaves that signed two or more messages, most messages on one leaf)."""
    structure = structure or Structure("unbalanced", 16)
    released = []
    store_a = Store(c0)
    snaps = {0: store_a.copy()}
    store_a.on_reserve = lambda s: snaps.setdefault(s.reservations, s.copy())
    psbt_a = Psbt("tx1", k)
    psbt_a.bad_sighash_input = j if j < k else None
    try:
        sign_pqc(psbt_a, Signer("A", structure, store_a, released))
    except SighashError:
        pass
    for n, (t, handoff) in enumerate(copies):
        signer = Signer(f"B{n}", structure, snaps[t].copy(), released)
        if handoff == "carried":
            psbt = copy.deepcopy(psbt_a)
            psbt.bad_sighash_input = None
        elif handoff == "unsigned":
            psbt = Psbt("tx1", k)
        else:
            psbt = Psbt(f"rebuilt{n}", k)
        sign_pqc(psbt, signer)
    by_pos = {}
    for sig in released:
        if sig["position"] is not None:
            by_pos.setdefault(sig["position"], set()).add(sig["message"])
    counts = [len(m) for m in by_pos.values()]
    return sum(1 for c in counts if c > 1), max(counts)


def main():
    structures = [Structure("unbalanced", 16), Structure("balanced", 3)]
    checked = mismatches = 0
    worst = {}
    guard_leftover = guard_false_alarm = 0
    for structure in structures:
        cap = structure.capacity()
        for k, slots in itertools.product(range(1, 9), (1, 2)):
            for c0 in sorted({0, 3, cap - 3, cap - 1}):
                for j in range(0, k + 1):
                    for fail in ("sighash", "store"):
                        for t in range(0, j * slots + 1):
                            for handoff in ("carried", "unsigned", "rebuilt"):
                                r = run(k, slots, structure, c0, j, fail, t, handoff)
                                if r is None:
                                    continue
                                total, in_tx, _, a_res = r
                                checked += 1
                                if total != closed_form(k, slots, structure, c0, j, t, handoff):
                                    mismatches += 1
                                if c0 == 0 and structure.shape == "unbalanced" and slots == 1:
                                    key = (handoff, k)
                                    old = worst.get(key, (0, 0, None))
                                    if (total, in_tx) > old[:2]:
                                        worst[key] = (total, in_tx, (j, t))
                                # The proposed check.
                                g = run(k, slots, structure, c0, j, fail, t, handoff, guard=True)
                                if handoff == "carried":
                                    guard_leftover += g[0]
                                    if t == a_res and g[2] > 0:
                                        guard_false_alarm += 1  # the copy equals A's final store
    print(f"cases run: {checked}; model vs closed form mismatches: {mismatches}")
    print(f"with the proposed check, leaves reused in carried cases, summed: {guard_leftover}")
    print(f"with the proposed check, times it fired although the copy equals A's final store: {guard_false_alarm}")

    print("\nWorst case for one retry by one copy (unbalanced depth 16, counter 0, one key per input)")
    print("k = inputs; cell = leaves reused overall / of those, both signatures inside the final")
    print("transaction; (j, t) = inputs A signed, A's reservations already in the copy")
    print(f"{'k':>2}  {'carried PSBT':<22}{'unsigned PSBT again':<24}{'rebuilt transaction':<22}")
    for k in range(1, 9):
        row = []
        for handoff in ("carried", "unsigned", "rebuilt"):
            total, in_tx, jt = worst.get((handoff, k), (0, 0, None))
            row.append(f"{total}/{in_tx} at {jt}" if total else "none")
        print(f"{k:>2}  {row[0]:<22}{row[1]:<24}{row[2]:<22}")

    print("\nOne consistent store (no copy), proposed check switched on")
    bad = trips = runs = 0
    for structure in structures:
        for k, slots in itertools.product(range(1, 9), (1, 2)):
            for j in range(0, k + 1):
                released = []
                store = Store(0)
                a = Signer("A", structure, store, released)
                p = Psbt("tx1", k, slots)
                p.bad_sighash_input = j if j < k else None
                try:
                    sign_pqc(p, a, guard=True)
                except SighashError:
                    pass
                p.bad_sighash_input = None
                sign_pqc(p, a, guard=True)  # retry with the partly signed PSBT, same store
                sign_pqc(p, a, guard=True)  # run again on the fully signed PSBT
                sign_pqc(Psbt("tx1", k, slots), a, guard=True)  # and from the unsigned PSBT
                q = copy.deepcopy(p)
                q.tx = "tx2"  # fee bump that still carries the old signatures
                sign_pqc(q, a, guard=True)
                runs += 1
                bad += len(reused(released))
                trips += store.guard_trips
    print(f"runs: {runs}; leaves reused: {bad}; times the check fired: {trips}")

    print("\nThe example wallet's case: 4 coins at one address, unbalanced depth 16, fresh key.")
    print("A signs inputs 0 and 1, fails at input 2; B has a copy of the store from before the job")
    print("and is handed A's PSBT.")
    released = []
    st = Structure("unbalanced", 16)
    store_a = Store(0)
    copy_b = store_a.copy()
    a, b = Signer("A", st, store_a, released), Signer("B", st, copy_b, released)
    p = Psbt("tx1", 4)
    p.bad_sighash_input = 2
    try:
        sign_pqc(p, a)
    except SighashError:
        pass
    p.bad_sighash_input = None
    sign_pqc(p, b)
    for (i, slot), s in sorted(p.sigs.items()):
        print(f"  input {i}: signed by {s['by']}, counter {st.counter_of(s['position'])}, "
              f"leaf (index, height) = {s['position']}")
    print(f"  leaves that signed two different messages inside this one transaction: "
          f"{len(reused(p.sigs.values()))}")

    print("\nSeveral copies, 4 inputs (leaves that signed two or more messages / most messages on one leaf)")
    rows = [
        ("A signs 2, one copy from before the job gets A's PSBT", 2, [(0, "carried")]),
        ("A signs 2, three such copies get A's PSBT", 2, [(0, "carried")] * 3),
        ("A signs 4, copies lagging by 0 and 1 get the unsigned PSBT", 4, [(0, "unsigned"), (1, "unsigned")]),
        ("A signs 4, copies lagging by 1, 2 and 3 get the unsigned PSBT", 4,
         [(1, "unsigned"), (2, "unsigned"), (3, "unsigned")]),
        ("A signs 4, one copy from before the job signs a rebuilt transaction", 4, [(0, "rebuilt")]),
        ("A signs 4, three such copies each sign their own rebuilt transaction", 4, [(0, "rebuilt")] * 3),
    ]
    for label, j, copies in rows:
        leaves, most = several_copies(4, j, copies)
        print(f"  {label}: {leaves} / {most}")


if __name__ == "__main__":
    main()
