//! What the Lambdas and the scripts ask this API, and what it answers: `tests/fixtures/task-api.json`. Their tests use the same file in
//! place of the API (`infra/lambdas/test/recorded-task-api.ts`), so both sides see when one of them changes.
//!
//!     UPDATE=1 cargo test --test contract      writes the answers of now
mod common;
use common::{api::{Api, Who, claim, profile}, checkout, fixture};
use serde_json::Value;
use shrincs_api::{db::Db, js};
use std::sync::atomic::Ordering;

/// 2026-12-10T12:00:00Z, the time of the tests on the other side.
const NOW: i64 = 1_796_904_000_000;

/// The rows that a story begins with.
fn begin(api: &Api, story: &str) {
    let person = |id: i64| {
        let who = api.sign_in(id);
        assert_eq!(api.ask(&who, "PUT", "/api/v1/me/profile", profile()).0, 200);
        who
    };
    let lease = |who: &Who| { let (status, body) = api.ask(who, "POST", "/api/v1/leases/claim", claim("unsolicited-finding")); assert_eq!(status, 200, "{body}"); body["lease"]["id"].as_str().unwrap().to_owned() };
    let opened = |pr: i64, author: i64, lease: Option<&str>| {
        let mut body = serde_json::json!({ "type": "pr.opened", "pr": pr, "author": author });
        if let Some(l) = lease { body["lease"] = l.into() }
        assert_eq!(api.signed_request("POST", "/internal/events", "before", &body.to_string()).0, 200);
    };
    let run = |sql: &str| { Db::hold(&api.env.db).run(sql, []).unwrap(); };
    match story {
        "approvers" => {
            (1001..=1005).for_each(|id| drop(person(id)));
            opened(30, 1001, None);
            run("UPDATE people SET tier = 'T3' WHERE id IN (1002, 1003, 1004, 1005)");
        }
        "approvers-without-subject" => { person(1101); person(1102); }
        "lease-holder" => {
            let l = lease(&person(1201));
            person(1202);
            opened(32, 1202, Some(&l));
            // The branch name alone does not tie someone else's lease to the pull request; a submission does.
            run(&format!("INSERT INTO submissions (lease, pr, pr_url, claim_hash, receipt_time, at, closing) VALUES ('{l}', 32, 'u', 'h', '2026-12-10T12:00:00.000Z', '2026-12-10T12:00:00.000Z', 0)"));
        }
        "branch-names-a-lease" => { let l = lease(&person(1301)); person(1302); opened(33, 1302, Some(&l)); }
        "finding" | "foreign-finding" | "failing-finding" => drop(lease(&person(4242))),
        "involvement" => { let l = lease(&person(901)); api.sign_in(902); opened(5, 901, Some(&l)); }
        "reassignable" => for id in 910..913 {
            let who = person(id);
            let l = lease(&who);
            assert_eq!(api.ask(&who, "POST", &format!("/api/v1/leases/{l}/release"), serde_json::json!({ "reason": "other" })).0, 200);
        },
        "attestation" | "snapshot" => {}
        other => panic!("what does the story {other} begin with?"),
    }
}

#[test]
fn the_other_side_gets_what_its_tests_expect() {
    let file = checkout().join("tests/fixtures/task-api.json");
    let text = std::fs::read_to_string(&file).unwrap();
    let mut recorded = js::parse(&text).unwrap();
    for (story, steps) in recorded["stories"].as_object_mut().unwrap() {
        let api = Api::at(&fixture(), NOW);
        begin(&api, story);
        for (i, step) in steps.as_array_mut().unwrap().iter_mut().enumerate() {
            let (method, path) = (step["method"].as_str().unwrap().to_owned(), step["path"].as_str().unwrap().to_owned());
            let body = step.get("body").map(js::stringify).unwrap_or_default();
            let (status, answer) = if path.starts_with("/internal/") { api.signed_request(&method, &path, &format!("d-{i}"), &body) } else { api.ask(&Who::Nobody, &method, &path, Value::Null) };
            step["status"] = status.into();
            step["answer"] = same_each_time(answer);
        }
    }
    let now = js::stringify_indented(&recorded, 1) + "\n";
    if std::env::var_os("UPDATE").is_some() {
        std::fs::write(&file, now).unwrap();
        return;
    }
    let first = now.lines().zip(text.lines()).position(|(a, b)| a != b);
    if let Some(i) = first {
        panic!("tests/fixtures/task-api.json, line {}:\n  API   {}\n  file  {}\nIf this is meant: UPDATE=1 cargo test --test contract, then `bun run test`", i + 1, now.lines().nth(i).unwrap(), text.lines().nth(i).unwrap());
    }
    assert_eq!(now.len(), text.len());
}

/// Without what is drawn anew each time, or comes from the machine.
fn same_each_time(answer: Value) -> Value {
    let text = js::stringify(&answer);
    let text = js::regex(r#""boundary":"[0-9a-f]{32}""#, "g").unwrap().replace_all(&text, r#""boundary":"0""#);
    js::parse(&js::regex(r"req_[A-Za-z0-9_-]{12}", "g").unwrap().replace_all(&text, "req_0")).unwrap()
}

#[test]
fn the_time_is_that_of_the_other_side() {
    assert_eq!(Api::at(&fixture(), NOW).env.clock.load(Ordering::SeqCst), js::parse_date("2026-12-10T12:00:00Z").unwrap());
}
