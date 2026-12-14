#!/usr/bin/env python3
"""Clean-room stdlib verification for FND-026943 (PIN-R1-famB-simplicity).

Models standalone lamport.simf (lines 8-90) and wots.simf (lines 11-161) plus
utils.simf helpers sha256_of_256, get_bit_at, and get_byte_at from static
inspection of BlockstreamResearch/shrincs-simplicity-verifier at commit
9d3791a2331928d6596abf922c5125ffec58aeeb. No upstream code or binary is run.
"""

import hashlib

SHA256_CALLS = 0


def sha256_of_256(val: int) -> int:
    """utils.simf L36-38: plain SHA-256 over a single big-endian u256."""
    global SHA256_CALLS
    assert 0 <= val < (1 << 256)
    SHA256_CALLS += 1
    return int.from_bytes(hashlib.sha256(val.to_bytes(32, "big")).digest(), "big")


def get_bit_at(val: int, position: int) -> int:
    """utils.simf L127-148: bit 0 is LSB of limb d; bit 255 is MSB of limb a."""
    assert 0 <= val < (1 << 256) and 0 <= position < 256
    return (val >> position) & 1


def get_byte_at(val: int, position: int) -> int:
    """utils.simf L150-193: position 0 is LSB (low byte of limb d); 31 is MSB."""
    assert 0 <= val < (1 << 256) and 0 <= position < 32
    return (val >> (8 * position)) & 0xFF


# --- Clean-room model of lamport.simf (L8-90) ---

def get_lamport_public_key(priv: list[tuple[int, int]]) -> list[tuple[int, int]]:
    assert len(priv) == 256
    return [(sha256_of_256(k1), sha256_of_256(k2)) for (k1, k2) in priv]


def lamport_verify(message_hash: int, sig: list[int], pub: list[tuple[int, int]]) -> bool:
    """lamport.simf L58-90: checks bit_pos = 255 - idx against selected half only."""
    assert len(sig) == 256 and len(pub) == 256
    for idx in range(256):
        bit_pos = 255 - idx
        bit = get_bit_at(message_hash, bit_pos)
        k1, k2 = pub[idx]
        pk_elem = k1 if bit == 0 else k2
        if sha256_of_256(sig[idx]) != pk_elem:
            return False
    return True


# --- Clean-room model of wots.simf (L11-144) ---

def wots_hash_n_times(val: int, n: int) -> int:
    assert 0 <= n <= 15
    cur = val
    for _ in range(n):
        cur = sha256_of_256(cur)
    return cur


def wots_nibble(message_hash: int, idx: int) -> int:
    """wots.simf L22-27 & L49-54: big-endian nibble idx in 0..63."""
    byte_idx = 31 - (idx // 2)
    b = get_byte_at(message_hash, byte_idx)
    return (b >> 4) if (idx % 2 == 0) else (b & 0x0F)


def get_wots_public_key(priv: tuple[list[int], list[int]]) -> tuple[list[int], list[int]]:
    sk, csk = priv
    assert len(sk) == 64 and len(csk) == 3
    return (
        [wots_hash_n_times(x, 15) for x in sk],
        [wots_hash_n_times(x, 15) for x in csk],
    )


def wots_signature(message_hash: int, priv: tuple[list[int], list[int]]) -> tuple[list[int], list[int]]:
    sk, csk = priv
    sig = []
    checksum = 0
    for idx in range(64):
        n = wots_nibble(message_hash, idx)
        sig.append(wots_hash_n_times(sk[idx], n))
        checksum = (checksum + 15 - n) & 0xFFFF
    n1 = (checksum >> 8) & 0x0F
    n2 = (checksum >> 4) & 0x0F
    n3 = checksum & 0x0F
    csig = [
        wots_hash_n_times(csk[0], n1),
        wots_hash_n_times(csk[1], n2),
        wots_hash_n_times(csk[2], n3),
    ]
    return sig, csig


def restore_wots_endpoints(message_hash: int, sig_pair: tuple[list[int], list[int]]) -> tuple[list[int], list[int], int]:
    """wots.simf L47-80: deterministic forward chain completion from bare message_hash."""
    sig, csig = sig_pair
    assert len(sig) == 64 and len(csig) == 3
    expected_pk = []
    checksum = 0
    for idx in range(64):
        n = wots_nibble(message_hash, idx)
        rem = 15 - n
        expected_pk.append(wots_hash_n_times(sig[idx], rem))
        checksum = (checksum + rem) & 0xFFFF
    c1 = 15 - ((checksum >> 8) & 0x0F)
    c2 = 15 - ((checksum >> 4) & 0x0F)
    c3 = 15 - (checksum & 0x0F)
    expected_cpk = [
        wots_hash_n_times(csig[0], c1),
        wots_hash_n_times(csig[1], c2),
        wots_hash_n_times(csig[2], c3),
    ]
    return expected_pk, expected_cpk, checksum


def wots_verify(message_hash: int, sig_pair: tuple[list[int], list[int]], pub_pair: tuple[list[int], list[int]]) -> bool:
    expected_pk, expected_cpk, _ = restore_wots_endpoints(message_hash, sig_pair)
    pk, cpk = pub_pair
    return expected_pk == pk and expected_cpk == cpk


def main() -> None:
    global SHA256_CALLS

    # 1. Verify Lamport 0-hash S-CEO and 0-hash S-DEO
    lamport_priv = [
        (
            int.from_bytes(hashlib.sha256(f"lamport-sk-{i}-0".encode()).digest(), "big"),
            int.from_bytes(hashlib.sha256(f"lamport-sk-{i}-1".encode()).digest(), "big"),
        )
        for i in range(256)
    ]
    lamport_pub = get_lamport_public_key(lamport_priv)
    m_alice = int.from_bytes(hashlib.sha256(b"Alice-authorized-tx").digest(), "big")
    m_mallory = int.from_bytes(hashlib.sha256(b"Mallory-arbitrary-tx").digest(), "big")
    assert m_alice != m_mallory

    # Valid signature matching lamport_verify's bit convention (bit_pos = 255 - idx)
    lamport_sig = [
        lamport_priv[idx][get_bit_at(m_alice, 255 - idx)] for idx in range(256)
    ]
    assert lamport_verify(m_alice, lamport_sig, lamport_pub)

    # 1a. 0-hash S-CEO: mutate all 256 unselected public-key halves without hashing
    SHA256_CALLS = 0
    sentinel = int.from_bytes(b"\xde\xad\xbe\xef" * 8, "big")
    pk_lamport_ceo = []
    for idx in range(256):
        bit = get_bit_at(m_alice, 255 - idx)
        k1, k2 = lamport_pub[idx]
        pk_lamport_ceo.append((k1, sentinel ^ idx) if bit == 0 else (sentinel ^ idx, k2))
    ceo_hashes = SHA256_CALLS
    assert ceo_hashes == 0
    assert pk_lamport_ceo != lamport_pub
    assert lamport_verify(m_alice, lamport_sig, pk_lamport_ceo)

    # 1b. 0-hash S-DEO: rebind Alice's unmodified signature to arbitrary m_mallory != m_alice
    SHA256_CALLS = 0
    pk_lamport_deo = []
    differing_bits = 0
    for idx in range(256):
        b_orig = get_bit_at(m_alice, 255 - idx)
        b_target = get_bit_at(m_mallory, 255 - idx)
        k1, k2 = lamport_pub[idx]
        if b_orig == b_target:
            pk_lamport_deo.append((k1, k2))
        else:
            differing_bits += 1
            pk_lamport_deo.append((k2, k1))
    deo_lamport_hashes = SHA256_CALLS
    assert deo_lamport_hashes == 0 and differing_bits > 0
    assert pk_lamport_deo != lamport_pub
    assert lamport_verify(m_mallory, lamport_sig, pk_lamport_deo)

    # 2. Verify WOTS deterministic O(1) S-DEO on both wots.simf's test vector and full 256-bit keys
    test_priv = ([4, 6, 1, 2, 6, 8, 4, 2, 3, 5, 7, 9, 0, 2, 4, 6] * 4, [4, 7, 3])
    test_msg = 671235314
    test_pub = get_wots_public_key(test_priv)
    test_sig = wots_signature(test_msg, test_priv)
    assert wots_verify(test_msg, test_sig, test_pub)

    SHA256_CALLS = 0
    forged_pk_test, forged_cpk_test, csum_test = restore_wots_endpoints(m_mallory, test_sig)
    test_attack_hashes = SHA256_CALLS
    assert test_attack_hashes <= 1005
    assert (forged_pk_test, forged_cpk_test) != test_pub
    assert wots_verify(m_mallory, test_sig, (forged_pk_test, forged_cpk_test))

    full_wots_priv = (
        [int.from_bytes(hashlib.sha256(f"wots-sk-{i}".encode()).digest(), "big") for i in range(64)],
        [int.from_bytes(hashlib.sha256(f"wots-csk-{j}".encode()).digest(), "big") for j in range(3)],
    )
    full_wots_pub = get_wots_public_key(full_wots_priv)
    full_wots_sig = wots_signature(m_alice, full_wots_priv)
    assert wots_verify(m_alice, full_wots_sig, full_wots_pub)

    SHA256_CALLS = 0
    forged_pk_full, forged_cpk_full, csum_full = restore_wots_endpoints(m_mallory, full_wots_sig)
    full_attack_hashes = SHA256_CALLS
    assert full_attack_hashes <= 1005
    assert (forged_pk_full, forged_cpk_full) != full_wots_pub
    assert wots_verify(m_mallory, full_wots_sig, (forged_pk_full, forged_cpk_full))

    # 3. Unkeyed sha256_of_256 cross-chain/step merge: colliding or equal states stay identical
    common = int.from_bytes(hashlib.sha256(b"shared-intermediate").digest(), "big")
    assert wots_hash_n_times(common, 5) == wots_hash_n_times(common, 5)

    print(f"m_alice   = 0x{m_alice:064x}")
    print(f"m_mallory = 0x{m_mallory:064x}")
    print(f"[Lamport S-CEO] attack_sha256_calls={ceo_hashes}, mutated_halves=256, verify=True")
    print(f"[Lamport S-DEO] attack_sha256_calls={deo_lamport_hashes}, swapped_pairs={differing_bits}, verify=True")
    print(f"[WOTS test_vec S-DEO] attack_sha256_calls={test_attack_hashes}, target_checksum=0x{csum_test:03x}, verify=True")
    print(f"[WOTS 256b_key S-DEO] attack_sha256_calls={full_attack_hashes}, target_checksum=0x{csum_full:03x}, verify=True")
    print("ALL VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
