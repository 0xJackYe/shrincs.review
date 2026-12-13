// Generator for offsum_b32.csv. Placed in tests/ of a copy of the crate and run once per target sum, with SWN in
// `impl Params for SHRINCS_B32` (src/constants.rs) changed to 2040, 2039, 2041, 2025 and 2055 in turn, nothing else
// changed. Key generation does not use SWN, so all five rows share one key.
use shrincs_rs::shrincs::{restore, sign_stateful, PublicKey, SecretKey, State};
use shrincs_rs::SHRINCS_B32;

#[test]
fn print_one_signature() {
    let (mut pk, mut sk, mut st) = (PublicKey::default(), SecretKey::default(), State::default());
    restore::<SHRINCS_B32>(&[0x5au8; 48], &mut pk, &mut sk, &mut st);
    st.valid = true;
    let msg = b"off-sum vector";
    let sig = sign_stateful::<SHRINCS_B32>(msg, &mut sk, &mut st).unwrap();
    let hex = |b: &[u8]| b.iter().map(|x| format!("{x:02x}")).collect::<String>();
    let mut pkb = pk.seed.to_vec();
    pkb.extend_from_slice(&pk.root);
    println!("VEC {} {} {}", hex(&pkb), hex(msg), hex(&sig));
}
