//! Runs the wallet crate (bdk_shrincs, shrincsnet/bdk-dev 88a2202a) on a probe file. One output line per probe:
//! <id>|<op>|<debug|release>|<observed>. Panics are caught and reported, never hidden.
//! Usage: shrincs-vec3 [probe file, default probes.txt] [expected build label: debug or release]
//!
//! Ops from the previous round (probes.txt, TASK-000435..438): twchain, cchain, twpkfromsig, twpkgen, grind, xmssroot.
//! Ops for gen3c (probes3c.txt, TASK-000446..450):
//!   verify      public `verify` (after the public `PublicKey::from_slice`)
//!   keygen      public `Structure::from_bytes` then public `keygen`
//!   sign, signnone, signrand, signsk   public `sign` (signsk: public `SecretKey::from_bytes` first)
//!   leafsel     public `Structure::from_bytes` then public `Structure::leaf_position`
//!   fxmssnode   `internals::fxmss_node`
//!   slhsign     `internals::slh_dsa_sign`
//!   fxmsspk     `internals::fxmss_pubkey_from_sig`
//!   slhverify   `internals::slh_dsa_verify`
//!   htverify    the private `hypertree_verify`, through the harness-only shim `internals::hypertree_verify_probe`
//!   forsnode    ASSEMBLED (the wallet has no fors_node): `Hasher::prf` + `Adrs::fors_prf`, `Hasher::th` +
//!               `Adrs::fors_tree`, `merkle_root_and_path`, the way the private `fors_sign` builds a tree
//! Harness-only shims in the crate copy (visibility only, bodies untouched): `chain_iter_probe` (wots.rs, previous
//! round) and `hypertree_verify_probe` (stateless.rs, this round).
use bdk_shrincs::internals::{self, Adrs, Hasher, Node};
use bdk_shrincs::{keygen, sign, verify, PublicKey, SecretKey, Structure};
use std::collections::HashMap;
use std::panic::{catch_unwind, AssertUnwindSafe};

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
    format!("PANIC: {}", m.replace('|', "/").replace('\n', " ").chars().take(240).collect::<String>())
}
macro_rules! num {
    ($s:expr, $t:ty) => {
        match $s.parse::<$t>() { Ok(v) => v, Err(_) => return format!("not expressible: {} does not fit {}", $s, stringify!($t)) }
    };
}
macro_rules! tryr {
    ($e:expr) => {
        match $e { Ok(v) => v, Err(e) => return e }
    };
}
/// The fixed gen3c seed 00 01 .. 2f.
fn seed() -> [u8; 48] { let mut s = [0u8; 48]; for (i, b) in s.iter_mut().enumerate() { *b = i as u8; } s }
/// The named gen3c keys (U3, U255, B8, ...), made by the wallet's own keygen from the gen3c seed.
fn named_key(cache: &mut HashMap<String, SecretKey>, name: &str) -> Result<SecretKey, String> {
    if let Some(k) = cache.get(name) { return Ok(k.clone()); }
    let depth: u8 = name.get(1..).and_then(|d| d.parse().ok()).ok_or_else(|| format!("unknown key name {}", name))?;
    let st = match name.as_bytes()[0] {
        b'U' => Structure::unbalanced(depth),
        b'B' => Structure::balanced(depth).map_err(|e| format!("key {}: Structure::balanced Err({:?})", name, e))?,
        _ => return Err(format!("unknown key name {}", name)),
    };
    let (sk, _) = keygen(&seed(), st).map_err(|e| format!("key {}: keygen Err({:?})", name, e))?;
    cache.insert(name.to_string(), sk.clone());
    Ok(sk)
}
fn structure(st_hex: &str) -> Result<Result<Structure, bdk_shrincs::Error>, String> {
    let st = unhex(st_hex);
    let b = <[u8; 2]>::try_from(st.as_slice()).map_err(|_| format!("not expressible: a {}-byte sf_structure where the crate takes [u8; 2]", st.len()))?;
    Ok(Structure::from_bytes(b))
}
fn ctr_opt(s: &str) -> Result<Option<u64>, String> {
    if s == "none" { return Ok(None); }
    s.parse::<u64>().map(Some).map_err(|_| format!("not expressible: state_ctr {} does not fit Option<u64>", s))
}
/// Describes a `sign` result against the R1 result field of the probe line (R1 hex, or `Err <kind>`).
fn describe(res: Result<Vec<u8>, bdk_shrincs::Error>, r1: &str, pk: &PublicKey, msg: &[u8], ctx: &[u8]) -> String {
    match res {
        Err(e) => format!("Err({:?})", e),
        Ok(sig) => {
            let own = verify(msg, &sig, ctx, pk);
            if hex(&sig) == r1 {
                format!("identical to the R1 signature ({} bytes, indicator {}; verifies under the key's own public key: {})", sig.len(), sig[0], own)
            } else {
                format!("DIFFERS from R1 (R1: {}; wallet: {} bytes, indicator {}; verifies under the key's own public key: {}) hex={}",
                        if r1.starts_with("Err") { r1.to_string() } else { format!("{} bytes", r1.len() / 2) },
                        sig.len(), sig[0], own, hex(&sig))
            }
        }
    }
}

fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    let mode = if cfg!(debug_assertions) { "debug" } else { "release" };
    let args: Vec<String> = std::env::args().collect();
    let path = args.get(1).cloned().unwrap_or_else(|| "probes.txt".into());
    if let Some(want) = args.get(2) {
        if want != mode { eprintln!("WARNING: asked for {} but this build has debug_assertions = {}", want, cfg!(debug_assertions)); }
    }
    let text = std::fs::read_to_string(&path).expect("probe file");
    let mut keys: HashMap<String, SecretKey> = HashMap::new();
    let mut count = 0;
    for line in text.lines().filter(|l| !l.trim().is_empty()) {
        let f: Vec<&str> = line.split('|').collect();
        let (id, op) = (f[0], f[1]);
        let r = catch_unwind(AssertUnwindSafe(|| -> String {
            match op {
                // ---- previous round (TASK-000435..438) ----
                "twchain" => {
                    let n = tryr!(node(f[2]));
                    let pks = tryr!(node(f[5]));
                    let (a, b) = (num!(f[3], u32), num!(f[4], u32));
                    let adrs = Adrs::wots_tw_hash(num!(f[6], u8), num!(f[7], u64), num!(f[8], u32), num!(f[9], u32), 0);
                    hex(&internals::chain_iter_probe(&Hasher::new(&pks), n, a, b, adrs))
                }
                "cchain" => {
                    let n = tryr!(node(f[2]));
                    let pks = tryr!(node(f[5]));
                    let (a, b) = (num!(f[3], u32), num!(f[4], u32));
                    let adrs = Adrs::wots_c_hash(num!(f[6], u8), num!(f[7], u64), num!(f[8], u32), 0);
                    hex(&internals::chain_iter_probe(&Hasher::new(&pks), n, a, b, adrs))
                }
                "twpkfromsig" => {
                    let sig = unhex(f[2]);
                    let msg = tryr!(node(f[3]));
                    let pks = tryr!(node(f[4]));
                    hex(&internals::wots_tw_pubkey_from_sig(&Hasher::new(&pks), &sig, &msg, num!(f[5], u8), num!(f[6], u64), num!(f[7], u32)))
                }
                "twpkgen" => {
                    let sk = tryr!(node(f[2]));
                    let pks = tryr!(node(f[3]));
                    hex(&internals::wots_tw_pubkey_gen(&Hasher::new(&pks), &sk, num!(f[4], u8), num!(f[5], u64), num!(f[6], u32)))
                }
                "grind" => {
                    let pks = tryr!(node(f[2]));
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
                    let sk = tryr!(node(f[2]));
                    let pks = tryr!(node(f[3]));
                    hex(&internals::xmss_root(&Hasher::new(&pks), &sk, num!(f[4], u8), num!(f[5], u64)))
                }
                // ---- gen3c (TASK-000446..450) ----
                "forsnode" => {
                    // forsnode|sk_seed|pk_seed|layer|tree|keypair|node_height|node_index
                    let sk = tryr!(node(f[2]));
                    let pks = tryr!(node(f[3]));
                    let (layer, tree, kp) = (num!(f[4], u8), num!(f[5], u64), num!(f[6], u32));
                    let (height, index) = (num!(f[7], u32), num!(f[8], u32));
                    if height >= 32 { return format!("not expressible: 2**{} leaves", height); }
                    let base = (index as u64) << height;
                    let count = 1u64 << height;
                    if base + count - 1 > u32::MAX as u64 { return "not expressible: a leaf index does not fit the u32 tree_index word".into(); }
                    let h = Hasher::new(&pks);
                    let leaves: Vec<Node> = (0..count as u32)
                        .map(|j| {
                            let li = base as u32 + j;
                            let s = h.prf(&sk, &Adrs::fors_prf(layer, tree, kp, li));
                            h.th(&Adrs::fors_tree(layer, tree, kp, 0, li), &s)
                        })
                        .collect();
                    let (root, _) = internals::merkle_root_and_path(leaves, 0, |ht, idx, l, r| {
                        h.h2(&Adrs::fors_tree(layer, tree, kp, ht, (base >> ht) as u32 + idx), l, r)
                    });
                    format!("ASSEMBLED (no wallet fors_node; Hasher::prf/th + Adrs::fors_prf/fors_tree + merkle_root_and_path): {}", hex(&root))
                }
                "fxmssnode" => {
                    // fxmssnode|sk_seed|pk_seed|node_index|node_height|shape|depth
                    let sk = tryr!(node(f[2]));
                    let pks = tryr!(node(f[3]));
                    let balanced = match f[6] { "0" => false, "1" => true, s => return format!("not expressible: shape {} (fxmss_node takes tree_balanced: bool)", s) };
                    hex(&internals::fxmss_node(&Hasher::new(&pks), &sk, num!(f[4], u64), num!(f[5], u8), balanced, num!(f[7], u8)))
                }
                "keygen" => {
                    // keygen|sf_structure|<R1 pubkey, or the expected Err / wallet note>
                    match tryr!(structure(f[2])) {
                        Err(e) => format!("Err({:?}) at Structure::from_bytes (lib.rs:168-174); keygen takes a Structure, so it is not reached", e),
                        Ok(s) => match keygen(&seed(), s) {
                            Ok((sk, pk)) => format!("Ok pubkey={} sf_structure={}{}", hex(&pk.to_bytes()), hex(&sk.to_bytes()[64..66]),
                                                    if hex(&pk.to_bytes()) == f[3] { " (identical to R1)" } else { "" }),
                            Err(e) => format!("Err({:?}) from keygen", e),
                        },
                    }
                }
                "leafsel" => {
                    // leafsel|sf_structure|state_ctr or none
                    match tryr!(structure(f[2])) {
                        Err(e) => format!("not expressible: Structure::from_bytes gives Err({:?}) (lib.rs:168-174), so leaf_position has no Structure to run on", e),
                        Ok(s) => {
                            if f[3] == "none" {
                                return "None without a call (leaf_position takes u64; sign maps a None counter first, lib.rs:579)".into();
                            }
                            match s.leaf_position(num!(f[3], u64)) {
                                Some((i, h)) => format!("({}, {})", i, h),
                                None => "None".into(),
                            }
                        }
                    }
                }
                "sign" => {
                    // sign|msg|ctx|KEY|state_ctr|<R1 hex or Err kind>
                    let (msg, ctx) = (unhex(f[2]), unhex(f[3]));
                    let sk = tryr!(named_key(&mut keys, f[4]));
                    let ctr = num!(f[5], u64);
                    describe(sign(&msg, &ctx, &sk, Some(ctr), None), f[6], &sk.public_key(), &msg, &ctx)
                }
                "signnone" => {
                    // signnone|msg|ctx|KEY|<R1 hex>
                    let (msg, ctx) = (unhex(f[2]), unhex(f[3]));
                    let sk = tryr!(named_key(&mut keys, f[4]));
                    describe(sign(&msg, &ctx, &sk, None, None), f[5], &sk.public_key(), &msg, &ctx)
                }
                "signrand" => {
                    // signrand|msg|ctx|KEY|state_ctr|opt_rand|<R1 hex>
                    let (msg, ctx) = (unhex(f[2]), unhex(f[3]));
                    let sk = tryr!(named_key(&mut keys, f[4]));
                    let ctr = num!(f[5], u64);
                    let opt = tryr!(node(f[6]));
                    describe(sign(&msg, &ctx, &sk, Some(ctr), Some(&opt)), f[7], &sk.public_key(), &msg, &ctx)
                }
                "signsk" => {
                    // signsk|msg|ctx|seckey hex|state_ctr or none|<R1 hex or Err kind>
                    let (msg, ctx, skb) = (unhex(f[2]), unhex(f[3]), unhex(f[4]));
                    let arr = match <[u8; 82]>::try_from(skb.as_slice()) {
                        Ok(a) => a,
                        Err(_) => return format!("not expressible: a {}-byte secret key where SecretKey::from_bytes takes [u8; 82]", skb.len()),
                    };
                    let ctr = tryr!(ctr_opt(f[5]));
                    match SecretKey::from_bytes(arr) {
                        Err(e) => format!("Err({:?}) at SecretKey::from_bytes (lib.rs:439-442); sign takes a &SecretKey, so it is not reached", e),
                        Ok(sk) => describe(sign(&msg, &ctx, &sk, ctr, None), f[6], &sk.public_key(), &msg, &ctx),
                    }
                }
                "slhsign" => {
                    // slhsign|sf_root|msg|ctx|sk_seed|sk_prf|pk_seed|sl_root  (message = sf_root || msg, opt_rand None)
                    let sf = tryr!(node(f[2]));
                    let msg = unhex(f[3]);
                    let ctx = unhex(f[4]);
                    let (sks, skp, pks, sl) = (tryr!(node(f[5])), tryr!(node(f[6])), tryr!(node(f[7])), tryr!(node(f[8])));
                    let mut out = Vec::new();
                    internals::slh_dsa_sign(&Hasher::new(&pks), &[&sf[..], msg.as_slice()], &ctx, &sks, &skp, &sl, None, &mut out);
                    format!("returned {} bytes, no panic (ctx is {} bytes) hex={}", out.len(), ctx.len(), hex(&out))
                }
                "fxmsspk" => {
                    // fxmsspk|leaf_index|leaf_height|fxmss_sig|message_digest|pk_seed
                    let (idx, ht) = (num!(f[2], u64), num!(f[3], u8));
                    let sig = unhex(f[4]);
                    let d = unhex(f[5]);
                    let md = match <[u8; 32]>::try_from(d.as_slice()) {
                        Ok(x) => x,
                        Err(_) => return format!("not expressible: a {}-byte digest where the crate takes &[u8; 32]", d.len()),
                    };
                    let pks = tryr!(node(f[6]));
                    match internals::fxmss_pubkey_from_sig(&Hasher::new(&pks), idx, ht, &sig, &md) {
                        Some(n) => hex(&n),
                        None => "None (WOTS+C counter not constant-sum)".into(),
                    }
                }
                "slhverify" => {
                    // slhverify|sf_root|msg|sphx_sig|ctx|pk_seed|sl_root
                    let sf = unhex(f[2]);
                    let msg = unhex(f[3]);
                    let sig = unhex(f[4]);
                    let ctx = unhex(f[5]);
                    let (pks, sl) = (tryr!(node(f[6])), tryr!(node(f[7])));
                    internals::slh_dsa_verify(&Hasher::new(&pks), &[sf.as_slice(), msg.as_slice()], &sig, &ctx, &sl).to_string()
                }
                "htverify" => {
                    // htverify|msg|hypertree_sig|pk_seed|tree_index|leaf_index|sl_root
                    let msg = tryr!(node(f[2]));
                    let sig = unhex(f[3]);
                    let pks = tryr!(node(f[4]));
                    let (tree, leaf) = (num!(f[5], u64), num!(f[6], u32));
                    let sl = tryr!(node(f[7]));
                    format!("via harness-only shim hypertree_verify_probe: {}",
                            internals::hypertree_verify_probe(&Hasher::new(&pks), &msg, &sig, tree, leaf, &sl))
                }
                "verify" => {
                    // verify|msg|sig|ctx|pk|<R1 true/false>
                    let (msg, sig, ctx, pk) = (unhex(f[2]), unhex(f[3]), unhex(f[4]), unhex(f[5]));
                    match PublicKey::from_slice(&pk) {
                        Ok(pk) => verify(&msg, &sig, &ctx, &pk).to_string(),
                        Err(e) => format!("rejected before verify: PublicKey::from_slice Err({:?}) (verify takes &PublicKey; a {}-byte key cannot reach it)", e, pk.len()),
                    }
                }
                _ => format!("unknown op {}", op),
            }
        }));
        println!("{}|{}|{}|{}", id, op, mode, r.unwrap_or_else(panic_text));
        count += 1;
    }
    eprintln!("{}: {} probes from {}", mode, count, path);
}
