#!/usr/bin/env python3
"""Clean-room stdlib verification for FND-025265 (PIN-R1-impl-gsr).

Zero upstream code imported, copied, or executed. Reconstructs the BIP-4cd63a6
WOTS+C SHA-256 tweakable hashes from the specification and compares:
  1. Sequential keygen-then-sign on a shared 22-byte ADRS buffer when
     ADRS[10:12] is wiped in-place to b"\x00\x00" and not restored on exit.
  2. Chain-0 PRF contamination when ADRS[12:14] carries residual non-zero bytes
     (e.g. from a preceding keypair index) and is cleared only after chain 0's
     PRF evaluation.
"""
from __future__ import annotations

import hashlib

CHAIN_COUNT = 32
CHAIN_BITS = 4
CHAIN_MAX = (1 << CHAIN_BITS) - 1  # 15
TARGET_SUM = 240

TYPE_SF_HASH = 16
TYPE_SF_PK = 17
TYPE_SF_PRF = 21
TYPE_SF_GRIND = 22


def sha256_16(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()[:16]


def prf_spec(pk_seed: bytes, sk_seed: bytes, adrs22: bytes) -> bytes:
    return sha256_16(pk_seed + bytes(48) + adrs22 + sk_seed)


def f_spec(pk_seed: bytes, adrs22: bytes, node16: bytes) -> bytes:
    return sha256_16(pk_seed + bytes(48) + adrs22 + node16)


def t_sf_spec(pk_seed: bytes, adrs22: bytes, tips: bytes) -> bytes:
    return sha256_16(pk_seed + bytes(48) + adrs22 + tips)


def h_grind_spec(pk_seed: bytes, adrs10: bytes, digest32: bytes, counter: int) -> bytes:
    return sha256_16(pk_seed + bytes(48) + adrs10 + digest32 + bytes(4) + counter.to_bytes(2, "big"))


def digits_4bit(buf16: bytes) -> list[int]:
    out: list[int] = []
    for b in buf16:
        out.append((b >> 4) & 0xF)
        out.append(b & 0xF)
    return out


def walk_chain(val: bytes, chain_idx: int, start: int, steps: int, pk_seed: bytes, adrs: bytearray) -> bytes:
    cur = val
    for pos in range(start, start + steps):
        adrs[9] = TYPE_SF_HASH
        adrs[14:18] = chain_idx.to_bytes(4, "big")
        adrs[18:22] = pos.to_bytes(4, "big")
        cur = f_spec(pk_seed, bytes(adrs), cur)
    return cur


def model_gsr_pubkey_gen(sk_seed: bytes, pk_seed: bytes, adrs: bytearray) -> bytes:
    """Clean-room model of shrincs-gsr wots_c_pubkey_gen in-place ADRS mutation."""
    tips: list[bytes] = []
    saved_struct = bytes(adrs[10:12])
    for idx in range(CHAIN_COUNT):
        adrs[9] = TYPE_SF_PRF
        adrs[10:12] = saved_struct
        # Note: adrs[12:14] is NOT cleared before PRF on idx == 0!
        adrs[14:18] = idx.to_bytes(4, "big")
        adrs[18:22] = bytes(4)
        secret = prf_spec(pk_seed, sk_seed, bytes(adrs))
        adrs[10:14] = bytes(4)
        tips.append(walk_chain(secret, idx, 0, CHAIN_MAX, pk_seed, adrs))
    adrs[9] = TYPE_SF_PK
    adrs[14:22] = bytes(8)
    # Note: adrs[10:12] remains b"\x00\x00" on return!
    return t_sf_spec(pk_seed, bytes(adrs), b"".join(tips))


def model_gsr_sign(digest32: bytes, sk_seed: bytes, pk_seed: bytes, adrs: bytearray) -> bytes:
    """Clean-room model of shrincs-gsr wots_c_sign in-place ADRS mutation."""
    adrs[9] = TYPE_SF_GRIND
    chosen_ctr = -1
    chosen_digits: list[int] = []
    for ctr in range(1 << 16):
        d = digits_4bit(h_grind_spec(pk_seed, bytes(adrs[:10]), digest32, ctr))
        if sum(d) == TARGET_SUM:
            chosen_ctr = ctr
            chosen_digits = d
            break
    assert chosen_ctr >= 0

    elems: list[bytes] = []
    saved_struct = bytes(adrs[10:12])
    for idx in range(CHAIN_COUNT):
        adrs[9] = TYPE_SF_PRF
        adrs[10:12] = saved_struct
        adrs[14:18] = idx.to_bytes(4, "big")
        adrs[18:22] = bytes(4)
        secret = prf_spec(pk_seed, sk_seed, bytes(adrs))
        adrs[10:14] = bytes(4)
        elems.append(walk_chain(secret, idx, 0, chosen_digits[idx], pk_seed, adrs))
    return chosen_ctr.to_bytes(2, "big") + b"".join(elems)


def spec_pubkey_from_sig(sig: bytes, digest32: bytes, pk_seed: bytes, adrs_loc9: bytes) -> bytes:
    ctr = int.from_bytes(sig[:2], "big")
    adrs = bytearray(22)
    adrs[:9] = adrs_loc9
    adrs[9] = TYPE_SF_GRIND
    d = digits_4bit(h_grind_spec(pk_seed, bytes(adrs[:10]), digest32, ctr))
    assert sum(d) == TARGET_SUM
    tips: list[bytes] = []
    for idx in range(CHAIN_COUNT):
        elem = sig[2 + 16 * idx : 2 + 16 * (idx + 1)]
        adrs[10:14] = bytes(4)
        tips.append(walk_chain(elem, idx, d[idx], CHAIN_MAX - d[idx], pk_seed, adrs))
    adrs[9] = TYPE_SF_PK
    adrs[10:22] = bytes(12)
    return t_sf_spec(pk_seed, bytes(adrs), b"".join(tips))


def main() -> None:
    sk_seed = bytes(range(16))
    pk_seed = bytes(range(16, 32))
    digest32 = bytes(range(32))

    # 1. Sequential reuse on BXMSS depth 8 ([1, 8]) at leaf (height=247, index=5)
    adrs = bytearray(22)
    adrs[0] = 247
    adrs[1:9] = (5).to_bytes(8, "big")
    adrs[10:12] = b"\x01\x08"

    pk_bxmss8 = model_gsr_pubkey_gen(sk_seed, pk_seed, adrs)
    assert bytes(adrs[10:12]) == b"\x00\x00", "Expected ADRS[10:12] wiped to 0000"
    assert adrs[0] == 247 and int.from_bytes(adrs[1:9], "big") == 5

    sig_after_reuse = model_gsr_sign(digest32, sk_seed, pk_seed, adrs)
    recovered_pk = spec_pubkey_from_sig(sig_after_reuse, digest32, pk_seed, bytes(adrs[:9]))

    adrs_depth0 = bytearray(22)
    adrs_depth0[0] = 247
    adrs_depth0[1:9] = (5).to_bytes(8, "big")
    adrs_depth0[10:12] = b"\x00\x00"
    pk_uxmss0 = model_gsr_pubkey_gen(sk_seed, pk_seed, adrs_depth0)

    assert recovered_pk == pk_uxmss0
    assert recovered_pk != pk_bxmss8

    # 2. Stale ADRS[12:14] residual bytes (e.g. 0x03e8 from keypair_index=1000)
    adrs_dirty = bytearray(22)
    adrs_dirty[0] = 247
    adrs_dirty[1:9] = (5).to_bytes(8, "big")
    adrs_dirty[10:14] = (1000).to_bytes(4, "big")  # 00 00 03 e8 from prior stateless call
    adrs_dirty[10:12] = b"\x01\x08"                # caller sets 2-byte structure [1, 8]
    assert bytes(adrs_dirty[10:14]) == b"\x01\x08\x03\xe8"

    pk_dirty_chain0 = model_gsr_pubkey_gen(sk_seed, pk_seed, adrs_dirty)
    assert pk_dirty_chain0 != pk_bxmss8

    print("pk_bxmss8       =", pk_bxmss8.hex())
    print("recovered_pk    =", recovered_pk.hex(), "(matches UXMSS depth-0:", recovered_pk == pk_uxmss0, ")")
    print("pk_dirty_chain0 =", pk_dirty_chain0.hex(), "(contaminated chain 0:", pk_dirty_chain0 != pk_bxmss8, ")")
    print("ALL_CHECKS_PASSED")


if __name__ == "__main__":
    main()
