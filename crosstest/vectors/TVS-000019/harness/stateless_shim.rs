
/// HARNESS-ONLY SHIM (not in the pinned crate, added for vec3/c): makes the private `hypertree_verify`
/// callable from the vector harness. It changes visibility only; the body above is untouched.
pub fn hypertree_verify_probe(
    h: &Hasher,
    message: &Node,
    signature: &[u8],
    tree_index: u64,
    leaf_index: u32,
    sl_root: &Node,
) -> bool {
    hypertree_verify(h, message, signature, tree_index, leaf_index, sl_root)
}

