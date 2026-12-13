//! Live channel-interception verification harness against unmodified pinned ff4
//! (pGerhart/SHRINCS-MPC @ 431a01456b2376fb9bb0082ba7da2b19af1822e0).
//!
//! Place at `ff4/tests/equivocation_poc.rs` in a clean checkout of pinned commit
//! `431a01456b2376fb9bb0082ba7da2b19af1822e0` and run:
//!   cargo test -p ff4 --test equivocation_poc -- --nocapture

use std::sync::mpsc::{channel, Receiver, Sender};
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::Duration;

use ff4::shares::lanes_of;
use ff4::{dkg_party, sign_sf, Key, Party, R};
use shrincs::{
    bound_message, grind, h_msg_sf, hmac_sha256, keygen_chains, prf_msg_sf_input, sf_prf_key,
    shrincs_pubkey, shrincs_sf_signature, shrincs_verify, t_sf, Fxmss, Structure,
    WOTS_C_CHAIN_COUNT,
};

#[derive(Default, Clone)]
struct Taps {
    p1_to_p3: Arc<Mutex<Vec<Vec<u64>>>>,
    p2_to_p3: Arc<Mutex<Vec<Vec<u64>>>>,
    p3_to_p0: Arc<Mutex<Vec<Vec<u64>>>>,
    p3_to_p1: Arc<Mutex<Vec<Vec<u64>>>>,
    p3_to_p2: Arc<Mutex<Vec<Vec<u64>>>>,
}

impl Taps {
    fn clear(&self) {
        self.p1_to_p3.lock().unwrap().clear();
        self.p2_to_p3.lock().unwrap().clear();
        self.p3_to_p0.lock().unwrap().clear();
        self.p3_to_p1.lock().unwrap().clear();
        self.p3_to_p2.lock().unwrap().clear();
    }
}

fn spawn_tap(
    tap: Arc<Mutex<Vec<Vec<u64>>>>,
    mut hook: Option<Box<dyn FnMut(Vec<u64>) -> Vec<u64> + Send>>,
) -> (Sender<Vec<u64>>, Receiver<Vec<u64>>) {
    let (t_in, r_mid) = channel::<Vec<u64>>();
    let (t_mid, r_out) = channel::<Vec<u64>>();
    thread::spawn(move || {
        while let Ok(msg) = r_mid.recv() {
            tap.lock().unwrap().push(msg.clone());
            let out = match hook.as_mut() {
                Some(f) => f(msg),
                None => msg,
            };
            if t_mid.send(out).is_err() {
                break;
            }
        }
    });
    (t_in, r_out)
}

fn build_parties_with_p3_proxy(
    seed: [u8; 32],
    tx0_hook: impl FnMut(Vec<u64>) -> Vec<u64> + Send + 'static,
    taps: &Taps,
) -> Vec<Party> {
    let mut tx0_hook: Option<Box<dyn FnMut(Vec<u64>) -> Vec<u64> + Send>> =
        Some(Box::new(tx0_hook));
    let mut txs: Vec<Vec<Option<Sender<Vec<u64>>>>> =
        (0..4).map(|_| vec![None, None, None, None]).collect();
    let mut rxs: Vec<Vec<Option<Receiver<Vec<u64>>>>> =
        (0..4).map(|_| vec![None, None, None, None]).collect();

    for from in 0..4 {
        for to in 0..4 {
            if from == to {
                continue;
            }
            let (t, r) = match (from, to) {
                (3, 0) => spawn_tap(taps.p3_to_p0.clone(), tx0_hook.take()),
                (3, 1) => spawn_tap(taps.p3_to_p1.clone(), None),
                (3, 2) => spawn_tap(taps.p3_to_p2.clone(), None),
                (1, 3) => spawn_tap(taps.p1_to_p3.clone(), None),
                (2, 3) => spawn_tap(taps.p2_to_p3.clone(), None),
                _ => channel(),
            };
            txs[from][to] = Some(t);
            rxs[to][from] = Some(r);
        }
    }

    let key = |m: usize| {
        let mut s = seed;
        s[31] ^= m as u8;
        s
    };
    txs.into_iter()
        .zip(rxs)
        .enumerate()
        .map(|(id, (tx, rx))| {
            let keys = std::array::from_fn(|m| (m != id).then(|| key(m)));
            let mut p = Party::new(id, keys, tx.try_into().unwrap(), rx.try_into().unwrap());
            p.timeout = Duration::from_secs(10);
            p
        })
        .collect()
}

fn run_all<T: Send>(ps: &mut [Party], f: impl Fn(&mut Party) -> T + Sync) -> Vec<T> {
    thread::scope(|s| {
        let f = &f;
        let hs: Vec<_> = ps.iter_mut().map(|p| s.spawn(move || f(p))).collect();
        hs.into_iter().map(|h| h.join().unwrap()).collect()
    })
}

fn xor_four(s0: &[u64], s1: &[u64], s2: &[u64], s3: &[u64]) -> Vec<u64> {
    (0..s0.len())
        .map(|i| s0[i] ^ s1[i] ^ s2[i] ^ s3[i])
        .collect()
}

#[test]
fn test_1_verify_round2_equivocation_extracts_stateful_sig_cache_false() {
    let plan = ff4::sha256_plan();
    let plan_ref = &plan;
    let structure = Structure::balanced(1);
    let leaves = structure.leaves();
    // 64 stateful WOTS+C chains (2 leaves * 32 chains = 1 bitsliced word)
    let chains = keygen_chains(&leaves)[..leaves.len() * WOTS_C_CHAIN_COUNT].to_vec();
    let msg = b"equivocation-test-msg";
    let ctx = b"ctx";

    for exact in [false, true] {
        let taps = Taps::default();
        let flip_armed = Arc::new(Mutex::new(false));
        let flip_armed_hook = flip_armed.clone();
        let flipped_count = Arc::new(Mutex::new(0usize));
        let flipped_count_hook = flipped_count.clone();

        // In exact=false: sign_sf calls verify() once (at sign.rs L83).
        // In exact=true: sign_sf calls verify() twice (hmac_open L61, then sign.rs L83).
        let target_ok_vote = if exact { 2usize } else { 1usize };
        let mut seen_ok_votes = 0usize;

        let mut ps = build_parties_with_p3_proxy(
            [42u8; 32],
            move |mut msg| {
                if *flip_armed_hook.lock().unwrap() && msg == vec![1u64] {
                    seen_ok_votes += 1;
                    if seen_ok_votes == target_ok_vote {
                        msg[0] = 0;
                        *flipped_count_hook.lock().unwrap() += 1;
                    }
                }
                msg
            },
            &taps,
        );

        let pk_seeds = run_all(&mut ps, |p| {
            let coin = p.random_secret(1);
            lanes_of(&p.open_agreed(&coin).unwrap(), 1, 1)[0]
        });
        let pk_seed = pk_seeds[0];
        let sk_prfs = run_all(&mut ps, |p| p.random_secret(1));
        let keys: Vec<ff4::PartyKeys> =
            run_all(&mut ps, |p| dkg_party(p, plan_ref, &pk_seed, &chains).unwrap());
        let prfs: Vec<ff4::PrfKeys> = thread::scope(|s| {
            let hs: Vec<_> = ps
                .iter_mut()
                .zip(sk_prfs.iter())
                .map(|(p, sk_prf)| s.spawn(move || p.prf_keys(plan_ref, sk_prf).unwrap()))
                .collect();
            hs.into_iter().map(|h| h.join().unwrap()).collect()
        });

        let leaf_pks: Vec<[u8; 16]> = leaves
            .iter()
            .zip(keys[0].tips.chunks(WOTS_C_CHAIN_COUNT))
            .map(|(l, t)| t_sf(&pk_seed, l, t))
            .collect();
        let tree = Fxmss::new(&pk_seed, structure, &leaf_pks);
        let sf_root = tree.root();
        let sl_root = [0xAAu8; 16]; // public root bound into stateful signing
        let pk = shrincs_pubkey(&pk_seed, &sl_root, &sf_root);
        let bound = bound_message(ctx, &sl_root, msg).unwrap();
        let bound_ref = &bound;
        let leaf = structure.leaf(0).unwrap();

        taps.clear();
        *flip_armed.lock().unwrap() = true;

        let results: Vec<Result<([u8; 16], Vec<u8>), ff4::Error>> = thread::scope(|s| {
            let hs: Vec<_> = ps
                .iter_mut()
                .enumerate()
                .map(|(id, p)| {
                    let k = Key {
                        sk_seed: &keys[id].sk_seed,
                        nodes: None, // cache = false!
                        top_offset: chains.len(),
                        top_pks: &[],
                    };
                    let r_mode = if exact { R::Exact(&prfs[id]) } else { R::Fast };
                    s.spawn(move || {
                        sign_sf(p, plan_ref, &k, &leaf, 0, &pk_seed, &sf_root, bound_ref, r_mode)
                    })
                })
                .collect();
            hs.into_iter().map(|h| h.join().unwrap()).collect()
        });

        assert_eq!(*flipped_count.lock().unwrap(), 1);
        println!(
            "[Test 1 exact={exact}, cache=false] results: P0={:?}, P1={:?}, P2={:?}, P3={:?}",
            results[0], results[1], results[2], results[3]
        );
        assert_eq!(results[0], Err(ff4::Error::HashMismatch));
        assert_eq!(results[1], Err(ff4::Error::PeerGone(0)));
        assert_eq!(results[2], Err(ff4::Error::PeerGone(0)));

        // Reconstruct R purely from P_3's view in Round 1:
        let r_val: [u8; 16] = if exact {
            let mut sk_prf_bytes = [0u8; 16];
            for b in 0..128 {
                let v = (0..4).fold(0u64, |acc, m| acc ^ sk_prfs[(m + 1) % 4].s[m][b]);
                sk_prf_bytes[b / 8] |= ((v & 1) as u8) << (b % 8);
            }
            let mac = hmac_sha256(
                &sf_prf_key(&sk_prf_bytes),
                &prf_msg_sf_input(&pk_seed, &leaf, &bound),
            );
            mac[..16].try_into().unwrap()
        } else {
            let c0 = taps.p3_to_p0.lock().unwrap().first().unwrap().clone();
            let c1 = taps.p3_to_p1.lock().unwrap().first().unwrap().clone();
            let c2 = taps.p3_to_p2.lock().unwrap().first().unwrap().clone();
            let c3 = taps.p1_to_p3.lock().unwrap().first().unwrap().clone();
            lanes_of(&xor_four(&c0, &c1, &c2, &c3), 1, 1)[0]
        };

        // Reconstruct the 32 WOTS+C chain values from P_3's own held shares XORed with the
        // sel.s[3] that P_1 and P_2 transmitted to P_3 before failing on recv(0):
        let s0 = taps.p3_to_p0.lock().unwrap().last().unwrap().clone();
        let s1 = taps.p3_to_p1.lock().unwrap().last().unwrap().clone();
        let s2 = taps.p3_to_p2.lock().unwrap().last().unwrap().clone();
        let s3_p1 = taps.p1_to_p3.lock().unwrap().last().unwrap().clone();
        let s3_p2 = taps.p2_to_p3.lock().unwrap().last().unwrap().clone();
        assert_eq!(s0.len(), 128);
        assert_eq!(s3_p1.len(), 128);
        assert_eq!(s3_p1, s3_p2);

        let opened = xor_four(&s0, &s1, &s2, &s3_p1);
        let vals = lanes_of(&opened, 1, WOTS_C_CHAIN_COUNT);
        let digest = h_msg_sf(&r_val, &pk_seed, &sf_root, &leaf, &bound);
        let (ctr, _idx) = grind(&pk_seed, &leaf, &digest).unwrap();
        let mut wots = ctr.to_be_bytes().to_vec();
        for v in vals {
            wots.extend_from_slice(&v);
        }
        let full_sig = shrincs_sf_signature(&r_val, &leaf, &wots, &tree.auth_path(&leaf));
        assert!(
            shrincs_verify(msg, &full_sig, ctx, &pk),
            "P3 unilaterally assembled a VALID stateful SHRINCS signature (exact={exact}, cache=false)!"
        );
        println!(
            "[Test 1 exact={exact}, cache=false] CONFIRMED: P3 extracted VALID {}-byte stateful signature (r={}, sig[..16]={}) while ALL 3 honest parties aborted (P0=HashMismatch, P1=PeerGone(0), P2=PeerGone(0))!",
            full_sig.len(),
            hex::encode(r_val),
            hex::encode(&full_sig[..16])
        );
    }
}

#[test]
fn test_2_verify_round2_equivocation_extracts_prf_msg_r_in_hmac_open() {
    let plan = ff4::sha256_plan();
    let plan_ref = &plan;
    let taps = Taps::default();
    let flip_armed = Arc::new(Mutex::new(false));
    let flip_armed_hook = flip_armed.clone();

    let mut ps = build_parties_with_p3_proxy(
        [77u8; 32],
        move |mut msg| {
            if *flip_armed_hook.lock().unwrap() && msg == vec![1u64] {
                msg[0] = 0;
            }
            msg
        },
        &taps,
    );

    let sk_prfs = run_all(&mut ps, |p| p.random_secret(1));
    let prfs: Vec<ff4::PrfKeys> = thread::scope(|s| {
        let hs: Vec<_> = ps
            .iter_mut()
            .zip(sk_prfs.iter())
            .map(|(p, sk_prf)| s.spawn(move || p.prf_keys(plan_ref, sk_prf).unwrap()))
            .collect();
        hs.into_iter().map(|h| h.join().unwrap()).collect()
    });

    let data = b"test-hmac-data-for-prf-msg";
    taps.clear();
    *flip_armed.lock().unwrap() = true;

    let rs: Vec<Result<[u8; 16], ff4::Error>> = thread::scope(|s| {
        let hs: Vec<_> = ps
            .iter_mut()
            .enumerate()
            .map(|(id, p)| {
                let k = &prfs[id].sf;
                s.spawn(move || p.hmac_open(plan_ref, k, data))
            })
            .collect();
        hs.into_iter().map(|h| h.join().unwrap()).collect()
    });

    assert_eq!(rs[0], Err(ff4::Error::HashMismatch));
    assert_eq!(rs[1], Err(ff4::Error::PeerGone(0)));
    assert_eq!(rs[2], Err(ff4::Error::PeerGone(0)));

    let s0 = taps.p3_to_p0.lock().unwrap().last().unwrap().clone();
    let s1 = taps.p3_to_p1.lock().unwrap().last().unwrap().clone();
    let s2 = taps.p3_to_p2.lock().unwrap().last().unwrap().clone();
    let s3_p1 = taps.p1_to_p3.lock().unwrap().last().unwrap().clone();
    let s3_p2 = taps.p2_to_p3.lock().unwrap().last().unwrap().clone();
    assert_eq!(s3_p1.len(), 128);
    assert_eq!(s3_p1, s3_p2);

    let v = xor_four(&s0, &s1, &s2, &s3_p1);
    let extracted_r: Vec<u8> = (0..16)
        .map(|k| (0..8).fold(0u8, |b, i| b | (((v[8 * k + i] & 1) as u8) << i)))
        .collect();

    let mut sk_prf_bytes = [0u8; 16];
    for b in 0..128 {
        let bit = (0..4).fold(0u64, |acc, m| acc ^ sk_prfs[(m + 1) % 4].s[m][b]);
        sk_prf_bytes[b / 8] |= ((bit & 1) as u8) << (b % 8);
    }
    let expected = hmac_sha256(&sf_prf_key(&sk_prf_bytes), data);
    assert_eq!(&extracted_r[..], &expected[..16]);
    println!(
        "[Test 2 hmac_open] CONFIRMED: P3 extracted exact R={} matching plaintext HMAC-SHA256 while P0=HashMismatch, P1=PeerGone(0), P2=PeerGone(0)!",
        hex::encode(&extracted_r)
    );
}

#[test]
fn test_3_open_agreed_round2_equivocation_splits_honest_parties_and_dkg() {
    {
        let taps = Taps::default();
        let mut ps = build_parties_with_p3_proxy(
            [11u8; 32],
            move |mut msg| {
                if msg == vec![1u64] {
                    msg[0] = 0;
                }
                msg
            },
            &taps,
        );
        let rs = run_all(&mut ps, |p| {
            let x = p.random_secret(1);
            p.open_agreed(&x)
        });
        assert_eq!(rs[0], Err(ff4::Error::PeerAborted));
        assert!(rs[1].is_ok());
        assert!(rs[2].is_ok());
        assert_eq!(rs[1].as_ref().unwrap(), rs[2].as_ref().unwrap());
        println!("[Test 3a open_agreed] CONFIRMED: P0=Err(PeerAborted), P1=Ok, P2=Ok!");
    }

    {
        let plan = ff4::sha256_plan();
        let plan_ref = &plan;
        let chains = keygen_chains(&Structure::balanced(1).leaves())[..64].to_vec();
        let taps = Taps::default();
        let mut ok_count = 0usize;
        let mut ps = build_parties_with_p3_proxy(
            [12u8; 32],
            move |mut msg| {
                if msg == vec![1u64] {
                    ok_count += 1;
                    if ok_count == 2 {
                        msg[0] = 0;
                    }
                }
                msg
            },
            &taps,
        );
        let sk_prfs = run_all(&mut ps, |p| p.random_secret(1));
        let dkg_res = run_all(&mut ps, |p| dkg_party(p, plan_ref, &[1u8; 16], &chains));
        assert_eq!(dkg_res[0].as_ref().err(), Some(&ff4::Error::PeerAborted));
        assert!(dkg_res[1].is_ok());
        assert!(dkg_res[2].is_ok());

        let prf_res: Vec<Option<Result<ff4::PrfKeys, ff4::Error>>> = thread::scope(|s| {
            let hs: Vec<_> = ps
                .iter_mut()
                .enumerate()
                .map(|(id, p)| {
                    let ok = dkg_res[id].is_ok();
                    let sk_prf = &sk_prfs[id];
                    s.spawn(move || if ok { Some(p.prf_keys(plan_ref, sk_prf)) } else { None })
                })
                .collect();
            hs.into_iter().map(|h| h.join().unwrap()).collect()
        });
        assert_eq!(
            prf_res[1].as_ref().unwrap().as_ref().err(),
            Some(&ff4::Error::PeerGone(0))
        );
        assert_eq!(
            prf_res[2].as_ref().unwrap().as_ref().err(),
            Some(&ff4::Error::PeerGone(1))
        );
        println!(
            "[Test 3b dkg_party + Node::keygen L87 prf_keys] CONFIRMED: dkg_party splits (P0=PeerAborted, P1=Ok, P2=Ok), then prf_keys fails (P1=PeerGone(0), P2=PeerGone(1))!"
        );
    }
}

#[test]
fn test_4_verify_round1_digest_equivocation_is_detected_by_all_honest() {
    let plan = ff4::sha256_plan();
    let plan_ref = &plan;
    let taps = Taps::default();
    let mut ps = build_parties_with_p3_proxy(
        [99u8; 32],
        move |mut msg| {
            if msg.len() == 4 {
                msg[0] ^= 1;
            }
            msg
        },
        &taps,
    );
    let sk_prfs = run_all(&mut ps, |p| p.random_secret(1));
    let rs: Vec<Result<(), ff4::Error>> = thread::scope(|s| {
        let hs: Vec<_> = ps
            .iter_mut()
            .zip(sk_prfs.iter())
            .map(|(p, sk_prf)| {
                s.spawn(move || {
                    let _ = p.prf_keys(plan_ref, sk_prf)?;
                    p.verify()
                })
            })
            .collect();
        hs.into_iter().map(|h| h.join().unwrap()).collect()
    });
    assert_eq!(rs[0], Err(ff4::Error::HashMismatch));
    assert_eq!(rs[1], Err(ff4::Error::HashMismatch));
    assert_eq!(rs[2], Err(ff4::Error::HashMismatch));
    println!("[Test 4 Round-1 digest equivocation] CONFIRMED: P0=P1=P2=Err(HashMismatch)!");
}
