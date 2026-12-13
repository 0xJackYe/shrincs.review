// Standalone Rust reproduction for FND-001080 (TASK-003352, LSE-001938).
//
// Demonstrates both:
//   1. On generic odd-y nonce points R (e.g., canonical y >= 2^64) and R = O,
//      `bdk_p521::verify` rejects as specified (matching bitcoin-dev p521::VerifySchnorr).
//   2. On P-521 curve points whose canonical y-coordinate is small (< ~2^64),
//      `p521 0.13.3`'s `FieldElement::is_odd()` inspects bit 0 of the unreduced
//      unsaturated limb `self.0[0]` without modulo-p reduction, inverting parity
//      when `fiat_p521_carry_mul` or `fiat_p521_carry_square` outputs `y + p`:
//        - `AffinePoint::decompress(&x, Choice::from(0))` (called by `bdk_p521::lift_x`)
//          returns an ODD-y point for y = 5, 7, 9 (and y = 10, 14 via negation to p - y).
//        - `ProjectivePoint::to_affine().y_is_odd()` (called by `bdk_p521::verify` L270
//          and `SecretKey::sign` L204, L220) returns `false` on odd y = 5, 7, 9
//          and `true` on even y = 4, 10, 14.
//
// Run inside a Cargo project depending on:
//   bdk_p521 = { path = "<path-to-bdk-dev-at-88a2202a>/crates/p521" }
//   p521 = { version = "0.13.3", default-features = false, features = ["arithmetic", "std"] }
//   sha2 = "0.10"

use bdk_p521::{verify, SecretKey};
use p521::elliptic_curve::point::{AffineCoordinates, DecompressPoint};
use p521::elliptic_curve::sec1::ToEncodedPoint;
use p521::elliptic_curve::subtle::Choice;
use p521::elliptic_curve::{Group, PrimeField};
use p521::{AffinePoint, FieldBytes, ProjectivePoint, Scalar};
use sha2::{Digest, Sha512};

fn from_hex(s: &str) -> Vec<u8> {
    (0..s.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap())
        .collect()
}

fn tagged_hash(tag: &str, parts: &[&[u8]]) -> [u8; 64] {
    let tag_hash = Sha512::digest(tag.as_bytes());
    let mut engine = Sha512::new();
    engine.update(tag_hash);
    engine.update(tag_hash);
    for part in parts {
        engine.update(part);
    }
    engine.finalize().into()
}

fn scalar_from_512(bytes: &[u8; 64]) -> Scalar {
    let mut repr = FieldBytes::default();
    repr[2..].copy_from_slice(bytes);
    Option::from(Scalar::from_repr(repr)).unwrap()
}

fn main() {
    // Part 1: Real P-521 points (x, y) with small canonical y = 4, 5, 7, 9, 10, 14
    // satisfying y^2 = x^3 - 3x + b (mod 2^521 - 1).
    let small_y_cases: [(u64, bool, &str); 6] = [
        (
            4,
            false,
            "0094b99fc9641a9a63c4fbe43c80fe367a87343730b4771f445bea05d0cadc5d46\
             78b05469d432426d6699ca6af3ff7794e18fd089fad2718116a515bb4ce68b961b",
        ),
        (
            5,
            true,
            "01ffd8039dc64fe6497ece809915d331305b319b4c0e3e4082a802fac04a1b7fee\
             5817f10ac2d9aa339f4e38bd7400eadf0732f8849d50046864e77fd8040c523fe5",
        ),
        (
            7,
            true,
            "0062dd73f2b3872c18431bda570c5cd8acaa7cd9cb343b77410fa9406f966e3cc0\
             e3b67657511ea6f3f1ad0ecee980657d29d082ff2d728630e5ee6217997d9237fd",
        ),
        (
            9,
            true,
            "01483d34adb8a0212de563e4004013d44010adeb25fa54c418ea9c4e5bd1e2a002\
             94e3b1d25daf5864b8b75dd5fda07d293b68a445d4a2472840af3431dbb1540e92",
        ),
        (
            10,
            false,
            "001ac0171b356d5a6f513a9d5185b7edab36070909c71eb2dbd53352ea010766ab\
             47b2d6b24817310a5ed3375c2794ef4922d2fbd05bbc5670d6f766594b722e6324",
        ),
        (
            14,
            false,
            "019505aeda8d5b6f294f1adb21b016a3c7443009a07addf8a14670f9dd95d39c1f\
             f032542b95864f65823a33a2142928fb63fdbf3a9f951be3b6b8007c39a897c2cb",
        ),
    ];

    for (y_small, small_is_odd, x_hex) in small_y_cases {
        let xb = from_hex(x_hex);
        let mut repr = FieldBytes::default();
        repr.copy_from_slice(&xb);

        // (A) Exact call made by bdk_p521::lift_x (crates/p521/src/lib.rs L98):
        let lifted: AffinePoint =
            Option::from(AffinePoint::decompress(&repr, Choice::from(0))).unwrap();
        let lifted_y = lifted.to_encoded_point(false).y().unwrap().to_vec();
        let lifted_canon_odd = (lifted_y[65] & 1) == 1;

        if y_small != 4 {
            // BUG: Choice::from(0) requested an EVEN y-coordinate, yet canonical y is ODD!
            assert!(
                lifted_canon_odd,
                "expected parity bug in lift_x/decompress for y={y_small}"
            );
        }

        // (B) Exact to_affine().y_is_odd() path used by bdk_p521::verify (L268-270)
        //     and SecretKey::sign (L203-204, L219-220):
        let small_pt = if lifted_canon_odd == small_is_odd {
            lifted
        } else {
            -lifted
        };
        // Force a non-trivial projective Z coordinate (as produced by s*G - e*P).
        let proj =
            (ProjectivePoint::from(small_pt) + ProjectivePoint::generator())
                - ProjectivePoint::generator();
        let aff = proj.to_affine();
        let aff_y = aff.to_encoded_point(false).y().unwrap().to_vec();
        let aff_canon_odd = (aff_y[65] & 1) == 1;
        let aff_reported_odd = bool::from(aff.y_is_odd());

        assert_eq!(aff_canon_odd, small_is_odd);
        // BUG: y_is_odd() returns the exact OPPOSITE of canonical y parity!
        assert_ne!(
            aff_reported_odd, aff_canon_odd,
            "expected inverted y_is_odd() after to_affine() for y={y_small}"
        );
    }

    // Part 2: Generic odd-y R, infinity R, and r + p signatures are rejected
    // (confirming bdk_p521::verify intends even-y enforcement and matches bitcoin-dev
    // outside the non-canonical small-y window).
    let sk = SecretKey::from_seed(&[0u8; 32]);
    let pk = sk.public_key();
    let mut d_repr = FieldBytes::default();
    d_repr.copy_from_slice(&sk.to_bytes());
    let mut d: Scalar = Option::from(Scalar::from_repr(d_repr)).unwrap();
    if bool::from((ProjectivePoint::generator() * d).to_affine().y_is_odd()) {
        d = -d;
    }
    let msg = [0u8; 32];
    let mut k = Scalar::from(100u64);
    let mut r_aff = (ProjectivePoint::generator() * k).to_affine();
    if !bool::from(r_aff.y_is_odd()) {
        k = -k;
        r_aff = (ProjectivePoint::generator() * k).to_affine();
    }
    let r_bytes = r_aff.x();
    let e = scalar_from_512(&tagged_hash(
        "P521Schnorr/challenge",
        &[&r_bytes, pk.as_bytes(), &msg],
    ));

    let mut sig_valid = [0u8; 132];
    sig_valid[..66].copy_from_slice(&r_bytes);
    sig_valid[66..].copy_from_slice(&((-k) + e * d).to_repr());
    assert!(verify(pk.as_bytes(), &sig_valid, &msg));

    let mut sig_odd_r = [0u8; 132];
    sig_odd_r[..66].copy_from_slice(&r_bytes);
    sig_odd_r[66..].copy_from_slice(&(k + e * d).to_repr());
    assert!(!verify(pk.as_bytes(), &sig_odd_r, &msg));

    let mut sig_inf_r = [0u8; 132];
    sig_inf_r[..66].copy_from_slice(&r_bytes);
    sig_inf_r[66..].copy_from_slice(&(e * d).to_repr());
    assert!(!verify(pk.as_bytes(), &sig_inf_r, &msg));

    println!("Reproduced FND-001080 successfully.");
}
