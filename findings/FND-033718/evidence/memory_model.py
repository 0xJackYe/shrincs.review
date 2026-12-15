#!/usr/bin/env python3
"""Clean-room arithmetic for compact_metadata depth-0 stateful entries."""
COUNT = 65_000
COPIES = 300
VEC_LENGTH_BYTES = 8
COMPACT_HEADER_BYTES = 3
TAG_BYTES = (COUNT + 7) // 8
STATEFUL_DEPTH_ZERO_BYTES = 1 + 0 + 16
SIGNATURE_METADATA_BYTES = 120  # 112-byte largest variant + tag/alignment
per_buffer = VEC_LENGTH_BYTES + COMPACT_HEADER_BYTES + TAG_BYTES + COUNT * STATEFUL_DEPTH_ZERO_BYTES
per_allocation = COUNT * SIGNATURE_METADATA_BYTES
total_wire = COPIES * per_buffer
total_allocation = COPIES * per_allocation
assert per_buffer == 1_113_136
assert per_allocation == 7_800_000
assert total_wire == 333_940_800
assert total_allocation == 2_340_000_000
print(f"wire bytes per expanded metadata buffer: {per_buffer:,}")
print(f"metadata capacity per expanded BatchProof: {per_allocation:,}")
print(f"wire bytes for {COPIES} copies: {total_wire:,} ({total_wire / 2**20:.2f} MiB)")
print(f"retained metadata capacity: {total_allocation:,} ({total_allocation / 2**30:.2f} GiB)")
