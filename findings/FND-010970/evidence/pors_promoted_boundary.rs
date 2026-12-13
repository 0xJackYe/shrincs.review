//! PORS+FP round trip at the boundary between full-depth leaves and leaves
//! promoted to height 1 (leaf index 2s, where s = T - 2^(h-1)). The set
//! includes index 1 and T - 1, so the Octopus path climbs to the full root.
extern crate shrincs_rs as shrincs;
use shrincs::address::{Adrs, set_type_and_clear};
use shrincs::constants::address_types::PORS_PK;
use shrincs::hash::sha256_finalize;
use shrincs::constants::Params;
use shrincs::hash::Sha256Ctx;
use shrincs::pors_fp::{pors_auth_path, pors_pk_from_sig, pors_sk_gen, pors_treehash, tree_height};
use shrincs::{SHRINCS_B, SHRINCS_B32};

fn round_trip<P: Params>() {
    let h = tree_height::<P>();
    let s = (P::T - (1 << (h - 1))) as u32;
    let t = P::T as u32;
    let mut indices: Vec<u32> = vec![2 * s - 1, 2 * s, 2 * s + 1, 2 * s + 2, 1, t - 1, 2 * s - 2, 2 * s + 3, 3, t - 2, s];
    indices.truncate(P::K);
    indices.sort_unstable();

    let sk_seed = [7u8; 16];
    let zero = [0u8; 32];
    let hash_ctx = Sha256Ctx::new().add_to_ctx(&[9u8; 16]).add_to_ctx(&zero).add_to_ctx(&zero[..16]);
    let mut adrs: Adrs = [0u8; 32];
    let tree_root = pors_treehash::<P>(&sk_seed, &hash_ctx, &mut adrs, h as u32, 0);
    set_type_and_clear(&mut adrs, PORS_PK);
    let mut root = [0u8; 16];
    sha256_finalize(&hash_ctx.add_to_ctx(&adrs).add_to_ctx(&tree_root), &mut root);

    let mut sig = vec![0u8; P::PORS_SIGN_LEN];
    let mut off = P::R_LEN;
    for &i in &indices {
        let sk_i = pors_sk_gen::<P>(&sk_seed, &hash_ctx, &mut adrs, i);
        sig[off..off + P::N].copy_from_slice(&sk_i);
        off += P::N;
    }
    let (auth, a_len) = pors_auth_path::<P>(&sk_seed, &hash_ctx, &mut adrs, &indices);
    sig[off..off + a_len * P::N].copy_from_slice(&auth);

    let got = pors_pk_from_sig::<P>(&sig, &indices, &hash_ctx, &mut adrs).unwrap();
    assert_eq!(&got[..], &root[..], "2s = {}, indices = {:?}", 2 * s, indices);
}

#[test]
fn pors_round_trip_at_promoted_boundary_b32() {
    round_trip::<SHRINCS_B32>();
}

#[test]
fn pors_round_trip_at_promoted_boundary_b() {
    round_trip::<SHRINCS_B>();
}
