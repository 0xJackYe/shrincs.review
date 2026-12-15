// SPDX-License-Identifier: MIT
//
// TVS-000054 differential harness for PIN-R4-net-wallet (bdk_shrincs at 88a2202a).
//
// Line-oriented stdin/stdout protocol matching harness_libshrincs.c, plus STRUCT for
// Structure::from_bytes([shape, depth]) and H2 for Hasher::h2.

use std::io::{self, BufRead, Write};

use bdk_shrincs::internals::{
    base_2b, wots_c_map_digest, wots_c_pubkey_from_sig, wots_c_pubkey_gen, wots_c_sign, Adrs,
    Hasher, Node, WOTS_C_CHAIN_COUNT, WOTS_C_SIGNATURE_SIZE, N,
};
use bdk_shrincs::Structure;
use hashes::{sha256, Hash};

fn parse_hex(s: &str) -> Vec<u8> {
    if s == "-" {
        return Vec::new();
    }
    assert_eq!(s.len() % 2, 0, "odd hex length");
    (0..s.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&s[i..i + 2], 16).expect("valid hex"))
        .collect()
}

fn to_hex(bytes: &[u8]) -> String {
    let mut out = String::with_capacity(bytes.len() * 2);
    for b in bytes {
        use std::fmt::Write as _;
        let _ = write!(&mut out, "{:02x}", b);
    }
    out
}

fn as_arr<const K: usize>(v: &[u8]) -> [u8; K] {
    v.try_into().expect("exact byte length")
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line in stdin.lock().lines() {
        let line = line.expect("read line");
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let parts: Vec<&str> = line.split_whitespace().collect();
        match parts[0] {
            "ADRS_TYPED" => {
                // ADRS_TYPED <ctor> <args...>
                let adrs = match parts[1] {
                    "wots_c_prf" => {
                        let h: u8 = parts[2].parse().unwrap();
                        let idx = u64::from_str_radix(parts[3], 16).unwrap();
                        let bal = parts[4].parse::<u8>().unwrap() != 0;
                        let depth: u8 = parts[5].parse().unwrap();
                        let chain: u32 = parts[6].parse().unwrap();
                        Adrs::wots_c_prf(h, idx, bal, depth, chain)
                    }
                    "wots_c_hash" => {
                        let h: u8 = parts[2].parse().unwrap();
                        let idx = u64::from_str_radix(parts[3], 16).unwrap();
                        let chain: u32 = parts[4].parse().unwrap();
                        let hash_i: u32 = parts[5].parse().unwrap();
                        Adrs::wots_c_hash(h, idx, chain, hash_i)
                    }
                    "wots_c_pk" => {
                        let h: u8 = parts[2].parse().unwrap();
                        let idx = u64::from_str_radix(parts[3], 16).unwrap();
                        Adrs::wots_c_pk(h, idx)
                    }
                    "wots_c_grind" => {
                        let h: u8 = parts[2].parse().unwrap();
                        let idx = u64::from_str_radix(parts[3], 16).unwrap();
                        Adrs::wots_c_grind(h, idx)
                    }
                    "fxmss_tree" => {
                        let h: u8 = parts[2].parse().unwrap();
                        let idx = u64::from_str_radix(parts[3], 16).unwrap();
                        Adrs::fxmss_tree(h, idx)
                    }
                    "wots_tw_hash" => {
                        let layer: u8 = parts[2].parse().unwrap();
                        let tree = u64::from_str_radix(parts[3], 16).unwrap();
                        let kp: u32 = parts[4].parse().unwrap();
                        let chain: u32 = parts[5].parse().unwrap();
                        let hash_i: u32 = parts[6].parse().unwrap();
                        Adrs::wots_tw_hash(layer, tree, kp, chain, hash_i)
                    }
                    other => panic!("unknown adrs ctor: {}", other),
                };
                writeln!(out, "OK {}", to_hex(&adrs.0)).unwrap();
            }
            "STRUCT" => {
                let shape: u8 = parts[1].parse().unwrap();
                let depth: u8 = parts[2].parse().unwrap();
                match Structure::from_bytes([shape, depth]) {
                    Ok(st) => {
                        let cap = match st.capacity() {
                            Some(c) => c.to_string(),
                            None => "u64_overflow".to_string(),
                        };
                        writeln!(out, "OK {} {} {}", st.to_bytes()[0], st.to_bytes()[1], cap)
                            .unwrap();
                    }
                    Err(e) => {
                        writeln!(out, "ERR {:?}", e).unwrap();
                    }
                }
            }
            "SHA256" => {
                let msg = parse_hex(parts[1]);
                let digest = sha256::Hash::hash(&msg);
                writeln!(out, "OK {}", to_hex(digest.as_byte_array())).unwrap();
            }
            "THASH" => {
                let pk_seed: Node = as_arr(&parse_hex(parts[1]));
                let adrs = Adrs(as_arr(&parse_hex(parts[2])));
                let msg = parse_hex(parts[3]);
                let hasher = Hasher::new(&pk_seed);
                let digest = hasher.th(&adrs, &msg);
                writeln!(out, "OK {}", to_hex(&digest)).unwrap();
            }
            "H2" => {
                let pk_seed: Node = as_arr(&parse_hex(parts[1]));
                let adrs = Adrs(as_arr(&parse_hex(parts[2])));
                let left: Node = as_arr(&parse_hex(parts[3]));
                let right: Node = as_arr(&parse_hex(parts[4]));
                let hasher = Hasher::new(&pk_seed);
                let digest = hasher.h2(&adrs, &left, &right);
                writeln!(out, "OK {}", to_hex(&digest)).unwrap();
            }
            "HGRIND" => {
                let pk_seed: Node = as_arr(&parse_hex(parts[1]));
                let height: u8 = parts[2].parse().unwrap();
                let index = u64::from_str_radix(parts[3], 16).unwrap();
                let digest: [u8; 32] = as_arr(&parse_hex(parts[4]));
                let counter: u16 = parts[5].parse().unwrap();
                let hasher = Hasher::new(&pk_seed);
                let adrs = Adrs::wots_c_grind(height, index);
                let hashed = hasher.h_grind(&adrs, &digest, counter);
                let mut indexes = [0u32; WOTS_C_CHAIN_COUNT];
                base_2b(&hashed, 4, &mut indexes);
                let sum: u32 = indexes.iter().sum();
                let mapped = if wots_c_map_digest(&hasher, &digest, height, index, counter).is_some()
                {
                    1
                } else {
                    0
                };
                writeln!(out, "OK {} {} {} 8", to_hex(&hashed), sum, mapped).unwrap();
            }
            "WOTS_PKGEN" => {
                let sk_seed: Node = as_arr(&parse_hex(parts[1]));
                let pk_seed: Node = as_arr(&parse_hex(parts[2]));
                let height: u8 = parts[3].parse().unwrap();
                let index = u64::from_str_radix(parts[4], 16).unwrap();
                let balanced = parts[5].parse::<u8>().unwrap() != 0;
                let depth: u8 = parts[6].parse().unwrap();
                let hasher = Hasher::new(&pk_seed);
                let pk = wots_c_pubkey_gen(&hasher, &sk_seed, height, index, balanced, depth);
                writeln!(out, "OK {}", to_hex(&pk)).unwrap();
            }
            "WOTS_SIGN" => {
                let digest: [u8; 32] = as_arr(&parse_hex(parts[1]));
                let sk_seed: Node = as_arr(&parse_hex(parts[2]));
                let pk_seed: Node = as_arr(&parse_hex(parts[3]));
                let height: u8 = parts[4].parse().unwrap();
                let index = u64::from_str_radix(parts[5], 16).unwrap();
                let balanced = parts[6].parse::<u8>().unwrap() != 0;
                let depth: u8 = parts[7].parse().unwrap();
                let hasher = Hasher::new(&pk_seed);
                let mut sig = Vec::with_capacity(WOTS_C_SIGNATURE_SIZE);
                match wots_c_sign(
                    &hasher, &digest, &sk_seed, height, index, balanced, depth, &mut sig,
                ) {
                    Some(()) => {
                        let ctr = u16::from_be_bytes([sig[0], sig[1]]);
                        writeln!(out, "OK {} {}", ctr, to_hex(&sig)).unwrap();
                    }
                    None => writeln!(out, "ERR -2").unwrap(),
                }
            }
            "WOTS_PKFROM" => {
                let sig = parse_hex(parts[1]);
                assert_eq!(sig.len(), WOTS_C_SIGNATURE_SIZE);
                let digest: [u8; 32] = as_arr(&parse_hex(parts[2]));
                let pk_seed: Node = as_arr(&parse_hex(parts[3]));
                let height: u8 = parts[4].parse().unwrap();
                let index = u64::from_str_radix(parts[5], 16).unwrap();
                let hasher = Hasher::new(&pk_seed);
                let _ = N;
                match wots_c_pubkey_from_sig(&hasher, &sig, &digest, height, index) {
                    Some(pk) => writeln!(out, "OK {}", to_hex(&pk)).unwrap(),
                    None => writeln!(out, "ERR -1").unwrap(),
                }
            }
            other => panic!("unknown cmd: {}", other),
        }
    }
    out.flush().unwrap();
}
