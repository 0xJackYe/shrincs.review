#![cfg(feature = "kat-tests")]
//! Signer-side PORS+FP check against the C++ reference vectors: keep the
//! reference's randomizer and indices, and require the Rust signer's leaf
//! secrets and octopus authentication path to equal the reference bytes.
extern crate shrincs_rs as shrincs;
use shrincs::address::{Adrs, set_type_and_clear};
use shrincs::constants::Params;
use shrincs::constants::address_types::SL_H_MSG;
use shrincs::hash::{Sha256Ctx, sha256_finalize_32};
use shrincs::pors_fp::{pors_auth_path, pors_msg_to_indices, pors_sk_gen};
use shrincs::{PublicKey, SHRINCS_B, SHRINCS_L, SecretKey, State, restore};

fn hex(s: &str) -> Vec<u8> {
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap()).collect()
}

fn stateless_records(text: &str) -> Vec<([u8; 48], Vec<u8>, Vec<u8>)> {
    let mut out = Vec::new();
    for block in text.split("\n\n") {
        let f: Vec<(&str, &str)> = block
            .lines()
            .filter_map(|l| l.split_once('='))
            .map(|(k, v)| (k.trim(), v.trim()))
            .collect();
        let g = |k: &str| f.iter().find(|(a, _)| *a == k).map(|(_, v)| *v);
        if let (Some(l), Some(s), Some(m), Some(sig)) = (g("label"), g("seed"), g("msg"), g("sig")) {
            if l.contains("stateless") && sig != "N/A" {
                out.push((hex(s).try_into().unwrap(), hex(m), hex(sig)));
            }
        }
    }
    out
}

fn check<P: Params>(text: &str, name: &str) {
    let recs = stateless_records(text);
    assert!(!recs.is_empty());
    let mut checked = 0;
    for (seed, msg, sig) in &recs {
        if sig.len() != P::SL_SIZE {
            continue;
        }
        let (mut pk, mut sk, mut st) = (PublicKey::default(), SecretKey::default(), State::default());
        restore::<P>(seed, &mut pk, &mut sk, &mut st);
        let zero = [0u8; 32];
        let hash_ctx = Sha256Ctx::new().add_to_ctx(&pk.seed).add_to_ctx(&zero).add_to_ctx(&zero[..16]);
        let pors_sig = &sig[P::N..P::N + P::PORS_SIGN_LEN];
        let r = &pors_sig[..P::R_LEN];

        let mut adrs: Adrs = [0u8; 32];
        set_type_and_clear(&mut adrs, SL_H_MSG);
        let ctx = hash_ctx.add_to_ctx(&adrs).add_to_ctx(r).add_to_ctx(&pk.root).add_to_ctx(msg);
        let mut digest = [0u8; 32];
        sha256_finalize_32(&ctx, &mut digest);
        let mut xof = vec![0u8; P::XOF_BLOCK_IDX * 32];
        let indices = pors_msg_to_indices::<P>(&digest, &mut adrs, &hash_ctx, &mut xof);

        let mut adrs: Adrs = [0u8; 32];
        let mut off = P::R_LEN;
        for &i in &indices {
            let sk_i = pors_sk_gen::<P>(&sk.seed, &hash_ctx, &mut adrs, i);
            assert_eq!(&sk_i[..], &pors_sig[off..off + P::N], "{name}: leaf secret {i}");
            off += P::N;
        }
        let (auth, a_len) = pors_auth_path::<P>(&sk.seed, &hash_ctx, &mut adrs, &indices);
        assert_eq!(&auth[..], &pors_sig[off..off + a_len * P::N], "{name}: octopus auth path");
        checked += 1;
    }
    assert!(checked > 0, "{name}: no stateless records");
    eprintln!("{name}: {checked} stateless record(s) matched");
}

#[test]
fn pors_signer_matches_cpp_b() {
    check::<SHRINCS_B>(include_str!("SHRINCS-B_pass.rsp"), "B-pass");
    check::<SHRINCS_B>(include_str!("SHRINCS-B_fail.rsp"), "B-fail");
}

#[test]
fn pors_signer_matches_cpp_l() {
    check::<SHRINCS_L>(include_str!("SHRINCS-L_pass.rsp"), "L-pass");
    check::<SHRINCS_L>(include_str!("SHRINCS-L_fail.rsp"), "L-fail");
}
