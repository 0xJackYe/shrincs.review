
// HARNESS-ONLY SHIM (not in the pinned crate, module 3a): makes the private `xmss_sign`, `xmss_pubkey_from_sig`,
// `hypertree_sign` and `hypertree_verify` callable from the vector harness as `internals::*_probe`. Visibility
// only; each wrapper forwards its arguments unchanged and the four bodies above are untouched. Appended at the end
// of the file so that every line number above still matches the pinned 88a2202a source.
pub fn xmss_sign_probe(h: &Hasher, message: &Node, sk_seed: &Node, keypair: u32, layer: u8, tree: u64) -> Vec<u8> {
    let mut out = Vec::new();
    xmss_sign(h, message, sk_seed, keypair, layer, tree, &mut out);
    out
}
pub fn xmss_pubkey_from_sig_probe(h: &Hasher, keypair: u32, signature: &[u8], message: &Node, layer: u8, tree: u64) -> Node {
    xmss_pubkey_from_sig(h, keypair, signature, message, layer, tree)
}
pub fn hypertree_sign_probe(h: &Hasher, message: &Node, sk_seed: &Node, tree_index: u64, leaf_index: u32) -> Vec<u8> {
    let mut out = Vec::new();
    hypertree_sign(h, message, sk_seed, tree_index, leaf_index, &mut out);
    out
}
pub fn hypertree_verify_probe(h: &Hasher, message: &Node, signature: &[u8], tree_index: u64, leaf_index: u32, sl_root: &Node) -> bool {
    hypertree_verify(h, message, signature, tree_index, leaf_index, sl_root)
}
