//! A corpus that is patched after a designation says what a new one says, and a postponed atlas is made again once it is due.
mod common;
use common::Env;
use serde_json::json;
use shrincs_api::{
    checker::{loader::load_repo, model::RecordFile},
    db::Db,
    mcp::corpus::{Corpus, corpus},
};
use std::sync::{Arc, atomic::Ordering};

const FINDING: &str = "FND-000001";

/// The fixture with enough tasks that the atlas is not made for every designation.
fn large() -> Env {
    let env = Env::new();
    let mut repo = load_repo(&common::fixture()).unwrap();
    let template = (*repo.tasks[0]).clone();
    for i in 0..600 {
        let mut data = template.data.clone();
        data["id"] = json!(format!("TASK-{:06}", 50_000 + i));
        repo.tasks.push(Arc::new(RecordFile { path: format!("tasks/TASK-{:06}.md", 50_000 + i), data, body: template.body.clone() }));
    }
    env.app.content.write().repo = Some(Arc::new(repo));
    env
}

fn designate(env: &Env, verdict: &str, severity: Option<&str>) {
    let db = Db::hold(&env.db);
    db.run("DELETE FROM designations WHERE object = ?", [FINDING]).unwrap();
    db.run(
        "INSERT INTO designations (object, kind, job, content_hash, verdict, severity, confidence, citations, reasoning, model, cost_micros, effect, at)
         VALUES (?, 'finding', 'J', 'h', ?, ?, 0.95, '[]', 'r', 'm', 10, 'decides', '2026-12-16T00:00:00.000Z')",
        rusqlite::params![FINDING, verdict, severity],
    ).unwrap();
}

fn now(env: &Env) -> Arc<Corpus> {
    corpus(&env.app.ctx(Db::hold(&env.db))).unwrap()
}

fn state(c: &Corpus) -> (String, String) {
    (c.get(FINDING).unwrap().state.unwrap().to_owned(), c.atlas.records.get(FINDING).unwrap().state.clone())
}

#[test]
fn a_patched_corpus_equals_a_new_one_and_a_postponed_atlas_follows() {
    let env = large();
    let first = now(&env);
    let before = state(&first).1;

    designate(&env, "valid", Some("low"));
    let patched = now(&env);
    assert_eq!(state(&patched), ("accepted".to_owned(), before), "the entry changes at once, and the atlas is postponed");
    assert_eq!(patched.atlas_ptr(), first.atlas_ptr());

    // No other designation comes. The atlas still has to follow.
    env.clock.fetch_add(31_000, Ordering::Relaxed);
    let later = now(&env);
    assert_eq!(state(&later), ("accepted".to_owned(), "accepted".to_owned()));
    assert!(Arc::ptr_eq(&later, &now(&env)), "made once");

    // Rejected after that: the derived null result appears, as in a corpus made from nothing.
    designate(&env, "invalid", None);
    env.clock.fetch_add(31_000, Ordering::Relaxed);
    let (c, fresh_env) = (now(&env), large());
    designate(&fresh_env, "invalid", None);
    let fresh = now(&fresh_env);
    let derived = format!("GRV-auto-{FINDING}");
    assert!(c.has(&derived) && fresh.has(&derived));
    let facts = |c: &Corpus| c.atlas.records.iter().map(|(id, r)| (id.clone(), r.state.clone(), c.get(id).and_then(|e| e.state.map(str::to_owned)))).collect::<Vec<_>>();
    assert_eq!(facts(&c), facts(&fresh));
}
