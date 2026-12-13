#!/usr/bin/env python3
"""
Clean-room verification for BlockstreamResearch/shrincs-cpp (7643d953):
Asymmetric 64-bit -> uint32_t truncation of std::vector::size() across signing and verification.

Models the exact SHA-256 message-hashing calls in:
  - src/shrincs.cpp L119 -> uxmss_sign -> wots_sign (uint32_t message_len)
  - src/shrincs.cpp L247 -> uxmss_pk_from_sig -> wots_pk_from_sig (uint32_t message_len)
  - src/shrincs.cpp L155 -> pors_sign -> pors_grind (uint32_t message_len)
  - src/shrincs.cpp L307 -> sha256_add_to_ctx(..., message.size()) (size_t len, 64-bit)

Pure Python 3 stdlib only; builds and executes no upstream binaries.
Streams 4 GiB in 1 MiB chunks (~1 MiB RAM) to compute exact SHA-256 digests on
messages of length 2^32 and 2^32 + 32.
"""

import hashlib
import struct

N = 16
R_LEN = 32
SF_H_MSG = 0x04
SL_H_MSG = 0x0F


def adrs_with_type(adrs_type: int) -> bytes:
    return bytes(16) + struct.pack(">I", adrs_type) + bytes(12)


def pk_seed_block(pk_seed: bytes) -> bytes:
    assert len(pk_seed) == N
    return pk_seed + bytes(48)


def prf_msg_stream(sk_prf: bytes, pk_seed: bytes, opt_rand: bytes, prefix: bytes,
                   extra_chunks: int, chunk: bytes, is_ctr: bool, ctr: int,
                   truncate_u32: bool) -> bytes:
    """Model HASH::prf_msg (src/hash.cpp L32-55) with 32-bit or 64-bit length."""
    total_len = len(prefix) + extra_chunks * len(chunk)
    effective_len = (total_len & 0xFFFFFFFF) if truncate_u32 else total_len

    h = hashlib.sha256()
    h.update(sk_prf)
    h.update(pk_seed)
    h.update(opt_rand)
    if is_ctr:
        h.update(struct.pack("<I", ctr))

    rem = effective_len
    take = min(rem, len(prefix))
    h.update(prefix[:take])
    rem -= take
    while rem > 0:
        take = min(rem, len(chunk))
        h.update(chunk[:take])
        rem -= take

    h.update(struct.pack(">I", 0))
    return h.digest()


def h_msg_stream(adrs_type: int, pk_seed: bytes, pk_root: bytes, r: bytes,
                 prefix: bytes, extra_chunks: int, chunk: bytes,
                 truncate_u32: bool, out_len: int) -> bytes:
    """Model H_msg (wots_c.cpp L237-242 / L317-322) and H_msg_pors (pors_fp.cpp L170-173 / shrincs.cpp L303-310)."""
    total_len = len(prefix) + extra_chunks * len(chunk)
    effective_len = (total_len & 0xFFFFFFFF) if truncate_u32 else total_len

    h = hashlib.sha256()
    h.update(pk_seed_block(pk_seed))
    h.update(adrs_with_type(adrs_type))
    h.update(r)
    h.update(pk_root)

    rem = effective_len
    take = min(rem, len(prefix))
    h.update(prefix[:take])
    rem -= take
    while rem > 0:
        take = min(rem, len(chunk))
        h.update(chunk[:take])
        rem -= take

    return h.digest()[:out_len]


def main() -> None:
    sk_prf = bytes(range(0x10, 0x20))
    pk_seed = bytes(range(0x20, 0x30))
    pk_root = bytes(range(0x30, 0x40))

    # 1 MiB chunk; 4096 chunks = exactly 2^32 bytes (4 GiB)
    chunk_size = 1 << 20
    chunks_4gib = (1 << 32) // chunk_size
    chunk = b"\xA5" * chunk_size

    for label, m in [("empty message (k=0)", b""), ("32-byte message (k=32)", b"SHRINCS-CPP-LEN-TRUNCATION-DEMO!")]:
        k = len(m)
        long_len = (1 << 32) + k
        print(f"=== Case: {label}; |M| = 2^32 + {k} = {long_len} (u32 = {long_len & 0xFFFFFFFF}) ===")

        # --- Stateful path: BOTH sign (L119) and verify (L247) narrow message.size() to uint32_t ---
        r_sf_short = prf_msg_stream(sk_prf, pk_seed, pk_seed, m, 0, chunk, False, 0, truncate_u32=True)
        d_sf_sign_short = h_msg_stream(SF_H_MSG, pk_seed, pk_root, r_sf_short, m, 0, chunk, truncate_u32=True, out_len=N)
        d_sf_verify_long_cpp = h_msg_stream(SF_H_MSG, pk_seed, pk_root, r_sf_short, m, chunks_4gib, chunk, truncate_u32=True, out_len=N)
        d_sf_verify_long_64 = h_msg_stream(SF_H_MSG, pk_seed, pk_root, r_sf_short, m, chunks_4gib, chunk, truncate_u32=False, out_len=N)

        assert d_sf_sign_short == d_sf_verify_long_cpp
        assert d_sf_sign_short != d_sf_verify_long_64
        print(f"  [Stateful]  H_msg(m)                 = {d_sf_sign_short.hex()}")
        print(f"  [Stateful]  verify_stateful(m||4GiB) = {d_sf_verify_long_cpp.hex()}  (MATCH -> FORGERY ACCEPTED)")
        print(f"  [Stateful]  true 64-bit H_msg(m||4G) = {d_sf_verify_long_64.hex()}  (DIFFERENT)")

        # --- Stateless path: sign (L155) narrows to uint32_t, verify (L307) keeps 64-bit size_t ---
        r_sl_long_cpp = prf_msg_stream(sk_prf, pk_seed, pk_seed, m, chunks_4gib, chunk, True, 0, truncate_u32=True)
        d_sl_sign_long_cpp = h_msg_stream(SL_H_MSG, pk_seed, pk_root, r_sl_long_cpp, m, chunks_4gib, chunk, truncate_u32=True, out_len=32)
        d_sl_verify_long_cpp = h_msg_stream(SL_H_MSG, pk_seed, pk_root, r_sl_long_cpp, m, chunks_4gib, chunk, truncate_u32=False, out_len=32)
        d_sl_verify_short_cpp = h_msg_stream(SL_H_MSG, pk_seed, pk_root, r_sl_long_cpp, m, 0, chunk, truncate_u32=False, out_len=32)

        assert d_sl_sign_long_cpp != d_sl_verify_long_cpp
        assert d_sl_sign_long_cpp == d_sl_verify_short_cpp
        print(f"  [Stateless] sign_stateless(m||4GiB)  = {d_sl_sign_long_cpp.hex()}")
        print(f"  [Stateless] verify_stateless(m||4G)  = {d_sl_verify_long_cpp.hex()}  (MISMATCH -> OWN SIG REJECTED)")
        print(f"  [Stateless] verify_stateless(m)      = {d_sl_verify_short_cpp.hex()}  (MATCH -> SHORT PREFIX ACCEPTED)")

    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
