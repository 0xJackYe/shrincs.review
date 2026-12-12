// MIT. Only public, positive comparison fixtures from compare.py.
use bdk_shrincs::{sign, verify, PublicKey, SecretKey};
use std::io::{self, BufRead};

fn decode(s: &str) -> Vec<u8> {
    assert_eq!(s.len() % 2, 0);
    (0..s.len()).step_by(2)
        .map(|p| u8::from_str_radix(&s[p..p + 2], 16).unwrap())
        .collect()
}

fn main() {
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let f: Vec<_> = line.split('\t').collect();
        assert_eq!(f.len(), 7);
        let sk = SecretKey::from_bytes(decode(f[0]).try_into().unwrap()).unwrap();
        let pk = PublicKey::from_bytes(decode(f[1]).try_into().unwrap());
        assert_eq!(pk.as_bytes(), sk.public_key().as_bytes());
        let msg = decode(f[2]);
        let ctx = decode(f[3]);
        let rand: Option<[u8; 16]> =
            (!f[4].is_empty()).then(|| decode(f[4]).try_into().unwrap());
        let ctr = (!f[5].is_empty()).then(|| f[5].parse::<u64>().unwrap());
        let candidate = decode(f[6]);
        assert!(verify(&msg, &candidate, &ctx, &pk));
        let replay = sign(&msg, &ctx, &sk, ctr, rand.as_ref()).unwrap();
        assert!(candidate == replay);
        println!("{}", replay.len());
    }
}
