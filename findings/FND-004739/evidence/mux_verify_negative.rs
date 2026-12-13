//! Witnesses that `shrincs::verify_mux_input` must refuse and that the other tests do not offer:
//! an extra stack item, more signatures than the threshold, and a witness of a single item.

use bdk_wallet::bitcoin::secp256k1::Secp256k1;
use bdk_wallet::bitcoin::{Amount, FeeRate, Psbt, ScriptBuf, Witness};
use bdk_wallet::shrincs::{self, MemoryStateStore, MuxKey, MuxSpend, ShrincsSigner, Structure, VerifyError};
use bdk_wallet::test_utils::*;
use bdk_wallet::Wallet;

const TPRV: &str = "tprv8ZgxMBicQKsPdy6LMhUtFHAgpocR8GC6QmwMSFpZs7h6Eziw3SpThFfczTDh5rW2krkqffa11UpX3XkeTTB2FvzZKWXqPY54Y6Rq4AQ5R8L";

fn seed(tag: u8) -> [u8; 48] {
    core::array::from_fn(|i| (i as u8).wrapping_mul(17) ^ tag)
}

fn signer(tag: u8) -> ShrincsSigner {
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

fn verify_with(psbt: &Psbt, items: &[Vec<u8>]) -> Result<MuxSpend, VerifyError> {
    let mut psbt = psbt.clone();
    psbt.inputs[0].final_script_witness = Some(Witness::from_slice(items));
    shrincs::verify_finalized_psbt_input(&Secp256k1::new(), &psbt, 0)
}

/// A finalized spend through a `pk_mux(shrincs(..))` leaf: `<sig> <script> <control block>`.
fn single_key_spend() -> (Psbt, Vec<Vec<u8>>) {
    let mut s = signer(50);
    let pk = s.public_key();
    let external = shrincs::fallback_descriptor(format!("{TPRV}/86'/1'/0'/0/*"), &pk);
    let internal = shrincs::fallback_descriptor(format!("{TPRV}/86'/1'/0'/1/*"), &pk);
    let (mut wallet, _) = get_funded_wallet(&external, &internal);
    let mut psbt = build(&mut wallet);
    assert_eq!(s.sign_psbt(&mut psbt, &Secp256k1::new()).unwrap().len(), 1);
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
    assert_eq!(verify_with(&psbt, &[last]).map(|_| ()), Err(VerifyError::NotMuxSpend));
}

#[test]
fn more_signatures_than_the_threshold_are_rejected() {
    let secp = Secp256k1::new();
    let mut signers = [signer(51), signer(52)];
    let descriptor = format!(
        "tr({},multi_mux(1,shrincs({}),shrincs({})))",
        shrincs::UNSPENDABLE_INTERNAL_KEY,
        signers[0].public_key(),
        signers[1].public_key()
    );
    let (mut wallet, _) = get_funded_wallet_single(&descriptor);
    let mut psbt = build(&mut wallet);
    for s in signers.iter_mut() {
        assert_eq!(s.sign_psbt(&mut psbt, &secp).unwrap().len(), 1);
    }
    let signed = psbt.clone();
    assert!(wallet.finalize_psbt(&mut psbt).unwrap());
    let mut items = psbt.inputs[0].final_script_witness.clone().unwrap().to_vec();
    let spend = verify_with(&psbt, &items).unwrap();
    assert_eq!(spend.signed.iter().filter(|s| **s).count(), 1);

    // Put the other key's signature, made for this transaction, in the slot the finalizer left empty.
    let keys = spend.leaf.keys();
    for (i, key) in keys.iter().enumerate() {
        let slot = keys.len() - 1 - i;
        if items[slot].is_empty() {
            let MuxKey::Shrincs(pk) = key else { panic!("a SHRINCS key") };
            items[slot] = signed.inputs[0].proprietary[&pk.psbt_sig_key(&spend.leaf_hash)].clone();
        }
    }
    assert!(items[..2].iter().all(|item| !item.is_empty()));
    assert_eq!(
        verify_with(&psbt, &items).map(|_| ()),
        Err(VerifyError::WrongSignatureCount { expected: 1, found: 2 })
    );
}
