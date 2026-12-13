// Standalone reproducer for FND-000964 against shrincsnet/bdk-dev at commit
// 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R1-net-wallet).
//
// To run offline in a local scratch Cargo project:
//   [dependencies]
//   bdk_wallet = { path = "<path-to-bdk-dev-at-88a2202a>" }
//   bdk_shrincs = { path = "<path-to-bdk-dev-at-88a2202a>/crates/shrincs" }
//   [patch.crates-io]
//   miniscript = { git = "https://github.com/shrincsnet/rust-miniscript-dev", branch = "p2mr" }
//   Then run: cargo run --release

use bdk_shrincs::{PublicKey, Structure};
use bdk_wallet::shrincs::{FileStateStore, FileStateStoreError, KeyState, StateStore};
use std::sync::{Arc, Barrier};
use std::thread;
use std::time::Duration;

fn main() {
    let base = std::env::temp_dir().join(format!("fnd_000964_repro_{}", std::process::id()));
    std::fs::create_dir_all(&base).unwrap();
    let structure = Structure::unbalanced(16);

    let mut both_ok = 0usize;
    let mut mark_ok_res_err = 0usize;
    let mut corrupt = 0usize;
    let mut ended_exhausted = 0usize;
    let mut other = 0usize;

    for t in 0..200u64 {
        let dir = base.join(format!("t_{t}"));
        let pk = PublicKey::from_bytes([(t & 0xff) as u8; 48]);
        let mut init = FileStateStore::open(&dir).unwrap();
        init.register(&pk).unwrap();

        let barrier = Arc::new(Barrier::new(2));
        let b1 = barrier.clone();
        let d1 = dir.clone();
        let h1 = thread::spawn(move || {
            let mut s = FileStateStore::open(&d1).unwrap();
            b1.wait();
            if t >= 100 {
                thread::sleep(Duration::from_micros((t - 100) * 5));
            }
            s.reserve(&pk, structure)
        });

        let b2 = barrier.clone();
        let d2 = dir.clone();
        let h2 = thread::spawn(move || {
            let mut s = FileStateStore::open(&d2).unwrap();
            b2.wait();
            if t < 100 {
                thread::sleep(Duration::from_micros(t * 2));
            }
            s.mark_exhausted(&pk)
        });

        let r_res = h1.join().unwrap();
        let m_res = h2.join().unwrap();
        let final_state = FileStateStore::open(&dir).unwrap().state(&pk);
        let lock_exists = dir.join(format!("{pk}.lock")).exists();

        match (&m_res, &r_res, &final_state) {
            (Ok(()), Ok(Some(c)), Ok(Some(KeyState::Next(n)))) => {
                both_ok += 1;
                if both_ok <= 3 {
                    println!("BOTH_OK t={t}: mark=Ok, reserve=Ok(Some({c})), final=Next({n}), lock={lock_exists}");
                }
            }
            (Ok(()), Err(_), Ok(Some(KeyState::Next(n)))) => {
                mark_ok_res_err += 1;
                if mark_ok_res_err <= 3 {
                    println!("MARK_OK_RES_ERR t={t}: mark=Ok, reserve=Err, final=Next({n}), lock={lock_exists}");
                }
            }
            (_, _, Err(FileStateStoreError::Corrupt(_))) => {
                corrupt += 1;
                if corrupt <= 3 {
                    let raw = std::fs::read(dir.join(format!("{pk}.state"))).unwrap_or_default();
                    println!(
                        "CORRUPT t={t}: mark={m_res:?}, reserve={r_res:?}, raw={:?}, lock={lock_exists}",
                        String::from_utf8_lossy(&raw)
                    );
                }
            }
            (_, _, Ok(Some(KeyState::Exhausted))) => ended_exhausted += 1,
            _ => other += 1,
        }
    }

    println!("reserve vs mark_exhausted (200 trials): both_ok={both_ok}, mark_ok_res_err={mark_ok_res_err}, corrupt={corrupt}, exhausted={ended_exhausted}, other={other}");
    let _ = std::fs::remove_dir_all(&base);
}
