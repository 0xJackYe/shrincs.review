// MIT. Test-only public inputs. The parent compares both serializations in memory.
use bdk_shrincs::{keygen_with_limit, sign, verify, Structure};
use std::io::{self, BufRead};

fn decode(s: &str) -> Vec<u8> {
    assert_eq!(s.len() % 2, 0);
    (0..s.len()).step_by(2)
        .map(|p| u8::from_str_radix(&s[p..p + 2], 16).unwrap())
        .collect()
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}

fn main() {
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let fields: Vec<_> = line.split('\t').collect();
        assert_eq!(fields.len(), 5);
        let seed: [u8; 48] = decode(fields[0]).try_into().unwrap();
        let shape = Structure::from_bytes(decode(fields[1]).try_into().unwrap()).unwrap();
        let counter = fields[2].parse::<u64>().unwrap();
        let msg = decode(fields[3]);
        let context = decode(fields[4]);
        let (sk, pk) = keygen_with_limit(&seed, shape, 256).unwrap();
        assert_eq!(sk.public_key().as_bytes(), pk.as_bytes());
        let sig = sign(&msg, &context, &sk, Some(counter), None).unwrap();
        assert!(verify(&msg, &sig, &context, &pk));
        println!("{}\t{}\t{}", hex(&sk.to_bytes()), hex(pk.as_bytes()), hex(&sig));
    }
}
