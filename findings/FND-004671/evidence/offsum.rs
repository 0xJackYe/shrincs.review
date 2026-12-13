// Five SHRINCS-B32 stateful signatures under one key whose WOTS+C digits sum to 2040, 2039, 2041, 2025 and 2055, with
// chain values made honestly for those digits by this crate's own signer (built with SHRINCS_B32's SWN set to each
// value in turn). Only the first is valid. Columns: pubkey,message,signature,digit_sum,expected.
use shrincs_rs::shrincs::{verify, PublicKey};
use shrincs_rs::SHRINCS_B32;

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap()).collect()
}

#[test]
fn signatures_whose_digits_miss_the_target_sum_are_rejected() {
    for row in include_str!("offsum_b32.csv").lines().skip(1) {
        let f: Vec<&str> = row.split(',').collect();
        let pkb = unhex(f[0]);
        let mut pk = PublicKey::default();
        pk.seed.copy_from_slice(&pkb[..16]);
        pk.root.copy_from_slice(&pkb[16..32]);
        let got = verify::<SHRINCS_B32>(&unhex(f[1]), &unhex(f[2]), &pk);
        assert_eq!(got, f[4] == "1", "digit sum {}", f[3]);
    }
}
