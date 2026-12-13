//! Control blocks that `shrincs::verify_mux_input` must refuse and that the other tests do not offer:
//! ones that no longer commit to the output key.

use bdk_wallet::bitcoin::secp256k1::Secp256k1;
use bdk_wallet::bitcoin::{Amount, FeeRate, Psbt, ScriptBuf, Witness};
use bdk_wallet::shrincs::{self, MemoryStateStore, MuxSpend, ShrincsSigner, Structure, VerifyError};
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
fn a_control_block_that_does_not_commit_to_the_output_is_rejected() {
    let (psbt, items) = single_key_spend();
    let n = items.len();
    // Flip the output key parity bit, then separately one byte of the internal key, then the last byte of the
    // Merkle path, if any. The script and the signature are unchanged, so only the commitment is wrong.
    let mut positions = vec![(0usize, 0x01u8), (1, 0x01)];
    if items[n - 1].len() > 33 {
        positions.push((items[n - 1].len() - 1, 0x01));
    }
    for (pos, mask) in positions {
        let mut bad = items.clone();
        bad[n - 1][pos] ^= mask;
        let result = verify_with(&psbt, &bad).map(|_| ());
        assert!(
            matches!(result, Err(VerifyError::InvalidCommitment) | Err(VerifyError::NotMuxSpend)),
            "control block byte {} changed: {:?}",
            pos,
            result
        );
        assert!(result.is_err());
    }
}
