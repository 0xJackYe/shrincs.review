// Five stateful signatures under one key whose WOTS+C digits sum to 240, 239, 241, 225 and 255, with chain values
// made honestly for those digits by this crate's own signer (built with WOTS_C_CONSTANT_SUM set to each value in
// turn). Only the first is valid. Columns: pubkey,message,ctx,signature,digit_sum,expected.
use shrincs_driver::verify_bytes;

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap()).collect()
}

#[test]
fn signatures_whose_digits_miss_the_constant_sum_are_rejected() {
    for row in include_str!("offsum.csv").lines().skip(1) {
        let f: Vec<&str> = row.split(',').collect();
        let got = verify_bytes(&unhex(f[0]), &unhex(f[1]), &unhex(f[2]), &unhex(f[3]));
        assert_eq!(got, f[5] == "1", "digit sum {}", f[4]);
    }
}
