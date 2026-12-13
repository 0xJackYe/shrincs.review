// Line-protocol driver for the wallet crate (shrincsnet/bdk-dev 88a2202a, crates/shrincs, used unchanged).
// One mode per process, chosen by the first argument; one request per input line, one answer per output line.
// Hex fields; "-" is an empty byte string or None.
//
//   verify:  pubkey message ctx signature           -> 1 | 0 | K (key refused by PublicKey::from_slice) | E | P:<where>
//   keygen:  seed structure                         -> <seckey> <pubkey> | ERR:<Error> | E | P:<where>
//   sign:    seckey message ctx state_ctr opt_rand  -> <signature> | ERR:<Error> | E | P:<where>
//
// The verify answers 1/0/E/P are those of the 12-10 differential tester; K is added so that a key the crate's
// types cannot hold is not reported as a verification result.
use std::io::{self, BufRead, Write};
use std::panic::{catch_unwind, AssertUnwindSafe};
use std::sync::Mutex;

use bdk_shrincs::{keygen, sign, verify, PublicKey, SecretKey, Structure};

static PANIC_AT: Mutex<String> = Mutex::new(String::new());

fn unhex(field: &str) -> Option<Vec<u8>> {
    if field == "-" {
        return Some(Vec::new());
    }
    if field.len() % 2 != 0 {
        return None;
    }
    (0..field.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&field[i..i + 2], 16).ok())
        .collect()
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{:02x}", b)).collect()
}

fn do_verify(f: &[&str]) -> String {
    if f.len() != 4 {
        return "E".into();
    }
    let (Some(pk), Some(msg), Some(ctx), Some(sig)) = (unhex(f[0]), unhex(f[1]), unhex(f[2]), unhex(f[3])) else {
        return "E".into();
    };
    let Ok(pk) = PublicKey::from_slice(&pk) else {
        return "K".into();
    };
    if verify(&msg, &sig, &ctx, &pk) { "1".into() } else { "0".into() }
}

fn do_keygen(f: &[&str]) -> String {
    if f.len() != 2 {
        return "E".into();
    }
    let (Some(seed), Some(st)) = (unhex(f[0]), unhex(f[1])) else {
        return "E".into();
    };
    let (Ok(seed), Ok(st)) = (<[u8; 48]>::try_from(seed.as_slice()), <[u8; 2]>::try_from(st.as_slice())) else {
        return "E".into();
    };
    let structure = match Structure::from_bytes(st) {
        Ok(s) => s,
        Err(e) => return format!("ERR:{:?}", e),
    };
    match keygen(&seed, structure) {
        Ok((sk, pk)) => format!("{} {}", hex(&sk.to_bytes()), hex(pk.as_bytes())),
        Err(e) => format!("ERR:{:?}", e),
    }
}

fn do_sign(f: &[&str]) -> String {
    if f.len() != 5 {
        return "E".into();
    }
    let (Some(sk), Some(msg), Some(ctx)) = (unhex(f[0]), unhex(f[1]), unhex(f[2])) else {
        return "E".into();
    };
    let Ok(sk) = <[u8; 82]>::try_from(sk.as_slice()) else {
        return "E".into();
    };
    let sk = match SecretKey::from_bytes(sk) {
        Ok(k) => k,
        Err(e) => return format!("ERR:{:?}", e),
    };
    let state_ctr = if f[3] == "-" {
        None
    } else {
        match f[3].parse::<u64>() {
            Ok(c) => Some(c),
            Err(_) => return "E".into(),
        }
    };
    let opt_rand = if f[4] == "-" {
        None
    } else {
        match unhex(f[4]).and_then(|r| <[u8; 16]>::try_from(r.as_slice()).ok()) {
            Some(r) => Some(r),
            None => return "E".into(),
        }
    };
    match sign(&msg, &ctx, &sk, state_ctr, opt_rand.as_ref()) {
        Ok(sig) => hex(&sig),
        Err(e) => format!("ERR:{:?}", e),
    }
}

fn main() {
    std::panic::set_hook(Box::new(|info| {
        let at = info.location().map(|l| format!("{}:{}", l.file(), l.line())).unwrap_or_default();
        *PANIC_AT.lock().unwrap() = at;
    }));
    let mode = std::env::args().nth(1).unwrap_or_default();
    let handler: fn(&[&str]) -> String = match mode.as_str() {
        "verify" => do_verify,
        "keygen" => do_keygen,
        "sign" => do_sign,
        _ => {
            eprintln!("usage: vec5-wallet verify|keygen|sign < requests");
            std::process::exit(2);
        }
    };
    let stdin = io::stdin();
    let mut out = io::BufWriter::new(io::stdout());
    for line in stdin.lock().lines() {
        let answer = match line {
            Ok(text) => {
                let text = text.trim_end_matches('\r').to_string();
                let fields: Vec<&str> = text.split(' ').collect();
                match catch_unwind(AssertUnwindSafe(|| handler(&fields))) {
                    Ok(a) => a,
                    Err(_) => format!("P:{}", PANIC_AT.lock().unwrap()),
                }
            }
            Err(_) => "E".into(),
        };
        if writeln!(out, "{}", answer).and_then(|_| out.flush()).is_err() {
            return;
        }
    }
}
