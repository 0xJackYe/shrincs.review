//! TASK-000305 wallet harness: runs the wallet crate (bdk_shrincs, shrincsnet/bdk-dev 88a2202a, crates/shrincs copied
//! unchanged, no shim) through its public API only (keygen, sign, verify, SecretKey::from_bytes,
//! PublicKey::from_slice, Structure::from_bytes) on the probe lines in the file named by the first argument (default
//! probes305.txt). One output line per probe: <id>|<op>|<debug|release>|<observed>. Panics are caught and reported
//! with their file:line, never hidden.
//!
//! Probe lines (hex fields):
//!   <id>|verify|<message>|<signature>|<ctx>|<pubkey>
//!   <id>|sign|<message>|<ctx>|<seckey>|<state_ctr or none>|<opt_rand or none>[|<R1 signature to compare>]
//!   <id>|keygen|<seed>|<sf_structure>
//! An input the crate's types cannot hold (a seckey that is not 82 bytes, an opt_rand that is not 16 bytes, a seed
//! that is not 48 bytes, a public key that `PublicKey::from_slice` refuses) is reported as "not expressible" and the
//! function is not called.
use bdk_shrincs::{keygen, sign, verify, PublicKey, SecretKey, Structure};
use std::panic::{catch_unwind, AssertUnwindSafe};
use std::sync::Mutex;

static PANIC_AT: Mutex<String> = Mutex::new(String::new());

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).expect("hex")).collect()
}
fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{:02x}", x)).collect()
}
fn panic_text(e: Box<dyn std::any::Any + Send>) -> String {
    let m = e.downcast_ref::<&str>().map(|s| s.to_string()).or_else(|| e.downcast_ref::<String>().cloned()).unwrap_or_default();
    let at = std::mem::take(&mut *PANIC_AT.lock().unwrap_or_else(|p| p.into_inner()));
    let at = if at.is_empty() { String::new() } else { format!(" at {}", at) };
    format!("PANIC{}: {}", at, m.replace('|', "/").replace('\n', " ").chars().take(200).collect::<String>())
}

fn run(f: &[&str]) -> String {
    let op = f[1];
    match op {
        "verify" if f.len() == 6 => {
            let (msg, sig, ctx, pk) = (unhex(f[2]), unhex(f[3]), unhex(f[4]), unhex(f[5]));
            match PublicKey::from_slice(&pk) {
                Ok(pk) => verify(&msg, &sig, &ctx, &pk).to_string(),
                Err(e) => format!("not expressible: PublicKey::from_slice Err({:?}) for a {}-byte key", e, pk.len()),
            }
        }
        "sign" if f.len() == 7 || f.len() == 8 => {
            let (msg, ctx, skb) = (unhex(f[2]), unhex(f[3]), unhex(f[4]));
            let arr: [u8; 82] = match <[u8; 82]>::try_from(skb.as_slice()) {
                Ok(a) => a,
                Err(_) => return format!("not expressible: SecretKey::from_bytes takes [u8; 82], not {} bytes", skb.len()),
            };
            let sk = match SecretKey::from_bytes(arr) {
                Ok(sk) => sk,
                Err(e) => return format!("SecretKey::from_bytes Err({:?})", e),
            };
            let ctr: Option<u64> = if f[5] == "none" {
                None
            } else {
                match f[5].parse::<u64>() {
                    Ok(c) => Some(c),
                    Err(_) => return format!("not expressible: state_ctr {} does not fit Option<u64>", f[5]),
                }
            };
            let opt_v = if f[6] == "none" { None } else { Some(unhex(f[6])) };
            let opt: Option<[u8; 16]> = match &opt_v {
                None => None,
                Some(v) => match <[u8; 16]>::try_from(v.as_slice()) {
                    Ok(a) => Some(a),
                    Err(_) => return format!("not expressible: opt_rand is Option<&[u8; 16]>, not {} bytes", v.len()),
                },
            };
            match sign(&msg, &ctx, &sk, ctr, opt.as_ref()) {
                Err(e) => format!("Err({:?})", e),
                Ok(sig) => {
                    if f.len() == 8 {
                        if hex(&sig) == f[7] { format!("= R1 ({} bytes)", sig.len()) } else { format!("DIFFERS from R1: {}", hex(&sig)) }
                    } else {
                        hex(&sig)
                    }
                }
            }
        }
        "keygen" if f.len() == 4 => {
            let (seed, st) = (unhex(f[2]), unhex(f[3]));
            let seed: [u8; 48] = match <[u8; 48]>::try_from(seed.as_slice()) {
                Ok(a) => a,
                Err(_) => return format!("not expressible: keygen takes &[u8; 48], not {} bytes", seed.len()),
            };
            let st: [u8; 2] = match <[u8; 2]>::try_from(st.as_slice()) {
                Ok(a) => a,
                Err(_) => return format!("not expressible: Structure::from_bytes takes [u8; 2], not {} bytes", st.len()),
            };
            match Structure::from_bytes(st) {
                Err(e) => format!("Structure::from_bytes Err({:?})", e),
                Ok(s) => match keygen(&seed, s) {
                    Ok((sk, pk)) => format!("seckey {} pubkey {}", hex(&sk.to_bytes()), hex(&pk.to_bytes())),
                    Err(e) => format!("Err({:?})", e),
                },
            }
        }
        _ => format!("harness error: unknown op or wrong field count ({} fields)", f.len()),
    }
}

fn main() {
    std::panic::set_hook(Box::new(|info| {
        if let Some(l) = info.location() {
            let file = l.file();
            let file = file.find("shrincs/src/").map(|i| &file[i..]).unwrap_or(file);
            *PANIC_AT.lock().unwrap_or_else(|p| p.into_inner()) = format!("{}:{}:{}", file, l.line(), l.column());
        }
    }));
    let mode = if cfg!(debug_assertions) { "debug" } else { "release" };
    let path = std::env::args().nth(1).unwrap_or_else(|| "probes305.txt".into());
    let text = std::fs::read_to_string(&path).expect("probe file");
    let mut count = 0usize;
    for line in text.lines().filter(|l| !l.trim().is_empty()) {
        let f: Vec<&str> = line.split('|').collect();
        let r = catch_unwind(AssertUnwindSafe(|| run(&f)));
        println!("{}|{}|{}|{}", f[0], f.get(1).unwrap_or(&""), mode, r.unwrap_or_else(panic_text));
        count += 1;
    }
    eprintln!("{}: {} probes", mode, count);
}
