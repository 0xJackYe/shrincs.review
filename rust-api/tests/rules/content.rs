//! What the loader makes of whole content trees. Each begins with the line `tree <directory>`.
use serde_json::{Value, json};
use shrincs_api::{autoreview::finding_content_hash, checker::loader, js, util::{Object, sha256}};
use std::path::Path;

pub fn compare(lines: &[Value]) -> Vec<String> {
    let lines: Vec<&str> = lines.iter().map(|l| l.as_str().unwrap()).collect();
    let mut found = vec![];
    let mut rest = &lines[..];
    while let Some(root) = rest.first().and_then(|l| l.strip_prefix("tree ")) {
        let end = rest[1..].iter().position(|l| l.starts_with("tree ")).map_or(rest.len(), |n| n + 1);
        let (want, got) = (&rest[1..end], entries(Path::new(root)));
        for i in 0..want.len().max(got.len()) {
            found.extend(super::different(root, want.get(i).unwrap_or(&"(nothing)"), got.get(i).map_or("(nothing)", String::as_str)));
        }
        rest = &rest[end..];
    }
    found
}

fn entries(root: &Path) -> Vec<String> {
    let mut out = vec![];
    let h = |v: &Value| sha256(js::stringify(v));
    let error = |k: &str, e: String| format!("{k} error {}", e.split(": ").take_while(|p| *p != "invalid YAML").collect::<Vec<_>>().join(": ") + if e.contains("invalid YAML") { ": invalid YAML" } else { "" });
    match loader::load_repo(root) {
        Err(e) => out.push(error("repo", e)),
        Ok(repo) => {
            for b in &repo.findings { out.push(format!("finding {} {} {}", b.dir, h(&json!(b)), finding_content_hash(b))) }
            let Value::Object(all) = json!(repo) else { unreachable!() };
            for (k, v) in all {
                if k == "findings" { continue }
                match v.as_array() { Some(a) => { out.push(format!("{k} {}", a.len())); for r in a { out.push(format!("{k} {} {}", r["path"].as_str().unwrap(), h(r))) } } None => out.push(format!("{k} {}", h(&if k == "governance" { sorted(&v) } else { v }))) }
            }
        }
    }
    match loader::load_governance(root) {
        Ok(g) => out.push(format!("governance {}", h(&sorted(&json!(g))))),
        Err(e) => out.push(error("governance", e)),
    }
    if root.join("policy").is_dir() {
        match loader::load_policy(root) {
            Ok(p) => out.extend(p.0.as_object().unwrap().iter().map(|(k, v)| format!("policy {k} {}", h(v)))),
            Err(e) => out.push(error("policy", e)),
        }
    }
    out
}

fn sorted(v: &Value) -> Value {
    match v {
        Value::Array(a) => a.iter().map(sorted).collect(),
        Value::Object(o) => {
            let mut keys: Vec<&String> = o.keys().collect();
            keys.sort();
            keys.into_iter().map(|k| (k.clone(), sorted(&o[k]))).collect::<Object>().into()
        }
        _ => v.clone(),
    }
}
