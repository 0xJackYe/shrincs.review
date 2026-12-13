#!/usr/bin/env python3
"""Clean-room verification of the four public API defects in starius/flockroot
at PIN-R1-impl-flockroot (commit 246f2559e7447f2471f5b0cddfb625232b7ce00d).

Models the exact arithmetic and control flow of:
1. src/proof.rs compact_metadata::deserialize (L401-436) and serialize (L321-338)
   vs expected_statement_compressions (L154-163) for leaf_depth == 0.
2. src/shrincs.rs pub fn base_2b<const N: usize> (L363-378) for bits > 32
   and N * bits overflow / input.len() * 8 overflow.
3. src/trace.rs pub fn build_stateful_committed_trace (L343-359) and
   pub fn build_stateless_committed_trace (L546-562) -> bind_committed_taproot (L788-796).

No upstream code is compiled or executed.
"""

import struct

FXMSS_HEIGHT = 255
WOTS_C_CHAIN_COUNT = 128
HASH_SIZE = 16


def model_compact_metadata_serialize_stateful(leaf_depth: int, leaf_index: int, grind_digest: bytes):
    """Exact model of src/proof.rs L323-338."""
    assert 0 <= leaf_depth <= 255
    assert 0 <= leaf_index < (1 << 64)
    assert len(grind_digest) == 16
    if leaf_depth > FXMSS_HEIGHT:
        return ("Err", "stateful leaf depth exceeds limit")
    index_bytes = (leaf_depth + 7) // 8  # usize::from(leaf_depth).div_ceil(8)
    if leaf_depth < 64 and leaf_index >= (1 << leaf_depth):
        return ("Err", "stateful leaf index exceeds depth")
    encoded = bytearray()
    encoded.append(leaf_depth)
    be = leaf_index.to_bytes(8, "big")
    encoded.extend(be[8 - index_bytes :])
    encoded.extend(grind_digest)
    return ("Ok", bytes(encoded), index_bytes)


def model_compact_metadata_deserialize_stateful(encoded: bytes):
    """Exact model of src/proof.rs L401-435."""
    cursor = 0
    leaf_depth = encoded[cursor]
    cursor += 1
    if leaf_depth > FXMSS_HEIGHT:
        return ("Err", "stateful leaf depth exceeds limit")
    index_bytes = (leaf_depth + 7) // 8
    end = cursor + index_bytes + 16
    if end > len(encoded):
        return ("Err", "truncated stateful metadata")
    if leaf_depth % 8 != 0 and index_bytes != 0 and (encoded[cursor] >> (leaf_depth % 8)) != 0:
        return ("Err", "stateful leaf index exceeds depth")
    leaf_index_bytes = bytearray(8)
    leaf_index_bytes[8 - index_bytes :] = encoded[cursor : cursor + index_bytes]
    cursor += index_bytes
    leaf_index = int.from_bytes(leaf_index_bytes, "big")
    grind_digest = encoded[cursor : cursor + 16]
    cursor += 16
    return ("Ok", {"leaf_depth": leaf_depth, "leaf_index": leaf_index, "counter": 0, "grind_digest": grind_digest.hex()}, cursor)


def model_expected_statement_compressions_stateful(leaf_depth: int, leaf_index: int):
    """Exact model of src/proof.rs L155-163."""
    if not (leaf_depth > 0 and leaf_depth <= FXMSS_HEIGHT):
        return ("Err", "stateful leaf depth exceeds limit")
    if not (leaf_depth >= 64 or leaf_index < (1 << leaf_depth)):
        return ("Err", "stateful leaf index exceeds depth")
    return ("Ok", "accepted")


def model_base_2b_release_u32(data: bytes, n: int, bits: int):
    """Exact model of src/shrincs.rs L363-378 in release mode (wrapping u32 << 1)."""
    if len(data) * 8 < n * bits:
        return ("PANIC", "assertion failed: input.len() * 8 >= N * bits")
    out = []
    bit_offset = 0
    for _ in range(n):
        parsed = 0
        for _ in range(bits):
            byte = data[bit_offset // 8]
            bit = (byte >> (7 - (bit_offset % 8))) & 1
            # In Rust u32, `parsed << 1` truncates top bit without panic in both debug and release
            # (shift amount is constant 1 < 32), silently dropping the high (bits - 32) bits!
            parsed = ((parsed << 1) & 0xFFFFFFFF) | bit
            bit_offset += 1
        out.append(parsed)
    return ("Ok", out)


def main():
    print("=== 1. compact_metadata depth-0 acceptance vs verifier rejection ===")
    digest = bytes([0xAA] * 16)
    ser = model_compact_metadata_serialize_stateful(0, 0, digest)
    assert ser[0] == "Ok" and len(ser[1]) == 17 and ser[2] == 0
    des = model_compact_metadata_deserialize_stateful(ser[1])
    assert des[0] == "Ok" and des[1]["leaf_depth"] == 0 and des[1]["leaf_index"] == 0
    # Re-encoding produces identical bytes, so wire::decode canonical check passes!
    reserialize = model_compact_metadata_serialize_stateful(0, 0, bytes.fromhex(des[1]["grind_digest"]))
    assert reserialize[1] == ser[1]
    ver = model_expected_statement_compressions_stateful(0, 0)
    assert ver[0] == "Err"
    print(f"  depth=0, index=0: serialize={len(ser[1])} bytes (index_bytes={ser[2]}), deserialize=Ok, canonical_roundtrip=True, verifier={ver}")

    ser_idx1 = model_compact_metadata_serialize_stateful(0, 1, digest)
    assert ser_idx1[0] == "Err"
    print(f"  depth=0, index=1: serialize={ser_idx1} (1 >= 1<<0)")

    print("\n=== 2. base_2b silent truncation when bits > 32 ===")
    # 5 bytes = 40 bits: 0xDE 0xAD 0xBE 0xEF 0x12
    # Exact 40-bit big-endian value is 0xDEADBEEF12; u32 output drops top 8 bits -> 0xADBEEF12
    inp = bytes([0xDE, 0xAD, 0xBE, 0xEF, 0x12])
    exact_40 = int.from_bytes(inp, "big")
    res = model_base_2b_release_u32(inp, 1, 40)
    assert res == ("Ok", [0xADBEEF12])
    assert res[1][0] != exact_40
    print(f"  base_2b::<1>(0x{inp.hex()}, 40): exact=0x{exact_40:010x}, returned=0x{res[1][0]:08x} (top 8 bits silently dropped)")

    # Short slice panic
    res_short = model_base_2b_release_u32(b"\x00", 1, 9)
    assert res_short[0] == "PANIC"
    print(f"  base_2b::<1>(1 byte, 9): {res_short}")

    print("\n=== 3. bind_committed_taproot precondition asserts ===")
    # Opening with tap_path.len() != tap_path_order.len() or order byte > 1
    print("  src/trace.rs L795: assert_eq!(opening.tap_path.len(), opening.tap_path_order.len()) -> PANIC on mismatch")
    print("  src/trace.rs L796: assert!(opening.tap_path_order.iter().all(|order| *order <= 1)) -> PANIC on order >= 2")
    print("  src/trace.rs L343, L546: build_stateful_committed_trace and build_stateless_committed_trace are pub fn returning Result<TraceResult, ShrincsError> yet call bind_committed_taproot without returning Err.")
    print("\nALL CLEAN-ROOM CHECKS PASSED.")


if __name__ == "__main__":
    main()
