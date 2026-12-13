"""Does an authentic remote state record survive being moved to another key's slot?

Models the mitigation at docs/state.md L171 as an implementer would build it from
the text alone: one wallet-wide symmetric key, one sealed record per key, no
associated data. Then the same store with the key identity bound in the AAD, and
again with a per-key encryption key instead.

No contributor code is imported (protocol F2). stdlib hmac/hashlib only, xor
keystream in counter mode in place of a real AEAD, tag over nonce + ciphertext +
AAD. The shape of the AEAD API is what matters, not the cipher.
"""

from __future__ import annotations

import hashlib
import hmac

MASTER = hashlib.sha256(b"wallet master secret").digest()
C5, C40 = b"\x00\x05", b"\x00\x28"


def seal(key: bytes, aad: bytes, plaintext: bytes) -> bytes:
    nonce = b"\x01" * 16
    stream = b"".join(hashlib.sha256(key + nonce + bytes([i])).digest()
                      for i in range((len(plaintext) + 31) // 32))
    ct = bytes(a ^ b for a, b in zip(plaintext, stream))
    tag = hmac.new(key, nonce + ct + aad, hashlib.sha256).digest()
    return nonce + ct + tag


def open_(key: bytes, aad: bytes, blob: bytes) -> bytes | None:
    nonce, ct, tag = blob[:16], blob[16:-32], blob[-32:]
    if not hmac.compare_digest(hmac.new(key, nonce + ct + aad, hashlib.sha256).digest(), tag):
        return None
    stream = b"".join(hashlib.sha256(key + nonce + bytes([i])).digest()
                      for i in range((len(ct) + 31) // 32))
    return bytes(a ^ b for a, b in zip(ct, stream))


PK_A = hashlib.sha256(b"key A public key").digest()
PK_B = hashlib.sha256(b"key B public key").digest()


def report(name: str, aad_a: bytes, aad_b: bytes, key_a: bytes, key_b: bytes) -> None:
    """Key A is fresh (counter 5), key B is far along on the same wallet (counter 40)."""
    blob_a = seal(key_a, aad_a, C5)
    blob_b = seal(key_b, aad_b, C40)
    print(f"== {name} ==")
    replayed = open_(key_b, aad_b, blob_a)
    if replayed is None:
        print("  key A's record in key B's slot: rejected, key B keeps counter 40")
    else:
        print(f"  key A's record in key B's slot: accepted, counter is now "
              f"{int.from_bytes(replayed, 'big')} (was 40)")
        if int.from_bytes(replayed, "big") <= 40:
            print("  -> leaf 5 of key B is already spent, so the signer reuses it")
    print(f"  key B's own record still opens: {open_(key_b, aad_b, blob_b) == C40}")
    print()


report("shared key, no AAD (all L171 alone specifies)", b"", b"", MASTER, MASTER)
report("shared key, key identity in the AAD", PK_A, PK_B, MASTER, MASTER)

key_of = lambda pk: hmac.new(MASTER, pk, hashlib.sha256).digest()
report("no AAD, but a per-key encryption key (the other valid fix)",
       b"", b"", key_of(PK_A), key_of(PK_B))

print("== the same store, bound to an epoch as well as to the key ==")
EPOCH, OLD_EPOCH = b"restore-2", b"restore-1"
blob = seal(MASTER, PK_A + OLD_EPOCH, C5)
print(f"  pre-restore record in the post-restore store: "
      f"rejected={open_(MASTER, PK_A + EPOCH, blob) is None}")
print(f"  same record under its own epoch: "
      f"accepted={open_(MASTER, PK_A + OLD_EPOCH, blob) is not None}")
