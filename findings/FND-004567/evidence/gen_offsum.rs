// Generator for offsum.csv. Placed in driver/tests/ of a copy of the crate and run once per target sum, with
// `pub(crate) const WOTS_C_CONSTANT_SUM: u32 = 240;` in driver/src/params.rs changed to 240, 239, 241, 225 and 255
// in turn and nothing else changed. Key generation does not use the constant, so all five rows share one key.
use shrincs_driver::{keygen, sign_stateful, TreeShape};

#[test]
fn print_one_signature() {
    let (sk, pk) = keygen(&[0x5au8; 48], TreeShape::Unbalanced, 3).unwrap();
    let msg = b"off-sum vector";
    let sig = sign_stateful(&sk, msg, b"", 1).unwrap();
    let hex = |b: &[u8]| b.iter().map(|x| format!("{x:02x}")).collect::<String>();
    println!("VEC {} {} {}", hex(&pk.to_bytes()), hex(msg), hex(&sig));
}
