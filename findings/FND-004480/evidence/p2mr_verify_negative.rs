//! Witnesses that `verify_p2mr_input` must refuse and that the other P2MR tests do not offer:
//! an extra stack item, more signatures than the threshold, and a witness of a single item.

use bdk_wallet::bitcoin::{Amount, FeeRate, Psbt, ScriptBuf, Witness};
use bdk_wallet::p2mr::{self, VerifyError, p521};
use bdk_wallet::shrincs::{MemoryStateStore, ShrincsSigner, Structure};
use bdk_wallet::test_utils::*;
use bdk_wallet::Wallet;

fn seed(tag: u8) -> [u8; 48] {
    core::array::from_fn(|i| (i as u8).wrapping_mul(17) ^ tag)
}

fn shrincs_signer(tag: u8) -> ShrincsSigner {
    ShrincsSigner::generate(&seed(tag), Structure::unbalanced(8), MemoryStateStore::new()).unwrap()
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

fn verify_with(psbt: &Psbt, items: &[Vec<u8>]) -> Result<p2mr::P2mrSpend, VerifyError> {
    let mut psbt = psbt.clone();
    psbt.inputs[0].final_script_witness = Some(Witness::from_slice(items));
    p2mr::verify_finalized_psbt_input(&psbt, 0)
}

/// A finalized spend through a leaf of a single SHRINCS key: `<sig> <script> <control block>`.
fn single_key_spend() -> (Psbt, Vec<Vec<u8>>) {
    let mut signer = shrincs_signer(40);
    let p521_key = p521::SecretKey::from_seed(b"negative");
    let descriptor = p2mr::pqc_and_ecc_descriptor(&signer.public_key(), &p521_key.public_key());
    let (mut wallet, _) = get_funded_wallet_single(&descriptor);
    let mut psbt = build(&mut wallet);
    p2mr::sign_pqc(&mut psbt, &mut signer, None, None).unwrap();
    assert!(wallet.finalize_psbt(&mut psbt).unwrap());
    let items = psbt.inputs[0].final_script_witness.clone().unwrap().to_vec();
    assert_eq!(items.len(), 3);
    assert!(verify_with(&psbt, &items).is_ok());
    (psbt, items)
}

#[test]
fn an_extra_stack_item_is_rejected() {
    let (psbt, items) = single_key_spend();
    let mut more = items.clone();
    more.insert(0, vec![0x01]);
    assert_eq!(
        verify_with(&psbt, &more).map(|_| ()),
        Err(VerifyError::WrongStackSize { expected: 1, found: 2 })
    );
}

#[test]
fn a_witness_of_one_item_is_rejected() {
    let (psbt, items) = single_key_spend();
    let last = items.last().unwrap().clone();
    assert_eq!(verify_with(&psbt, &[last]).map(|_| ()), Err(VerifyError::WitnessTooShort));
}

#[test]
fn more_signatures_than_the_threshold_are_rejected() {
    let mut signers = [shrincs_signer(41), shrincs_signer(42)];
    let p521_key = p521::SecretKey::from_seed(b"negative ecc");
    let descriptor = format!(
        "mr({{multi_mr(1,shrincs({}),shrincs({})),pk_mr(p521({}))}})",
        signers[0].public_key(),
        signers[1].public_key(),
        p521_key.public_key()
    );
    let (mut wallet, _) = get_funded_wallet_single(&descriptor);
    let mut psbt = build(&mut wallet);
    for signer in signers.iter_mut() {
        assert_eq!(p2mr::sign_pqc(&mut psbt, signer, None, None).unwrap().len(), 1);
    }
    let signed = psbt.clone();
    assert!(wallet.finalize_psbt(&mut psbt).unwrap());
    let mut items = psbt.inputs[0].final_script_witness.clone().unwrap().to_vec();
    let spend = verify_with(&psbt, &items).unwrap();
    assert_eq!(spend.signed.iter().filter(|s| **s).count(), 1);

    // Put the second key's signature, made for this transaction, in the slot the finalizer left empty.
    let leaf_hash = spend.leaf.leaf_hash();
    let keys = spend.leaf.keys();
    for (i, key) in keys.iter().enumerate() {
        let slot = keys.len() - 1 - i;
        if items[slot].is_empty() {
            items[slot] = signed.inputs[0].proprietary[&key.psbt_sig_key(&leaf_hash)].clone();
        }
    }
    assert!(items[..2].iter().all(|item| !item.is_empty()));
    assert_eq!(
        verify_with(&psbt, &items).map(|_| ()),
        Err(VerifyError::WrongSignatureCount { expected: 1, found: 2 })
    );
}
