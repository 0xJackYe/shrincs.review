// A context of 256 bytes must be rejected by verify on both paths. The length byte hashed with the message would
// wrap to 0, and each signature below is an ordinary one over the empty context and a message chosen so that both
// readings hash the same bytes: ctx || other_root || message == other_root || message2.
use bdk_shrincs::{keygen, sign, verify, Structure};

fn case(state_ctr: Option<u64>) {
    let (sk, pk) = keygen(&[7u8; 48], Structure::unbalanced(3)).unwrap();
    // The stateful digest binds the stateless root, and the stateless digest binds the stateful root.
    let other_root = if state_ctr.is_some() { pk.sl_root() } else { pk.sf_root() };
    let filler = [0x41u8; 240];
    let message = b"tail";
    let mut message2 = filler.to_vec();
    message2.extend_from_slice(&other_root);
    message2.extend_from_slice(message);
    let sig = sign(&message2, b"", &sk, state_ctr, None).unwrap();
    assert!(verify(&message2, &sig, b"", &pk));
    let mut ctx = other_root.to_vec();
    ctx.extend_from_slice(&filler);
    assert_eq!(ctx.len(), 256);
    assert!(!verify(message, &sig, &ctx, &pk));
}

#[test]
fn stateful_signature_is_rejected_under_a_256_byte_context() {
    case(Some(1));
}

#[test]
fn stateless_signature_is_rejected_under_a_256_byte_context() {
    case(None);
}
