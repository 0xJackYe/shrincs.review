//! pors_msg_to_indices must skip an XOF candidate equal to T (indices are in
//! [0, T)). The test searches for a digest whose first XOF block yields T
//! before K indices are collected, then checks the derived index set.
extern crate shrincs_rs as shrincs;
use shrincs::address::{Adrs, set_type_and_clear};
use shrincs::constants::Params;
use shrincs::constants::address_types::PORS_XOF;
use shrincs::hash::{Sha256Ctx, sha256_finalize_32};
use shrincs::pors_fp::{extract_bits, pors_msg_to_indices};
use shrincs::{SHRINCS_B, SHRINCS_B32};

fn t_reached_early<P: Params>(hash_ctx: &Sha256Ctx, digest: &[u8; 32]) -> bool {
    let mut adrs: Adrs = [0u8; 32];
    set_type_and_clear(&mut adrs, PORS_XOF);
    let mut block = [0u8; 32];
    sha256_finalize_32(&hash_ctx.add_to_ctx(&adrs).add_to_ctx(digest).add_to_ctx(&0u32.to_be_bytes()), &mut block);
    let mut seen: Vec<u32> = Vec::new();
    for i in 0..P::C {
        if seen.len() == P::K {
            return false;
        }
        let c = extract_bits(&block, (i * P::B) as u32, P::B as u32);
        if c as usize == P::T {
            return true;
        }
        if (c as usize) < P::T && !seen.contains(&c) {
            seen.push(c);
        }
    }
    false
}

fn check<P: Params>() {
    let zero = [0u8; 32];
    let hash_ctx = Sha256Ctx::new().add_to_ctx(&[3u8; 16]).add_to_ctx(&zero).add_to_ctx(&zero[..16]);
    let mut digest = [0u8; 32];
    let mut n: u64 = 0;
    while !t_reached_early::<P>(&hash_ctx, &digest) {
        n += 1;
        digest[..8].copy_from_slice(&n.to_be_bytes());
    }
    let mut adrs: Adrs = [0u8; 32];
    let mut xof = vec![0u8; P::XOF_BLOCK_IDX * 32];
    let indices = pors_msg_to_indices::<P>(&digest, &mut adrs, &hash_ctx, &mut xof);
    assert_eq!(indices.len(), P::K);
    assert!(indices.iter().all(|&i| (i as usize) < P::T), "digest #{n}: index set {indices:?} contains T = {}", P::T);
}

#[test]
fn pors_indices_skip_t_b32() {
    check::<SHRINCS_B32>();
}

#[test]
fn pors_indices_skip_t_b() {
    check::<SHRINCS_B>();
}
