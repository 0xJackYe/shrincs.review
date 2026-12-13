//! Inputs the SHRINCS PSBT signer must handle and that the other tests do not offer: an input whose previous
//! output is given only as non_witness_utxo (the right transaction, then a wrong one), and a tree whose leaf
//! count equals the signer's max_leaves.

use bdk_wallet::bitcoin::secp256k1::Secp256k1;
use bdk_wallet::bitcoin::{Amount, FeeRate, Psbt, ScriptBuf, Transaction, TxOut};
use bdk_wallet::shrincs::{self, MemoryStateStore, ShrincsSigner, Structure};
use bdk_wallet::test_utils::*;
use bdk_wallet::Wallet;

const TPRV: &str = "tprv8ZgxMBicQKsPdy6LMhUtFHAgpocR8GC6QmwMSFpZs7h6Eziw3SpThFfczTDh5rW2krkqffa11UpX3XkeTTB2FvzZKWXqPY54Y6Rq4AQ5R8L";

fn seed(tag: u8) -> [u8; 48] {
    core::array::from_fn(|i| (i as u8).wrapping_mul(17) ^ tag)
}

fn signer(tag: u8) -> ShrincsSigner {
    ShrincsSigner::generate(&seed(tag), Structure::unbalanced(8), MemoryStateStore::new()).unwrap()
}

/// A signer, a funded wallet whose descriptors use its key, an unsigned PSBT spending the funding output, and the
/// funding transaction.
fn setup(tag: u8) -> (ShrincsSigner, Psbt, Transaction) {
    let s = signer(tag);
    let pk = s.public_key();
    let external = shrincs::fallback_descriptor(format!("{TPRV}/86'/1'/0'/0/*"), &pk);
    let internal = shrincs::fallback_descriptor(format!("{TPRV}/86'/1'/0'/1/*"), &pk);
    let (mut wallet, txid) = get_funded_wallet(&external, &internal);
    let psbt = build(&mut wallet);
    let funding = (*wallet.get_tx(txid).unwrap().tx_node.tx).clone();
    (s, psbt, funding)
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
fn an_input_with_only_non_witness_utxo_is_signed() {
    let (mut s, mut psbt, funding) = setup(60);
    assert_eq!(psbt.inputs.len(), 1);
    assert_eq!(funding.compute_txid(), psbt.unsigned_tx.input[0].previous_output.txid);
    psbt.inputs[0].witness_utxo = None;
    psbt.inputs[0].non_witness_utxo = Some(funding);
    assert_eq!(s.sign_psbt(&mut psbt, &Secp256k1::new()).unwrap().len(), 1);
}

#[test]
fn a_non_witness_utxo_of_another_transaction_is_refused() {
    let (mut s, mut psbt, funding) = setup(61);
    // The same outputs in another transaction: its txid differs from the one the input spends.
    let mut other = funding.clone();
    other.output.push(TxOut { value: Amount::from_sat(1), script_pubkey: ScriptBuf::new() });
    assert_ne!(other.compute_txid(), psbt.unsigned_tx.input[0].previous_output.txid);
    psbt.inputs[0].witness_utxo = None;
    psbt.inputs[0].non_witness_utxo = Some(other);
    assert!(s.sign_psbt(&mut psbt, &Secp256k1::new()).is_err());
}

#[test]
fn a_tree_with_exactly_max_leaves_leaves_signs_statefully() {
    let structure = Structure::unbalanced(8);
    let leaves = structure.leaf_count().unwrap();
    let s = ShrincsSigner::generate(&seed(63), structure, MemoryStateStore::new()).unwrap().with_max_leaves(leaves);
    let pk = s.public_key();
    let mut s = s;
    let external = shrincs::fallback_descriptor(format!("{TPRV}/86'/1'/0'/0/*"), &pk);
    let internal = shrincs::fallback_descriptor(format!("{TPRV}/86'/1'/0'/1/*"), &pk);
    let (mut wallet, _) = get_funded_wallet(&external, &internal);
    let mut psbt = build(&mut wallet);
    let signed = s.sign_psbt(&mut psbt, &Secp256k1::new()).unwrap();
    assert_eq!(signed.len(), 1);
    assert!(matches!(signed[0].kind, shrincs::SignatureKind::Stateful { .. }), "{:?}", signed[0].kind);
}
