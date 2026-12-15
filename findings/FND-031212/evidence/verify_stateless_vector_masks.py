#!/usr/bin/env python3
"""Clean-room stdlib check for FND-031212.

Independently implements R1 PRF_msg_sl and H_msg_sl from SHRINCS.md (CC0-1.0 or MIT)
for fixture 4 (the sole stateless row in vectors/signatures_valid.csv at
PIN-R1-bip-vectors, commit 4a01ad55578d83931ffa4b29f6a8931691725a12) and checks
four mutated digest slicers:
  1. leaf_8bit:  reads 1 byte (digest[23] / & 0xff) instead of 9 bits (& 0x1ff)
  2. tree_37bit: masks tree to 37 bits (& ((1<<37)-1)) instead of 36 bits
  3. tree_38bit: masks tree to 38 bits (& ((1<<38)-1)) instead of 36 bits
  4. tree_39bit: masks tree to 39 bits (& ((1<<39)-1)) instead of 36 bits

All four mutants reproduce the exact (tree, leaf) pair (0xc36ec822e, 20) on
fixture 4 — and therefore match both official fingerprints — while failing on
50%, 50%, 75%, and 87.5% of uniformly random stateless digests respectively.
"""

import hashlib
import hmac

# Public test-vector secret-key fields for fixture 4 (UXMSS depth 6, stateless)
SK_PRF = bytes.fromhex("d46620508f040f53774de8070795a061")
PK_SEED = bytes.fromhex("759a6b5e090187b5ec68cd47e03b7339")
SL_ROOT = bytes.fromhex("b001fdf281e15e0cdf8f43c54ebc8a96")
SF_ROOT = bytes.fromhex("08aaad9493ab2c607c3c3addfa746b6b")
MESSAGE = b"hello"
CTX = b""


def r1_stateless_digest(sk_prf: bytes, pk_seed: bytes, sl_root: bytes, sf_root: bytes, msg: bytes, ctx: bytes) -> bytes:
    contextualized = b"\x00" + bytes([len(ctx)]) + ctx + sf_root + msg
    # opt_rand = None -> defaults to pk_seed per SHRINCS.md
    r_sl = hmac.new(sk_prf, pk_seed + contextualized, hashlib.sha256).digest()[:16]
    inner = hashlib.sha256(r_sl + pk_seed + sl_root + contextualized).digest()
    return hashlib.sha256(r_sl + pk_seed + inner + b"\x00\x00\x00\x00").digest()


def decode_reference(digest: bytes) -> tuple[int, int]:
    tree = int.from_bytes(digest[17:22], "big") & ((1 << 36) - 1)
    leaf = int.from_bytes(digest[22:24], "big") & ((1 << 9) - 1)
    return tree, leaf


def main() -> None:
    digest = r1_stateless_digest(SK_PRF, PK_SEED, SL_ROOT, SF_ROOT, MESSAGE, CTX)
    ref_tree, ref_leaf = decode_reference(digest)
    tree_raw = int.from_bytes(digest[17:22], "big")
    leaf_raw = int.from_bytes(digest[22:24], "big")

    print(f"fixture 4 digest = {digest.hex()}")
    print(f"  digest[17:22] = 0x{tree_raw:010x} (top 4 bits = {tree_raw >> 36:04b}) -> tree = 0x{ref_tree:09x}")
    print(f"  digest[22:24] = 0x{leaf_raw:04x} -> leaf = {ref_leaf} (0b{ref_leaf:09b})")
    layer_leaves = [ref_leaf] + [(ref_tree >> (9 * i)) & 0x1FF for i in range(4)]
    print(f"  hypertree layer leaves L0..L4 = {layer_leaves}")

    mutants = {
        "leaf_8bit (50.0% fail)": lambda d: (decode_reference(d)[0], int.from_bytes(d[22:24], "big") & 0xFF),
        "tree_37bit (50.0% fail)": lambda d: (int.from_bytes(d[17:22], "big") & ((1 << 37) - 1), decode_reference(d)[1]),
        "tree_38bit (75.0% fail)": lambda d: (int.from_bytes(d[17:22], "big") & ((1 << 38) - 1), decode_reference(d)[1]),
        "tree_39bit (87.5% fail)": lambda d: (int.from_bytes(d[17:22], "big") & ((1 << 39) - 1), decode_reference(d)[1]),
    }

    for name, fn in mutants.items():
        got = fn(digest)
        assert got == (ref_tree, ref_leaf), f"{name} unexpectedly differed"
        print(f"  mutant {name:24s}: EXACT MATCH on fixture 4 -> matches official fingerprints")

    # Verify exact failure rates over 10,000 synthetic digests
    n = 10_000
    for name, fn in mutants.items():
        mismatches = 0
        for i in range(n):
            d = hashlib.sha256(f"probe-{i}".encode()).digest()
            if fn(d) != decode_reference(d):
                mismatches += 1
        print(f"  empirical mismatch rate for {name}: {mismatches}/{n} ({100.0 * mismatches / n:.2f}%)")


if __name__ == "__main__":
    main()
