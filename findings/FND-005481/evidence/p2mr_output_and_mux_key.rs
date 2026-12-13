// Negative cases for two checks of the P2MR and mux code that the crate's own tests do not have:
// verify_p2mr_commitment must refuse an output that is not P2MR, and shrincs() in a mux leaf takes exactly one key.
use std::str::FromStr;

use miniscript::bitcoin::hashes::Hash;
use miniscript::bitcoin::key::XOnlyPublicKey;
use miniscript::bitcoin::taproot::{LeafVersion, TapLeafHash, TapNodeHash};
use miniscript::bitcoin::ScriptBuf;
use miniscript::descriptor::mr::verify_p2mr_commitment;
use miniscript::descriptor::MuxLeaf;

fn leaf_script() -> ScriptBuf { ScriptBuf::from_bytes(vec![0x51]) }

// A control block of depth 1 for the leaf, and the 32-byte root it commits to.
fn commitment() -> (Vec<u8>, [u8; 32]) {
    let leaf = TapNodeHash::from(TapLeafHash::from_script(&leaf_script(), LeafVersion::from_consensus(0xc2).unwrap()));
    let sibling = TapNodeHash::from_byte_array([7; 32]);
    let mut control_block = vec![0xc3];
    control_block.extend_from_slice(sibling.as_byte_array());
    (control_block, TapNodeHash::from_node_hashes(leaf, sibling).to_byte_array())
}

fn output(version_opcode: u8, program: &[u8]) -> ScriptBuf {
    let mut bytes = vec![version_opcode, program.len() as u8];
    bytes.extend_from_slice(program);
    ScriptBuf::from_bytes(bytes)
}

#[test]
fn an_output_that_is_not_p2mr_is_refused() {
    let (control_block, root) = commitment();
    assert!(verify_p2mr_commitment(&output(0x52, &root), &leaf_script(), &control_block).is_some());
    // The same 32-byte program as witness version 1 (P2TR), version 0 (P2WSH) and version 3.
    for version_opcode in [0x51, 0x00, 0x53] {
        let spk = output(version_opcode, &root);
        assert!(
            verify_p2mr_commitment(&spk, &leaf_script(), &control_block).is_none(),
            "accepted {:?}", spk
        );
    }
}

#[test]
fn shrincs_takes_exactly_one_key() {
    let key = "ab".repeat(48);
    let one = format!("pk_mux(shrincs({key}))");
    assert!(MuxLeaf::<XOnlyPublicKey>::from_str(&one).is_ok());
    let two = format!("pk_mux(shrincs({key},{key}))");
    assert!(MuxLeaf::<XOnlyPublicKey>::from_str(&two).is_err(), "accepted {}", two);
}
