// TASK-003420 reproduction (scratch copy only). Written by the orchestrator, not upstream code.
use std::str::FromStr;
use miniscript::bitcoin::secp256k1::{Keypair, Message, Secp256k1, SecretKey};
use miniscript::bitcoin::{taproot, TapLeafHash, XOnlyPublicKey};
use miniscript::descriptor::{Descriptor, DescriptorPublicKey, DefiniteDescriptorKey, MuxLeaf};
use miniscript::{Satisfier, ToPublicKey};

const NUMS: &str = "50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0";
const X: &str = "79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"; // x(G): secret key 1

struct OneSig { x: XOnlyPublicKey, sig: taproot::Signature }
impl Satisfier<DefiniteDescriptorKey> for OneSig {
    fn lookup_tap_leaf_script_sig(&self, pk: &DefiniteDescriptorKey, _: &TapLeafHash) -> Option<taproot::Signature> {
        if pk.to_x_only_pubkey() == self.x { Some(self.sig) } else { None }
    }
}

fn check(label: &str, k1: &str, k2: &str) {
    let s = format!("tr({},multi_mux(2,{},{}))", NUMS, k1, k2);
    let desc = Descriptor::<DescriptorPublicKey>::from_str(&s);
    println!("[{}] descriptor: {}", label, s);
    let desc = match desc { Ok(d) => d, Err(e) => { println!("[{}] PARSE REJECTED: {}", label, e); return; } };
    println!("[{}] parse ok; sanity_check = {:?}", label, desc.sanity_check());
    let def = desc.at_derivation_index(0).unwrap();
    println!("[{}] definite sanity_check = {:?}", label, def.sanity_check());
    let tr = match &def { Descriptor::Tr(t) => t, _ => unreachable!() };
    let leaf: &MuxLeaf<DefiniteDescriptorKey> = tr.iter_leaves().next().unwrap().1.as_mux().unwrap();
    let script = leaf.encode();
    println!("[{}] leaf script = {}", label, script.to_hex_string());
    println!("[{}] address = {}", label, def.address(miniscript::bitcoin::Network::Regtest).map(|a| a.to_string()).unwrap_or_else(|e| format!("ERR {}", e)));
    println!("[{}] MuxLeaf::parse_script(encoded) is_some = {}", label, MuxLeaf::parse_script(&script).is_some());
    // One BIP 340 signature by the single secret key 1.
    let secp = Secp256k1::new();
    let kp = Keypair::from_secret_key(&secp, &SecretKey::from_slice(&[0u8;31].iter().chain([1u8].iter()).cloned().collect::<Vec<_>>()).unwrap());
    let (x, _) = kp.x_only_public_key();
    assert_eq!(x.to_string(), X);
    let msg = Message::from_digest([7u8; 32]); // stand-in for the 0xc2 signature message, which has no slot field
    let sig = taproot::Signature { signature: secp.sign_schnorr_no_aux_rand(&msg, &kp), sighash_type: miniscript::bitcoin::TapSighashType::All };
    let wit = leaf.satisfy(&OneSig { x, sig }).expect("satisfy");
    let sigb = sig.to_vec();
    let n = wit.iter().filter(|w| **w == sigb).count();
    println!("[{}] k = {}, witness items = {}, items equal to the one signature = {}", label, leaf.k(), wit.len(), n);
    // Both pushed keys are the same 32 bytes, so the same signature verifies against each.
    let b = script.as_bytes();
    let (p1, p2) = (&b[2..34], &b[37..69]);
    println!("[{}] slot1 key == slot2 key: {}", label, p1 == p2);
    for p in [p1, p2] { let xk = XOnlyPublicKey::from_slice(p).unwrap(); println!("[{}] verify vs slot key: {:?}", label, secp.verify_schnorr(&sig.signature, &msg, &xk).is_ok()); }
}

#[test]
fn repro() {
    check("xonly_vs_03", X, &format!("03{}", X));
    check("02_vs_03", &format!("02{}", X), &format!("03{}", X));
    check("xonly_vs_02", X, &format!("02{}", X));
    check("origin_vs_none", &format!("[deadbeef/0]{}", X), X);
    check("literal_dup_control", X, X);
}
