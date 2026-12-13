// Reproduction test for the finding in ../finding.md. This file is not part of flockroot.
// To run it: copy it to tests/depth65_carrier.rs in a checkout of starius/flockroot at
// 246f2559e7447f2471f5b0cddfb625232b7ce00d and run `cargo test --test depth65_carrier` in an
// isolated container. It calls only the crate's public decode_proof_carrier.
//
// Expected at the pin: `depth_64_item_is_an_error` passes; `depth_65_item_is_an_error` fails with a
// panic raised in src/proof.rs L424 ("attempt to subtract with overflow" in the test profile).
use bitcoin_pq_flock::block::decode_proof_carrier;

/// A carrier that ends right after one stateful metadata item of the given leaf depth.
fn carrier(depth: u8) -> Vec<u8> {
    let index_bytes = usize::from(depth).div_ceil(8);
    // metadata: version 0, one item, tag bits 0 (stateful), depth, index bytes (value 1), digest
    let mut metadata = vec![0u8, 1, 0, 0, depth];
    metadata.extend(std::iter::repeat_n(0u8, index_bytes - 1));
    metadata.push(1);
    metadata.extend([0xaau8; 16]);

    let mut bytes = b"FLOCKRT\0".to_vec();
    bytes.push(1); // carrier version
    bytes.push(1); // block proof version
    bytes.push(1); // profile
    bytes.extend(3u64.to_le_bytes()); // authorizations: a 3-byte vector
    bytes.extend([0u8, 0, 0]); //   version 0, count 0
    bytes.extend(1u64.to_le_bytes()); // one batch proof
    bytes.push(0); // batch proof version
    bytes.extend((metadata.len() as u64).to_le_bytes());
    bytes.extend(metadata);
    bytes
}

#[test]
fn depth_64_item_is_an_error() {
    // The metadata decodes; the carrier then ends where the next field should start.
    assert!(decode_proof_carrier(&carrier(64)).is_err());
}

#[test]
fn depth_65_item_is_an_error() {
    assert_eq!(carrier(65).len(), 69);
    assert!(decode_proof_carrier(&carrier(65)).is_err());
}
