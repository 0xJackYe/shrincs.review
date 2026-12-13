// The boundaries of a balanced tree that the crate's own tests do not reach.
use shrincs::{keygen, keygen_with_max_balanced_depth, sign, verify, Error, TreeStructure};

#[test]
fn balanced_tree_falls_back_to_stateless_past_its_last_leaf() {
    let pair = keygen(&[3u8; 48], TreeStructure::Balanced { depth: 2 }).unwrap();
    for ctr in 0..4u64 {
        let sig = sign(b"message", b"", &pair.secret, Some(ctr), None).unwrap();
        assert!(sig.is_stateful(), "counter {ctr}");
        assert!(verify(b"message", &sig, b"", &pair.public), "counter {ctr}");
    }
    // Counter 4 is past the last of the 2^2 leaves: the signer must fall back to the stateless path.
    let sig = sign(b"message", b"", &pair.secret, Some(4), Some(&[0x22; 16])).unwrap();
    assert!(sig.is_stateless());
    assert!(verify(b"message", &sig, b"", &pair.public));
}

#[test]
fn a_balanced_tree_at_exactly_the_depth_limit_is_allowed() {
    let tree = TreeStructure::Balanced { depth: 2 };
    assert!(keygen_with_max_balanced_depth(&[3u8; 48], tree, 2).is_ok());
    assert_eq!(
        keygen_with_max_balanced_depth(&[3u8; 48], tree, 1).map(|_| ()),
        Err(Error::BalancedDepthLimit)
    );
}
