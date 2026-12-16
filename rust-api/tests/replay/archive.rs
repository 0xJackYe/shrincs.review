//! The recording: one zstd file of JSON lines. The first line is the `Header`, then come the files that the steps read, then the
//! steps, those of one trace together and in order.
use crate::SchemaObject;
use serde::{Deserialize, Serialize};
use shrincs_api::js;
use std::{collections::BTreeMap, ops::Range, path::{Path, PathBuf}};

pub fn path() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/replay/recording.jsonl.zst")
}

/// The database that the rows of the recording belong to.
#[derive(Clone, Default, Serialize, Deserialize)]
pub struct Header {
    /// The columns of every table, in the order of the recorded values.
    pub columns: BTreeMap<String, Vec<String>>,
    pub schema: Vec<SchemaObject>,
}

#[derive(Deserialize)]
struct File {
    file: String,
    text: String,
}

pub struct Trace {
    pub id: String,
    pub test: String,
    /// Where its lines are.
    at: Range<usize>,
}

pub struct Archive {
    text: String,
    pub header: Header,
    /// The lines of the files.
    files: Range<usize>,
    pub traces: Vec<Trace>,
}

impl Archive {
    pub fn read(path: &Path) -> Result<Archive, String> {
        let fail = |e: &dyn std::fmt::Display| format!("{}: {e}", path.display());
        let packed = std::fs::read(path).map_err(|e| fail(&e))?;
        let text = String::from_utf8(zstd::decode_all(&*packed).map_err(|e| fail(&e))?).map_err(|e| fail(&e))?;
        let first = text.find('\n').ok_or_else(|| fail(&"no header"))?;
        let header = serde_json::from_str(&text[..first]).map_err(|e| fail(&e))?;
        let (mut traces, mut files, mut at) = (Vec::<Trace>::new(), first + 1..first + 1, first + 1);
        for line in text[at..].split_inclusive('\n') {
            let end = at + line.len();
            if line.starts_with(r#"{"file":"#) {
                files.end = end;
            } else {
                // A quote inside the name of the test is escaped.
                let name = |key: &str| { let from = line.find(key)? + key.len(); Some(&line[from..from + line[from..].find('"')?]) };
                let step = name(r#","step":""#).ok_or_else(|| fail(&"a line without a step"))?;
                let id = step.split_once('/').ok_or_else(|| fail(&"a step without a number"))?.0;
                match traces.last_mut() {
                    Some(t) if t.id == id => t.at.end = end,
                    _ => {
                        #[derive(Deserialize)]
                        struct Test { test: String }
                        let test: Test = serde_json::from_str(&js::unescape_halves(line)).map_err(|e| fail(&e))?;
                        traces.push(Trace { id: id.to_owned(), test: test.test, at: at..end });
                    }
                }
            }
            at = end;
        }
        Ok(Archive { text, header, files, traces })
    }

    /// The steps of a trace, a line each, as they are written.
    pub fn lines(&self, t: &Trace) -> Vec<&str> {
        self.text[t.at.clone()].lines().collect()
    }

    /// Writes the files that the steps read below `dir`.
    pub fn unpack(&self, dir: &Path) {
        for line in self.text[self.files.clone()].lines() {
            let f: File = serde_json::from_str(line).expect("a file");
            let to = dir.join(f.file);
            std::fs::create_dir_all(to.parent().unwrap()).unwrap();
            std::fs::write(to, f.text).unwrap();
        }
    }

    /// Writes the recording again. `lines`: those of each trace, in order; a trace without any is left out.
    pub fn write(&self, path: &Path, header: &Header, lines: &[Vec<String>]) {
        let mut out = serde_json::to_string(header).unwrap() + "\n" + &self.text[self.files.clone()];
        for line in lines.iter().flatten() {
            out.push_str(line);
            out.push('\n');
        }
        // One long window: the state that many traces begin with is then stored once.
        let mut z = zstd::Encoder::new(Vec::new(), 19).unwrap();
        z.long_distance_matching(true).unwrap();
        z.window_log(27).unwrap();
        z.multithread(std::thread::available_parallelism().map_or(1, |n| n.get().min(8) as u32)).unwrap();
        std::io::Write::write_all(&mut z, out.as_bytes()).unwrap();
        let new = path.with_extension("new");
        std::fs::write(&new, z.finish().unwrap()).unwrap();
        std::fs::rename(new, path).unwrap();
    }
}
