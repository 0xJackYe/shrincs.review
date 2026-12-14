#!/usr/bin/env python3
"""Clean-room stdlib check for FND-031230.

Recomputes the stateless H_msg_sl digests and 36-bit TREE values (verify.clsp
L107-109) across all three positive stateless fixtures in vectors.json of
bramcohen/chialisp-shrincs at commit 285fd6f38ae30e5a55eb55da69b470e6db193ba8.

Proves that 8 of the 36 TREE bits are constant across every positive stateless
fixture:
  - Always 0: bits [2, 8, 33, 34] (mask 0x0600000104)
  - Always 1: bits [3, 17, 28, 31] (mask 0x090020008)

In particular, bit 8 = 0 in all three fixtures (layer-1 leaves are 88, 107, 185,
all < 256), so masking layer-1 leaf to 8 bits (50% rejection), clearing all 4
always-0 bits (0x0fffffffff -> 0x09fffffefb, 93.75% rejection), or fixing all 8
constant bits (99.61% rejection) produces identical TREE values on every positive
stateless fixture in vectors.json.
"""

import hashlib

# Exact (name, public_key, message_hash, sig[1:17] = R) from vectors.json (Apache-2.0)
FIXTURES = [
    (
        "0-255-None",
        "202122232425262728292a2b2c2d2e2f017bd5a63a0ec4689a6e7ab02a58182b38033ed2e491f21b70e06ea41c20e540",
        "6d3d26a57bdd5023c0016a8bdd435020b62707bd8aeeff2f6c3d4154386ae1e2",
        "7be3a872521137efef807216c593ad49",
    ),
    (
        "stateless-0",
        "202122232425262728292a2b2c2d2e2f017bd5a63a0ec4689a6e7ab02a58182b3a5ab60a0756e48b3191768bdb637e33",
        "0000000000000000000000000000000000000000000000000000000000000000",
        "1aae0af4ada1cd26c5095555ca76a75c",
    ),
    (
        "stateless-255",
        "202122232425262728292a2b2c2d2e2f017bd5a63a0ec4689a6e7ab02a58182b3a5ab60a0756e48b3191768bdb637e33",
        "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff",
        "aa08d0c80c94c5c1dbd787a79360ff54",
    ),
]


def compute_digest(pk_hex: str, msg_hex: str, r_hex: str) -> bytes:
    pk = bytes.fromhex(pk_hex)
    seed, sl_root, sf_root = pk[0:16], pk[16:32], pk[32:48]
    msg = bytes.fromhex(msg_hex)
    r = bytes.fromhex(r_hex)
    inner = hashlib.sha256(r + seed + sl_root + b"\x00\x00" + sf_root + msg).digest()
    return hashlib.sha256(r + seed + inner + b"\x00\x00\x00\x00").digest()


def main() -> None:
    trees = []
    for name, pk_hex, msg_hex, r_hex in FIXTURES:
        d = compute_digest(pk_hex, msg_hex, r_hex)
        tree_raw = int.from_bytes(d[17:22], "big")
        tree = tree_raw & 0x0FFFFFFFFF
        l1 = tree & 511
        l2 = (tree >> 9) & 511
        l3 = (tree >> 18) & 511
        l4 = (tree >> 27) & 511
        trees.append((name, tree_raw, tree))
        print(f"{name:14s}: TREE=0x{tree:09x} L1={l1:3d} L2={l2:3d} L3={l3:3d} L4={l4:3d}")

    always_zero = [b for b in range(36) if all(((t >> b) & 1) == 0 for _, _, t in trees)]
    always_one = [b for b in range(36) if all(((t >> b) & 1) == 1 for _, _, t in trees)]
    assert always_zero == [2, 8, 33, 34], f"unexpected always_zero: {always_zero}"
    assert always_one == [3, 17, 28, 31], f"unexpected always_one: {always_one}"
    print(f"Always-0 TREE bits (4): {always_zero}")
    print(f"Always-1 TREE bits (4): {always_one}")

    mutants = {
        "l1_8bit_mask (0x0ffffffeff, 50.00% fail)": lambda raw: raw & 0x0FFFFFFEFF,
        "clear_4_zero_bits (0x09fffffefb, 93.75% fail)": lambda raw: raw & 0x09FFFFFEFB,
        "fix_all_8_bits (99.61% fail)": lambda raw: (raw & 0x09FFFFFEFB) | 0x090020008,
    }
    for mname, fn in mutants.items():
        for name, raw, expected in trees:
            assert fn(raw) == expected, f"{mname} differed on {name}"
        print(f"  mutant {mname}: EXACT MATCH on all 3 stateless fixtures")


if __name__ == "__main__":
    main()
