// P2MR cases for the PSBT finalizer and its interpreter check that the crate's own tests do not have.
use std::str::FromStr;

use miniscript::bitcoin::secp256k1::Secp256k1;
use miniscript::bitcoin::{absolute, transaction, Amount, OutPoint, Psbt, Transaction, TxIn, TxOut, Witness};
use miniscript::descriptor::MrLeafInfo;
use miniscript::psbt::{interpreter_check, PsbtExt, PsbtInputExt};
use miniscript::{Descriptor, DescriptorPublicKey};

fn shrincs(tag: u8) -> String { format!("{:02x}", tag).repeat(48) }
fn p521(tag: u8) -> String { format!("00{}", format!("{:02x}", tag).repeat(65)) }

/// A PSBT spending a two-leaf P2MR output, a SHRINCS leaf and a P-521 leaf, and the leaves.
fn psbt() -> (Psbt, Vec<(Vec<u8>, Vec<u8>, miniscript::bitcoin::psbt::raw::ProprietaryKey)>) {
    let s = format!("mr({{pk_mr(shrincs({})),pk_mr(p521({}))}})", shrincs(1), p521(2));
    let desc = Descriptor::<DescriptorPublicKey>::from_str(&s).unwrap();
    let derived = desc.at_derivation_index(0).unwrap();
    let spk = derived.script_pubkey();
    let tx = Transaction {
        version: transaction::Version::TWO,
        lock_time: absolute::LockTime::ZERO,
        input: vec![TxIn { previous_output: OutPoint::null(), ..Default::default() }],
        output: vec![TxOut { value: Amount::from_sat(1000), script_pubkey: spk.clone() }],
    };
    let mut psbt = Psbt::from_unsigned_tx(tx).unwrap();
    psbt.inputs[0].witness_utxo = Some(TxOut { value: Amount::from_sat(2000), script_pubkey: spk });
    psbt.inputs[0].update_with_descriptor_unchecked(&derived).unwrap();
    let mr = match &derived {
        Descriptor::Mr(mr) => mr,
        _ => unreachable!(),
    };
    let leaves = mr
        .leaves()
        .iter()
        .map(|info: &MrLeafInfo<'_>| {
            let key = info.leaf.keys()[0];
            (info.script.to_bytes(), info.control_block.clone(), key.psbt_sig_key(&info.leaf_hash))
        })
        .collect();
    (psbt, leaves)
}

#[test]
fn the_finalizer_uses_the_cheapest_signed_leaf() {
    let (mut psbt, leaves) = psbt();
    // A 549-byte signature for the SHRINCS leaf and a 132-byte one for the P-521 leaf.
    psbt.inputs[0].proprietary.insert(leaves[0].2.clone(), vec![1; 549]);
    psbt.inputs[0].proprietary.insert(leaves[1].2.clone(), vec![7; 132]);
    psbt.finalize_mut(&Secp256k1::verification_only()).unwrap();
    let witness = psbt.inputs[0].final_script_witness.as_ref().unwrap().to_vec();
    assert_eq!(witness, [vec![7; 132], leaves[1].0.clone(), leaves[1].1.clone()]);
}

#[test]
fn the_interpreter_check_refuses_a_control_block_that_does_not_commit() {
    let (mut psbt, leaves) = psbt();
    psbt.inputs[0].proprietary.insert(leaves[1].2.clone(), vec![7; 132]);
    let secp = Secp256k1::verification_only();
    psbt.finalize_mut(&secp).unwrap();
    assert!(interpreter_check(&psbt, &secp).is_ok());
    // The control block of the other leaf, with this leaf's script.
    psbt.inputs[0].final_script_witness =
        Some(Witness::from_slice(&[vec![7; 132], leaves[1].0.clone(), leaves[0].1.clone()]));
    assert!(interpreter_check(&psbt, &secp).is_err());
    assert!(psbt.extract(&secp).is_err());
}

#[test]
fn the_interpreter_check_refuses_a_witness_of_one_item() {
    let (mut psbt, leaves) = psbt();
    psbt.inputs[0].final_script_witness = Some(Witness::from_slice(&[leaves[1].1.clone()]));
    assert!(interpreter_check(&psbt, &Secp256k1::verification_only()).is_err());
}

#[test]
fn the_interpreter_check_accepts_a_committed_spend_with_an_annex() {
    let (mut psbt, leaves) = psbt();
    psbt.inputs[0].proprietary.insert(leaves[1].2.clone(), vec![7; 132]);
    let secp = Secp256k1::verification_only();
    psbt.finalize_mut(&secp).unwrap();
    let mut items = psbt.inputs[0].final_script_witness.as_ref().unwrap().to_vec();
    items.push(vec![0x50, 0x01]);
    psbt.inputs[0].final_script_witness = Some(Witness::from_slice(&items));
    assert!(interpreter_check(&psbt, &secp).is_ok());
}
