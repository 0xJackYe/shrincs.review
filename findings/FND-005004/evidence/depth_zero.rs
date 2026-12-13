// A key whose stateful tree has depth zero has no stateful leaf: signing must fall back to the stateless path at every
// counter, and the signature must verify.
use shrincs::{keygen, sign, verify, Structure};

#[test]
fn a_depth_zero_tree_signs_statelessly_at_every_counter() {
    let (sk, pk) = keygen(&[5u8; 48], Structure::unbalanced(0)).unwrap();
    for state in [Some(0u64), Some(1), None] {
        let sig = sign(b"message", b"", &sk, state, None).unwrap();
        assert_eq!(sig.len(), 5777, "state {state:?}");
        assert_eq!(sig[0], 255, "state {state:?}");
        assert!(verify(b"message", &sig, b"", &pk), "state {state:?}");
    }
}
