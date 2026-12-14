//! Cases where `p2mr::sign_pqc` must not sign, and so must not spend a one-time key, that the other
//! tests do not offer: a leaf script the spent output does not commit to, and an input already finalized.

use bdk_wallet::bitcoin::opcodes::all::{OP_CHECKSIG, OP_NUMEQUAL};
use bdk_wallet::bitcoin::script::{Builder, PushBytesBuf};
use bdk_wallet::bitcoin::{Amount, FeeRate, Psbt, ScriptBuf, Witness};
use bdk_wallet::p2mr::{self, p521};
use bdk_wallet::shrincs::{KeyState, MemoryStateStore, ShrincsSigner, StateStore, Structure};
use bdk_wallet::test_utils::*;
use bdk_wallet::Wallet;

fn seed(tag: u8) -> [u8; 48] {
    core::array::from_fn(|i| (i as u8).wrapping_mul(17) ^ tag)
}

fn build(wallet: &mut Wallet) -> Psbt {
    let mut builder = wallet.build_tx();
    builder
        .add_recipient(
            ScriptBuf::from_hex("0014c692ecf13534982a9a2834565cbd37add8027140").unwrap(),
            Amount::from_sat(20_000),
        )
        .fee_rate(FeeRate::from_sat_per_vb(2).unwrap());
    builder.finish().unwrap()
}

fn setup() -> (Wallet, ShrincsSigner, Psbt) {
    let signer = ShrincsSigner::generate(&seed(60), Structure::unbalanced(8), MemoryStateStore::new()).unwrap();
    let p521_key = p521::SecretKey::from_seed(b"sign negative");
    let descriptor = p2mr::pqc_and_ecc_descriptor(&signer.public_key(), &p521_key.public_key());
    let (mut wallet, _) = get_funded_wallet_single(&descriptor);
    let psbt = build(&mut wallet);
    (wallet, signer, psbt)
}

#[test]
fn a_leaf_the_output_does_not_commit_to_is_not_signed() {
    let (_wallet, mut signer, mut psbt) = setup();
    let pk = signer.public_key();
    // `<0x01 || key> OP_CHECKSIG OP_1 OP_NUMEQUAL`, a 1-of-1 leaf with our key, with a control block
    // that commits to nothing in the output.
    let mut key = vec![p2mr::P2MR_KEY_TYPE_SHRINCS];
    key.extend_from_slice(&pk.to_bytes());
    let script = Builder::new()
        .push_slice(PushBytesBuf::try_from(key).unwrap())
        .push_opcode(OP_CHECKSIG)
        .push_int(1)
        .push_opcode(OP_NUMEQUAL)
        .into_script();
    let mut control_block = vec![0xc3];
    control_block.extend([0x42u8; 32]);
    psbt.inputs[0]
        .proprietary
        .insert(p2mr::psbt_leaf_script_key(&control_block), script.to_bytes());

    let signed = p2mr::sign_pqc(&mut psbt, &mut signer, None, None).unwrap();
    // One signature, for the real leaf; the extra entry spends nothing.
    assert_eq!(signed.len(), 1);
    assert_eq!(signer.store().unwrap().state(&pk).unwrap(), Some(KeyState::Next(1)));
}

#[test]
fn a_finalized_input_is_not_signed_again() {
    // An input that already has a final witness, as another finalizer might leave it, with the PSBT's
    // leaf entries still present.
    let (_wallet, mut signer, mut psbt) = setup();
    let pk = signer.public_key();
    psbt.inputs[0].final_script_witness = Some(Witness::from_slice(&[vec![0x01]]));
    assert!(p2mr::sign_pqc(&mut psbt, &mut signer, None, None).unwrap().is_empty());
    assert_eq!(signer.store().unwrap().state(&pk).unwrap(), Some(KeyState::Next(0)));
}
