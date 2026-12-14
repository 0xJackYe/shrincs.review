// TASK-905429 probe: what does XuJiandong/shrincs-rs sign_stateful do with a stored q = u32::MAX?
// Run with `cargo test --test zz_q_wrap -- --nocapture` (debug) and with `--release`.
use shrincs_rs::{restore, sign_stateful, verify, Params, PublicKey, SecretKey, State, SHRINCS_B, SHRINCS_B32, SHRINCS_L};

fn hex8(b: &[u8]) -> String { b.iter().take(8).map(|x| format!("{x:02x}")).collect() }

fn run<P: Params>(name: &str) {
    let seed: [u8; 48] = core::array::from_fn(|i| i as u8 ^ 0x5a);
    let (mut pk, mut sk, mut st) = (PublicKey::default(), SecretKey::default(), State::default());
    restore::<P>(&seed, &mut pk, &mut sk, &mut st);
    st.valid = true;
    let wots = P::WOTS_SIGN_LEN;

    // 1. Normal first signature: position q = 1.
    let sig_a = sign_stateful::<P>(b"message A", &mut sk, &mut st).expect("sign A");
    println!("[{name}] A: q after = {}, len = {}, verify = {}", st.q, sig_a.len(), verify::<P>(b"message A", &sig_a, &pk));

    // 2. Stored state q = 0xFFFFFFFF, valid = 1 (the bytes FF FF FF FF 01 that wasm read_state accepts).
    let mut st2 = State { q: u32::MAX, valid: true };
    let r = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| sign_stateful::<P>(b"message B", &mut sk.clone(), &mut st2)));
    match r {
        Err(_) => { println!("[{name}] B: sign_stateful PANICKED (overflow check) with q = u32::MAX"); return; }
        Ok(Err(e)) => { println!("[{name}] B: sign_stateful returned Err({e:?}); state q = {}", st2.q); return; }
        Ok(Ok(sig_b)) => println!("[{name}] B: sign_stateful returned Ok, len = {} (= N + WOTS_SIGN_LEN: {}), verify = {}, state q now = {}",
            sig_b.len(), sig_b.len() == P::N + wots, verify::<P>(b"message B", &sig_b, &pk), st2.q),
    }

    // 3. Next signature from the wrapped state.
    let sig_c = sign_stateful::<P>(b"message C", &mut sk, &mut st2).expect("sign C");
    println!("[{name}] C: q after = {}, len = {}, verify = {}", st2.q, sig_c.len(), verify::<P>(b"message C", &sig_c, &pk));
    let same_len = sig_a.len() == sig_c.len();
    let same_auth = same_len && sig_a[P::N + wots..] == sig_c[P::N + wots..];
    let wots_differs = sig_a[P::N..P::N + wots] != sig_c[P::N..P::N + wots];
    println!("[{name}] A vs C: same length = {same_len}, same auth path (same leaf) = {same_auth}, WOTS+C part differs = {wots_differs}");
    println!("[{name}]   A wots[..8] = {}  C wots[..8] = {}", hex8(&sig_a[P::N..]), hex8(&sig_c[P::N..]));
}

#[test]
fn q_wrap_all_params() {
    run::<SHRINCS_B>("B");
    run::<SHRINCS_L>("L");
    run::<SHRINCS_B32>("B32");
}
