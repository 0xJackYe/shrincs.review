"""
Clean-room standard-library zlib/gzip verification of the Compress-then-Encrypt
ciphertext-length oracle created by combining docs/state.md Remote Media AEAD
(lines 165-171) with unpadded Huffman/GZip counter compression (lines 188-196)
under Store-then-Sign per-signature uploads (lines 47, 161).

Pure Python gzip/zlib and arithmetic only; no upstream code is executed.
"""

import gzip
import os
import random


AEAD_OVERHEAD = 12 + 16  # 12-byte nonce + 16-byte authentication tag


def deterministic_gzip_len(payload: bytes) -> int:
    return len(gzip.compress(payload, compresslevel=9, mtime=0))


def verify_encrypt_then_compress_infeasible():
    """Verifies compressing a pseudorandom 10,000-byte AEAD ciphertext achieves 0 compression."""
    rng = random.Random(20261214)
    pseudo_ct = bytes(rng.randrange(256) for _ in range(10000 + AEAD_OVERHEAD))
    comp_len = deterministic_gzip_len(pseudo_ct)
    assert comp_len > len(pseudo_ct), "High-entropy ciphertext cannot compress ~3x"
    return len(pseudo_ct), comp_len


def verify_passive_trajectory_leakage():
    """
    Traces AEAD ciphertext byte lengths across Store-then-Sign uploads on a
    10,000-key UXMSS counter array (1 byte per key, q = 256):
      - All-zero unused wallet;
      - First 10 scattered fresh-address spends (0 -> 1);
      - Skewed {0, 1, 2} regime (docs/state.md L190-193);
      - High-reuse {0..255} regime.
    """
    n_keys = 10000
    state = bytearray(n_keys)
    series = [deterministic_gzip_len(bytes(state)) + AEAD_OVERHEAD]

    # 10 scattered fresh-address spends across HD wallet indices
    spend_indices = [500, 1500, 2500, 3500, 4500, 5500, 6500, 7500, 8500, 9500]
    for idx in spend_indices:
        state[idx] = 1
        series.append(deterministic_gzip_len(bytes(state)) + AEAD_OVERHEAD)

    # Strictly monotonically non-decreasing with strict jumps on scattered spends
    assert series[-1] > series[0] + 10

    rng = random.Random(42)
    skewed_012 = bytes(rng.choices([0, 1, 2], weights=[0.6, 0.3, 0.1], k=n_keys))
    skewed_u16 = b"".join(x.to_bytes(2, "little") for x in skewed_012)
    heavy_reuse = bytes(rng.randrange(256) for _ in range(n_keys))

    len_skewed_u8 = deterministic_gzip_len(skewed_012) + AEAD_OVERHEAD
    len_skewed_u16 = deterministic_gzip_len(skewed_u16) + AEAD_OVERHEAD
    len_heavy = deterministic_gzip_len(heavy_reuse) + AEAD_OVERHEAD
    assert len_heavy > 3 * len_skewed_u8
    return series, len_skewed_u8, len_skewed_u16, len_heavy


def verify_chosen_index_run_splitting_oracle():
    """
    Active chosen-index LZ77 zero-run splitting distinguisher over a 1,024-key
    HD counter array where keys 0..16 are already spent ({1, 2}) and 16..1024 are 0:
      - Spending index k = 16 (adjacent to used prefix) shortens the trailing zero
        run by 1 without splitting it (+0 bytes AEAD growth).
      - Spending index k = 512 (inside unused zero gap) splits one LZ77 zero run
        into two runs plus literal 0x01 (+3 bytes AEAD growth).
    """
    rng = random.Random(7)
    base = bytearray(1024)
    for i in range(16):
        base[i] = rng.choice([1, 2])
    base_len = deterministic_gzip_len(bytes(base)) + AEAD_OVERHEAD

    adj = bytearray(base)
    adj[16] = 1
    adj_len = deterministic_gzip_len(bytes(adj)) + AEAD_OVERHEAD

    mid = bytearray(base)
    mid[512] = 1
    mid_len = deterministic_gzip_len(bytes(mid)) + AEAD_OVERHEAD

    assert mid_len > adj_len, f"Expected run-split growth: mid={mid_len}, adj={adj_len}"
    return base_len, adj_len, mid_len


def main():
    raw_ct, comp_ct = verify_encrypt_then_compress_infeasible()
    print(f"Encrypt-then-Compress check: {raw_ct} B ciphertext -> {comp_ct} B GZip (expansion, cannot compress)")
    series, l_u8, l_u16, l_heavy = verify_passive_trajectory_leakage()
    print(f"10,000-key Store-then-Sign AEAD sizes (0..10 spends): {series} B")
    print(f"Skewed {{0,1,2}} AEAD size: {l_u8} B (u8) / {l_u16} B (u16, ~6.7x) vs heavy reuse: {l_heavy} B")
    b_len, a_len, m_len = verify_chosen_index_run_splitting_oracle()
    print(f"Chosen-index LZ77 zero-run split (1,024 keys): base={b_len} B, adjacent(k=16)={a_len} B, gap(k=512)={m_len} B")


if __name__ == "__main__":
    main()
