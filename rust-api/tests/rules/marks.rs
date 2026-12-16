//! Records with numbers that JSON does not have.
use super::Found;
use serde_json::{Value, json};
use shrincs_api::{checker::{frontmatter::parse_front_matter_marked, schema::validate_marked_record}, js};

pub fn compare(c: &Value) -> Found {
    let [kind, path, text] = [0, 1, 2].map(|i| c[i].as_str().unwrap());
    let got: Value = match parse_front_matter_marked(text, path) {
        Ok((data, _, marks)) => validate_marked_record(kind, path, data.as_object().unwrap(), &marks).iter().map(|i| json!({ "path": i.path, "rule": i.rule, "message": i.message, "level": i.level.text() })).collect(),
        Err(_) => "refused".into(),
    };
    // A message names the number, and a Rust value cannot hold an infinity.
    let want = ["-Infinity", "Infinity", "NaN"].iter().fold(js::stringify(&c[3]), |s, n| s.replace(&format!(": {n} is not"), ": null is not"));
    super::different(&format!("{kind} {path}\n{}", js::slice(text, 0, 1_500)), &want, &js::stringify(&got))
}
