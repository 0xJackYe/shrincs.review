//! Evidence test (not upstream): a stateful signature whose WOTS+C counter maps to a digit
//! vector with sum != 240, with honestly computed chains. Only the constant-sum check in
//! wots_c_map_digest rejects it.

use bdk_shrincs::internals::*;
use bdk_shrincs::*;

const CHAIN_MAX: u32 = 15;

fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{x:02x}")).collect()
}

fn digits(h: &Hasher, digest: &[u8; 32], height: u8, index: u64, counter: u16) -> [u32; 32] {
    let hashed = h.h_grind(&Adrs::wots_c_grind(height, index), digest, counter);
    let mut out = [0u32; 32];
    base_2b(&hashed, 4, &mut out);
    out
}

fn chain(h: &Hasher, mut node: Node, start: u32, stop: u32, mut adrs: Adrs) -> Node {
    for j in start..stop {
        adrs.set_word3(j);
        node = h.th(&adrs, &node);
    }
    node
}

fn case(structure: Structure, ctr: u64, want_low: bool) -> bool {
    let (sk, pk) = keygen(&[0x5a; 48], structure).unwrap();
    let skb = sk.to_bytes();
    let n16 = |o: usize| -> Node { skb[o..o + 16].try_into().unwrap() };
    let (sk_seed, pk_seed, sl_root, sf_root) = (n16(0), n16(32), n16(48), n16(66));
    let (balanced, depth) = (skb[64] == 1, skb[65]);
    let msg = b"constant-sum isolation";
    let ctx: &[u8] = b"";
    let sig = sign(msg, ctx, &sk, Some(ctr), None).unwrap();
    assert!(verify(msg, &sig, ctx, &pk));

    let leaf_height = sig[0];
    let leaf_depth = (FXMSS_HEIGHT - leaf_height) as usize;
    let wots_off = sig.len() - leaf_depth * 16 - WOTS_C_SIGNATURE_SIZE;
    let mut ib = [0u8; 8];
    let isz = wots_off - 17;
    ib[8 - isz..].copy_from_slice(&sig[17..wots_off]);
    let leaf_index = u64::from_be_bytes(ib);
    let r: Node = sig[1..17].try_into().unwrap();
    let prefix = [0u8, ctx.len() as u8];
    let bound: [&[u8]; 4] = [&prefix, ctx, &sl_root, msg];
    let digest = h_msg_sf(&r, &pk_seed, &sf_root, leaf_height, leaf_index, &bound);
    let h = Hasher::new(&pk_seed);

    let good = u16::from_be_bytes([sig[wots_off], sig[wots_off + 1]]);
    let (g2, _) = wots_c_grind_to_constant_sum(&h, &digest, leaf_height, leaf_index).unwrap();
    assert_eq!(good, g2);

    // First counter whose digit sum is below (or above) 240.
    let bad = (0..=u16::MAX)
        .find(|&c| {
            let s: u32 = digits(&h, &digest, leaf_height, leaf_index, c).iter().sum();
            if want_low { s < 240 } else { s > 240 }
        })
        .unwrap();
    let d = digits(&h, &digest, leaf_height, leaf_index, bad);
    let sum: u32 = d.iter().sum();

    let mut forged = sig.clone();
    forged[wots_off..wots_off + 2].copy_from_slice(&bad.to_be_bytes());
    let mut tips = Vec::new();
    for (i, &di) in d.iter().enumerate() {
        let sk_i = h.prf(&sk_seed, &Adrs::wots_c_prf(leaf_height, leaf_index, balanced, depth, i as u32));
        let adrs = Adrs::wots_c_hash(leaf_height, leaf_index, i as u32, 0);
        let node = chain(&h, sk_i, 0, di, adrs);
        forged[wots_off + 2 + i * 16..wots_off + 2 + (i + 1) * 16].copy_from_slice(&node);
        tips.extend_from_slice(&chain(&h, node, di, CHAIN_MAX, adrs));
    }
    // The chains are honest: walked to the top they give the leaf's real WOTS+C public key.
    let leaf_pk = wots_c_pubkey_gen(&h, &sk_seed, leaf_height, leaf_index, balanced, depth);
    assert_eq!(h.th(&Adrs::wots_c_pk(leaf_height, leaf_index), &tips), leaf_pk);
    // ... and the leaf the signer used has that public key.
    let wots_sig = &sig[wots_off..wots_off + WOTS_C_SIGNATURE_SIZE];
    assert_eq!(wots_c_pubkey_from_sig(&h, wots_sig, &digest, leaf_height, leaf_index), Some(leaf_pk));

    let accepted = verify(msg, &forged, ctx, &pk);
    println!(
        "VECTOR structure={:?} ctr={} leaf_height={} leaf_index={} good_counter={} bad_counter={} bad_sum={} accepted={} pk={} sig_len={} forged_sig_first_48_bytes={}",
        structure.to_bytes(), ctr, leaf_height, leaf_index, good, bad, sum, accepted,
        hex(pk.as_ref()), forged.len(), hex(&forged[..48])
    );
    accepted
}

#[test]
fn non_constant_sum_counter_with_honest_chains_is_rejected() {
    let accepted = [
        case(Structure::unbalanced(4), 0, true),
        case(Structure::unbalanced(4), 0, false),
        case(Structure::unbalanced(4), 3, true),
        case(Structure::balanced(3).unwrap(), 5, true),
        case(Structure::balanced(3).unwrap(), 5, false),
    ];
    assert_eq!(accepted, [false; 5], "non-constant-sum counters accepted");
}
