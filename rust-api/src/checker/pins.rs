//! Pin citation checks (02 §7.1, §7.4; REQ-1104). Mirrors checker/src/pins.ts.
//! Not ported: `checkPinCitations` and `checkBaselineCurrent`, which read the whole repository for the gate.
use super::issues::{Issue, err, flag};
use crate::{js, util::Object};
use serde_json::Value;
use std::{collections::HashMap, sync::LazyLock};

pub struct IndexedPin<'a> {
    data: &'a Value,
    paths: Option<&'a Object>,
    /// Verified path blobs from another baseline's pin of the exact same `(key, repo, commit)` (issue #28806).
    same_commit_paths: HashMap<&'a str, &'a str>,
}

/// The front matter of pins, by ID.
pub fn build_pin_map<'a>(pins: &[&'a Value]) -> HashMap<&'a str, IndexedPin<'a>> {
    let commit_key = |d: &'a Value| { let text = |k: &str| d.get(k).and_then(Value::as_str); Some((text("key")?, text("repo")?, text("commit")?)) };
    let paths = |d: &'a Value| d.get("paths").and_then(Value::as_object);
    let mut by_commit: HashMap<_, HashMap<&str, &str>> = HashMap::new();
    for d in pins {
        let Some(key) = commit_key(d) else { continue };
        let merged = by_commit.entry(key).or_default();
        for (p, blob) in paths(d).into_iter().flatten().filter_map(|(p, b)| Some((p, b.as_str()?))) {
            if merged.get(p.as_str()).is_none_or(|b| *b == "unverified") {
                merged.insert(p, blob);
            }
        }
    }
    pins.iter().filter_map(|d| {
        let same_commit_paths = commit_key(d).and_then(|k| by_commit.get(&k)).cloned().unwrap_or_default();
        Some((d.get("id")?.as_str()?, IndexedPin { data: d, paths: paths(d), same_commit_paths }))
    }).collect()
}

/// Check one node's `pins[]` citations (the entries that are objects) against the pre-indexed baseline pin map.
pub fn check_node_pin_citations(path: &str, baseline: Option<&str>, refs: &[&Value], pins: &HashMap<&str, IndexedPin>) -> Vec<Issue> {
    static PIN_ID: LazyLock<regex::Regex> = LazyLock::new(|| regex::Regex::new("^PIN-(R[0-9]+|EXT)-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*$").unwrap());
    static GITHUB_FILE: LazyLock<regex::Regex> = LazyLock::new(|| regex::Regex::new(r"^https://github\.com/[^/]+/[^/]+/(?:blob|tree)/").unwrap());
    let mut issues = vec![];
    for (i, r) in refs.iter().enumerate() {
        // Schema reports a pin ID that is no text.
        let Some(id) = r.get("pin").and_then(Value::as_str) else { continue };
        let at = format!("pins[{i}] ({id})");
        let Some(pin) = pins.get(id) else {
            issues.push(err(path, "pin.unknown", format!("{at}: no such pin file in baseline/")));
            continue;
        };
        if let Some(of) = PIN_ID.captures(id).map(|m| m.get(1).unwrap().as_str()) && of != "EXT" && let Some(b) = baseline.filter(|b| !b.is_empty() && *b != of) {
            issues.push(err(path, "pin.baseline-mismatch", format!("{at}: pin belongs to {of}, but the node's baseline is {b} (02 §7.4)")));
        }
        let (file, blob) = (r.get("path").and_then(Value::as_str), r.get("blob"));
        let written = js::text_of(blob);
        if let Some(file) = file.filter(|_| pin.paths.is_some_and(|p| !p.is_empty()) || !pin.same_commit_paths.is_empty()) {
            let listed = pin.paths.and_then(|paths| {
                // Directory entries (`dir/`, value `unverified`) cover every path below them.
                paths.get(file).or_else(|| paths.iter().find(|(dir, _)| dir.ends_with('/') && file.starts_with(dir.as_str())).map(|(_, v)| v))
            });
            let recorded = listed.map(|v| js::text_of(Some(v))).or_else(|| pin.same_commit_paths.get(file).map(|b| (*b).into()));
            match recorded.as_deref() {
                None => issues.push(err(path, "pin.path-unknown", format!("{at}: path {file} is not listed in {id}"))),
                Some("unverified") if blob.is_some() => {
                    issues.push(flag(path, "pin.blob-unverified", format!("{at}: {id} records no verified blob for {file}, so blob {written} cannot be checked")));
                }
                Some("unverified") => {}
                Some(recorded) => if blob.is_some_and(|b| b.as_str() != Some(recorded)) {
                    issues.push(err(path, "pin.blob-mismatch", format!("{at}: blob {written} does not match {recorded} recorded in {id} (02 §7.4)")));
                }
            }
        } else if blob.is_some() && file.is_some() {
            issues.push(err(path, "pin.path-unknown", format!("{at}: {id} lists no paths, so blob {written} cannot be verified")));
        }
        if let Some(link) = r.get("permalink").and_then(Value::as_str).filter(|l| GITHUB_FILE.is_match(l))
            && let Some(commit) = pin.data.get("commit").and_then(Value::as_str).filter(|c| !link.contains(&format!("/{c}/")))
        {
            issues.push(err(path, "pin.permalink-commit", format!("{at}: permalink must be pinned to commit {commit}")));
        }
    }
    issues
}
