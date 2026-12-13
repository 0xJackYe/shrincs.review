// Evidence program for the finding in ../finding.md. It is my own code, not code from the pin.
// It performs the standard-library steps of a "write a temporary file, sync it, rename it over the
// state file, then open the directory and sync it" update, twice, and prints what each step returns
// on the platform it runs on. Build: rustc dirsync.rs. Run: dirsync <an empty or new directory>.
use std::fs::{self, File};
use std::io::Write;
use std::path::Path;

fn update(dir: &Path, content: &str) -> std::io::Result<()> {
    let tmp = dir.join("k.tmp");
    let path = dir.join("k.state");
    let mut file = File::create(&tmp)?;
    file.write_all(content.as_bytes())?;
    file.sync_all()?;
    drop(file);
    fs::rename(&tmp, &path)?;
    println!("  rename done; state file now holds {:?}", fs::read_to_string(&path)?);
    // Directory sync, so that the rename survives a power loss (the step that fails on Windows).
    File::open(dir)?.sync_all()?;
    Ok(())
}

fn main() {
    let dir = std::env::args().nth(1).expect("directory argument");
    let dir = Path::new(&dir);
    fs::create_dir_all(dir).expect("create dir");
    println!("target_os = {}", std::env::consts::OS);
    for content in ["next=0\n", "next=1\n"] {
        println!("update to {:?}:", content);
        match update(dir, content) {
            Ok(()) => println!("  update returned Ok"),
            Err(e) => println!(
                "  update returned Err: kind={:?} raw_os_error={:?} text={}",
                e.kind(),
                e.raw_os_error(),
                e
            ),
        }
    }
    match File::open(dir) {
        Ok(_) => println!("File::open(directory) = Ok"),
        Err(e) => println!(
            "File::open(directory) = Err kind={:?} raw_os_error={:?}",
            e.kind(),
            e.raw_os_error()
        ),
    }
}
