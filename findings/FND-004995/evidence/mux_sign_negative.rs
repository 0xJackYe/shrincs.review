//! An input that is already finalized, with its 0xc2 leaf still described in the PSBT, must not be
//! signed by `ShrincsSigner::sign_psbt`, so that no one-time key is spent on it. The other tests do
//! not offer such an input.

use bdk_wallet::bitcoin::secp256k1::Secp256k1;
use bdk_wallet::bitcoin::{Amount, FeeRate, Psbt, ScriptBuf, Witness};
use bdk_wallet::shrincs::{self, KeyState, MemoryStateStore, ShrincsSigner, StateStore, Structure};
use bdk_wallet::test_utils::*;
use bdk_wallet::Wallet;

const TPRV: &str = "tprv8ZgxMBicQKsPdy6LMhUtFHAgpocR8GC6QmwMSFpZs7h6Eziw3SpThFfczTDh5rW2krkqffa11UpX3XkeTTB2FvzZKWXqPY54Y6Rq4AQ5R8L";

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

#[test]
fn a_finalized_input_is_not_signed_again() {
    let mut signer = ShrincsSigner::generate(&seed(70), Structure::unbalanced(8), MemoryStateStore::new()).unwrap();
    let pk = signer.public_key();
    let external = shrincs::fallback_descriptor(format!("{TPRV}/86'/1'/0'/0/*"), &pk);
    let internal = shrincs::fallback_descriptor(format!("{TPRV}/86'/1'/0'/1/*"), &pk);
    let (mut wallet, _) = get_funded_wallet(&external, &internal);
    let mut psbt = build(&mut wallet);
    assert!(!psbt.inputs[0].tap_scripts.is_empty());
    // A final witness, as another finalizer might leave it, with the leaf still in `tap_scripts`.
    psbt.inputs[0].final_script_witness = Some(Witness::from_slice(&[vec![0x01]]));
    assert!(signer.sign_psbt(&mut psbt, &Secp256k1::new()).unwrap().is_empty());
    assert_eq!(signer.store().unwrap().state(&pk).unwrap(), Some(KeyState::Next(0)));
}
