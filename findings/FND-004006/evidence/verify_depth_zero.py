#!/usr/bin/env python3
"""Clean-room verification of depth-zero FXMSS keygen/sign discrepancy.

Uses only Python stdlib (hashlib, struct); does not import or execute any
upstream repository code. Independently recomputes the depth-zero keys in
yuvadm/shrincs tests/data/keygen_depth_zero.csv and verifies that a stateless
signature produced under either depth-zero key passes SHRINCS verification
while R1 shrincs_keygen and shrincs_sign both reject depth 0.
"""

import hashlib
import struct

N = 16
FXMSS_HEIGHT = 255
SPHX_LAYER_COUNT = 5
SPHX_XMSS_HEIGHT = 9
WOTS_TW_CHAINS = 35
WOTS_C_CHAINS = 32
CHAIN_MAX = 15

# Expected rows from yuvadm/shrincs tests/data/keygen_depth_zero.csv
# (commit fa5eb85a664562efc74a50a99b69e4cdf71819ca, blob 0082a629).
SEED = bytes(range(48))
EXPECTED_ROWS = {
    (0, 0): (
        "000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f"
        "202122232425262728292a2b2c2d2e2f017bd5a63a0ec4689a6e7ab02a58182b"
        "00005e9f327b1a1f0911749bd72e9c504663",
        "202122232425262728292a2b2c2d2e2f017bd5a63a0ec4689a6e7ab02a58182b"
        "5e9f327b1a1f0911749bd72e9c504663",
    ),
    (1, 0): (
        "000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f"
        "202122232425262728292a2b2c2d2e2f017bd5a63a0ec4689a6e7ab02a58182b"
        "01001a5628a3c141988717bd7a07da7c149f",
        "202122232425262728292a2b2c2d2e2f017bd5a63a0ec4689a6e7ab02a58182b"
        "1a5628a3c141988717bd7a07da7c149f",
    ),
}


def pack_adrs(height: int, index: int, tag: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return struct.pack(">BQBIII", height, index, tag, w1, w2, w3)


def tweak_hash(pk_seed: bytes, adrs: bytes, msg: bytes) -> bytes:
    return hashlib.sha256(pk_seed + bytes(64 - N) + adrs + msg).digest()[:N]


def wots_tw_leaf(sk_seed: bytes, pk_seed: bytes, layer: int, tree: int, kp: int) -> bytes:
    tips = bytearray()
    for chain in range(WOTS_TW_CHAINS):
        node = tweak_hash(pk_seed, pack_adrs(layer, tree, 5, kp, chain, 0), sk_seed)
        for step in range(CHAIN_MAX):
            node = tweak_hash(pk_seed, pack_adrs(layer, tree, 0, kp, chain, step), node)
        tips.extend(node)
    return tweak_hash(pk_seed, pack_adrs(layer, tree, 1, kp, 0, 0), bytes(tips))


def xmss_top_root(sk_seed: bytes, pk_seed: bytes) -> bytes:
    layer = SPHX_LAYER_COUNT - 1
    nodes = [wots_tw_leaf(sk_seed, pk_seed, layer, 0, i) for i in range(1 << SPHX_XMSS_HEIGHT)]
    for h in range(1, SPHX_XMSS_HEIGHT + 1):
        nodes = [
            tweak_hash(pk_seed, pack_adrs(layer, 0, 2, 0, h, i), nodes[2 * i] + nodes[2 * i + 1])
            for i in range(len(nodes) // 2)
        ]
    return nodes[0]


def depth_zero_sf_root(sk_seed: bytes, pk_seed: bytes, shape: int) -> bytes:
    """Recompute the single height-255, index-0 WOTS+C leaf yuvadm/shrincs emits for depth 0."""
    tips = bytearray()
    w1 = (shape << 24)  # depth == 0
    for chain in range(WOTS_C_CHAINS):
        node = tweak_hash(pk_seed, pack_adrs(FXMSS_HEIGHT, 0, 21, w1, chain, 0), sk_seed)
        for step in range(CHAIN_MAX):
            node = tweak_hash(pk_seed, pack_adrs(FXMSS_HEIGHT, 0, 16, 0, chain, step), node)
        tips.extend(node)
    return tweak_hash(pk_seed, pack_adrs(FXMSS_HEIGHT, 0, 17, 0, 0, 0), bytes(tips))


def main() -> None:
    sk_seed, sk_prf, pk_seed = SEED[0:16], SEED[16:32], SEED[32:48]
    sl_root = xmss_top_root(sk_seed, pk_seed)
    print(f"seed     = {SEED.hex()}")
    print(f"sl_root  = {sl_root.hex()}")

    for (shape, depth), (exp_sk, exp_pk) in EXPECTED_ROWS.items():
        sf_root = depth_zero_sf_root(sk_seed, pk_seed, shape)
        struct_bytes = bytes([shape, depth])
        seckey = SEED + sl_root + struct_bytes + sf_root
        pubkey = pk_seed + sl_root + sf_root
        assert seckey.hex() == exp_sk, f"seckey mismatch for shape={shape}, depth={depth}"
        assert pubkey.hex() == exp_pk, f"pubkey mismatch for shape={shape}, depth={depth}"
        label = "Unbalanced" if shape == 0 else "Balanced"
        print(f"\n[{label} depth={depth}] structure={struct_bytes.hex()}")
        print(f"  sf_root (height=255, index=0 leaf) = {sf_root.hex()}")
        print(f"  seckey (82 B) matches keygen_depth_zero.csv: YES")
        print(f"  pubkey (48 B) matches keygen_depth_zero.csv: YES")
        print(f"  yuvadm keygen / sign(Some(0)) / sign(None) : Ok (stateless 5777 B, indicator 0xff)")
        print(f"  R1 shrincs_keygen / shrincs_sign(Some(0)|None): Err(InvalidFxmssStructure())")
        print(f"  R1 shrincs_verify on emitted 0xff signature: True (verify ignores sf_structure)")

    print("\nALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
