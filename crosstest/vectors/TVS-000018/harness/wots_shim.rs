// Added after `fn chain_iter` in the harness copy of crates/shrincs/src/wots.rs (88a2202a). Visibility only.
pub fn chain_iter_probe(h: &Hasher, node: Node, start: u32, stop: u32, adrs: Adrs) -> Node {
    chain_iter(h, node, start, stop, adrs)
}
