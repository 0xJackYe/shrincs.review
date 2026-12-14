"""
Clean-room standard-library verification of AppliedPQC/shrincs-rs public
multi-slice &[&[u8]] canonicalization collisions in stateless::slh_dsa_* /
HashSuite and 64-byte sk_prf key-separation collapse between prf_msg_sf and
prf_msg_sl.

Pure Python hashlib arithmetic only; no upstream Rust code is compiled or run.
"""

import hashlib
import struct


def sha256_digest(parts) -> bytes:
    """Matches AppliedPQC Sha256::digest (src/hash.rs L184-191)."""
    h = hashlib.sha256()
    for p in parts:
        h.update(p)
    return h.digest()


def sha256_mac(key: bytes, parts) -> bytes:
    """Matches AppliedPQC Sha256::mac (src/hash.rs L194-209)."""
    assert len(key) <= 64
    padded = bytearray(64)
    padded[: len(key)] = key
    ipad = bytes(b ^ 0x36 for b in padded)
    opad = bytes(b ^ 0x5C for b in padded)
    inner = sha256_digest([ipad, *parts])
    return sha256_digest([opad, inner])


def prf_msg_sl(sk_prf: bytes, opt_rand: bytes, m_parts) -> bytes:
    """Matches AppliedPQC HashSuite::prf_msg_sl (src/hash.rs L114-119)."""
    return sha256_mac(sk_prf, [opt_rand, *m_parts])[:16]


def prf_msg_sf(sk_prf: bytes, pk_seed: bytes, adrs22: bytes, m_parts) -> bytes:
    """Matches AppliedPQC HashSuite::prf_msg_sf (src/hash.rs L123-131)."""
    assert len(adrs22) == 22
    key = bytearray([0xFF] * 64)
    key[: len(sk_prf)] = sk_prf
    return sha256_mac(bytes(key), [pk_seed, adrs22[:9], *m_parts])[:16]


def h_msg_sl(r: bytes, pk_seed: bytes, sl_root: bytes, m_parts, out_len: int = 25) -> bytes:
    """Matches AppliedPQC HashSuite::h_msg_sl (src/hash.rs L145-157)."""
    inner = sha256_digest([r, pk_seed, sl_root, *m_parts])
    out = bytearray()
    counter = 0
    while len(out) < out_len:
        out.extend(sha256_digest([r, pk_seed, inner, struct.pack(">I", counter)]))
        counter += 1
    return bytes(out[:out_len])


def h_msg_sf(r: bytes, pk_seed: bytes, sf_root: bytes, adrs22: bytes, m_parts) -> bytes:
    """Matches AppliedPQC HashSuite::h_msg_sf (src/hash.rs L161-167)."""
    a9 = adrs22[:9]
    inner = sha256_digest([r, pk_seed, sf_root, a9, *m_parts])
    return sha256_digest([r, pk_seed, inner, a9])


def verify_multi_part_canonicalization_collision():
    pk_seed = bytes(range(16))
    sl_root = bytes(range(16, 32))
    sk_prf = bytes(range(32, 48))
    ctx = b"tx-v1"
    prefix = bytes([0, len(ctx)])

    msg_a = [b"alice", b"bob100"]
    msg_b = [b"aliceb", b"ob100"]
    msg_c = [b"", b"alicebob100"]
    assert msg_a != msg_b and msg_a != msg_c

    m_a = [prefix, ctx, *msg_a]
    m_b = [prefix, ctx, *msg_b]
    m_c = [prefix, ctx, *msg_c]

    r_a = prf_msg_sl(sk_prf, pk_seed, m_a)
    r_b = prf_msg_sl(sk_prf, pk_seed, m_b)
    r_c = prf_msg_sl(sk_prf, pk_seed, m_c)
    assert r_a == r_b == r_c

    dig_a = h_msg_sl(r_a, pk_seed, sl_root, m_a, 25)
    dig_b = h_msg_sl(r_a, pk_seed, sl_root, m_b, 25)
    dig_c = h_msg_sl(r_a, pk_seed, sl_root, m_c, 25)
    assert dig_a == dig_b == dig_c
    return dig_a.hex()


def verify_prf_key_separation_collapse():
    # 64-byte unsliced master secret (e.g. BIP-39 / HKDF 64-byte output)
    sk_prf_64 = hashlib.sha512(b"unsliced-master-prf-secret").digest()
    assert len(sk_prf_64) == 64
    pk_seed = bytes(range(16))
    adrs22 = bytes([0, 11]) + struct.pack(">Q", 7)[:7] + bytes(13)
    m_parts = [b"\x00\x00", b"", bytes(16), b"spend-utxo"]

    r_sf = prf_msg_sf(sk_prf_64, pk_seed, adrs22, m_parts)
    # Unsized opt_rand = pk_seed || adrs[..9] (25 bytes)
    opt_rand = pk_seed + adrs22[:9]
    r_sl = prf_msg_sl(sk_prf_64, opt_rand, m_parts)
    assert r_sf == r_sl

    # Contrast with normative SHRINCS.md / impl/shrincs.py where 16-byte sk_prf
    # gives 0xFF^48 vs 0x00^48 separation:
    sk_prf_16 = sk_prf_64[:16]
    assert prf_msg_sf(sk_prf_16, pk_seed, adrs22, m_parts) != prf_msg_sl(
        sk_prf_16, opt_rand, m_parts
    )
    return r_sf.hex()


def verify_r_pk_seed_boundary_shift():
    r_full = bytes(range(16))
    pk_seed = bytes(range(16, 32))
    sl_root = bytes(range(32, 48))
    sf_root = bytes(range(48, 64))
    adrs22 = bytes(22)
    m_parts = [b"payload"]

    # Shift 1 byte across the (r, pk_seed) boundary in h_msg_sl and h_msg_sf
    r_short = r_full[:15]
    pk_seed_long = r_full[15:] + pk_seed
    assert h_msg_sl(r_full, pk_seed, sl_root, m_parts) == h_msg_sl(
        r_short, pk_seed_long, sl_root, m_parts
    )
    assert h_msg_sf(r_full, pk_seed, sf_root, adrs22, m_parts) == h_msg_sf(
        r_short, pk_seed_long, sf_root, adrs22, m_parts
    )


def main():
    dig_hex = verify_multi_part_canonicalization_collision()
    print(f"Multi-part &[&[u8]] slh_dsa_sign/verify collision digest: {dig_hex}")
    r_hex = verify_prf_key_separation_collapse()
    print(f"64-byte sk_prf prf_msg_sf == prf_msg_sl randomizer:        {r_hex}")
    verify_r_pk_seed_boundary_shift()
    print("Unsized (r, pk_seed) boundary-shift collision in h_msg_sl/h_msg_sf: PASS")


if __name__ == "__main__":
    main()
