#!/usr/bin/env python3
"""Clean-room model reproducing the bit-order mismatch in lamport.simf (PIN-R1-famB-simplicity).

Models:
  - utils.simf L127-148: get_bit_at(value, possition) -> LSB-first bit extraction
  - lamport.simf L8-26, L48-56: get_lamport_public_key, lamport_signature (reads bit idx)
  - lamport.simf L58-90: check_lamport_signature, lamport_verify (reads bit 255 - idx)
"""

import hashlib


def sha256_of_256(val: int) -> int:
    return int.from_bytes(hashlib.sha256(val.to_bytes(32, "big")).digest(), "big")


def get_bit_at(value: int, position: int) -> int:
    """Matches utils.simf L127-148: position 0 = LSB, position 255 = MSB."""
    return (value >> position) & 1


def bit_reverse_256(value: int) -> int:
    return int(f"{value:0256b}"[::-1], 2)


def get_lamport_public_key(private_key: list[tuple[int, int]]) -> list[tuple[int, int]]:
    return [(sha256_of_256(k0), sha256_of_256(k1)) for (k0, k1) in private_key]


def lamport_signature(message_hash: int, private_key: list[tuple[int, int]]) -> list[int]:
    """Matches lamport.simf L14-26, L53-56: uses get_bit_at(message_hash, idx)."""
    sig: list[int] = []
    for idx in range(256):
        bit = get_bit_at(message_hash, idx)
        key1, key2 = private_key[idx]
        sig.append(key1 if bit == 0 else key2)
    return sig


def lamport_verify(
    message_hash: int,
    signature: list[int],
    public_key: list[tuple[int, int]],
) -> tuple[bool, int | None]:
    """Matches lamport.simf L58-90: uses get_bit_at(message_hash, 255 - idx) against public_key[idx]."""
    for idx in range(256):
        bit_pos = (255 - idx) & 0xFF
        bit = get_bit_at(message_hash, bit_pos)
        pk_elem = public_key[idx][0] if bit == 0 else public_key[idx][1]
        if sha256_of_256(signature[idx]) != pk_elem:
            return False, idx
    return True, None


def main() -> None:
    private_key = [(2 * i + 1, 2 * i + 2) for i in range(256)]
    public_key = get_lamport_public_key(private_key)

    vectors = [
        ("m = 0 (palindrome, repo test)", 0),
        ("m = 1 (0x00..01)", 1),
        ("SHA256('hello')", int.from_bytes(hashlib.sha256(b"hello").digest(), "big")),
        ("SHA256('shrincs')", int.from_bytes(hashlib.sha256(b"shrincs").digest(), "big")),
    ]

    for label, msg in vectors:
        sig = lamport_signature(msg, private_key)
        ok_msg, fail_idx = lamport_verify(msg, sig, public_key)
        rev = bit_reverse_256(msg)
        ok_rev, _ = lamport_verify(rev, sig, public_key)
        print(f"{label}: verify(m)={ok_msg} (first_fail_idx={fail_idx}), verify(bitrev(m))={ok_rev}")
        if msg == rev:
            assert ok_msg and ok_rev
        else:
            assert (not ok_msg) and ok_rev


if __name__ == "__main__":
    main()
