//! Edge cases of the native SHRINCS verifier: non-zero stateful leaf indices,
//! parser bounds, the 255-byte context limit, and exact stateless and public
//! key lengths.
use bitcoin_pq_flock::protocol::{output_opening, pq_root, tap_tweak};
use bitcoin_pq_flock::recoverable::derive_key_pair;
use bitcoin_pq_flock::shrincs::{
    FLOCKROOT_SHRINCS_CONTEXT, FXMSS_HEIGHT, STATEFUL_SIGNATURE_FIXED_SIZE, ShrincsError,
    StatefulSignature, verify_stateful, verify_stateless,
};
use bitcoin_pq_flock::signer::{CachedStatefulSigner, keygen_balanced};
use bitcoin_pq_flock::{
    BatchStatement, BlockAuthorization, BlockStatement, ShrincsPublicKey, prove_block, verify_block,
};
use secp256k1::{PublicKey, Secp256k1, SecretKey};

const SEED: [u8; 48] = [0x5a; 48];

#[test]
fn stateful_signatures_verify_at_every_leaf_of_a_depth_3_key() {
    let key = keygen_balanced(&SEED, 3).unwrap();
    let signer = CachedStatefulSigner::new(&key.secret_key).unwrap();
    for leaf in 0..8u64 {
        let signature = signer.sign(FLOCKROOT_SHRINCS_CONTEXT, b"leaf message", leaf).unwrap();
        let metadata = verify_stateful(&key.public_key, FLOCKROOT_SHRINCS_CONTEXT, b"leaf message", &signature)
            .unwrap_or_else(|e| panic!("leaf {leaf}: {e}"));
        assert_eq!(metadata.leaf_index, leaf);
        assert_eq!(metadata.leaf_depth, 3);
    }
}

#[test]
fn stateful_parser_rejects_first_index_outside_the_tree() {
    let key = keygen_balanced(&SEED, 3).unwrap();
    let signer = CachedStatefulSigner::new(&key.secret_key).unwrap();
    let mut signature = signer.sign(FLOCKROOT_SHRINCS_CONTEXT, b"m", 7).unwrap();
    assert!(signature.parse().is_ok());
    signature.bytes[16..24].copy_from_slice(&8u64.to_be_bytes());
    assert!(matches!(signature.parse(), Err(ShrincsError::LeafIndex)));
}

#[test]
fn stateful_parser_rejects_depth_above_fxmss_height() {
    let signature = StatefulSignature {
        bytes: vec![0; STATEFUL_SIGNATURE_FIXED_SIZE + (FXMSS_HEIGHT + 1) * 16],
    };
    assert!(matches!(signature.parse(), Err(ShrincsError::SignatureLength(_))));
}

#[test]
fn context_of_255_bytes_verifies_and_256_is_refused() {
    let key = keygen_balanced(&SEED, 1).unwrap();
    let signer = CachedStatefulSigner::new(&key.secret_key).unwrap();
    let context = [0x63u8; 255];
    let signature = signer.sign(&context, b"m", 1).unwrap();
    verify_stateful(&key.public_key, &context, b"m", &signature).unwrap();
    let long = [0x63u8; 256];
    assert!(matches!(
        verify_stateful(&key.public_key, &long, b"m", &signature),
        Err(ShrincsError::ContextLength(256))
    ));
}

#[test]
fn stateless_signature_must_have_the_exact_length() {
    let statement: BatchStatement = serde_json::from_str(include_str!("stateless-vector.json")).unwrap();
    let mut padded = statement.signature.clone();
    padded.bytes.push(0);
    assert!(matches!(
        verify_stateless(&statement.public_key, FLOCKROOT_SHRINCS_CONTEXT, &statement.message, &padded),
        Err(ShrincsError::StatelessSignatureLength(_))
    ));
    let mut short = statement.signature.clone();
    short.bytes.pop();
    assert!(matches!(
        verify_stateless(&statement.public_key, FLOCKROOT_SHRINCS_CONTEXT, &statement.message, &short),
        Err(ShrincsError::StatelessSignatureLength(_))
    ));
}

#[test]
fn public_key_must_have_48_bytes() {
    let key = keygen_balanced(&SEED, 1).unwrap();
    let bytes = key.public_key.to_bytes();
    assert!(ShrincsPublicKey::from_bytes(&bytes).is_ok());
    assert!(ShrincsPublicKey::from_bytes(&bytes[..47]).is_err());
    let mut long = bytes.to_vec();
    long.push(0);
    assert!(ShrincsPublicKey::from_bytes(&long).is_err());
}

#[test]
fn block_proof_accepts_a_stateful_signature_at_leaf_5() {
    let key = keygen_balanced(&SEED, 3).unwrap();
    let signer = CachedStatefulSigner::new(&key.secret_key).unwrap();
    let message = [0x11u8; 32];
    let signature = signer.sign(FLOCKROOT_SHRINCS_CONTEXT, &message, 5).unwrap();

    let secp = Secp256k1::new();
    let mut sk = [0u8; 32];
    sk[31] = 9;
    let mut secret = SecretKey::from_byte_array(sk).unwrap();
    let mut public = PublicKey::from_secret_key(&secp, &secret);
    if public.x_only_public_key().1 == secp256k1::Parity::Odd {
        secret = secret.negate();
        public = public.negate(&secp);
    }
    let internal_key = public.x_only_public_key().0.serialize();
    let root = pq_root(&key.public_key, &[]);
    let tweak = tap_tweak(&internal_key, &root);
    let keys = derive_key_pair(secret.secret_bytes(), tweak).unwrap();
    let opening = output_opening(&internal_key, &tweak).unwrap();
    let authorization = BlockAuthorization {
        output_key: keys.output_key,
        internal_key,
        public_key: key.public_key,
        tap_path: vec![],
        message,
        signature,
    };
    let expected = BlockStatement { output_key: keys.output_key, message, signed_tweak: opening.signed_tweak };
    let proof = prove_block(&[authorization]).unwrap();
    verify_block(&[expected], &proof).unwrap();
}

#[test]
fn stateful_parser_accepts_any_index_at_depth_64() {
    let mut bytes = vec![0; STATEFUL_SIGNATURE_FIXED_SIZE + 64 * 16];
    bytes[16..24].copy_from_slice(&(1u64 << 63).to_be_bytes());
    let signature = StatefulSignature { bytes };
    let parsed = signature.parse().unwrap();
    assert_eq!(parsed.leaf_depth, 64);
    assert_eq!(parsed.leaf_index, 1u64 << 63);
}
