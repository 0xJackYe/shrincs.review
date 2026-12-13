#!/usr/bin/env python3
"""Custom-key stateful SHRINCS vectors for the node at d8b78453. My own script (MIT, as this repository). A key is one WOTS+C leaf placed at any
height and index, with made-up sibling nodes, so that the walk in fxmss_pubkey_from_sig ends in its sf_root.
Uses the node tree's own Python primitives. Regtest-style test keys from fixed seeds; nothing is signed twice."""
import hashlib, sys
sys.path.insert(0, sys.argv[1] + "/test/functional")  # argument: a checkout of shrincsnet/bitcoin-dev at d8b78453
from test_framework.crypto import shrincs as S

M64 = 2**64 - 1

def rnd(tag, n=16):
    return hashlib.sha256(b"claude forge " + tag.encode()).digest()[:n]

def make(name, depth, index, msg=b"\x01" * 32, ctx=b""):
    """A key whose only leaf is at `depth` with wire index `index`, and one signature by it."""
    h = S.FXMSS_HEIGHT - depth
    pk_seed, sl_root = rnd(name + " seed"), rnd(name + " slroot")
    sks = [rnd(f"{name} sk {i}") for i in range(S.WOTS_C_CHAIN_COUNT)]
    wots_pk = S.T_sf(pk_seed, S.WotsCPk(h, index), b"".join(S.wots_c_chain_iter(sk, 0, 15, pk_seed, h, index, i) for i, sk in enumerate(sks)))
    auth = [rnd(f"{name} auth {l}") for l in range(depth)]
    node = wots_pk
    for level in range(depth):
        anc = (index >> level) if level < 64 else 0
        parent = S.FxmssTree(h + level + 1, anc >> 1)
        node = S.H(pk_seed, parent, node + auth[level] if anc % 2 == 0 else auth[level] + node)
    sf_root = node
    R = rnd(name + " R")
    bound = bytes([0, len(ctx)]) + ctx + sl_root + msg
    digest = S.H_msg_sf(R, pk_seed, sf_root, h, index, bound)
    counter, idx = S.wots_c_grind_to_constant_sum(pk_seed, digest, h, index)
    chains = b"".join(S.wots_c_chain_iter(sk, 0, idx[i], pk_seed, h, index, i) for i, sk in enumerate(sks))
    size = (min(depth, 64) + 7) // 8
    sig = bytes([h]) + R + index.to_bytes(size, "big") + counter.to_bytes(2, "big") + chains + b"".join(auth)
    pub = pk_seed + sl_root + sf_root
    return name, pub, msg, ctx, sig

CASES = [
    # in range: must verify everywhere
    ("in-range depth 1 index 1", 1, 1),
    ("in-range depth 4 index 15", 4, 15),
    ("in-range depth 9 index 511", 9, 511),
    ("in-range depth 63 index 2^63-1", 63, 2**63 - 1),
    ("in-range depth 64 index 2^63 (bit 63 set)", 64, 2**63),
    ("in-range depth 64 index 2^64-1", 64, M64),
    ("in-range depth 65 index 2^63+5", 65, 2**63 + 5),
    ("in-range depth 70 index 2^64-2", 70, M64 - 1),
    ("in-range depth 255 index 2^64-1", 255, M64),
    ("in-range depth 255 index 0", 255, 0),
    # out of range: the wire index does not fit the depth
    ("out-of-range depth 1 index 2", 1, 2),
    ("out-of-range depth 1 index 3", 1, 3),
    ("out-of-range depth 1 index 255", 1, 255),
    ("out-of-range depth 4 index 16", 4, 16),
    ("out-of-range depth 4 index 255", 4, 255),
    ("out-of-range depth 9 index 512", 9, 512),
    ("out-of-range depth 9 index 65535", 9, 65535),
    ("out-of-range depth 33 index 2^33", 33, 2**33),
    ("out-of-range depth 63 index 2^63", 63, 2**63),
    ("out-of-range depth 63 index 2^64-1", 63, M64),
]
with open("forged.txt", "w") as f:
    for name, depth, index in CASES:
        _, pub, msg, ctx, sig = make(name, depth, index)
        ref = S.shrincs_verify(msg, sig, ctx, pub)
        f.write(f"{name.replace(' ', '_')} {int(ref)} {pub.hex()} {msg.hex()} {ctx.hex() or '-'} {sig.hex()}\n")
        print(f"{name:46s} sig {len(sig):5d} bytes  node's Python shrincs_verify: {ref}")
