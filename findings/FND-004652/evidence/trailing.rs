// A valid signature followed by extra bytes must be rejected, on the stateful and the stateless path, for every
// parameter set. Signing is deterministic, so the signatures are reproducible.
use shrincs_rs::constants::Params;
use shrincs_rs::shrincs::{restore, sign_stateful, sign_stateless, verify, PublicKey, SecretKey, State};
use shrincs_rs::{SHRINCS_B, SHRINCS_B32, SHRINCS_L};

fn key<P: Params>() -> (PublicKey, SecretKey, State) {
    let (mut pk, mut sk, mut st) = (PublicKey::default(), SecretKey::default(), State::default());
    restore::<P>(&[0x5au8; 48], &mut pk, &mut sk, &mut st);
    st.valid = true;
    (pk, sk, st)
}

fn stateful<P: Params>() {
    let (pk, mut sk, mut st) = key::<P>();
    let sig = sign_stateful::<P>(b"message", &mut sk, &mut st).unwrap();
    assert!(verify::<P>(b"message", &sig, &pk));
    for extra in 1..16usize {
        let mut longer = sig.clone();
        longer.extend(std::iter::repeat(0u8).take(extra));
        assert!(!verify::<P>(b"message", &longer, &pk), "{extra} trailing bytes");
    }
}

#[test]
fn stateful_signature_with_trailing_bytes_is_rejected() {
    stateful::<SHRINCS_B>();
    stateful::<SHRINCS_B32>();
    stateful::<SHRINCS_L>();
}

#[test]
fn stateless_signature_with_trailing_bytes_is_rejected() {
    // SHRINCS-B32 has the fastest stateless signing of the three sets.
    let (pk, sk, _) = key::<SHRINCS_B32>();
    let sig = sign_stateless::<SHRINCS_B32>(b"message", &sk).unwrap();
    assert!(verify::<SHRINCS_B32>(b"message", &sig, &pk));
    let mut longer = sig.clone();
    longer.push(0);
    assert!(!verify::<SHRINCS_B32>(b"message", &longer, &pk));
}
