// Leaves the documentation allows and the crate's tests never build: multi_mr and multi_mux with one key
// (1 <= k <= n holds for k = n = 1), and the structural check of a pk_mux leaf.
use std::str::FromStr;

use miniscript::bitcoin::key::XOnlyPublicKey;
use miniscript::descriptor::mr::MrLeaf;
use miniscript::descriptor::MuxLeaf;

fn shrincs(tag: u32) -> String { format!("shrincs({:04x}{})", tag, "00".repeat(46)) }

#[test]
fn one_key_multi_mr_and_multi_mux_parse_and_round_trip() {
    let s = format!("multi_mr(1,{})", shrincs(1));
    let leaf = MrLeaf::from_str(&s).unwrap_or_else(|e| panic!("{} refused: {}", s, e));
    assert_eq!(leaf.to_string(), s);
    let s = format!("multi_mux(1,{})", shrincs(1));
    let leaf = MuxLeaf::<XOnlyPublicKey>::from_str(&s).unwrap_or_else(|e| panic!("{} refused: {}", s, e));
    assert_eq!(leaf.to_string(), s);
}

#[test]
fn a_pk_mux_leaf_passes_its_sanity_check() {
    let leaf = MuxLeaf::<XOnlyPublicKey>::from_str(&format!("pk_mux({})", shrincs(1))).unwrap();
    assert!(leaf.sanity_check().is_ok());
}
