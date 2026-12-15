// SPDX-License-Identifier: MIT
// TVS-000047 Rust lane (placed as crates/p521/examples/tvs47_lane.rs in PIN-R4-net-wallet):
// prints "id <bdk_p521::verify> <PublicKey::from_slice ok> <decompress(x, even) y parity>".
// The last column repeats lib.rs lift_x's decompress call to show the y it picks (diagnostic).
use p521::elliptic_curve::point::DecompressPoint as _;
use p521::elliptic_curve::sec1::ToEncodedPoint as _;
use p521::elliptic_curve::subtle::Choice;
use p521::{AffinePoint, FieldBytes};
use std::io::BufRead as _;

fn hex(s: &str) -> Vec<u8> {
    if s == "-" { return Vec::new(); }
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap()).collect()
}

fn main() {
    for line in std::io::stdin().lock().lines() {
        let line = line.unwrap();
        let f: Vec<&str> = line.split_whitespace().collect();
        let (pk, sig, msg) = (hex(f[1]), hex(f[2]), hex(f[3]));
        let ok = bdk_p521::verify(&pk, &sig, &msg);
        let valid = bdk_p521::PublicKey::from_slice(&pk).is_ok();
        let mut parity = String::from("-");
        if valid {
            let mut repr = FieldBytes::default();
            repr.copy_from_slice(&pk);
            let pt: Option<AffinePoint> = AffinePoint::decompress(&repr, Choice::from(0)).into();
            if let Some(pt) = pt {
                let enc = pt.to_encoded_point(false);
                parity = (enc.y().unwrap()[65] & 1).to_string();
            }
        }
        println!("{} {} {} {}", f[0], ok as u8, valid as u8, parity);
    }
}
