#!/usr/bin/env python3
"""Real SHRINCS signatures in the arrangement alignment_model.py predicts.

Written for shrincs.review (TASK-022328). The signing loop and the state store
are the own model in alignment_model.py (same directory). The signatures are
made and verified by the unchanged R1 reference implementation, impl/shrincs.py
of SHRINCS/shrincs-bip at 4a01ad55578d83931ffa4b29f6a8931691725a12 (git blob
414ed01cf03ab909cc4c3e1e248b890a33d9b04b), loaded from the path given on the
command line. Nothing of it is copied here.

Note on versions: bdk-dev's own crate follows an older draft (ab78e53), so its
signature bytes can differ from these. What is shown does not depend on that:
which counter signs which input is decided by the wallet loop and the store,
and both drafts select the leaf from the counter in the same way
(crates/shrincs/src/lib.rs L226-249 against shrincs_sf_leaf_select).

Run: python3 -I reference_run.py /path/to/impl/shrincs.py
"""
import hashlib
import importlib.util
import random
import statistics
import sys
import os
from math import log2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alignment_model as model  # noqa: E402

spec = importlib.util.spec_from_file_location("shrincs_ref", sys.argv[1])
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)

CTX = b""  # TAPSCRIPT_CONTEXT, src/shrincs/mod.rs L108
W = 2 ** ref.WOTS_C_CHAIN_BITS
CHAINS = ref.WOTS_C_CHAIN_COUNT
TARGET = ref.WOTS_C_CONSTANT_SUM


class RefSigner(model.Signer):
    """The model's signer, but the signature is a real one from the reference."""

    def __init__(self, name, structure, store, released, seckey):
        super().__init__(name, structure, store, released)
        self.seckey = seckey

    def sign_message(self, message):
        counter = self.store.reserve(self.structure)
        raw = ref.shrincs_sign(bytes.fromhex(message), CTX, self.seckey, counter, None)
        assert isinstance(raw, bytes)
        position = None if counter is None else self.structure.leaf_position(counter)
        sig = {"position": position, "message": message, "by": self.name, "raw": raw}
        self.released.append(sig)
        return sig


def header(raw):
    """(leaf_index, leaf_height) as shrincs_verify reads them from the signature."""
    height = raw[0]
    depth = ref.FXMSS_HEIGHT - height
    size = ref.ceildiv(min(depth, ref.FXMSS_INDEX_BITS), 8)
    return ref.from_bytes(raw[17:17 + size]), height, size


def wots_indexes(raw, message, pubkey):
    """The 32 hash chain indexes the WOTS+C part of a stateful signature opens."""
    pk_seed, sl_root, sf_root = pubkey[0:16], pubkey[16:32], pubkey[32:48]
    index, height, size = header(raw)
    bound = ref.to_bytes(0, 1) + ref.to_bytes(len(CTX), 1) + CTX + sl_root + message
    digest = ref.H_msg_sf(raw[1:17], pk_seed, sf_root, height, index, bound)
    fx = raw[17 + size:]
    counter = ref.from_bytes(fx[0:2])
    indexes = ref.wots_c_map_digest(pk_seed, digest, height, index, counter)
    assert indexes is not None
    return list(indexes)


def count_reachable(floor):
    """Constant-sum index sets with every index at or above `floor` (a forger who holds chain
    values at `floor` can walk each chain up, never down)."""
    ways = [0] * (TARGET + 1)
    ways[0] = 1
    for lo in floor:
        nxt = [0] * (TARGET + 1)
        for s, n in enumerate(ways):
            if n:
                for d in range(lo, W):
                    if s + d <= TARGET:
                        nxt[s + d] += n
        ways = nxt
    return ways[TARGET]


def forgery_work_bits(index_sets):
    floor = [min(col) for col in zip(*index_sets)]
    return log2(W ** CHAINS) - log2(count_reachable(floor))


def main():
    # A throwaway key for this run only; the seed is derived from a public label.
    seed = hashlib.sha512(b"shrincs.review TASK-022328 throwaway").digest()[:48]
    structure = model.Structure("unbalanced", 16)  # examples/p2mr_signet.rs L46
    keys = ref.shrincs_keygen(seed, bytes([ref.FXMSS_SHAPE_UNBALANCED, 16]))
    seckey, pubkey = keys
    print(f"public key {pubkey.hex()}")

    released = []
    store_a = model.Store(0)
    store_b = store_a.copy()  # the copy: taken before the job
    a = RefSigner("A", structure, store_a, released, seckey)
    b = RefSigner("B", structure, store_b, released, seckey)

    psbt = model.Psbt("tx1", 4)
    # Use the model's 32-byte message as the signature message.
    psbt.bad_sighash_input = 2
    try:
        model.sign_pqc(psbt, a)
    except model.SighashError:
        print("A: stopped with an error at input 2; inputs 0 and 1 keep their signatures")
    psbt.bad_sighash_input = None

    # B checks what is already there with the reference verifier, as sign_pqc does with
    # bdk_shrincs::verify, then signs the rest.
    for (i, slot), sig in psbt.sigs.items():
        assert ref.shrincs_verify(bytes.fromhex(psbt.message(i, slot)), sig["raw"], CTX, pubkey)
    model.sign_pqc(psbt, b)

    print("\nThe finished transaction")
    for (i, slot), sig in sorted(psbt.sigs.items()):
        message = bytes.fromhex(psbt.message(i, slot))
        ok = ref.shrincs_verify(message, sig["raw"], CTX, pubkey)
        index, height, _ = header(sig["raw"])
        print(f"  input {i}: by {sig['by']}, {len(sig['raw'])} bytes, leaf index {index} height {height}, "
              f"message {message.hex()[:16]}..., shrincs_verify = {ok}")
        assert ok

    print("\nLeaves that signed two different messages in this one transaction")
    by_leaf = {}
    for (i, slot), sig in sorted(psbt.sigs.items()):
        by_leaf.setdefault(header(sig["raw"])[:2], []).append((i, sig))
    works = []
    for leaf, entries in sorted(by_leaf.items(), reverse=True):
        if len(entries) < 2:
            continue
        sets = [wots_indexes(s["raw"], bytes.fromhex(s["message"]), pubkey) for _, s in entries]
        assert all(sum(x) == TARGET for x in sets)
        bits = forgery_work_bits(sets)
        works.append(bits)
        print(f"  leaf index {leaf[0]} height {leaf[1]}: inputs {[i for i, _ in entries]}, "
              f"sum of the lower index per chain {sum(min(c) for c in zip(*sets))} of {TARGET}, "
              f"expected H_grind calls to forge with this leaf 2^{bits:.2f}")
    print(f"  cheapest of the {len(works)} leaves: 2^{min(works):.2f}")

    # Sanity checks of the work figure.
    all_sets = count_reachable([0] * CHAINS)
    print(f"\nChecks: constant-sum index sets {all_sets} = 2^{log2(all_sets):.2f} of 2^{4 * CHAINS}")
    rng = random.Random(22328)

    def random_set():
        while True:
            x = [rng.randrange(W) for _ in range(CHAINS)]
            if sum(x) == TARGET:
                return x

    sample = [forgery_work_bits([random_set(), random_set()]) for _ in range(2000)]
    print(f"2,000 random pairs of constant-sum index sets: median 2^{statistics.median(sample):.2f} "
          f"(merged records report about 2^38.5 for two signatures on one leaf)")
    best2 = [min(forgery_work_bits([random_set(), random_set()]) for _ in range(2)) for _ in range(1000)]
    best4 = [min(forgery_work_bits([random_set(), random_set()]) for _ in range(4)) for _ in range(500)]
    print(f"cheapest of 2 such leaves: median 2^{statistics.median(best2):.2f}; "
          f"of 4: median 2^{statistics.median(best4):.2f}")
    three = [forgery_work_bits([random_set(), random_set(), random_set()]) for _ in range(2000)]
    four = [forgery_work_bits([random_set() for _ in range(4)]) for _ in range(2000)]
    print(f"three signatures on one leaf: median 2^{statistics.median(three):.2f}; "
          f"four: median 2^{statistics.median(four):.2f}")


if __name__ == "__main__":
    main()
