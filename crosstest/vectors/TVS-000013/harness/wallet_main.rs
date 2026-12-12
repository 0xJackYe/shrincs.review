//! Runs the wallet crate (bdk_shrincs, shrincsnet/bdk-dev 88a2202a) on a probe file (argv[1], default probes.txt).
//! Round 2 ops (TASK-000435..438): twchain, cchain, twpkfromsig, twpkgen, grind, xmssroot.
//! Module b ops (TASK-000443..445): fxmssnode, fxmsssign, fxmsspk, all through the crate's public `internals` API
//! (`#[doc(hidden)] pub mod internals`, lib.rs:47-54). No new shim was needed for them.
//! One output line per probe: <id>|<op>|<debug|release>|<observed>. Panics are caught and reported with the
//! panic location, never hidden. `chain_iter_probe` (wots.rs, round 2) is a harness-only shim that makes the
//! private `chain_iter` callable; only twchain/cchain use it.
//! With a second argument `pub`, lines with ids `pub-*` follow: the crate's PUBLIC keygen/sign/verify on inputs
//! built around the same probes (extra lines, not generator probes).
use bdk_shrincs::internals::{self, Adrs, Hasher, Node};
use bdk_shrincs::{keygen, sign, signature_kind, verify, PublicKey, Structure};
use std::panic::{catch_unwind, AssertUnwindSafe};
use std::sync::Mutex;

static LAST_PANIC_AT: Mutex<String> = Mutex::new(String::new());

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len()).step_by(2).map(|i| u8::from_str_radix(&s[i..i + 2], 16).expect("hex")).collect()
}
fn hex(b: &[u8]) -> String { b.iter().map(|x| format!("{:02x}", x)).collect() }
fn node(s: &str) -> Result<Node, String> {
    let v = unhex(s);
    <[u8; 16]>::try_from(v.as_slice()).map_err(|_| format!("not expressible: a {}-byte value where the crate takes Node ([u8; 16])", v.len()))
}
fn digest(s: &str) -> Result<[u8; 32], String> {
    let d = unhex(s);
    <[u8; 32]>::try_from(d.as_slice()).map_err(|_| format!("not expressible: a {}-byte digest where the crate takes &[u8; 32]", d.len()))
}
fn shape(s: &str) -> Result<bool, String> {
    match s {
        "0" => Ok(false),
        "1" => Ok(true),
        _ => Err(format!("not expressible: tree_shape {} (the crate takes tree_balanced: bool)", s)),
    }
}
fn panic_text(e: Box<dyn std::any::Any + Send>) -> String {
    let m = e.downcast_ref::<&str>().map(|s| s.to_string()).or_else(|| e.downcast_ref::<String>().cloned()).unwrap_or_default();
    let at = LAST_PANIC_AT.lock().map(|g| g.clone()).unwrap_or_default();
    format!("PANIC at {}: {}", at, m.replace('|', "/").replace('\n', " ").chars().take(200).collect::<String>())
}
macro_rules! num {
    ($s:expr, $t:ty) => {
        match $s.parse::<$t>() { Ok(v) => v, Err(_) => return format!("not expressible: {} does not fit {}", $s, stringify!($t)) }
    };
}
macro_rules! tryx {
    ($e:expr) => {
        match $e { Ok(v) => v, Err(e) => return e }
    };
}

fn run_probe(f: &[&str]) -> String {
    let op = f[1];
    match op {
        "twchain" => {
            let n = tryx!(node(f[2]));
            let pks = tryx!(node(f[5]));
            let (a, b) = (num!(f[3], u32), num!(f[4], u32));
            let adrs = Adrs::wots_tw_hash(num!(f[6], u8), num!(f[7], u64), num!(f[8], u32), num!(f[9], u32), 0);
            hex(&internals::chain_iter_probe(&Hasher::new(&pks), n, a, b, adrs))
        }
        "cchain" => {
            let n = tryx!(node(f[2]));
            let pks = tryx!(node(f[5]));
            let (a, b) = (num!(f[3], u32), num!(f[4], u32));
            let adrs = Adrs::wots_c_hash(num!(f[6], u8), num!(f[7], u64), num!(f[8], u32), 0);
            hex(&internals::chain_iter_probe(&Hasher::new(&pks), n, a, b, adrs))
        }
        "twpkfromsig" => {
            let sig = unhex(f[2]);
            let msg = tryx!(node(f[3]));
            let pks = tryx!(node(f[4]));
            hex(&internals::wots_tw_pubkey_from_sig(&Hasher::new(&pks), &sig, &msg, num!(f[5], u8), num!(f[6], u64), num!(f[7], u32)))
        }
        "twpkgen" => {
            let sk = tryx!(node(f[2]));
            let pks = tryx!(node(f[3]));
            hex(&internals::wots_tw_pubkey_gen(&Hasher::new(&pks), &sk, num!(f[4], u8), num!(f[5], u64), num!(f[6], u32)))
        }
        "grind" => {
            let pks = tryx!(node(f[2]));
            let dig = tryx!(digest(f[3]));
            match internals::wots_c_grind_to_constant_sum(&Hasher::new(&pks), &dig, num!(f[4], u8), num!(f[5], u64)) {
                Some((c, idx)) => format!("counter={} sum={} indexes={:?}", c, idx.iter().sum::<u32>(), idx),
                None => "None (exhausted)".into(),
            }
        }
        "xmssroot" => {
            let sk = tryx!(node(f[2]));
            let pks = tryx!(node(f[3]));
            hex(&internals::xmss_root(&Hasher::new(&pks), &sk, num!(f[4], u8), num!(f[5], u64)))
        }
        // <id>|fxmssnode|sk_seed|pk_seed|node_index|node_height|shape|tree_depth
        "fxmssnode" => {
            if f.len() != 8 { return format!("BAD PROBE LINE: {} fields", f.len()); }
            let sk = tryx!(node(f[2]));
            let pks = tryx!(node(f[3]));
            let (i, h) = (num!(f[4], u64), num!(f[5], u8));
            let bal = tryx!(shape(f[6]));
            let d = num!(f[7], u8);
            let r = internals::fxmss_node(&Hasher::new(&pks), &sk, i, h, bal, d);
            format!("bytes len=16 hex={}", hex(&r))
        }
        // <id>|fxmsssign|digest|sk_seed|pk_seed|leaf_index|leaf_height|shape|tree_depth
        "fxmsssign" => {
            if f.len() != 9 { return format!("BAD PROBE LINE: {} fields", f.len()); }
            let dig = tryx!(digest(f[2]));
            let sk = tryx!(node(f[3]));
            let pks = tryx!(node(f[4]));
            let (i, h) = (num!(f[5], u64), num!(f[6], u8));
            let bal = tryx!(shape(f[7]));
            let d = num!(f[8], u8);
            let mut out = Vec::new();
            match internals::fxmss_sign(&Hasher::new(&pks), &dig, &sk, i, h, bal, d, &mut out) {
                Some(()) => format!("bytes len={} hex={}", out.len(), hex(&out)),
                None => format!("None (grind exhausted; {} bytes appended)", out.len()),
            }
        }
        // <id>|fxmsspk|leaf_index|leaf_height|signature|digest|pk_seed
        "fxmsspk" => {
            if f.len() != 7 { return format!("BAD PROBE LINE: {} fields", f.len()); }
            let (i, h) = (num!(f[2], u64), num!(f[3], u8));
            let sig = unhex(f[4]);
            let dig = tryx!(digest(f[5]));
            let pks = tryx!(node(f[6]));
            match internals::fxmss_pubkey_from_sig(&Hasher::new(&pks), i, h, &sig, &dig) {
                Some(n) => format!("bytes len=16 hex={}", hex(&n)),
                None => "None".into(),
            }
        }
        _ => format!("unknown op {}", op),
    }
}

fn guarded(f: impl FnOnce() -> String) -> String {
    catch_unwind(AssertUnwindSafe(f)).unwrap_or_else(panic_text)
}

fn main() {
    std::panic::set_hook(Box::new(|info| {
        if let Some(l) = info.location() {
            if let Ok(mut g) = LAST_PANIC_AT.lock() {
                *g = format!("{}:{}", l.file(), l.line());
            }
        }
    }));
    let mode = if cfg!(debug_assertions) { "debug" } else { "release" };
    let args: Vec<String> = std::env::args().collect();
    let path = args.get(1).cloned().unwrap_or_else(|| "probes.txt".into());
    let want_pub = args.iter().skip(2).any(|a| a == "pub");
    let text = std::fs::read_to_string(&path).expect("probe file");
    let mut pk_probes: Vec<Vec<String>> = Vec::new();
    for line in text.lines().map(|l| l.trim_end_matches('\r')).filter(|l| !l.trim().is_empty()) {
        let f: Vec<&str> = line.split('|').collect();
        if f[1] == "fxmsspk" { pk_probes.push(f.iter().map(|s| s.to_string()).collect()); }
        let r = guarded(|| run_probe(&f));
        println!("{}|{}|{}|{}", f[0], f[1], mode, r);
    }
    if !want_pub { return; }

    // ---- Public entry points (extra lines) ----
    // verify() on a stateful signature built as in the node harness:
    // leaf_height || R (16 zero bytes) || leaf_index (leaf_index_size bytes) || <probe signature>,
    // pubkey = pk_seed || 16 zero bytes || U3 root. Message "a", empty ctx.
    let u3root = unhex("6b2eb9e1c51ea209d0172281939af6bf");
    for f in &pk_probes {
        let r = guarded(|| {
            let idx = num!(f[2], u64);
            let h = num!(f[3], u8);
            let fx = unhex(&f[4]);
            let pkseed = unhex(&f[6]);
            if pkseed.len() != 16 { return "skipped: pk_seed not 16 bytes".into(); }
            let depth = 255u32 - h as u32;
            let isz = ((depth.min(64) + 7) / 8) as usize;
            let mut sig = vec![h];
            sig.extend_from_slice(&[0u8; 16]);
            sig.extend_from_slice(&idx.to_be_bytes()[8 - isz..]);
            sig.extend_from_slice(&fx);
            let mut pk = [0u8; 48];
            pk[..16].copy_from_slice(&pkseed);
            pk[32..].copy_from_slice(&u3root);
            let ok = verify(b"a", &sig, b"", &PublicKey::from_bytes(pk));
            format!("verify returned {} (sig {} bytes, fxmss part {} bytes at h{})", ok, sig.len(), fx.len(), h)
        });
        println!("pub-{}|verify|{}|{}", f[0], mode, r);
    }

    // keygen + sign + verify on real keys from SEED = 00..2f (sk_seed 00..0f, pk_seed 20..2f), the generator's SEED.
    let mut seed = [0u8; 48];
    for (i, b) in seed.iter_mut().enumerate() { *b = i as u8; }
    let structures: Vec<(&str, Structure, u64)> = vec![
        ("u3", Structure::unbalanced(3), 5), // counters 0..3 stateful, 4 falls back to stateless
        ("b1", Structure::balanced(1).expect("b1"), 2),
        ("b3", Structure::balanced(3).expect("b3"), 8),
        ("u0", Structure::unbalanced(0), 0), // keygen only
    ];
    for (name, st, ctrs) in structures {
        let kp = catch_unwind(AssertUnwindSafe(|| keygen(&seed, st)));
        let (sk, pk) = match kp {
            Ok(Ok(kp)) => kp,
            Ok(Err(e)) => { println!("pub-keygen-{}|keygen|{}|Err({:?})", name, mode, e); continue; }
            Err(p) => { println!("pub-keygen-{}|keygen|{}|{}", name, mode, panic_text(p)); continue; }
        };
        println!("pub-keygen-{}|keygen|{}|sf_root={} structure={:?} capacity={:?}", name, mode, hex(&pk.sf_root()), st, st.capacity());
        for c in 0..ctrs {
            let r = guarded(|| {
                let sig = match sign(b"a", b"", &sk, Some(c), None) { Ok(s) => s, Err(e) => return format!("sign Err({:?})", e) };
                let ok = verify(b"a", &sig, b"", &pk);
                let mut longer = sig.clone();
                longer.push(0);
                let shorter = &sig[..sig.len() - 1];
                let mut longer16 = sig.clone();
                longer16.extend_from_slice(&[0u8; 16]);
                format!(
                    "len={} kind={:?} verify={} verify(+1 byte)={} verify(-1 byte)={} verify(+16 bytes)={}",
                    sig.len(), signature_kind(&sig), ok,
                    verify(b"a", &longer, b"", &pk), verify(b"a", shorter, b"", &pk), verify(b"a", &longer16, b"", &pk)
                )
            });
            println!("pub-sign-{}-ctr{}|sign|{}|{}", name, c, mode, r);
        }
    }
}
