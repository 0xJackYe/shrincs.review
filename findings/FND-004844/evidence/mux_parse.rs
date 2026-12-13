// 0xc2 CHECKSIGMUX leaf parsing and construction cases that the crate's own tests do not have.
use std::convert::TryFrom;
use miniscript::bitcoin::opcodes::all::{OP_CHECKSIG, OP_CHECKSIGADD, OP_NUMEQUAL};
use miniscript::bitcoin::script::{Builder, PushBytesBuf};
use miniscript::bitcoin::XOnlyPublicKey;
use miniscript::descriptor::{MuxKey, MuxLeaf, ShrincsPk};

/// A SHRINCS key as pushed in a 0xc2 leaf: the scheme flag `0x01`, then 48 bytes.
fn key(tag: u8) -> Vec<u8> {
    let mut k = vec![0x01];
    k.extend(std::iter::repeat(tag).take(48));
    k
}

fn push(b: Builder, bytes: Vec<u8>) -> Builder { b.push_slice(PushBytesBuf::try_from(bytes).unwrap()) }

#[test]
fn two_keys_without_a_threshold_are_not_a_leaf() {
    let two = || push(push(Builder::new(), key(1)).push_opcode(OP_CHECKSIG), key(2)).push_opcode(OP_CHECKSIGADD);
    assert!(MuxLeaf::parse_script(&two().push_int(1).push_opcode(OP_NUMEQUAL).into_script()).is_some());
    assert!(MuxLeaf::parse_script(&two().into_script()).is_none());
}

#[test]
fn multi_mux_refuses_more_than_999_keys() {
    let keys: Vec<MuxKey<XOnlyPublicKey>> = (0..1000u32)
        .map(|i| {
            let mut b = [0u8; 48];
            b[..4].copy_from_slice(&i.to_be_bytes());
            MuxKey::Shrincs(ShrincsPk::from_bytes(b))
        })
        .collect();
    assert!(MuxLeaf::multi(1, keys[..999].to_vec()).is_ok());
    assert!(MuxLeaf::multi(1, keys).is_err());
}
