//! Public helpers and constants of the crate, checked against their documentation. No other test checks
//! STATEFUL_SIGNATURE_MIN_SIZE, a balanced depth of 64, Signature::is_stateful on a stateless signature,
//! Signature::is_empty or Signature equality.

use shrincs::{
    STATEFUL_SIGNATURE_MAX_SIZE, STATEFUL_SIGNATURE_MIN_SIZE, STATELESS_SIGNATURE_SIZE, TreeStructure, keygen, sign,
};

#[test]
fn size_constants_match_their_documentation_and_real_signatures() {
    assert_eq!(STATEFUL_SIGNATURE_MIN_SIZE, 548);
    assert_eq!(STATEFUL_SIGNATURE_MAX_SIZE, 4619);
    assert_eq!(STATELESS_SIGNATURE_SIZE, 5777);
    let kp = keygen(&[4u8; 48], TreeStructure::Unbalanced { depth: 1 }).unwrap();
    // Counter 0 of a depth-1 tree is a leaf at depth 1, the shortest stateful signature.
    let sig = sign(b"m", b"", &kp.secret, Some(0), None).unwrap();
    assert_eq!(sig.len(), STATEFUL_SIGNATURE_MIN_SIZE);
}

#[test]
fn balanced_depth_64_is_a_valid_structure_and_65_is_not() {
    assert_eq!(TreeStructure::from_bytes([1, 64]).ok(), Some(TreeStructure::Balanced { depth: 64 }));
    assert!(TreeStructure::from_bytes([1, 65]).is_err());
    assert_eq!(TreeStructure::Balanced { depth: 64 }.stateful_capacity(), 1u128 << 64);
}

#[test]
fn signature_kind_helpers_and_equality() {
    let kp = keygen(&[5u8; 48], TreeStructure::Unbalanced { depth: 2 }).unwrap();
    let stateful = sign(b"m", b"", &kp.secret, Some(0), None).unwrap();
    let stateless = sign(b"m", b"", &kp.secret, None, None).unwrap();
    assert!(stateful.is_stateful() && !stateful.is_stateless());
    assert!(stateless.is_stateless() && !stateless.is_stateful());
    assert!(!stateful.is_empty() && !stateless.is_empty());
    assert!(stateful == stateful.clone());
    assert!(stateful != stateless);
}
