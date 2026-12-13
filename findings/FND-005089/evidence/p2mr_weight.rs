// The weight estimate of a P2MR spend must match the size of the witness it estimates, also where the number of
// witness elements needs a 3-byte length prefix: a multi_mr leaf of 251 keys has 251 + 2 = 253 elements.
use std::str::FromStr;

use miniscript::bitcoin::Witness;
use miniscript::{Descriptor, DescriptorPublicKey};

fn case(n: usize) {
    let keys: Vec<String> = (1..=n).map(|i| format!("shrincs({:096x})", i)).collect();
    let p521 = format!("00{}", "02".repeat(65));
    let s = format!("mr({{multi_mr(1,{}),pk_mr(p521({}))}})", keys.join(","), p521);
    let desc = Descriptor::<DescriptorPublicKey>::from_str(&s).unwrap().at_derivation_index(0).unwrap();
    let mr = match &desc {
        Descriptor::Mr(mr) => mr,
        _ => unreachable!(),
    };
    let leaves = mr.leaves();
    let big = leaves.iter().find(|info| info.leaf.keys().len() == n).unwrap();
    // The largest satisfaction of the big leaf: one SHRINCS signature of 548 bytes plus its sighash byte, and an empty
    // item for each other key, then the script and the control block.
    let mut items: Vec<Vec<u8>> = vec![vec![0u8; 549]];
    items.extend(std::iter::repeat(Vec::new()).take(n - 1));
    items.push(big.script.to_bytes());
    items.push(big.control_block.clone());
    let witness = Witness::from_slice(&items);
    // The transaction weight without witnesses already counts one byte for an empty witness.
    let expected = witness.size() - 1;
    let estimated = mr.max_weight_to_satisfy_with_shrincs_sig_size(548).unwrap().to_wu() as usize;
    assert_eq!(estimated, expected, "{n} keys");
}

#[test]
fn the_weight_estimate_matches_the_witness_around_the_element_count_boundary() {
    for n in [250, 251, 252] {
        case(n);
    }
}
