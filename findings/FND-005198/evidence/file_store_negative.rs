//! Counter files that FileCounterStore must refuse, and that the other tests do not offer: a counter cut short or
//! followed by extra data, a FIFO in place of the file, and a store directory replaced while the store is open.

use std::fs;
use std::process::Command;
use std::sync::mpsc;
use std::time::Duration;

use shrincs_driver::{keygen, CounterStore, Error, FileCounterStore, TreeShape};

fn pk() -> shrincs_driver::PublicKey {
    keygen(&[9u8; 48], TreeShape::Unbalanced, 1).unwrap().1
}

#[test]
fn a_counter_file_cut_short_or_with_trailing_data_is_refused() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("key.counter");
    let pk = pk();
    let mut store = FileCounterStore::create(&path, &pk).unwrap();
    for _ in 0..15 {
        store.reserve().unwrap();
    }
    drop(store);
    let contents = fs::read_to_string(&path).unwrap();
    assert!(contents.ends_with("\n15\n"), "{contents}");
    // A write cut short after the first digit of the counter: read as 1, it would hand out counters again.
    fs::write(&path, &contents[..contents.len() - 2]).unwrap();
    assert!(matches!(FileCounterStore::open(&path, &pk), Err(Error::CorruptStore(_))));
    // An extra line after the counter.
    fs::write(&path, format!("{contents}7\n")).unwrap();
    assert!(matches!(FileCounterStore::open(&path, &pk), Err(Error::CorruptStore(_))));
}

#[test]
fn a_fifo_at_the_store_path_is_refused_without_blocking() {
    let dir = tempfile::tempdir().unwrap();
    let path = dir.path().join("key.counter");
    assert!(Command::new("mkfifo").arg(&path).status().unwrap().success());
    let pk = pk();
    let (tx, rx) = mpsc::channel();
    std::thread::spawn(move || {
        let refused = matches!(FileCounterStore::open(&path, &pk), Err(Error::InvalidStorePath(_)));
        let _ = tx.send(refused);
    });
    assert_eq!(rx.recv_timeout(Duration::from_secs(10)), Ok(true));
}

#[test]
fn a_store_whose_directory_was_replaced_refuses_to_write() {
    let parent = tempfile::tempdir().unwrap();
    let dir = parent.path().join("d");
    fs::create_dir(&dir).unwrap();
    let path = dir.join("key.counter");
    let pk = pk();
    let mut store = FileCounterStore::create(&path, &pk).unwrap();
    assert_eq!(store.reserve().unwrap(), 0);
    // Replace the directory by a new one at the same path, holding the same store file.
    let old = parent.path().join("d.old");
    fs::rename(&dir, &old).unwrap();
    fs::create_dir(&dir).unwrap();
    fs::rename(old.join("key.counter"), &path).unwrap();
    assert!(matches!(store.reserve(), Err(Error::StoreReplaced(_))));
}
