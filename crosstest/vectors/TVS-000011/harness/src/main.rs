//! Runs the wallet crate (bdk_shrincs, shrincsnet/bdk-dev 88a2202a) on the probe lines in the file named by the
//! first argument (default probes.txt). One output line per probe: <id>|<op>|<debug|release>|<observed>. Panics are
//! caught and reported with their file:line, never hidden.
//!
//! Harness-only shims (visibility only, bodies untouched):
//!  - wots.rs `chain_iter_probe` (previous round: twchain, cchain);
//!  - stateless.rs `xmss_sign_probe`, `xmss_pubkey_from_sig_probe`, `hypertree_sign_probe`,
//!    `hypertree_verify_probe` (module 3a: xmsssign, xmsspkfromsig, htsign, htverify), appended at the end of the
//!    file. Everything else is the crate's public `internals` API.
//! Every 16-byte input (message, sk_seed, pk_seed, sl_root) is a `Node` ([u8; 16]) in the crate; any other length
//! is reported as "not expressible" and the function is not called.
use bdk_shrincs::internals::{self, Adrs, Hasher, Node};
use std::panic::{catch_unwind, AssertUnwindSafe};
use std::sync::Mutex;

static PANIC_AT: Mutex<String> = Mutex::new(String::new());

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).expect("hex")).collect()
}
fn hex(b: &[u8]) -> String { b.iter().map(|x| format!("{:02x}", x)).collect() }
fn node(s: &str) -> Result<Node, String> {
    let v = unhex(s);
    <[u8; 16]>::try_from(v.as_slice()).map_err(|_| format!("not expressible: a {}-byte value where the crate takes Node ([u8; 16])", v.len()))
}
fn panic_text(e: Box<dyn std::any::Any + Send>) -> String {
    let m = e.downcast_ref::<&str>().map(|s| s.to_string()).or_else(|| e.downcast_ref::<String>().cloned()).unwrap_or_default();
    let at = std::mem::take(&mut *PANIC_AT.lock().unwrap_or_else(|p| p.into_inner()));
    let at = if at.is_empty() { String::new() } else { format!(" at {}", at) };
    format!("PANIC{}: {}", at, m.replace('|', "/").replace('\n', " ").chars().take(200).collect::<String>())
}
macro_rules! num {
    ($s:expr, $t:ty) => {
        match $s.parse::<$t>() { Ok(v) => v, Err(_) => return format!("not expressible: {} does not fit {}", $s, stringify!($t)) }
    };
}
macro_rules! nd {
    ($s:expr) => {
        match node($s) { Ok(n) => n, Err(e) => return e }
    };
}

fn main() {
    std::panic::set_hook(Box::new(|info| {
        if let Some(l) = info.location() {
            // Keep the path from the crate directory on, e.g. shrincs/src/hash.rs:310:20.
            let file = l.file();
            let file = file.find("shrincs/src/").map(|i| &file[i..]).unwrap_or(file);
            *PANIC_AT.lock().unwrap_or_else(|p| p.into_inner()) = format!("{}:{}:{}", file, l.line(), l.column());
        }
    }));
    let mode = if cfg!(debug_assertions) { "debug" } else { "release" };
    let path = std::env::args().nth(1).unwrap_or_else(|| "probes.txt".into());
    let text = std::fs::read_to_string(&path).expect("probe file");
    let mut count = 0usize;
    for line in text.lines().filter(|l| !l.trim().is_empty()) {
        let f: Vec<&str> = line.split('|').collect();
        let (id, op) = (f[0], f[1]);
        let r = catch_unwind(AssertUnwindSafe(|| -> String {
            match op {
                "twchain" => {
                    let n = nd!(f[2]);
                    let pks = nd!(f[5]);
                    let (a, b) = (num!(f[3], u32), num!(f[4], u32));
                    let adrs = Adrs::wots_tw_hash(num!(f[6], u8), num!(f[7], u64), num!(f[8], u32), num!(f[9], u32), 0);
                    hex(&internals::chain_iter_probe(&Hasher::new(&pks), n, a, b, adrs))
                }
                "cchain" => {
                    let n = nd!(f[2]);
                    let pks = nd!(f[5]);
                    let (a, b) = (num!(f[3], u32), num!(f[4], u32));
                    let adrs = Adrs::wots_c_hash(num!(f[6], u8), num!(f[7], u64), num!(f[8], u32), 0);
                    hex(&internals::chain_iter_probe(&Hasher::new(&pks), n, a, b, adrs))
                }
                "twpkfromsig" => {
                    let sig = unhex(f[2]);
                    let msg = nd!(f[3]);
                    let pks = nd!(f[4]);
                    hex(&internals::wots_tw_pubkey_from_sig(&Hasher::new(&pks), &sig, &msg, num!(f[5], u8), num!(f[6], u64), num!(f[7], u32)))
                }
                "twpkgen" => {
                    let sk = nd!(f[2]);
                    let pks = nd!(f[3]);
                    hex(&internals::wots_tw_pubkey_gen(&Hasher::new(&pks), &sk, num!(f[4], u8), num!(f[5], u64), num!(f[6], u32)))
                }
                "grind" => {
                    let pks = nd!(f[2]);
                    let d = unhex(f[3]);
                    let dig = match <[u8; 32]>::try_from(d.as_slice()) {
                        Ok(x) => x,
                        Err(_) => return format!("not expressible: a {}-byte digest where the crate takes &[u8; 32]", d.len()),
                    };
                    match internals::wots_c_grind_to_constant_sum(&Hasher::new(&pks), &dig, num!(f[4], u8), num!(f[5], u64)) {
                        Some((c, idx)) => format!("counter={} sum={} indexes={:?}", c, idx.iter().sum::<u32>(), idx),
                        None => "None (exhausted)".into(),
                    }
                }
                "xmssroot" => {
                    let sk = nd!(f[2]);
                    let pks = nd!(f[3]);
                    hex(&internals::xmss_root(&Hasher::new(&pks), &sk, num!(f[4], u8), num!(f[5], u64)))
                }
                // Module 3a. Field order follows R1's argument order (gen3a.notes.md, "Probe ops").
                "xmsssign" => {
                    // msg, sk_seed, keypair_index, pk_seed, layer, tree_address
                    if f.len() != 8 { return format!("harness error: {} fields", f.len()); }
                    let msg = nd!(f[2]);
                    let sk = nd!(f[3]);
                    let kp = num!(f[4], u32);
                    let pks = nd!(f[5]);
                    let (layer, tree) = (num!(f[6], u8), num!(f[7], u64));
                    hex(&internals::xmss_sign_probe(&Hasher::new(&pks), &msg, &sk, kp, layer, tree))
                }
                "xmsspkfromsig" => {
                    // keypair_index, signature, msg, pk_seed, layer, tree_address
                    if f.len() != 8 { return format!("harness error: {} fields", f.len()); }
                    let kp = num!(f[2], u32);
                    let sig = unhex(f[3]);
                    let msg = nd!(f[4]);
                    let pks = nd!(f[5]);
                    let (layer, tree) = (num!(f[6], u8), num!(f[7], u64));
                    hex(&internals::xmss_pubkey_from_sig_probe(&Hasher::new(&pks), kp, &sig, &msg, layer, tree))
                }
                "htsign" => {
                    // msg, sk_seed, pk_seed, tree_index, leaf_index
                    if f.len() != 7 { return format!("harness error: {} fields", f.len()); }
                    let msg = nd!(f[2]);
                    let sk = nd!(f[3]);
                    let pks = nd!(f[4]);
                    let (ti, li) = (num!(f[5], u64), num!(f[6], u32));
                    hex(&internals::hypertree_sign_probe(&Hasher::new(&pks), &msg, &sk, ti, li))
                }
                "htverify" => {
                    // msg, signature, pk_seed, tree_index, leaf_index, sl_root
                    if f.len() != 8 { return format!("harness error: {} fields", f.len()); }
                    let msg = nd!(f[2]);
                    let sig = unhex(f[3]);
                    let pks = nd!(f[4]);
                    let (ti, li) = (num!(f[5], u64), num!(f[6], u32));
                    let root = nd!(f[7]);
                    internals::hypertree_verify_probe(&Hasher::new(&pks), &msg, &sig, ti, li, &root).to_string()
                }
                _ => format!("unknown op {}", op),
            }
        }));
        println!("{}|{}|{}|{}", id, op, mode, r.unwrap_or_else(panic_text));
        count += 1;
    }
    eprintln!("{}: {} probe lines done ({})", path, count, mode);
}
