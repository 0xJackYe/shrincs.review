// Negative cases for verify_p2mr_commitment that the crate's own tests do not have.
use miniscript::bitcoin::hashes::Hash;
use miniscript::bitcoin::taproot::{LeafVersion, TapLeafHash, TapNodeHash};
use miniscript::bitcoin::ScriptBuf;
use miniscript::descriptor::mr::verify_p2mr_commitment;

fn leaf_script() -> ScriptBuf { ScriptBuf::from_bytes(vec![0x51]) }

fn leaf_hash() -> TapNodeHash {
    TapNodeHash::from(TapLeafHash::from_script(&leaf_script(), LeafVersion::from_consensus(0xc2).unwrap()))
}

fn p2mr(root: TapNodeHash) -> ScriptBuf {
    let mut bytes = vec![0x52, 0x20];
    bytes.extend_from_slice(root.as_byte_array());
    ScriptBuf::from_bytes(bytes)
}

// The output and control block of a leaf at the given depth, with arbitrary siblings.
fn at_depth(depth: usize) -> (ScriptBuf, Vec<u8>) {
    let mut node = leaf_hash();
    let mut control_block = vec![0xc3];
    for i in 0..depth {
        let sibling = TapNodeHash::from_byte_array([i as u8; 32]);
        control_block.extend_from_slice(sibling.as_byte_array());
        node = TapNodeHash::from_node_hashes(node, sibling);
    }
    (p2mr(node), control_block)
}

#[test]
fn control_byte_with_the_low_bit_clear_is_rejected() {
    let (spk, mut control_block) = at_depth(1);
    assert!(verify_p2mr_commitment(&spk, &leaf_script(), &control_block).is_some());
    control_block[0] = 0xc2;
    assert!(verify_p2mr_commitment(&spk, &leaf_script(), &control_block).is_none());
}

#[test]
fn tree_of_a_single_leaf_is_rejected() {
    let (spk, control_block) = at_depth(0);
    assert_eq!(control_block, [0xc3]);
    assert!(verify_p2mr_commitment(&spk, &leaf_script(), &control_block).is_none());
}

#[test]
fn branch_deeper_than_128_is_rejected() {
    let (spk, control_block) = at_depth(128);
    assert!(verify_p2mr_commitment(&spk, &leaf_script(), &control_block).is_some());
    let (spk, control_block) = at_depth(129);
    assert!(verify_p2mr_commitment(&spk, &leaf_script(), &control_block).is_none());
}
