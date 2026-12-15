#!/usr/bin/env python3
"""Clean-room model of parse_idx at H_PRIME=32 (no upstream code used)."""

idx = 0xDEADBEEF
h_prime = 32
u32_mask = (1 << 32) - 1

# Mathematical parse required by the specification.
expected_leaf = idx & ((1 << h_prime) - 1)
expected_tree = idx >> h_prime

# Rust u32 shifts with overflow checks disabled mask the shift count to 0..31.
release_count = h_prime & 31
release_leaf = idx & (((1 << release_count) & u32_mask) - 1)
release_tree = (idx >> release_count) & u32_mask

print(f"input idx=0x{idx:08X}, H_PRIME={h_prime}, D=1")
print(f"specified: leaf_idx=[0x{expected_leaf:08X}], tree_idx=[0x{expected_tree:08X}]")
print(f"release:   leaf_idx=[0x{release_leaf:08X}], tree_idx=[0x{release_tree:08X}]")
assert (expected_leaf, expected_tree) == (idx, 0)
assert (release_leaf, release_tree) == (0, idx)
assert (release_leaf, release_tree) != (expected_leaf, expected_tree)
print("confirmed: release swaps the specified leaf/tree split for leaf 0 and the full input as tree")
