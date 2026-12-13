// Negative cases the crate's own tests do not have. Each must be rejected.
use shrincs::{keygen, sign, verify, Structure};

fn key() -> ([u8; 82], [u8; 48]) {
    keygen(&[7u8; 48], Structure::unbalanced(3)).unwrap()
}

#[test]
fn stateful_signature_with_trailing_bytes_is_rejected() {
    let (sk, pk) = key();
    let sig = sign(b"message", b"", &sk, Some(0), None).unwrap();
    assert!(verify(b"message", &sig, b"", &pk));
    for extra in [1usize, 15, 16] {
        let mut longer = sig.clone();
        longer.extend(std::iter::repeat(0u8).take(extra));
        assert!(!verify(b"message", &longer, b"", &pk), "{extra} trailing bytes");
    }
}

#[test]
fn stateless_signature_with_trailing_bytes_is_rejected() {
    let (sk, pk) = key();
    let sig = sign(b"message", b"", &sk, None, None).unwrap();
    assert!(verify(b"message", &sig, b"", &pk));
    let mut longer = sig.clone();
    longer.push(0);
    assert!(!verify(b"message", &longer, b"", &pk));
}

// A 256-byte context whose length byte would wrap to 0. The signature is an ordinary one over the empty context
// and a message chosen so that both readings hash the same bytes: ctx || sl_root || message == sl_root || message2.
#[test]
fn stateful_signature_is_rejected_under_a_256_byte_context() {
    let (sk, pk) = key();
    let sl_root = &pk[16..32];
    let filler = [0x41u8; 240];
    let message = b"tail";
    let mut message2 = filler.to_vec();
    message2.extend_from_slice(sl_root);
    message2.extend_from_slice(message);
    let sig = sign(&message2, b"", &sk, Some(1), None).unwrap();
    assert!(verify(&message2, &sig, b"", &pk));
    let mut ctx = sl_root.to_vec();
    ctx.extend_from_slice(&filler);
    assert_eq!(ctx.len(), 256);
    assert!(!verify(message, &sig, &ctx, &pk));
}
