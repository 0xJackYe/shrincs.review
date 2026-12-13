// Standalone integration test for FileStateStore's plain-text counter parser.
// Run against shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab
// by placing this file in tests/parser_audit.rs and running:
//   cargo test --test parser_audit -- --nocapture

use bdk_wallet::shrincs::{
    FileStateStore, FileStateStoreError, KeyState, PublicKey, StateStore, Structure,
};
use std::io;

fn key(tag: u8) -> PublicKey {
    PublicKey::from_bytes([tag; 48])
}

#[derive(Debug, PartialEq, Eq)]
enum Outcome {
    None,
    Next(u64),
    Exhausted,
    Corrupt,
    Io(io::ErrorKind),
    Other(String),
}

fn classify(res: Result<Option<KeyState>, FileStateStoreError>) -> Outcome {
    match res {
        Ok(None) => Outcome::None,
        Ok(Some(KeyState::Next(n))) => Outcome::Next(n),
        Ok(Some(KeyState::Exhausted)) => Outcome::Exhausted,
        Err(FileStateStoreError::Corrupt(_)) => Outcome::Corrupt,
        Err(FileStateStoreError::Io(e)) => Outcome::Io(e.kind()),
        Err(e) => Outcome::Other(format!("{e:?}")),
    }
}

#[test]
fn audit_file_state_store_parser() {
    let dir = tempfile::tempdir().unwrap();
    let mut store = FileStateStore::open(dir.path()).unwrap();
    let pk = key(0x42);
    let state_path = dir.path().join(format!("{pk}.state"));

    let cases: &[(&str, &[u8], Outcome)] = &[
        // Canonical format produced by FileStateStore::write
        ("canonical_zero", b"next=0\n", Outcome::Next(0)),
        ("canonical_10", b"next=10\n", Outcome::Next(10)),
        ("canonical_u64_max", b"next=18446744073709551615\n", Outcome::Next(u64::MAX)),
        ("canonical_exhausted", b"exhausted\n", Outcome::Exhausted),

        // Truncated files (prefixes of canonical files)
        ("empty_file", b"", Outcome::Corrupt),
        ("trunc_n", b"n", Outcome::Corrupt),
        ("trunc_next", b"next", Outcome::Corrupt),
        ("trunc_next_eq", b"next=", Outcome::Corrupt),
        ("trunc_next_eq_nl", b"next=\n", Outcome::Corrupt),
        ("trunc_next_1_from_10", b"next=1", Outcome::Next(1)),
        ("trunc_next_12_from_123", b"next=12", Outcome::Next(12)),
        ("trunc_next_0_no_nl", b"next=0", Outcome::Next(0)),
        ("trunc_next_10_no_nl", b"next=10", Outcome::Next(10)),
        ("trunc_u64_max_drop_last_digit", b"next=1844674407370955161", Outcome::Next(1844674407370955161)),
        ("trunc_exh", b"exh", Outcome::Corrupt),
        ("trunc_exhauste", b"exhauste", Outcome::Corrupt),
        ("trunc_exhausted_no_nl", b"exhausted", Outcome::Exhausted),

        // Trailing padding, CRLF, whitespace-corrupted digits, Unicode whitespace
        ("crlf_next", b"next=5\r\n", Outcome::Next(5)),
        ("crlf_exhausted", b"exhausted\r\n", Outcome::Exhausted),
        ("cr_only_next", b"next=5\r", Outcome::Next(5)),
        ("trailing_spaces_tabs_nl", b"next=5   \t\r\n\n", Outcome::Next(5)),
        ("trailing_digit_corrupted_to_space", b"next=1 \n", Outcome::Next(1)),
        ("trailing_digit_corrupted_to_tab", b"next=1\t\n", Outcome::Next(1)),
        ("trailing_digit_corrupted_to_cr", b"next=1\r\n", Outcome::Next(1)),
        ("trailing_digit_corrupted_to_nl", b"next=1\n\n", Outcome::Next(1)),
        ("trailing_unicode_ws", "next=5\u{00A0}\u{2003}\n".as_bytes(), Outcome::Next(5)),
        ("trailing_ws_exhausted", b"exhausted  \t\r\n\n", Outcome::Exhausted),

        // Leading whitespace, internal spaces, UTF-8 BOM (all rejected)
        ("leading_space", b" next=5\n", Outcome::Corrupt),
        ("leading_tab", b"\tnext=5\n", Outcome::Corrupt),
        ("leading_nl", b"\nnext=5\n", Outcome::Corrupt),
        ("leading_crlf", b"\r\nnext=5\n", Outcome::Corrupt),
        ("leading_space_exhausted", b" exhausted\n", Outcome::Corrupt),
        ("space_after_eq", b"next= 5\n", Outcome::Corrupt),
        ("space_before_eq", b"next =5\n", Outcome::Corrupt),
        ("utf8_bom", b"\xef\xbb\xbfnext=5\n", Outcome::Corrupt),

        // NUL bytes and invalid UTF-8
        ("trailing_nul", b"next=5\0", Outcome::Corrupt),
        ("nul_before_nl", b"next=5\0\n", Outcome::Corrupt),
        ("nul_after_nl", b"next=5\n\0", Outcome::Corrupt),
        ("leading_nul", b"\0next=5\n", Outcome::Corrupt),
        ("exhausted_nul", b"exhausted\0\n", Outcome::Corrupt),
        ("single_nul", b"\0", Outcome::Corrupt),
        ("invalid_utf8_trailing", b"next=5\xff\n", Outcome::Io(io::ErrorKind::InvalidData)),
        ("invalid_utf8_bom_utf16", b"\xff\xfe", Outcome::Io(io::ErrorKind::InvalidData)),

        // Non-canonical u64::from_str forms and overflow
        ("plus_sign", b"next=+1\n", Outcome::Next(1)),
        ("plus_zero", b"next=+0\n", Outcome::Next(0)),
        ("double_plus", b"next=++1\n", Outcome::Corrupt),
        ("minus_one", b"next=-1\n", Outcome::Corrupt),
        ("minus_zero", b"next=-0\n", Outcome::Corrupt),
        ("leading_zeros_00", b"next=00\n", Outcome::Next(0)),
        ("leading_zeros_05", b"next=05\n", Outcome::Next(5)),
        ("leading_zeros_0005", b"next=0005\n", Outcome::Next(5)),
        ("plus_leading_zeros", b"next=+0005\n", Outcome::Next(5)),
        ("underscore_sep", b"next=1_000\n", Outcome::Corrupt),
        ("hex_prefix", b"next=0x10\n", Outcome::Corrupt),
        ("u64_overflow", b"next=18446744073709551616\n", Outcome::Corrupt),
        ("huge_overflow", b"next=999999999999999999999999999999\n", Outcome::Corrupt),

        // Multi-line / spliced files
        ("spliced_next_ed", b"next=1\ned\n", Outcome::Corrupt),
        ("multiline_two_nexts", b"next=1\nnext=99\n", Outcome::Corrupt),
        ("multiline_exhausted_next", b"exhausted\nnext=0\n", Outcome::Corrupt),
        ("multiline_next_exhausted", b"next=1\nexhausted\n", Outcome::Corrupt),
        ("cr_two_nexts", b"next=1\rnext=2\n", Outcome::Corrupt),
        ("two_numbers_space", b"next=1 2\n", Outcome::Corrupt),
        ("trailing_blank_lines_next", b"next=1\n\n\n", Outcome::Next(1)),
        ("trailing_blank_lines_exhausted", b"exhausted\n\n\n", Outcome::Exhausted),
    ];

    for (name, bytes, expected) in cases {
        std::fs::write(&state_path, bytes).unwrap();
        let got = classify(store.state(&pk));
        assert_eq!(got, *expected, "case {name} ({bytes:?}): got {got:?}, expected {expected:?}");
        println!("PASS {name:38} -> {got:?}");
    }

    // register() never resets corrupt or invalid UTF-8 files
    for (name, bytes) in [
        ("empty", &b""[..]),
        ("corrupt", &b"next=banana\n"[..]),
        ("bad_utf8", &b"\xff\xfe"[..]),
    ] {
        std::fs::write(&state_path, bytes).unwrap();
        assert!(store.register(&pk).is_err(), "register must fail on {name}");
    }

    // End-to-end counter reuse via 2-byte prefix truncation of b"next=10\n" -> b"next=1"
    let pk2 = key(0x43);
    let state_path2 = dir.path().join(format!("{pk2}.state"));
    let structure = Structure::balanced(5).unwrap(); // 32 leaves: counters 0..=31
    store.register(&pk2).unwrap();
    for expected in 0..10u64 {
        assert_eq!(store.reserve(&pk2, structure).unwrap(), Some(expected));
    }
    assert_eq!(std::fs::read(&state_path2).unwrap(), b"next=10\n");

    let full = std::fs::read(&state_path2).unwrap();
    std::fs::write(&state_path2, &full[..6]).unwrap(); // b"next=1"
    assert_eq!(store.state(&pk2).unwrap(), Some(KeyState::Next(1)));
    assert_eq!(store.reserve(&pk2, structure).unwrap(), Some(1));
    assert_eq!(std::fs::read(&state_path2).unwrap(), b"next=2\n");
    println!("REUSE_TRUNC: b\"next=10\\n\" truncated to b\"next=1\" -> reserve() returned 1 (reused), persisted b\"next=2\\n\"");

    // End-to-end counter reuse via single-bit flip 0x30 ('0') ^ 0x10 -> 0x20 (' ') in b"next=10\n"
    let mut flipped = full.clone();
    assert_eq!(flipped[6], b'0');
    flipped[6] ^= 0x10;
    assert_eq!(flipped, b"next=1 \n");
    std::fs::write(&state_path2, &flipped).unwrap();
    assert_eq!(store.state(&pk2).unwrap(), Some(KeyState::Next(1)));
    assert_eq!(store.reserve(&pk2, structure).unwrap(), Some(1));
    assert_eq!(std::fs::read(&state_path2).unwrap(), b"next=2\n");
    println!("REUSE_BITFLIP_SPACE: b\"next=10\\n\" -> b\"next=1 \\n\" -> reserve() returned 1 (reused), persisted b\"next=2\\n\"");

    // End-to-end counter reuse via single-bit flip 0x31 ('1') ^ 0x01 -> 0x30 ('0') in b"next=15\n" -> b"next=05\n"
    let mut lead_zero = b"next=15\n".to_vec();
    lead_zero[5] ^= 0x01;
    assert_eq!(lead_zero, b"next=05\n");
    std::fs::write(&state_path2, &lead_zero).unwrap();
    assert_eq!(store.state(&pk2).unwrap(), Some(KeyState::Next(5)));
    assert_eq!(store.reserve(&pk2, structure).unwrap(), Some(5));
    assert_eq!(std::fs::read(&state_path2).unwrap(), b"next=6\n");
    println!("REUSE_LEADING_ZERO: b\"next=15\\n\" -> b\"next=05\\n\" -> reserve() returned 5 (reused), persisted b\"next=6\\n\"");

    // Verify u64::MAX text roundtrip & exhaustion in FileStateStore
    let pk3 = key(0x44);
    let state_path3 = dir.path().join(format!("{pk3}.state"));
    let full64 = Structure::balanced(64).unwrap();
    std::fs::write(&state_path3, format!("next={}\n", u64::MAX)).unwrap();
    assert_eq!(store.reserve(&pk3, full64).unwrap(), Some(u64::MAX));
    assert_eq!(std::fs::read(&state_path3).unwrap(), b"exhausted\n");
    assert_eq!(store.reserve(&pk3, full64).unwrap(), None);
    println!("U64_MAX_ROUNDTRIP: reserve() returned u64::MAX, persisted b\"exhausted\\n\"");
}
