//! Stateful signing must refuse a state that is not marked valid, as restore leaves it.
//! The only other test of this (tests/kat.rs) needs the kat-tests feature, which CI does not enable.

extern crate shrincs_rs as shrincs;

use shrincs::{SHRINCS_B, SHRINCS_B32, SHRINCS_L, constants::Params, shrincs as shrincs_api};

fn refuses_invalid_state<P: Params>() {
    let seed = [5u8; 48];
    let mut pk = shrincs_api::PublicKey::default();
    let mut sk = shrincs_api::SecretKey::default();
    let mut st = shrincs_api::State::default();
    shrincs_api::restore::<P>(&seed, &mut pk, &mut sk, &mut st);
    assert!(!st.valid);
    assert!(matches!(
        shrincs_api::sign_stateful::<P>(b"message", &mut sk, &mut st),
        Err(shrincs_api::Error::InvalidState)
    ));
    assert_eq!(st.q, 0, "a refused signature must not advance the counter");
}

#[test]
fn stateful_signing_refuses_a_restored_state() {
    refuses_invalid_state::<SHRINCS_L>();
    refuses_invalid_state::<SHRINCS_B>();
    refuses_invalid_state::<SHRINCS_B32>();
}
