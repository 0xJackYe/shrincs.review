//! The Rust side of atlas-gen.ts: FILE.jsonl.
use serde_json::{Value, json};
use shrincs_api::{checker::{derive::FindingOutcome, finding_web::*, knowledge_web::*, model::RepoContent, policy::Policy}, context::*, db::{Db, open_db}, js, util::Object};
use std::{collections::{BTreeMap, HashMap}, io::BufRead, sync::Arc};

struct H;
impl Host for H {
    fn now(&self) -> i64 { 0 }
    fn random(&self) -> f64 { 0.5 }
    fn random_bytes(&self, n: usize) -> Vec<u8> { vec![7; n] }
}
impl Outbound for H {
    fn call(&self, _: &str, _: &str, _: &[Value]) -> Result<Value, CallError> { Ok(Value::Null) }
}

fn record(r: &LiveRecordFact) -> Value {
    let mut v = json!({
        "amnesty_promoted_to": r.amnesty_promoted_to, "assumptions": r.assumptions, "authors": r.authors, "boundary_tested": r.boundary_tested, "created": r.created, "finding_type": r.finding_type,
        "id": r.id, "kind": r.kind, "parent_task": r.parent_task, "path": r.path, "pin_hint": r.pin_hint, "pin_paths": r.pin_paths, "reproduction": r.reproduction, "severity": r.severity,
        "sha256": r.sha256, "state": r.state, "stratum": r.stratum, "sublayer": r.sublayer, "summary": r.summary, "targets": r.targets, "title": r.title,
    });
    let o = v.as_object_mut().unwrap();
    for k in ["assumptions", "finding_type", "path", "pin_paths"] { if o[k].is_null() { o.shift_remove(k); } }
    if r.kind != "graveyard" { o.shift_remove("boundary_tested"); }
    // A finding without a claimed severity has none in TypeScript either, not null.
    if r.kind == "finding" && r.severity.is_none() { o.shift_remove("severity"); }
    v
}

/// Where two values differ first, key order included.
fn differ(path: &str, a: &Value, b: &Value) -> Option<String> {
    match (a, b) {
        (Value::Object(x), Value::Object(y)) => {
            let (kx, ky): (Vec<_>, Vec<_>) = (x.keys().collect(), y.keys().collect());
            x.iter().find_map(|(k, v)| differ(&format!("{path}.{k}"), v, y.get(k)?)).or_else(|| (kx != ky).then(|| format!("{path} keys\n  ts   {kx:?}\n  rust {ky:?}")))
        }
        (Value::Array(x), Value::Array(y)) => x.iter().zip(y).enumerate().find_map(|(i, (v, w))| differ(&format!("{path}[{i}]"), v, w)).or_else(|| (x.len() != y.len()).then(|| format!("{path} length {} and {}", x.len(), y.len()))),
        _ => (js::stringify(a) != js::stringify(b)).then(|| format!("{path}\n  ts   {}\n  rust {}", js::stringify(a), js::stringify(b))),
    }
}

fn main() {
    let file = std::env::args().nth(1).expect("FILE");
    let mut lines = std::io::BufReader::new(std::fs::File::open(file).unwrap()).lines()
        // JavaScript writes half of an emoji that a limit cut in two, Rust a replacement character (PORTING.md, differences kept).
        .map(|l| js::parse(&l.unwrap().replace("\\ud83d", "\u{fffd}").replace("\\ude00", "\u{fffd}")).unwrap());
    let mut policy = Policy(lines.next().unwrap()["policy"].take());
    let content = Content { policy: Arc::new(policy.clone()), governance: Default::default(), repo: None, repo_root: "/none".into() };
    let app = Arc::new(App::new(Box::new(H), Box::new(H), Box::new(DiskLoader), ApiConfig::default(), ApiSecrets { internal_hmac_key: "k".into(), address_hash_key: "k".into(), bot_request_key: "k".into() }, Flags::default(), content));
    let shared = open_db(None).unwrap();
    let ctx = app.ctx(Db::hold(&shared));
    let mut tally: BTreeMap<String, (u32, u32)> = BTreeMap::new();
    for (n, c) in lines.enumerate() {
        let repo: RepoContent = serde_json::from_value(c["repo"].clone()).unwrap();
        policy.0["strata"]["synthesis"]["target_records_per_digest"] = c["perDigest"].clone();
        let outcomes: Option<Vec<FindingOutcome>> = c.get("outcomes").map(|o| serde_json::from_value(o.clone()).unwrap());
        let statuses: Option<&Object> = c.get("nodeStatuses").and_then(Value::as_object);
        let live: Option<HashMap<String, String>> = c.get("live").map(|l| serde_json::from_value::<Vec<(String, String)>>(l.clone()).unwrap().into_iter().collect());
        let a = build_knowledge_atlas(&repo, BuildAtlasOptions {
            policy: Some(Arc::new(policy.clone())), outcomes: outcomes.as_deref(), node_statuses: statuses, live_task_states: live.as_ref(), compute_all_shas: c["computeAllShas"] == true, ..Default::default()
        }).unwrap();
        let list = |k: &str| c[k].as_array().unwrap().iter();
        let strings = |v: &Value| -> Vec<String> { serde_json::from_value(v.clone()).unwrap() };
        let leases: Vec<Value> = list("leases").map(|l| {
            let (targets, pins) = (strings(&l["targets"]), strings(&l["pins"]));
            build_lease_knowledge_context(&ctx, &a, &LeaseKnowledgeInput { task_id: l["taskId"].as_str().unwrap(), targets: &targets, pins: &pins, subject: l["subject"].as_str(), site_origin: "https://x" }, "b0unda4z").unwrap()
        }).collect();
        let webs: Vec<Value> = list("webs").map(|o| finding_web(&ctx, &a, o)).collect();
        let trees: Vec<Value> = list("trees").map(|t| tree(&a, t["id"].as_str().unwrap(), t["depth"].as_i64().unwrap())).collect();
        let got = json!({
            "strata": a.strata, "records": a.records.iter().map(|(id, r)| json!([id, record(r)])).collect::<Vec<_>>(), "curated": a.curated_node_ids, "neighbors": a.curated_neighbors.iter().collect::<Vec<_>>(),
            "topics": a.topics.iter().collect::<Vec<_>>(), "by_target": a.topics_by_target.iter().collect::<Vec<_>>(), "fresh": a.web_freshness.iter().collect::<Vec<_>>(),
            "out": a.edges_out.iter().collect::<Vec<_>>(), "in": a.edges_in.iter().collect::<Vec<_>>(), "shards": plan_digest_shards(&a).unwrap(), "leases": leases, "webs": webs, "trees": trees,
        });
        for (k, want) in c["expect"].as_object().unwrap() {
            let e = tally.entry(k.clone()).or_default();
            e.0 += 1;
            if let Some(d) = differ(k, want, &js::parse(&js::stringify(&got[k])).unwrap()) {
                e.1 += 1;
                if e.1 <= 2 { println!("case {n}: {}", d.chars().take(1500).collect::<String>()); }
            }
        }
    }
    println!("part: cases, different\n{tally:#?}");
    std::process::exit(i32::from(tally.values().any(|t| t.1 > 0)));
}

fn finding_web(ctx: &Ctx, a: &KnowledgeAtlas, o: &Value) -> Value {
    let (s, n) = (|k: &str| o.get(k).and_then(Value::as_str), |k: &str| o.get(k).and_then(Value::as_i64));
    let opts = FindingWebOptions {
        target: s("target"), topic: s("topic"), sublayer: s("sublayer"), stratum: s("stratum"), depth: n("depth"), min_severity: s("min_severity"), include_in_review: o.get("include_in_review") == Some(&true.into()),
        max_findings: n("max_findings"), max_invariants: n("max_invariants"), max_open_questions: n("max_open_questions"), site_origin: "https://x",
    };
    build_finding_web(ctx, a, opts, "b0unda4z").unwrap_or_else(|e| json!({ "error": e }))
}

fn tree(a: &KnowledgeAtlas, id: &str, depth: i64) -> Value {
    fn node(n: &LineageTreeNode) -> Value {
        let r = n.record;
        json!({ "id": r.id, "kind": r.kind, "stratum": r.stratum, "state": r.state, "severity": r.severity, "title": r.title, "relation_from_parent": n.relation_from_parent, "children": n.children.iter().map(node).collect::<Vec<_>>() })
    }
    let all = |l: &[LineageTreeNode]| l.iter().map(node).collect::<Vec<_>>();
    lineage_tree(a, id, depth).map_or(Value::Null, |t| json!({ "root": t.root.id, "ancestors": all(&t.ancestors), "descendants": all(&t.descendants), "matching_topics": t.matching_topics }))
}
