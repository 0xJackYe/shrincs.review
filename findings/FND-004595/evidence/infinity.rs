// A signature whose nonce point R = s*G - e*P is the point at infinity must be rejected.
// With P = G (the public key is the X coordinate of the generator, whose Y coordinate is even),
// r = 0 and s = e give R = e*G - e*G, for any message.
use sha2::{Digest, Sha512};

const GX: &str = "00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66";

fn hex(s: &str) -> Vec<u8> {
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap()).collect()
}

#[test]
fn a_signature_whose_nonce_point_is_infinity_is_rejected() {
    let gx = hex(GX);
    let r = [0u8; 66];
    for msg in [&b""[..], b"message", &[0x42u8; 32][..]] {
        let tag = Sha512::digest(b"P521Schnorr/challenge");
        let e = Sha512::new().chain_update(tag).chain_update(tag).chain_update(r).chain_update(&gx).chain_update(msg).finalize();
        // s = e, as a 66-byte big-endian number; e < 2^512 is below the order of the curve.
        let mut sig = [0u8; 132];
        sig[66 + 2..].copy_from_slice(&e);
        assert!(!bdk_p521::verify(&gx, &sig, msg), "message {msg:?}");
    }
}
