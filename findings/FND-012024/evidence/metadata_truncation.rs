//! Truncated compact metadata inside a BatchProof must be refused with an
//! error, not a panic.
use bitcoin_pq_flock::{BatchProof, BatchStatement, prove_batch, wire};

fn stateful() -> BatchStatement {
    serde_json::from_str::<Vec<BatchStatement>>(include_str!("stateful-vector.json"))
        .unwrap()
        .remove(0)
}

/// Replace the compact metadata bytes of an encoded BatchProof.
fn with_metadata(encoded: &[u8], metadata: &[u8]) -> Vec<u8> {
    let len = u64::from_le_bytes(encoded[1..9].try_into().unwrap()) as usize;
    let mut out = vec![encoded[0]];
    out.extend_from_slice(&(metadata.len() as u64).to_le_bytes());
    out.extend_from_slice(metadata);
    out.extend_from_slice(&encoded[9 + len..]);
    out
}

fn metadata_of(encoded: &[u8]) -> Vec<u8> {
    let len = u64::from_le_bytes(encoded[1..9].try_into().unwrap()) as usize;
    encoded[9..9 + len].to_vec()
}

#[test]
fn truncated_compact_metadata_is_an_error() {
    let proof = prove_batch(&[stateful()]).unwrap();
    let encoded = wire::encode(&proof).unwrap();
    let meta = metadata_of(&encoded);
    // version 0, count 1, one tag byte (stateful), depth, index bytes, 16-byte digest
    assert_eq!(&meta[..4], &[0, 1, 0, 0]);
    assert!(wire::decode::<BatchProof>(&with_metadata(&encoded, &meta)).is_ok());

    for cut in 0..meta.len() {
        let result = std::panic::catch_unwind(|| wire::decode::<BatchProof>(&with_metadata(&encoded, &meta[..cut])));
        match result {
            Ok(decoded) => assert!(decoded.is_err(), "metadata cut to {cut} bytes was accepted"),
            Err(_) => panic!("metadata cut to {cut} bytes panicked"),
        }
    }

    // One stateless entry announced by its tag bit, with no payload.
    let stateless_tag = [0u8, 1, 0, 1];
    let result = std::panic::catch_unwind(|| wire::decode::<BatchProof>(&with_metadata(&encoded, &stateless_tag)));
    assert!(matches!(result, Ok(Err(_))), "empty stateless entry panicked or was accepted");
}

#[test]
fn stateless_metadata_round_trips() {
    let statement: BatchStatement = serde_json::from_str(include_str!("stateless-vector.json")).unwrap();
    let proof = prove_batch(&[statement]).unwrap();
    let encoded = wire::encode(&proof).unwrap();
    assert_eq!(&metadata_of(&encoded)[..4], &[0, 1, 0, 1]);
    let decoded = wire::decode::<BatchProof>(&encoded).unwrap();
    assert_eq!(decoded.metadata, proof.metadata);
}

#[test]
fn encoder_checks_the_leaf_index_against_the_depth() {
    use bitcoin_pq_flock::shrincs::SignatureMetadata;
    let proof = prove_batch(&[stateful()]).unwrap();
    let SignatureMetadata::Stateful(base) = proof.metadata[0].clone() else { panic!("stateful") };

    let mut outside = proof.clone();
    let mut m = base.clone();
    m.leaf_depth = 4;
    m.leaf_index = 16;
    outside.metadata[0] = SignatureMetadata::Stateful(m);
    assert!(wire::encode(&outside).is_err());

    let mut deep = proof.clone();
    let mut m = base.clone();
    m.leaf_depth = 64;
    m.leaf_index = 1 << 63;
    deep.metadata[0] = SignatureMetadata::Stateful(m);
    assert!(wire::encode(&deep).is_ok());
}
