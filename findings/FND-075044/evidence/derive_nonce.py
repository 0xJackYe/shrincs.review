#!/usr/bin/env python3
"""Independently derive the deterministic test nonce from the pinned transcript."""
import hashlib

L = (1 << 446) - 13818066809895115352007386748515426880336692474882178609894547503885
SK = bytes.fromhex("037229262391d3d21972cd792f2c9817389342f74f5babea1f933bdd32f94bb84aae6e93d940dc829a5a6d7dddd922ea9cb306069178011c")
PK = bytes.fromhex("1aeef17b4b0ef2f64f95fece9df016bab3897f7f0157f3254b9d70178ce5b4cb6e248e34825a67f7cb704b211c9df55fe4e07245b0f8d963")
EXPECTED_K = bytes.fromhex("5504650924b9c5b076a664cc8e0be80a763f9ab6e8205c122b2f7e2c1bb01daeac325166b20bee218312560ff2387c6b73c02f1ed280bf3b")
DIGEST = bytes([0x24]) * 32

def expand(tag, chunks, blocks=4):
    tag_hash = hashlib.sha256(tag).digest()
    data = b"".join(chunks)
    return b"".join(hashlib.sha256(tag_hash + tag_hash + data + bytes([i])).digest() for i in range(blocks))

mask = expand(b"decaf448/schnorr/aux", [bytes(32)], 2)[:56]
masked_x = bytes(a ^ b for a, b in zip(SK, mask))
k = int.from_bytes(expand(b"decaf448/schnorr/nonce", [masked_x, PK, DIGEST])[:112], "little") % L
derived_k = k.to_bytes(56, "little")
print(f"mask={mask.hex()}")
print(f"masked_x={masked_x.hex()}")
print(f"derived_k={derived_k.hex()}")
print(f"expected_k={EXPECTED_K.hex()}")
print(f"DERIVED_K_MATCH={derived_k == EXPECTED_K}")
raise SystemExit(0 if derived_k == EXPECTED_K else 1)
