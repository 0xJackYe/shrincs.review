//! Signatures shorter than N + WOTS_SIGN_LEN, which verify must refuse without panicking, and which the other tests
//! do not offer.

extern crate shrincs_rs as shrincs;

use shrincs::{SHRINCS_B, SHRINCS_B32, SHRINCS_L, constants::Params, shrincs as shrincs_api};

fn check<P: Params>() {
    let seed = [3u8; 48];
    let mut pk = shrincs_api::PublicKey::default();
    let mut sk = shrincs_api::SecretKey::default();
    let mut st = shrincs_api::State::default();
    shrincs_api::restore::<P>(&seed, &mut pk, &mut sk, &mut st);
    let msg = b"message";
    let short = P::N + P::WOTS_SIGN_LEN;
    // Every length below the minimum, through the public verify and verify_stateful.
    for len in 0..short {
        let sig: Vec<u8> = (0..len).map(|i| (i * 7) as u8).collect();
        let r = std::panic::catch_unwind(|| shrincs_api::verify::<P>(msg, &sig, &pk));
        assert_eq!(r.ok(), Some(false), "length {}", len);
        let r = std::panic::catch_unwind(|| shrincs_api::verify_stateful::<P>(msg, &sig, &pk));
        assert_eq!(r.ok(), Some(false), "verify_stateful, length {}", len);
    }
}

#[test]
fn signatures_below_the_minimum_length_are_refused() {
    check::<SHRINCS_L>();
    check::<SHRINCS_B>();
    check::<SHRINCS_B32>();
}
