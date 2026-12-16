//! Follow-up leads, and the similarity of titles. The first line has the leads.
use serde_json::{Value, json};
use shrincs_api::{checker::{follow_ups as f, loader, text::tokens}, js};
use std::path::Path;

pub fn compare(lines: &[Value]) -> Vec<String> {
    let p = f::follow_up_policy(&loader::load_policy(super::checkout()).unwrap());
    let root = lines[0]["root"].as_str().unwrap();
    let leads: Value = f::derive_follow_ups(&loader::load_repo(Path::new(root)).unwrap()).iter().map(|d| json!({
        "id": d.id, "derived": true, "source": d.source, "source_path": d.source_path, "index": d.index, "title": d.title, "question": d.question, "why": d.why, "targets": d.targets, "severity_guess": d.severity_guess,
        "suggested_kind": d.suggested_kind, "credited": d.credited, "agent": d.agent, "created": d.created, "state": d.state, "promoted_to": d.promoted_to,
    })).collect();
    let mut out: Vec<String> = super::different("leads", &js::stringify(&lines[0]["leads"]), &js::stringify(&leads)).into_iter().collect();
    out.extend(lines[1..].iter().filter_map(|c| {
        let (a, b) = (c[0].as_str().unwrap(), c[1].as_str().unwrap());
        let got = json!([a, b, f::normalise_text(a), tokens(a), js::num(f::jaccard(&tokens(a), &tokens(b))), f::similar(a, b, &p)]);
        super::different("pair", &js::stringify(c), &js::stringify(&got))
    }));
    out
}
