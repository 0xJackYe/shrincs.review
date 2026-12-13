#!/usr/bin/env python3
"""Independent verification of SHA-256 domain-separation byte layouts and Assumption 4.1's
eps_ds bound when sf_root = zeros(16) vs a non-reserved transparent constant.

Original MIT-licensed script using Python standard library only.
No upstream code is copied or executed.
"""

from fractions import Fraction
import hashlib

N = 128
N_BYTES = N // 8  # 16

# Five 16-byte pad constants appearing at bytes 16..31 and 32..47 of SHRINCS SHA-256 inputs:
# - 0x00^16: padded-seed calls (F, H, T_k, T_sl, T_sf, PRF, H_grind)
# - 0x36^16: PRF_msg_sl inner HMAC (0x00 ^ 0x36)
# - 0x5C^16: PRF_msg_sl outer HMAC (0x00 ^ 0x5C)
# - 0xC9^16: PRF_msg_sf inner HMAC (0xFF ^ 0x36)
# - 0xA3^16: PRF_msg_sf outer HMAC (0xFF ^ 0x5C)
RESERVED_PAD_CONSTANTS = {
    "padded-seed": b"\x00" * 16,
    "PRF_msg_sl-inner": bytes([0x00 ^ 0x36]) * 16,
    "PRF_msg_sl-outer": bytes([0x00 ^ 0x5C]) * 16,
    "PRF_msg_sf-inner": bytes([0xFF ^ 0x36]) * 16,
    "PRF_msg_sf-outer": bytes([0xFF ^ 0x5C]) * 16,
}

# R1 SHRINCS.md padded-seed SHA-256 input tail lengths (after pk_seed || zeros(48)):
#   F:       22 (ADRS) + 16 (M_1)       = 38  -> total 102 bytes
#   PRF:     22 (ADRS) + 16 (sk_seed)   = 38  -> total 102 bytes
#   H_grind: 10 (ADRS[:10]) + 32 (md) + 8 (zeros) + 2 (ctr) = 52 -> total 116 bytes
#   H:       22 (ADRS) + 32 (M_2)       = 54  -> total 118 bytes
#   T_k:     22 (ADRS) + 10*16          = 182 -> total 246 bytes
#   T_sf:    22 (ADRS) + 32*16          = 534 -> total 598 bytes
#   T_sl:    22 (ADRS) + 35*16          = 582 -> total 646 bytes
PADDED_SEED_TAIL_LENS = {
    "F": 22 + 16,
    "PRF": 22 + 16,
    "H_grind": 10 + 32 + 8 + 2,
    "H": 22 + 32,
    "T_k": 22 + 10 * 16,
    "T_sf": 22 + 32 * 16,
    "T_sl": 22 + 35 * 16,
}


def padded_seed_sha_input(pk_seed: bytes, tail: bytes) -> bytes:
    assert len(pk_seed) == 16
    return pk_seed + (b"\x00" * 48) + tail


def h_msg_sf_inner_input(
    r: bytes, pk_seed: bytes, sf_root: bytes, leaf_height: int, leaf_index: int, msg: bytes
) -> bytes:
    assert len(r) == 16 and len(pk_seed) == 16 and len(sf_root) == 16
    leaf = leaf_height.to_bytes(1, "big") + leaf_index.to_bytes(8, "big")
    return r + pk_seed + sf_root + leaf + msg


def verify_zeros16_collisions() -> None:
    pk_seed = b"\x00" * 16
    sf_root = b"\x00" * 16
    for name, tail_len in PADDED_SEED_TAIL_LENS.items():
        tail = bytes((i * 17 + 3) & 0xFF for i in range(tail_len))
        lhs = padded_seed_sha_input(pk_seed, tail)
        # Set R = pk_seed = 0^16, leaf = (0, 0) = 0^9, M = 0^7 || tail
        rhs = h_msg_sf_inner_input(
            r=pk_seed,
            pk_seed=pk_seed,
            sf_root=sf_root,
            leaf_height=0,
            leaf_index=0,
            msg=(b"\x00" * 7) + tail,
        )
        assert lhs == rhs, f"Mismatch for {name}"
        assert hashlib.sha256(lhs).digest() == hashlib.sha256(rhs).digest()
        print(f"[PASS] {name:7s}: exact {len(lhs):3d}-byte SHA-256 input collision at pk_seed=0^16, sf_root=0^16")


def verify_non_reserved_constant() -> None:
    c = hashlib.sha256(b"SHRINCS-SF-DISABLED").digest()[:16]
    assert c not in RESERVED_PAD_CONSTANTS.values()
    # Bytes 32..47 of H_msg_sf inner input are always sf_root = c,
    # whereas bytes 32..47 of every padded-seed / HMAC call are one of RESERVED_PAD_CONSTANTS.
    for pad_name, pad_bytes in RESERVED_PAD_CONSTANTS.items():
        assert c != pad_bytes
    print(f"[PASS] Non-reserved constant {c.hex()} is unconditionally disjoint from all 5 pad constants at bytes 32..47")


def verify_eps_ds_bounds() -> None:
    p_n = Fraction(1, 2**N)
    p_2n = Fraction(1, 2 ** (2 * N))

    # Assumption 4.1 (uniform independent PK.seed, PK.sl, PK.sf):
    # Event (i): Pr[PK.sl = PK.sf] = 2^-n
    # Event (ii): 10 pairings (5 for H_msg_sl, 5 for H_msg_sf), each 2^-2n
    eps_uniform = p_n + 10 * p_2n

    # PK.sf = zeros(16):
    # Event (i): Pr[PK.sl = 0^16] = 2^-n (uses only uniformity of PK.sl)
    # Event (ii): H_msg_sf vs padded-seed needs only PK.seed = 0^16 -> 2^-n;
    #             H_msg_sf vs 4 HMAC calls -> 0;
    #             H_msg_sl vs 5 pad calls -> 5 * 2^-2n.
    eps_zeros16 = p_n + p_n + 5 * p_2n

    # PK.sf = c outside RESERVED_PAD_CONSTANTS:
    # Event (i): Pr[PK.sl = c] = 2^-n
    # Event (ii): H_msg_sf vs all 5 pad calls -> 0;
    #             H_msg_sl vs 5 pad calls -> 5 * 2^-2n.
    eps_non_reserved = p_n + 5 * p_2n

    assert eps_zeros16 > eps_uniform
    assert eps_zeros16 - eps_uniform == p_n - 5 * p_2n
    assert eps_non_reserved < eps_uniform
    assert eps_uniform - eps_non_reserved == 5 * p_2n

    print(f"[PASS] eps_ds (uniform):      2^-128 + 10*2^-256")
    print(f"[PASS] eps_ds (zeros(16)):    2*2^-128 + 5*2^-256  (exceeds Assumption 4.1 by 2^-128 - 5*2^-256)")
    print(f"[PASS] eps_ds (non-reserved): 2^-128 + 5*2^-256    (tightens Assumption 4.1 by 5*2^-256)")


def verify_remark_4_2_iiib_overlap() -> None:
    # Outer call of H_msg_sf: R (16) || pk_seed (16) || h_in (32) || idx (9) = 73 bytes.
    # Honest inner call of H_msg_sl of length 73:
    #   R (16) || pk_seed (16) || sl_root (16) || 0x00 (1) || len(ctx) (1) || ctx || sf_root (16) || M
    # Total = 66 + len(ctx) + len(M) = 73  =>  len(ctx) + len(M) = 7.
    # Bytes of sf_root occupy [50 + len(ctx) : 66 + len(ctx)].
    # In the 73-byte H_msg_sf outer call, h_in occupies [32 : 64] and idx occupies [64 : 73].
    for ctx_len in range(8):
        sf_start = 50 + ctx_len
        sf_end = sf_start + 16
        in_h_in = max(0, min(sf_end, 64) - sf_start)
        in_idx = max(0, sf_end - max(sf_start, 64))
        assert in_h_in + in_idx == 16
        assert in_idx == 2 + ctx_len
    print("[PASS] Remark 4.2 (iii.b): sf_root overlaps idx by 2..9 bytes (9 bytes at len(ctx)=7, leaving 7 digest bytes)")


if __name__ == "__main__":
    verify_zeros16_collisions()
    verify_non_reserved_constant()
    verify_eps_ds_bounds()
    verify_remark_4_2_iiib_overlap()
    print("ALL CHECKS PASSED")
