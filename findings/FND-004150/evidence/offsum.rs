// Five stateful signatures with honestly computed chains whose WOTS+C digits sum to 240, 239, 241, 225 and 255.
// Only the first is valid. Columns: pubkey,message,ctx,signature,digit_sum,reference_verdict.
fn unhex(s: &str) -> Vec<u8> {
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap()).collect()
}

#[test]
fn signatures_whose_digits_miss_the_constant_sum_are_rejected() {
    for row in include_str!("offsum.csv").lines().skip(1) {
        let f: Vec<&str> = row.split(',').collect();
        let pk: [u8; 48] = unhex(f[0]).try_into().unwrap();
        let got = shrincs::verify(&unhex(f[1]), &unhex(f[3]), &unhex(f[2]), &pk);
        assert_eq!(got, f[5] == "1", "digit sum {}", f[4]);
    }
}
