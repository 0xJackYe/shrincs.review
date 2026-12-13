//! Standalone PoC for FND-003951:
//! In-limit batches (`<= DEFAULT_MAX_COMPRESSIONS_PER_BATCH = 2^21` and
//! `<= MAX_BLOCK_COMPRESSIONS = 2^22`, `<= u16::MAX` statements) exceed
//! `EMBEDDED_CONFIGS` (`m = 22..=36` in `crates/flock-core/src/pcs/ligerito.rs:354-355`),
//! yielding `dense_m = 37` and panicking BOTH `prove_block`
//! (`crates/flock-prover/src/prover.rs:1135-1137`) and `verify_block`
//! (`crates/flock-core/src/verifier.rs:846-851`).
//!
//! Drop into `tests/poc_densem_panic.rs` of `starius/flockroot` at
//! `246f2559e7447f2471f5b0cddfb625232b7ce00d` and run:
//!   cargo test --release --test poc_densem_panic -- --nocapture --test-threads=1

use bitcoin_pq_flock::{
    BLOCK_PROOF_PROFILE, BatchProof, BatchStatement, BlockAuthorization, BlockStatement,
    FlockrootBlockProof, LigeritoProfile, ShrincsPublicKey,
    circuit_graph::CircuitGraph,
    protocol::{
        MAX_BLOCK_COMPRESSIONS, PublicAuthorization, output_opening, pq_root, tap_tweak,
    },
    prove_block,
    recoverable::{derive_key_pair, raw_opening_from_signed, recover_public_opening},
    shrincs::{FLOCKROOT_SHRINCS_CONTEXT, SignatureMetadata},
    trace::{
        CommittedTaprootOpening, build_stateful_committed_trace, build_stateless_committed_trace,
    },
    verify_block,
};
use flock_core::{
    challenger::{Challenger, FsChallenger},
    circuit::{CellSlot, WiringProof},
    field::F128,
    lincheck::{
        LincheckCircuit, LincheckProof, build_quirky_eq_table, eq_prefix_sum, eq_prefix_weight,
        union_comb_partial,
    },
    pcs::{
        BatchOpeningProofJaggedLigerito, Commitment, PcsParams,
        jagged::JaggedAssistProof,
        ligerito::{FinalProof, LigeritoProof, RecursiveProof, embedded_security_config},
    },
    product_gkr::{BatchedLayerProof, ProductGkrBatchedProof},
    proof::{BooleanPiopProof, R1csProofCircuitLigerito},
    union::UnionInstance,
    zerocheck::{K_SKIP, ZerocheckProof, univariate_skip::build_eq},
};
use secp256k1::{PublicKey, Secp256k1, SecretKey};

const DEFAULT_MAX_COMPRESSIONS_PER_BATCH: usize = 1 << 21;
const MAX_DENSE_WORDS_M36: usize = 1 << (36 - 7); // 2^29 = 536,870,912

fn stateless_vector() -> BatchStatement {
    serde_json::from_str(include_str!("stateless-vector.json")).unwrap()
}

fn stateful_vector() -> BatchStatement {
    serde_json::from_str::<Vec<BatchStatement>>(include_str!("stateful-vector.json"))
        .unwrap()
        .remove(0)
}

fn internal_secret(value: u32) -> ([u8; 32], [u8; 32]) {
    let secp = Secp256k1::new();
    let mut bytes = [0u8; 32];
    bytes[28..].copy_from_slice(&value.to_be_bytes());
    let mut secret = SecretKey::from_byte_array(bytes).unwrap();
    let public = PublicKey::from_secret_key(&secp, &secret);
    if public.x_only_public_key().1 == secp256k1::Parity::Odd {
        secret = secret.negate();
    }
    let public = PublicKey::from_secret_key(&secp, &secret);
    (
        secret.secret_bytes(),
        public.x_only_public_key().0.serialize(),
    )
}

fn make_committed_pair(vector: &BatchStatement) -> (BlockAuthorization, BlockStatement) {
    let root = pq_root(&vector.public_key, &[]);
    let (secret, internal_key) = internal_secret(5);
    let tweak = tap_tweak(&internal_key, &root);
    let keys = derive_key_pair(secret, tweak).unwrap();
    let opening = output_opening(&internal_key, &tweak).unwrap();
    let message: [u8; 32] = vector.message.clone().try_into().unwrap();
    let auth = BlockAuthorization {
        output_key: keys.output_key,
        internal_key,
        public_key: vector.public_key.clone(),
        tap_path: Vec::new(),
        message,
        signature: vector.signature.clone(),
    };
    let stmt = BlockStatement {
        output_key: keys.output_key,
        message,
        signed_tweak: opening.signed_tweak,
    };
    (auth, stmt)
}

fn s_id_eval(mu: usize, rho: &[F128]) -> F128 {
    let mut acc = F128::ZERO;
    for (i, &r) in rho.iter().enumerate().take(mu) {
        let basis_i = if i < 64 {
            F128::new(1u64 << i, 0)
        } else {
            F128::new(0, 1u64 << (i - 64))
        };
        acc += basis_i * r;
    }
    acc
}

fn panic_payload_to_string(payload: Box<dyn std::any::Any + Send>) -> String {
    if let Some(s) = payload.downcast_ref::<&str>() {
        (*s).to_string()
    } else if let Some(s) = payload.downcast_ref::<String>() {
        s.clone()
    } else {
        "<non-string panic payload>".to_string()
    }
}

/// Inspect exact `dense_words` and `dense_m` for a homogeneous batch of `n`
/// identical committed traces by measuring one trace's table counts and scaling.
fn measure_committed_stateless_batch(n: usize) -> (usize, usize, usize, Vec<(usize, usize)>) {
    let vec = stateless_vector();
    let (auth, _) = make_committed_pair(&vec);
    let root = pq_root(&auth.public_key, &[]);
    let tweak = tap_tweak(&auth.internal_key, &root);
    let single_trace = build_stateless_committed_trace(
        &auth.public_key,
        CommittedTaprootOpening {
            internal_key: &auth.internal_key,
            tap_tweak: &tweak,
            tap_path: &[],
            tap_path_order: &[],
            bind_tap_tweak: true,
        },
        FLOCKROOT_SHRINCS_CONTEXT,
        &auth.message,
        Some(&auth.signature),
        None,
    )
    .unwrap();
    let per_stmt_compressions = single_trace.compressions.len();
    let total_compressions = per_stmt_compressions * n;
    let graph = CircuitGraph::compile_streaming(
        (0..n).map(|_| Ok(single_trace.clone())),
        total_compressions,
    )
    .unwrap()
    .into_verifier()
    .unwrap();
    let union = UnionInstance::new(&graph.registry, graph.counts.clone());
    let breakdown: Vec<(usize, usize)> = union
        .registry()
        .types()
        .iter()
        .zip(union.counts())
        .map(|(ty, &cnt)| (ty.useful_bits.div_ceil(128).min(1usize << (ty.k_log - 7)), cnt))
        .collect();
    (total_compressions, union.dense_words(), union.dense_m(), breakdown)
}

fn measure_committed_stateful_batch(n: usize) -> (usize, usize, usize) {
    let vec = stateful_vector();
    let (auth, _) = make_committed_pair(&vec);
    let root = pq_root(&auth.public_key, &[]);
    let tweak = tap_tweak(&auth.internal_key, &root);
    let single_trace = build_stateful_committed_trace(
        &auth.public_key,
        CommittedTaprootOpening {
            internal_key: &auth.internal_key,
            tap_tweak: &tweak,
            tap_path: &[],
            tap_path_order: &[],
            bind_tap_tweak: true,
        },
        FLOCKROOT_SHRINCS_CONTEXT,
        &auth.message,
        Some(&auth.signature),
        None,
    )
    .unwrap();
    let per_stmt_compressions = single_trace.compressions.len();
    let total_compressions = per_stmt_compressions * n;
    let graph = CircuitGraph::compile_streaming(
        (0..n).map(|_| Ok(single_trace.clone())),
        total_compressions,
    )
    .unwrap()
    .into_verifier()
    .unwrap();
    let union = UnionInstance::new(&graph.registry, graph.counts.clone());
    (total_compressions, union.dense_words(), union.dense_m())
}

#[test]
fn poc_1_threshold_measurements() {
    assert!(embedded_security_config(36, LigeritoProfile::Slim).is_some());
    assert!(embedded_security_config(37, LigeritoProfile::Slim).is_none());
    assert!(embedded_security_config(37, LigeritoProfile::Fast).is_none());
    assert!(embedded_security_config(37, LigeritoProfile::Secure).is_none());

    let (c1324, w1324, m1324, _) = measure_committed_stateless_batch(1_324);
    let (c1325, w1325, m1325, _) = measure_committed_stateless_batch(1_325);
    let (c1326, w1326, m1326, bd1326) = measure_committed_stateless_batch(1_326);
    eprintln!(
        "[Stateless committed] n=1324: compressions={c1324} (<= 2^21={DEFAULT_MAX_COMPRESSIONS_PER_BATCH}), dense_words={w1324} (<= 2^29={MAX_DENSE_WORDS_M36}), dense_m={m1324}"
    );
    eprintln!(
        "[Stateless committed] n=1325: compressions={c1325} (<= 2^21={DEFAULT_MAX_COMPRESSIONS_PER_BATCH}), dense_words={w1325} (> 2^29={MAX_DENSE_WORDS_M36}), dense_m={m1325}"
    );
    eprintln!(
        "[Stateless committed] n=1326: compressions={c1326} (<= 2^21={DEFAULT_MAX_COMPRESSIONS_PER_BATCH}), dense_words={w1326} (> 2^29={MAX_DENSE_WORDS_M36}), dense_m={m1326}, table(used_cols,count)={bd1326:?}"
    );
    assert!(c1325 <= DEFAULT_MAX_COMPRESSIONS_PER_BATCH);
    assert!(c1326 <= DEFAULT_MAX_COMPRESSIONS_PER_BATCH);
    assert!((c1326 as u64) <= MAX_BLOCK_COMPRESSIONS);
    assert_eq!(m1324, 36);
    assert_eq!(m1325, 37);
    assert_eq!(m1326, 37);

    let (cs1, ws1, _) = measure_committed_stateful_batch(1);
    let sf_max_m36 = MAX_DENSE_WORDS_M36 / ws1;
    let sf_first_m37 = sf_max_m36 + 1;
    let (cs_ok, ws_ok, ms_ok) = measure_committed_stateful_batch(sf_max_m36);
    let (cs_bad, ws_bad, ms_bad) = measure_committed_stateful_batch(sf_first_m37);
    eprintln!(
        "[Stateful depth-4 committed] per_stmt: compressions={cs1}, dense_words={ws1} ({:.3} words/compression)",
        ws1 as f64 / cs1 as f64,
    );
    eprintln!(
        "[Stateful depth-4 committed] n={sf_max_m36}: compressions={cs_ok} (<= 2^22={MAX_BLOCK_COMPRESSIONS}), dense_words={ws_ok} (<= 2^29={MAX_DENSE_WORDS_M36}), dense_m={ms_ok}"
    );
    eprintln!(
        "[Stateful depth-4 committed] n={sf_first_m37}: compressions={cs_bad} (<= 2^22={MAX_BLOCK_COMPRESSIONS}), dense_words={ws_bad} (> 2^29={MAX_DENSE_WORDS_M36}), dense_m={ms_bad}"
    );
    assert!(sf_first_m37 <= u16::MAX as usize);
    assert!((cs_bad as u64) <= MAX_BLOCK_COMPRESSIONS);
    assert_eq!(ms_ok, 36);
    assert_eq!(ms_bad, 37);
}

#[test]
fn poc_2_prove_block_panics_on_1326_in_limit_stateless_statements() {
    let vec = stateless_vector();
    let (auth, _) = make_committed_pair(&vec);
    let authorizations = vec![auth; 1_326];

    let res = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
        prove_block(&authorizations)
    }));
    let msg = panic_payload_to_string(res.expect_err("prove_block must panic at m=37"));
    eprintln!("[Prover panic] prove_block(1326 stateless) panicked: {msg}");
    assert!(
        msg.contains("no security config registered for (m=37, profile=slim)"),
        "unexpected panic message: {msg}"
    );
}

#[test]
fn poc_3_verify_block_panics_on_1326_in_limit_stateless_statements() {
    let vec = stateless_vector();
    let (auth, stmt) = make_committed_pair(&vec);
    let n = 1_326usize;
    let statements = vec![stmt; n];

    // Recover public opening and build single stateless public trace & metadata.
    let opening = recover_public_opening(stmt.output_key, stmt.signed_tweak).unwrap();
    let (internal_key, tap_tweak) =
        raw_opening_from_signed(&opening.effective_internal_key, stmt.signed_tweak);
    let probe_trace = build_stateless_committed_trace(
        &auth.public_key,
        CommittedTaprootOpening {
            internal_key: &internal_key,
            tap_tweak: &tap_tweak,
            tap_path: &[],
            tap_path_order: &[],
            bind_tap_tweak: true,
        },
        FLOCKROOT_SHRINCS_CONTEXT,
        &stmt.message,
        Some(&auth.signature),
        None,
    )
    .unwrap();
    let SignatureMetadata::Stateless(stateless_meta) = probe_trace.metadata else {
        unreachable!();
    };
    let synthetic_key = ShrincsPublicKey {
        pk_seed: [0; 16],
        sl_root: [0; 16],
        sf_root: [0; 16],
    };
    let pub_trace = build_stateless_committed_trace(
        &synthetic_key,
        CommittedTaprootOpening {
            internal_key: &internal_key,
            tap_tweak: &tap_tweak,
            tap_path: &[],
            tap_path_order: &[],
            bind_tap_tweak: true,
        },
        FLOCKROOT_SHRINCS_CONTEXT,
        &stmt.message,
        None,
        Some(&stateless_meta),
    )
    .unwrap();
    let total_compressions = pub_trace.compressions.len() * n;
    let graph = CircuitGraph::compile_streaming(
        (0..n).map(|_| Ok(pub_trace.clone())),
        total_compressions,
    )
    .unwrap()
    .into_verifier()
    .unwrap();
    let union = UnionInstance::new(&graph.registry, graph.counts.clone());
    assert_eq!(union.dense_m(), 37);

    let profile = BLOCK_PROOF_PROFILE;
    let pcs_params = PcsParams {
        m: union.dense_m(),
        log_inv_rate: profile.log_inv_rate(),
        log_batch_size: 6,
        profile,
        num_lanes: union.commit_lanes(6),
        merkle_hash: Default::default(),
    };
    let commitment = Commitment {
        root: [0u8; 32],
        params: pcs_params,
    };

    // Forge passing PIOPs so `verify_block` passes `verify_union_piops` and reaches
    // `verify_claims_jagged_ligerito` -> `verifier_config_for(30, 6, Slim).expect(...)`.
    let mut ch = FsChallenger::new(b"flockroot-shrincs-circuit-v2");
    ch.observe_label(b"flockroot-public-batch-v0");
    ch.observe_label(b"flockroot-committed-keys-v4");
    ch.observe_bytes(&(n as u64).to_le_bytes());
    for _ in 0..n {
        ch.observe_bytes(&internal_key);
        ch.observe_bytes(&tap_tweak);
        ch.observe_bytes(&0u64.to_le_bytes());
        ch.observe_bytes(&[]);
        ch.observe_bytes(&(stmt.message.len() as u64).to_le_bytes());
        ch.observe_bytes(&stmt.message);
        ch.observe_bytes(&[1u8]);
        ch.observe_bytes(&stateless_meta.message_digest);
        for lm in &stateless_meta.layer_messages {
            ch.observe_bytes(lm);
        }
    }
    union.bind_statement_circuit(&mut ch, &commitment, &graph.circuit.digest(), &graph.public);

    let m_bool = union.m_bool();
    let zerocheck = ZerocheckProof {
        round1_ab: vec![F128::ZERO; 1 << K_SKIP],
        round1_c: vec![F128::ZERO; 1 << K_SKIP],
        multilinear_rounds: vec![(F128::ZERO, F128::ZERO); m_bool - K_SKIP],
        final_a_eval: F128::ZERO,
        final_b_eval: F128::ZERO,
        final_c_eval: F128::ZERO,
    };
    let zc_claim = flock_core::zerocheck::verify(m_bool, &zerocheck, &mut ch).unwrap();
    let x_ab = union.x_ab_from_mlv(zc_claim.z, &zc_claim.mlv_challenges);

    let circuits: Vec<&dyn LincheckCircuit> = graph
        .r1cs
        .iter()
        .map(|r| r.csc_lincheck_circuit() as &dyn LincheckCircuit)
        .collect();
    let nu = union.n_log();
    let inner_rest_len = (m_bool - nu) - K_SKIP;
    ch.observe_label(b"flock-lincheck-v0");
    let alpha_lc = ch.sample_f128();
    let mut combs: Vec<Vec<F128>> = union
        .registry()
        .boolean_types()
        .iter()
        .zip(union.registry().slots())
        .zip(&circuits)
        .map(|((ty, slot), circuit)| {
            let inner = ty.k_log - K_SKIP;
            let eq_inner = build_quirky_eq_table(x_ab.z_skip, &x_ab.x_inner_rest[..inner], K_SKIP);
            let mut comb = circuit.fold_alpha_batched(alpha_lc, &eq_inner);
            if slot.prefix_bits > 0 {
                let w_t = eq_prefix_weight(&x_ab.x_inner_rest[inner..], slot.prefix);
                for v in &mut comb {
                    *v *= w_t;
                }
            }
            comb
        })
        .collect();
    let mut target = alpha_lc * zc_claim.a_eval + zc_claim.b_eval;
    for ((circuit, comb), &n_t) in circuits.iter().zip(&mut combs).zip(union.counts()) {
        if let Some(col) = circuit.const_pin_col() {
            let beta = ch.sample_f128();
            comb[col] += beta;
            target += beta * eq_prefix_sum(&x_ab.x_outer, n_t);
        }
    }
    let lc_rounds = vec![(F128::ZERO, F128::ZERO); inner_rest_len];
    let mut running = target;
    let mut r_rounds = Vec::with_capacity(inner_rest_len);
    for &(e1, einf) in &lc_rounds {
        ch.observe_f128(e1);
        ch.observe_f128(einf);
        let r = ch.sample_f128();
        let e0 = running + e1;
        let c1 = e0 + e1 + einf;
        running = einf * r * r + c1 * r + e0;
        r_rounds.push(r);
    }
    let mut rr = r_rounds;
    rr.reverse();
    let comb_partial = union_comb_partial(union.registry(), &combs, &rr, K_SKIP);
    let pivot = comb_partial.iter().position(|&v| v != F128::ZERO).unwrap();
    let mut z_partial = vec![F128::ZERO; 1 << K_SKIP];
    z_partial[pivot] = running * comb_partial[pivot].inv();
    ch.observe_f128_slice(&z_partial);
    let _r_inner_skip = ch.sample_f128();
    let lincheck = LincheckProof {
        rounds: lc_rounds,
        z_partial,
    };

    let cells = graph.circuit.cells();
    let mu = cells.mu();
    let cell_nu = cells.nu();
    ch.observe_label(b"flock-product-gkr-batched-v0");
    let alpha_gkr = ch.sample_f128();
    let beta_gkr = ch.sample_f128();
    ch.observe_f128(F128::ZERO);
    ch.observe_f128(F128::ZERO);
    let mut claim_l = F128::ZERO;
    let mut claim_r = F128::ZERO;
    let mut r_pt: Vec<F128> = Vec::new();
    let mut layers = Vec::with_capacity(mu);
    for k in 0..mu {
        let lambda = ch.sample_f128();
        let mut c_run = claim_l + lambda * claim_r;
        let rounds = vec![(F128::ZERO, F128::ZERO); k];
        let mut r_prime = Vec::with_capacity(k + 1);
        for i in 0..k {
            let (g1, g_inf) = rounds[i];
            let r_eq = r_pt[i];
            let g0 = (c_run + r_eq * g1) * (F128::ONE + r_eq).inv();
            ch.observe_f128(g1);
            ch.observe_f128(g_inf);
            let rho = ch.sample_f128();
            r_prime.push(rho);
            let one_plus_rho = F128::ONE + rho;
            c_run = g0 * one_plus_rho + g1 * rho + g_inf * rho * one_plus_rho;
        }
        let (vl0, vl1, vr0, vr1) = if k + 1 < mu {
            (F128::ZERO, F128::ZERO, F128::ZERO, F128::ZERO)
        } else {
            let mut pt0 = r_prime.clone();
            pt0.push(F128::ZERO);
            let mut pt1 = r_prime.clone();
            pt1.push(F128::ONE);
            let d0 = alpha_gkr * (s_id_eval(mu, &pt0) + graph.circuit.sigma_eval(&pt0));
            let d1 = alpha_gkr * (s_id_eval(mu, &pt1) + graph.circuit.sigma_eval(&pt1));
            let (vl0, vl1) = if d0 != F128::ZERO && lambda != F128::ZERO {
                (F128::ZERO, d1 + c_run * (lambda * d0).inv())
            } else {
                let vl0 = F128::ONE;
                let coeff = (F128::ONE + lambda) * vl0 + lambda * d0;
                let rhs = c_run + lambda * (vl0 + d0) * d1;
                (vl0, rhs * coeff.inv())
            };
            (vl0, vl1, vl0 + d0, vl1 + d1)
        };
        for v in [vl0, vl1, vr0, vr1] {
            ch.observe_f128(v);
        }
        let c_k = ch.sample_f128();
        let one_plus_c = F128::ONE + c_k;
        claim_l = one_plus_c * vl0 + c_k * vl1;
        claim_r = one_plus_c * vr0 + c_k * vr1;
        r_prime.push(c_k);
        r_pt = r_prime;
        layers.push(BatchedLayerProof {
            rounds,
            vl0,
            vl1,
            vr0,
            vr1,
        });
    }
    let s_id_rho = s_id_eval(mu, &r_pt);
    let s_sigma_rho = graph.circuit.sigma_eval(&r_pt);
    let f_eval = claim_l + alpha_gkr * s_id_rho + beta_gkr;
    let g_eval = claim_r + alpha_gkr * s_sigma_rho + beta_gkr;
    assert_eq!(f_eval, g_eval);

    let eq_row = build_eq(&r_pt[..cell_nu]);
    let eq_slot = build_eq(&r_pt[cell_nu..]);
    let mut public_acc = F128::ZERO;
    for (iota, slot) in cells.slots().iter().enumerate() {
        if let CellSlot::Public { s } = *slot {
            let base = s << cell_nu;
            let hi = ((base + (1usize << cell_nu)).min(graph.public.len())).saturating_sub(base);
            let mut slot_eval = F128::ZERO;
            for j in 0..hi {
                slot_eval += eq_row[j] * graph.public[base + j];
            }
            public_acc += eq_slot[iota] * slot_eval;
        }
    }
    let gate_pivot = (0..cells.num_gate_slots())
        .find(|&iota| eq_slot[iota] != F128::ZERO)
        .unwrap();
    let mut gather = vec![F128::ZERO; cells.num_gate_slots()];
    gather[gate_pivot] = (f_eval + public_acc) * eq_slot[gate_pivot].inv();

    let batch_proof = BatchProof {
        version: 9,
        metadata: vec![SignatureMetadata::Stateless(stateless_meta); n],
        compression_count: total_compressions as u32,
        commitment,
        proof: R1csProofCircuitLigerito {
            boolean: Some(BooleanPiopProof {
                zerocheck,
                lincheck,
            }),
            element: None,
            wiring: WiringProof {
                gkr: ProductGkrBatchedProof {
                    top_lhs: F128::ZERO,
                    top_rhs: F128::ZERO,
                    layers,
                    f_eval,
                    g_eval,
                    s_sigma_eval: s_sigma_rho,
                },
                gather,
            },
            pcs_open: BatchOpeningProofJaggedLigerito {
                ring_switches: Vec::new(),
                virtual_open_rounds: Vec::new(),
                f_eval: F128::ZERO,
                ligerito: LigeritoProof {
                    initial_root: [0u8; 32],
                    initial_proof: RecursiveProof {
                        opened_rows: Vec::new(),
                        merkle_proof: Vec::new(),
                    },
                    recursive_roots: Vec::new(),
                    recursive_proofs: Vec::new(),
                    final_proof: FinalProof {
                        yr: Vec::new(),
                        opened_rows: Vec::new(),
                        merkle_proof: Vec::new(),
                    },
                    sumcheck_transcript: Vec::new(),
                    grinding_nonces: Vec::new(),
                    ood_values: Vec::new(),
                    fold_grinding_nonces: Vec::new(),
                },
                b_tilde: Vec::new(),
                jagged_assist: JaggedAssistProof {
                    beta: F128::ZERO,
                    rounds: Vec::new(),
                },
            },
        },
    };
    let block_proof = FlockrootBlockProof {
        version: 11,
        profile,
        authorizations: vec![PublicAuthorization { tap_path_order: Vec::new() }; n],
        shrincs_proofs: vec![batch_proof],
    };

    let res = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
        verify_block(&statements, &block_proof)
    }));
    let msg = panic_payload_to_string(res.expect_err("verify_block must panic at m=37"));
    eprintln!("[Verifier panic] verify_block(1326 stateless) panicked: {msg}");
    assert!(
        msg.contains("no security config registered for (m=37, profile=slim)"),
        "unexpected panic message: {msg}"
    );
}
