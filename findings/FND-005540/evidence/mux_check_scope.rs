// The finalizer's interpreter check skips the interpreter only for script path spends through a
// leaf of version 0xc2 (mux_spend_commitment_check). These tests pin down its two early returns.
use std::str::FromStr;

use miniscript::bitcoin::absolute::LockTime;
use miniscript::bitcoin::key::XOnlyPublicKey;
use miniscript::bitcoin::secp256k1::Secp256k1;
use miniscript::bitcoin::taproot::LeafVersion;
use miniscript::bitcoin::transaction::Version;
use miniscript::bitcoin::{Amount, OutPoint, Psbt, ScriptBuf, Sequence, Transaction, TxIn, TxOut, Witness};
use miniscript::psbt::interpreter_check;
use miniscript::Descriptor;

const NUMS: &str = "50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0";
const K1: &str = "c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5";

fn psbt_with_witness(spk: ScriptBuf, witness: Vec<Vec<u8>>) -> Psbt {
    let tx = Transaction {
        version: Version::TWO,
        lock_time: LockTime::ZERO,
        input: vec![TxIn {
            previous_output: OutPoint::default(),
            script_sig: ScriptBuf::new(),
            sequence: Sequence::MAX,
            witness: Witness::default(),
        }],
        output: vec![TxOut { value: Amount::from_sat(9_000), script_pubkey: ScriptBuf::new() }],
    };
    let mut psbt = Psbt::from_unsigned_tx(tx).unwrap();
    psbt.inputs[0].witness_utxo = Some(TxOut { value: Amount::from_sat(10_000), script_pubkey: spk });
    psbt.inputs[0].final_script_witness = Some(Witness::from_slice(&witness));
    psbt
}

// A script path spend of an ordinary tapscript (0xc0) leaf pk(K1), with a signature that is not
// valid, must fail the interpreter check: the commitment alone must not pass it.
#[test]
fn a_0xc0_leaf_spend_with_a_bad_signature_fails_the_check() {
    let desc = Descriptor::<XOnlyPublicKey>::from_str(&format!("tr({},pk({}))", NUMS, K1)).unwrap();
    let tr = match &desc {
        Descriptor::Tr(tr) => tr.clone(),
        _ => unreachable!(),
    };
    let info = tr.spend_info();
    let (script, version) = info.script_map().keys().next().unwrap().clone();
    assert_eq!(version, LeafVersion::TapScript);
    let control_block = info.control_block(&(script.clone(), version)).unwrap();
    let witness = vec![vec![1u8; 64], script.to_bytes(), control_block.serialize()];
    let psbt = psbt_with_witness(desc.script_pubkey(), witness);
    assert!(interpreter_check(&psbt, &Secp256k1::verification_only()).is_err());
}

// A one-item witness whose item happens to decode as a control block of leaf version 0xc2 must
// be refused, not make the check panic.
#[test]
fn a_one_item_witness_that_decodes_as_a_0xc2_control_block_does_not_panic() {
    let desc = Descriptor::<XOnlyPublicKey>::from_str(&format!("tr({})", K1)).unwrap();
    let mut item = vec![0xc2];
    item.extend_from_slice(&[0x50, 0x92, 0x9b, 0x74, 0xc1, 0xa0, 0x49, 0x54, 0xb7, 0x8b, 0x4b, 0x60, 0x35, 0xe9, 0x7a, 0x5e,
        0x07, 0x8a, 0x5a, 0x0f, 0x28, 0xec, 0x96, 0xd5, 0x47, 0xbf, 0xee, 0x9a, 0xce, 0x80, 0x3a, 0xc0]);
    item.extend_from_slice(&[7u8; 32]);
    assert_eq!(item.len(), 65);
    let psbt = psbt_with_witness(desc.script_pubkey(), vec![item]);
    let result = std::panic::catch_unwind(|| interpreter_check(&psbt, &Secp256k1::verification_only()).is_err());
    assert_eq!(result.ok(), Some(true), "the check panicked or passed");
}
