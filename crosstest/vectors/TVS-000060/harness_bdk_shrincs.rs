// SPDX-License-Identifier: MIT
// Line-protocol harness for the pinned bdk_shrincs crate (crates/shrincs of shrincsnet/bdk-dev),
// using only its public `internals` API. Same requests and replies as harness_libshrincs.c.
use bdk_shrincs::internals::{
    wots_c_pubkey_from_sig, wots_c_pubkey_gen, wots_c_sign, Adrs, Hasher,
};
use std::io::{self, BufRead, Write};

fn unhex(s: &str) -> Vec<u8> {
    if s == "-" {
        return Vec::new();
    }
    (0..s.len() / 2)
        .map(|i| u8::from_str_radix(&s[2 * i..2 * i + 2], 16).expect("hex"))
        .collect()
}
fn arr<const L: usize>(s: &str) -> [u8; L] {
    let v = unhex(s);
    let mut a = [0u8; L];
    a.copy_from_slice(&v);
    a
}
fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{:02x}", x)).collect()
}

fn main() {
    let stdin = io::stdin();
    let mut out = io::stdout().lock();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        let t: Vec<&str> = line.split_whitespace().collect();
        if t.is_empty() {
            continue;
        }
        let num = |i: usize| -> u64 { t[i].parse().unwrap() };
        let reply = match t[0] {
            "T" => {
                let h = Hasher::new(&arr::<16>(t[1]));
                hex(&h.th(&Adrs(arr::<22>(t[2])), &unhex(t[3])))
            }
            "P" => {
                let h = Hasher::new(&arr::<16>(t[1]));
                let a = Adrs::wots_c_prf(num(3) as u8, num(4), num(5) != 0, num(6) as u8, num(7) as u32);
                hex(&h.prf(&arr::<16>(t[2]), &a))
            }
            "F" => {
                let h = Hasher::new(&arr::<16>(t[1]));
                let a = Adrs::wots_c_hash(num(2) as u8, num(3), num(4) as u32, num(5) as u32);
                hex(&h.th(&a, &unhex(t[6])))
            }
            "G" => {
                let h = Hasher::new(&arr::<16>(t[1]));
                let a = Adrs::wots_c_grind(num(2) as u8, num(3));
                hex(&h.h_grind(&a, &arr::<32>(t[4]), num(5) as u16))
            }
            "S" => {
                let sk = arr::<16>(t[1]);
                let h = Hasher::new(&arr::<16>(t[2]));
                let dg = arr::<32>(t[3]);
                let (ht, idx, bal, depth) = (num(4) as u8, num(5), num(6) != 0, num(7) as u8);
                let pk = wots_c_pubkey_gen(&h, &sk, ht, idx, bal, depth);
                let mut sig = Vec::new();
                match wots_c_sign(&h, &dg, &sk, ht, idx, bal, depth, &mut sig) {
                    Some(()) => format!("{} {}", hex(&pk), hex(&sig)),
                    None => "SIGN_FAILED".to_string(),
                }
            }
            "V" => {
                let h = Hasher::new(&arr::<16>(t[1]));
                match wots_c_pubkey_from_sig(&h, &unhex(t[2]), &arr::<32>(t[3]), num(4) as u8, num(5)) {
                    Some(pk) => hex(&pk),
                    None => "REJECT".to_string(),
                }
            }
            _ => "ERR".to_string(),
        };
        writeln!(out, "{}", reply).unwrap();
        out.flush().unwrap();
    }
}
