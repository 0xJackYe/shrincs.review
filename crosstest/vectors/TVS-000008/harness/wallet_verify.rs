//! Compare the pinned wallet verifier on the staged published positive cases.

use bdk_shrincs::{verify, PublicKey};
use std::env;
use std::fs::File;
use std::io::{self, BufRead, BufReader};

fn invalid_data() -> io::Error {
    io::Error::new(io::ErrorKind::InvalidData, "invalid staged positive-corpus row")
}

fn unhex(value: &str) -> io::Result<Vec<u8>> {
    if value.len() % 2 != 0 {
        return Err(invalid_data());
    }
    value.as_bytes().chunks_exact(2).map(|pair| {
        let pair = std::str::from_utf8(pair).map_err(|_| invalid_data())?;
        u8::from_str_radix(pair, 16).map_err(|_| invalid_data())
    }).collect()
}

fn main() -> io::Result<()> {
    let path = env::args_os().nth(1).ok_or_else(invalid_data)?;
    let mut lines = BufReader::new(File::open(path)?).lines();
    let header = lines.next().transpose()?.ok_or_else(invalid_data)?;
    if header != "row\tinputs_sha256\tmsg\tsig\tctx\tpubkey" {
        return Err(invalid_data());
    }
    for line in lines {
        let line = line?;
        let fields: Vec<&str> = line.split('\t').collect();
        if fields.len() != 6 || fields[1].len() != 64
            || !fields[1].bytes().all(|c| c.is_ascii_hexdigit()) {
            return Err(invalid_data());
        }
        let row: usize = fields[0].parse().map_err(|_| invalid_data())?;
        let message = unhex(fields[2])?;
        let signature = unhex(fields[3])?;
        let context = unhex(fields[4])?;
        let key = PublicKey::from_slice(&unhex(fields[5])?).map_err(|_| invalid_data())?;
        let observed = if verify(&message, &signature, &context, &key) {
            "accepted"
        } else {
            "rejected"
        };
        println!(r#"{{"row":{},"inputs_sha256":"{}","observed":"{}"}}"#, row, fields[1], observed);
    }
    Ok(())
}
