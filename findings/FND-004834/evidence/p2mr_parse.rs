// P2MR leaf parsing and construction cases that the crate's own tests do not have.
use std::convert::TryFrom;
use miniscript::bitcoin::opcodes::all::{OP_CHECKSIG, OP_CHECKSIGADD, OP_NUMEQUAL, OP_PUSHNUM_1};
use miniscript::bitcoin::script::{Builder, PushBytesBuf};
use miniscript::descriptor::{MrKey, MrLeaf, MrLeafVersion, ShrincsPk};

/// A SHRINCS key as pushed in a P2MR leaf of the PQC version: `0x01 || 48 bytes`.
fn key(tag: u8) -> Vec<u8> {
    let mut k = vec![0x01];
    k.extend(std::iter::repeat(tag).take(48));
    k
}

fn push(b: Builder, bytes: Vec<u8>) -> Builder { b.push_slice(PushBytesBuf::try_from(bytes).unwrap()) }

fn two_keys() -> Builder {
    push(push(Builder::new(), key(1)).push_opcode(OP_CHECKSIG), key(2)).push_opcode(OP_CHECKSIGADD)
}

#[test]
fn a_shrincs_key_of_49_bytes_is_not_a_key() {
    assert!(ShrincsPk::from_slice(&[7u8; 49]).is_none());
    let mut long = vec![0x01];
    long.extend([7u8; 49]);
    let script = push(Builder::new(), long).push_opcode(OP_CHECKSIG).into_script();
    assert!(MrLeaf::parse_script(&script, MrLeafVersion::Pqc).is_none());
}

#[test]
fn two_keys_without_a_threshold_are_not_a_leaf() {
    let with_threshold = two_keys().push_int(1).push_opcode(OP_NUMEQUAL).into_script();
    assert!(MrLeaf::parse_script(&with_threshold, MrLeafVersion::Pqc).is_some());
    let without = two_keys().into_script();
    assert!(MrLeaf::parse_script(&without, MrLeafVersion::Pqc).is_none());
}

#[test]
fn opcodes_after_the_threshold_are_not_a_leaf() {
    let script = two_keys().push_int(1).push_opcode(OP_NUMEQUAL).push_opcode(OP_PUSHNUM_1).into_script();
    assert!(MrLeaf::parse_script(&script, MrLeafVersion::Pqc).is_none());
}

#[test]
fn multi_mr_refuses_more_than_999_keys() {
    let keys: Vec<MrKey> = (0..1000u32)
        .map(|i| {
            let mut b = [0u8; 48];
            b[..4].copy_from_slice(&i.to_be_bytes());
            MrKey::Shrincs(ShrincsPk::from_bytes(b))
        })
        .collect();
    assert!(MrLeaf::multi(1, keys[..999].to_vec()).is_ok());
    assert!(MrLeaf::multi(1, keys).is_err());
}
