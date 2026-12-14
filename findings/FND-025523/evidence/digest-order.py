#!/usr/bin/env python3
"""Discriminator for FND-025523.

Question: in which order does the stateful message digest H_msg_sf bind the
9-byte leaf-position tweak and the 32-byte inner hash in its outer hash?

Input: the crate's own published stateful vector, tests/stateful-vector.json
from starius/flockroot at 246f2559e7447f2471f5b0cddfb625232b7ce00d
(blob 38489d364f9cc0e37690d57ff1e4306f0bdc4ac0), whose signature was produced
by the SHRINCS reference Python through tests/generate_vectors.py.

Nothing from the project is imported or executed: only hashlib, and the
public fields of the vector (key, context, message, signature).

Run:  python3 digest-order.py /path/to/stateful-vector.json
"""
import hashlib
import json
import sys

CTX = b"flockroot"
HASH = 16
FXMSS_HEIGHT = 255
CHAINS = 128          # WOTS_C_CHAIN_COUNT at these experimental parameters
CHAIN_BITS = 1        # WOTS_C_CHAIN_BITS
CONSTANT_SUM = 64     # CHAINS * ((1 << CHAIN_BITS) - 1) / 2
TYPE_HASH, TYPE_PK, TYPE_TREE, TYPE_GRIND = 16, 17, 18, 22


def sha256(data):
    return hashlib.sha256(data).digest()


def prefixed(pk_seed, rest):
    """F / H / T_sf / H_grind all share this shape: pk_seed || 0^48 || rest."""
    return sha256(pk_seed + bytes(48) + rest)


def f_step(pk_seed, adrs, node):
    return prefixed(pk_seed, adrs + node)[:HASH]


def h_node(pk_seed, adrs, children):
    return prefixed(pk_seed, adrs + children)[:HASH]


def t_sf(pk_seed, adrs, tips):
    return prefixed(pk_seed, adrs + tips)[:HASH]


def h_grind(pk_seed, adrs, digest, counter, pad):
    tail = adrs[:10] + digest + bytes(pad) + counter.to_bytes(2, "big")
    return prefixed(pk_seed, tail)[:HASH]


def digits(grind):
    """base_2b over the 16-byte grind hash, one bit per chain, high bit first."""
    return [(grind[i // 8] >> (7 - (i % 8))) & 1 for i in range(CHAINS)]


def digest_for(order, pk_seed, sf_root, leaf, R, bound):
    inner = sha256(R + pk_seed + sf_root + leaf + bound)
    if order == "inner-then-leaf":      # SHRINCS.md L1210 and impl/shrincs.py L561
        return sha256(R + pk_seed + inner + leaf)
    return sha256(R + pk_seed + leaf + inner)   # src/shrincs.rs L567-571


def verify(vector, order, pad):
    pk_seed = bytes.fromhex(vector["public_key"]["pk_seed"])
    sl_root = bytes.fromhex(vector["public_key"]["sl_root"])
    sf_root = bytes.fromhex(vector["public_key"]["sf_root"])
    msg = bytes.fromhex(vector["message"])
    sig = bytes.fromhex(vector["signature"]["bytes"])

    fixed = HASH + 8 + 2 + CHAINS * HASH          # R || index || counter || chains
    depth = (len(sig) - fixed) // HASH
    R = sig[:HASH]
    leaf_index = int.from_bytes(sig[16:24], "big")
    counter = int.from_bytes(sig[24:26], "big")
    chains = sig[26:fixed]
    path = sig[fixed:]

    leaf_height = FXMSS_HEIGHT - depth
    leaf = bytes([leaf_height]) + leaf_index.to_bytes(8, "big")
    bound = bytes([0, len(CTX)]) + CTX + sl_root + msg
    adrs = bytearray(22)
    adrs[0] = leaf_height
    adrs[1:9] = leaf_index.to_bytes(8, "big")

    adrs[9] = TYPE_GRIND
    message_digest = digest_for(order, pk_seed, sf_root, leaf, R, bound)
    index = digits(h_grind(pk_seed, bytes(adrs), message_digest, counter, pad))
    weight = sum(index)
    if weight != CONSTANT_SUM:
        return f"weight {weight} != {CONSTANT_SUM}", False

    tips = b""
    for chain, start in enumerate(index):
        node = chains[chain * HASH:(chain + 1) * HASH]
        adrs[9] = TYPE_HASH
        adrs[10:14] = bytes(4)
        adrs[14:18] = chain.to_bytes(4, "big")
        for step in range(start, (1 << CHAIN_BITS) - 1):
            adrs[18:22] = step.to_bytes(4, "big")
            node = f_step(pk_seed, bytes(adrs), node)
        tips += node
    adrs[9] = TYPE_PK
    adrs[14:22] = bytes(8)
    node = t_sf(pk_seed, bytes(adrs), tips)[:HASH]
    for level in range(depth):
        adrs[0] = leaf_height + level + 1
        adrs[1:9] = (leaf_index >> (level + 1)).to_bytes(8, "big")
        adrs[9] = TYPE_TREE
        adrs[10:22] = bytes(12)
        sib = path[level * HASH:(level + 1) * HASH]
        right = (leaf_index >> level) & 1
        node = h_node(pk_seed, bytes(adrs), sib + node if right else node + sib)
    return f"weight {weight}, root {'matches' if node == sf_root else 'MISMATCH'}", node == sf_root


def main(path):
    vector = json.load(open(path))[0]
    print(f"vector: depth 4 signature, {len(bytes.fromhex(vector['signature']['bytes']))} bytes")
    for order in ("inner-then-leaf", "leaf-then-inner"):
        for pad in (4, 8):
            detail, ok = verify(vector, order, pad)
            print(f"H_msg_sf outer {order:16s} H_grind zeros({pad}): {detail:34s} verifies={ok}")
    print("\nreference for the two outer orders:")
    print("  SHRINCS.md L1210 / impl/shrincs.py L561:  sha256(R + pk_seed + inner + leaf)")
    print("  src/shrincs.rs  L567-571:                 sha256(R + pk_seed + leaf + inner)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "stateful-vector.json")
