//! Rules that no change may break by accident: who may do what, what a caller is limited to, and that points can be made again from
//! the content and the audit log. `tests/replay` has many more cases, but its answers can be written anew; these say why.
mod common;
use common::{Env, Temp, api::{Api, MIN, Signed, Who, answer, claim, profile}, checkout, copy};
use serde_json::{Value, json};
use shrincs_api::{audit::all_audit, db::{Db, open_db}, http_boundary::Reply, js, snapshot::rebuild_from_audit, tasks::{derive_ctx, import_repo}};
use std::path::Path;

const HOUR: i64 = 60 * MIN;
/// The fixture's governance names them.
const MAINTAINER: i64 = 1;
const BADGE: i64 = 2;

// ---- sessions ------------------------------------------------------------------------------------------------------------------------

#[test]
fn a_session_ends_by_itself_and_when_it_is_revoked() {
    let api = Api::new();
    let me = api.sign_in(9_500_001);
    let (status, body) = api.get(&me, "/api/v1/me");
    assert_eq!((status, &body["id"]), (200, &json!(9_500_001)));
    for who in [Who::Nobody, Who::Token("shr_at_made-up".into()), Who::Token(String::new())] {
        assert_eq!(api.get(&who, "/api/v1/me").0, 401);
    }
    // The second session revokes the first.
    let other = api.sign_in(9_500_001);
    let (_, list) = api.get(&other, "/api/v1/auth/sessions");
    let first = list["sessions"].as_array().unwrap().iter().find(|s| s["current"] != true).expect("two sessions")["session_id"].as_str().unwrap().to_owned();
    // Not somebody else's.
    let stranger = api.sign_in(9_500_002);
    assert_ne!(api.ask(&stranger, "DELETE", &format!("/api/v1/auth/sessions/{first}"), json!({})).0, 200);
    assert_eq!(api.get(&me, "/api/v1/me").0, 200);
    assert_eq!(api.ask(&other, "DELETE", &format!("/api/v1/auth/sessions/{first}"), json!({})).0, 200);
    assert_eq!(api.get(&me, "/api/v1/me").0, 401);
    api.pass(24 * HOUR - 1);
    assert_eq!(api.get(&other, "/api/v1/me").0, 200);
    api.pass(1);
    assert_eq!(api.get(&other, "/api/v1/me").0, 401);
}

/// Who shows a refresh token that was used before may have stolen it: the whole session ends.
#[test]
fn a_refresh_token_works_once() {
    let api = Api::new();
    let first = api.device(9_500_001);
    let refresh = |token: &Value| api.ask(&Who::Nobody, "POST", "/api/v1/auth/refresh", json!({ "refresh_token": token }));
    let (status, second) = refresh(&first["refresh_token"]);
    assert_eq!(status, 200);
    let now = Who::Token(second["access_token"].as_str().unwrap().into());
    assert_eq!(api.get(&now, "/api/v1/me").0, 200);
    api.pass(HOUR);
    assert_eq!(refresh(&first["refresh_token"]).0, 401);
    assert_eq!(api.get(&now, "/api/v1/me").0, 401);
    assert_eq!(refresh(&second["refresh_token"]).0, 401);
}

#[test]
fn no_token_is_stored() {
    let api = Api::new();
    let s = api.device(9_500_001);
    let mut all = String::new();
    for t in ["sessions", "audit", "meta", "device_flows", "idempotency"] {
        all += &js::stringify(&api.env.rows(&format!("SELECT * FROM {t}")).into());
    }
    for k in ["access_token", "refresh_token"] {
        assert!(!all.contains(s[k].as_str().unwrap()), "{k} is in the database");
    }
}

/// A page of somebody else can make a browser send the cookie. It cannot read the CSRF token, nor say that it is another page.
#[test]
fn a_cookie_alone_changes_nothing() {
    let api = Api::new();
    let browser = api.browser(9_500_001);
    let Who::Browser { cookie, csrf } = browser.clone() else { unreachable!() };
    assert_eq!(api.get(&browser, "/api/v1/me").0, 200);
    let csrf = csrf.unwrap();
    for origin in [None, Some("null"), Some("https://shrincs.review.example"), Some("http://shrincs.review")] {
        let mut headers = vec![("x-forwarded-for", "10.6.0.1"), ("cookie", cookie.as_str()), ("x-csrf-token", csrf.as_str()), ("idempotency-key", "key-of-a-page"), ("content-type", "application/json")];
        headers.extend(origin.map(|o| ("origin", o)));
        let (status, body) = answer(&api.send("PUT", "/api/v1/me/profile", &headers, &profile().to_string()));
        assert_eq!((status, &body["reason"]), (401, &json!("origin-mismatch")), "{origin:?}");
    }
    for wrong in [None, Some(String::new()), Some("x".repeat(csrf.len()))] {
        let (status, body) = api.ask(&Who::Browser { cookie: cookie.clone(), csrf: wrong }, "PUT", "/api/v1/me/profile", profile());
        assert_eq!((status, &body["reason"]), (401, &json!("csrf-token-invalid")));
    }
    assert_eq!(api.ask(&browser, "PUT", "/api/v1/me/profile", profile()).0, 200);
}

/// The state ties the answer of GitHub to the browser that asked.
#[test]
fn a_web_sign_in_of_somebody_else_is_refused() {
    let api = Api::new();
    *api.next.0.lock().unwrap() = 9_500_001;
    let login = api.send("GET", "/auth/github/login", &[("x-forwarded-for", "10.2.0.1")], "");
    let state = login.headers.iter().find(|h| h.0 == "set-cookie").unwrap().1.split(['=', ';']).nth(1).unwrap().to_owned();
    let path = format!("/auth/github/callback?code=c&state={state}");
    for cookie in [None, Some("__Host-shrincs_oauth=other")] {
        let mut headers = vec![("x-forwarded-for", "10.2.0.2")];
        headers.extend(cookie.map(|c| ("cookie", c)));
        assert_eq!(api.send("GET", &path, &headers, "").status, 401);
    }
    // Later than 10 minutes, also for the right browser.
    api.pass(10 * MIN + 1);
    assert_eq!(api.send("GET", &path, &[("x-forwarded-for", "10.2.0.2"), ("cookie", &format!("__Host-shrincs_oauth={state}"))], "").status, 401);
    assert_eq!(api.count("SELECT COUNT(*) FROM sessions"), 0);
}

// ---- rights --------------------------------------------------------------------------------------------------------------------------

#[test]
fn only_a_maintainer_who_signed_in_just_now_administers() {
    let api = Api::new();
    let contributor = api.browser(9_500_001);
    let maintainer = api.browser(MAINTAINER);
    let command = || json!({ "action": "pause", "target": "global", "reason": "a test" });
    let routes = ["/api/v1/admin/control", "/api/v1/admin/leases/LSE-000001/revoke", "/api/v1/admin/leases/LSE-000001/reassign", "/api/v1/admin/questions/review", "/api/v1/admin/prs/1/approve-runner"];
    for route in routes {
        assert_eq!(api.ask(&Who::Nobody, "POST", route, command()).0, 401, "{route}");
        assert_eq!(api.ask(&contributor, "POST", route, command()).0, 403, "{route}");
    }
    assert_eq!(api.get(&contributor, "/api/v1/admin/controls").0, 403);
    assert_eq!(api.count("SELECT COUNT(*) FROM controls"), 0);
    // After 15 minutes the maintainer has to sign in again.
    api.pass(15 * MIN + 1);
    for route in routes {
        assert!([401, 403].contains(&api.ask(&maintainer, "POST", route, command()).0), "{route}");
    }
    assert_eq!(api.count("SELECT COUNT(*) FROM controls"), 0);
    let again = api.browser(MAINTAINER);
    let (status, body) = api.ask(&again, "POST", "/api/v1/admin/control", command());
    assert_eq!(status, 200, "{body}");
    assert_eq!(api.count("SELECT COUNT(*) FROM controls WHERE scope = 'pause:global'"), 1);
}

#[test]
fn a_lease_belongs_to_its_holder() {
    let api = Api::new();
    let (holder, other) = (api.sign_in(9_500_001), api.sign_in(9_500_002));
    for who in [&holder, &other] {
        assert_eq!(api.ask(who, "PUT", "/api/v1/me/profile", profile()).0, 200);
    }
    let (status, body) = api.ask(&holder, "POST", "/api/v1/leases/claim", claim("TASK-000002"));
    assert_eq!(status, 200, "{body}");
    let id = body["lease"]["id"].as_str().unwrap().to_owned();
    let calls = [("heartbeat", json!({})), ("extend", json!({})), ("release", json!({ "reason": "other" })), ("notes", json!({ "type": "progress", "text": "x" })), ("submissions", json!({ "pr": 7, "claim": "c" }))];
    for (what, body) in calls {
        let status = api.ask(&other, "POST", &format!("/api/v1/leases/{id}/{what}"), body.clone()).0;
        assert!([403, 404].contains(&status), "{what}: {status}");
        assert_eq!(api.ask(&Who::Nobody, "POST", &format!("/api/v1/leases/{id}/{what}"), body).0, 401);
    }
    assert_eq!(api.count("SELECT COUNT(*) FROM leases WHERE state = 'active'"), 1);
    assert_eq!(api.count("SELECT COUNT(*) FROM submissions") + api.count("SELECT COUNT(*) FROM notes"), 0);
}

/// The front matter of a review says who confirmed it, and anybody can write that.
#[test]
fn a_human_confirmation_is_one_made_in_the_browser() {
    let env = Env::new();
    let confirmed = |person| {
        let ctx = env.app.ctx(Db::hold(&env.db));
        derive_ctx(&ctx, ctx.repo.as_ref()).unwrap().human_confirmed.unwrap()("REV-000900", person).unwrap()
    };
    assert!(!confirmed(BADGE));
    Db::hold(&env.db).run("INSERT INTO human_confirmations (review, person, at) VALUES ('REV-000900', 2, '2026-12-10T00:00:00.000Z')", []).unwrap();
    assert!(confirmed(BADGE));
    assert!(!confirmed(3));
}

// ---- signed commands -----------------------------------------------------------------------------------------------------------------

#[test]
fn internal_commands_need_a_fresh_signature_over_all_of_them() {
    let api = Api::new();
    let body = r#"{"type":"pr.opened","pr":41,"author":9500001}"#;
    let good = || Signed { key: "hmac", delivery: "d-1", seconds: 0, path: "/internal/events", body, signed_path: None, signed_body: None };
    let wrong = [
        ("another key", Signed { key: "other", ..good() }),
        ("too old", Signed { seconds: -301, ..good() }),
        ("from the future", Signed { seconds: 301, ..good() }),
        ("another body", Signed { signed_body: Some("{}"), ..good() }),
        ("another path", Signed { signed_path: Some("/internal/quotas/consume"), ..good() }),
    ];
    for (why, s) in &wrong {
        assert_eq!(api.signed(s).0, 401, "{why}");
    }
    let no_headers = api.send("POST", "/internal/events", &[("x-forwarded-for", "10.3.0.1")], body);
    assert_eq!(no_headers.status, 401);
    assert_eq!(api.count("SELECT COUNT(*) FROM prs"), 0);
    assert_eq!(api.signed(&good()).0, 200);
    assert_eq!(api.count("SELECT COUNT(*) FROM prs WHERE pr = 41"), 1);
    // The same delivery does its work once.
    let audit = api.count("SELECT COUNT(*) FROM audit");
    let (status, _) = api.signed(&good());
    assert!(status < 500);
    assert_eq!(api.count("SELECT COUNT(*) FROM audit"), audit);
    // A session is no signature, a maintainer's neither.
    let maintainer = api.browser(MAINTAINER);
    for path in ["/internal/people", "/internal/designations", "/internal/ids/held", "/internal/leases/reassignable", "/internal/orchestrator/research"] {
        assert_eq!(api.get(&maintainer, path).0, 401, "{path}");
    }
}

// ---- limits --------------------------------------------------------------------------------------------------------------------------

#[test]
fn public_reads_are_limited_per_address() {
    let api = Api::new();
    let read = |address: &str| api.send("GET", "/api/v1/queue", &[("x-forwarded-for", address)], "");
    let burst = api.env.app.content.read().policy.rate("public_burst", 30.0) as usize;
    for i in 0..burst {
        assert_eq!(read("203.0.113.7").status, 200, "{i}");
    }
    let refused = read("203.0.113.7");
    assert_eq!(refused.status, 429);
    assert!(refused.headers.iter().any(|h| h.0 == "retry-after"));
    // Only the last address counts: the CDN appends it, the rest is the caller's word.
    assert_eq!(read("198.51.100.1, 203.0.113.7").status, 429);
    assert_eq!(read("203.0.113.7, 198.51.100.1").status, 200);
    // One host has a whole /64.
    for i in 0..burst {
        assert_eq!(read(&format!("2001:db8::{i:x}")).status, 200);
    }
    assert_eq!(read("2001:db8::ffff").status, 429);
    assert_eq!(read("2001:db8:0:1::1").status, 200);
    api.pass(MIN);
    assert_eq!(read("203.0.113.7").status, 200);
}

#[test]
fn a_command_sent_twice_is_done_once() {
    let api = Api::new();
    let Who::Token(token) = api.sign_in(9_500_001) else { unreachable!() };
    assert_eq!(api.ask(&Who::Token(token.clone()), "PUT", "/api/v1/me/profile", profile()).0, 200);
    let send = |key: Option<&str>, body: Value| {
        let bearer = format!("Bearer {token}");
        let mut headers = vec![("x-forwarded-for", "10.4.0.1"), ("authorization", bearer.as_str()), ("content-type", "application/json")];
        headers.extend(key.map(|k| ("idempotency-key", k)));
        answer(&api.send("POST", "/api/v1/leases/claim", &headers, &body.to_string()))
    };
    let (status, first) = send(Some("a-key-0001"), claim("TASK-000002"));
    assert_eq!(status, 200, "{first}");
    let (status, second) = send(Some("a-key-0001"), claim("TASK-000002"));
    assert_eq!((status, &second["lease"]["id"]), (200, &first["lease"]["id"]));
    assert!(send(Some("a-key-0001"), claim("TASK-000003")).0 >= 400);
    assert_eq!(send(None, claim("TASK-000003")).0, 400);
    assert_eq!(api.count("SELECT COUNT(*) FROM leases"), 1);
}

/// CloudFront keeps these answers and gives them to everybody.
#[test]
fn what_the_edge_keeps_is_the_same_for_everybody() {
    let header = |r: &Reply, name: &str| r.headers.iter().find(|h| h.0 == name).map(|h| h.1.clone());
    for path in ["/api/v1/snapshot", "/api/v1/status", "/api/v1/queue", "/api/v1/board", "/api/v1/designations", "/api/v1/guardrails"] {
        let api = Api::new();
        let Who::Token(token) = api.sign_in(9_500_001) else { unreachable!() };
        let Who::Browser { cookie, .. } = api.browser(MAINTAINER) else { unreachable!() };
        // After the 15 s of the cache each time, so that nobody gets the answer made for another.
        let ask = |extra: &[(&str, &str)]| {
            api.pass(16_000);
            let r = api.send("GET", path, &[&[("x-forwarded-for", "10.5.0.1")], extra].concat(), "");
            assert!(r.status == 200 && header(&r, "set-cookie").is_none(), "{path}");
            assert!(header(&r, "cache-control").is_some_and(|c| c.starts_with("public, max-age=")), "{path}");
            // The time of the answer and the boundaries are new each time.
            let body = js::from_utf8(&r.body).into_owned();
            js::regex(r"[0-9a-f]{32}|\d{4}-\d\d-\d\dT[\d:.]+Z", "").unwrap().replace_all(&body, "X")
        };
        let anonymous = ask(&[]);
        assert_eq!(ask(&[("authorization", &format!("Bearer {token}"))]), anonymous, "{path}");
        assert_eq!(ask(&[("cookie", &cookie)]), anonymous, "{path}");
    }
    let api = Api::new();
    let Who::Token(t) = api.sign_in(9_500_001) else { unreachable!() };
    for path in ["/api/v1/me", "/api/v1/me/ledger", "/api/v1/me/attention", "/api/v1/auth/sessions"] {
        let r = api.send("GET", path, &[("x-forwarded-for", "10.5.0.2"), ("authorization", &format!("Bearer {t}"))], "");
        assert_eq!((r.status, header(&r, "cache-control").as_deref()), (200, Some("no-store")), "{path}");
    }
}

// ---- points --------------------------------------------------------------------------------------------------------------------------

/// The content of checker's fixture with a second review that accepts CON-one-time-signature.
fn settled_content(dir: &Path) {
    copy(&checkout().join("tests/fixtures/content"), dir);
    std::fs::write(dir.join("reviews/REV-000101.md"), "---\nid: REV-000101\ntype: review\ntitle: Object review of CON-one-time-signature\nsummary: Second fixture object review.\nauthors:\n  - 9000005\n\
        agent:\n  tool: fixture-agent-cli\n  model: fixture-model-b\n  autonomy: supervised\n  operator_reviewed: true\n  protocol_version: 0.1.0\ncreated: 2026-12-03\nupdated: 2026-12-03\nlicense: MIT\n\
        links:\n  - type: reviews\n    target: CON-one-time-signature\nsubject: CON-one-time-signature\nsubject_blob_sha: a3dbc4b644a9a2c51e74509ded5c46ccf31d84c6\nreview_round: 1\nlease: LSE-000201\n\
        verdict: valid\nreproduction: not-applicable\nreviewer_confidence: 0.9\n---\nAgrees with the first review.\n").unwrap();
}

#[test]
fn the_ledger_can_be_made_again() {
    let tmp = Temp::new();
    let root = tmp.join("content");
    settled_content(&root);
    let env = Api::on(&root).env;
    let ledger = |db| js::stringify(&Db::hold(db).all::<Value>("SELECT * FROM ledger ORDER BY seq", []).unwrap().into());
    let before = ledger(&env.db);
    assert!(before.contains("graph-accepted") && before.contains("CON-one-time-signature") && before.contains("finding-accepted"), "{before}");
    let again = |db, id: &str| { let ctx = env.app.ctx(Db::hold(db)); import_repo(&ctx, id, "system:import", ctx.repo.clone(), true).unwrap(); };
    // Another import of the same content posts nothing.
    again(&env.db, "again");
    assert_eq!(ledger(&env.db), before);
    // A new database, from the audit log and the content.
    let fresh = open_db(None).unwrap();
    rebuild_from_audit(&env.app.ctx(Db::hold(&fresh)), &all_audit(&Db::hold(&env.db)).unwrap()).unwrap();
    assert_eq!(ledger(&fresh), before);
    again(&fresh, "after-rebuild");
    assert_eq!(ledger(&fresh), before);
    // And without any audit log: the same entries.
    let shape = |db| Db::hold(db).all::<Value>("SELECT seq, person, centipoints, event, subject, reverses FROM ledger ORDER BY seq", []).unwrap();
    assert_eq!(shape(&Api::on(&root).env.db), shape(&env.db));
}

/// GOVERNANCE.md: a throughput profile is about limits only.
#[test]
fn a_throughput_profile_changes_no_points() {
    let tmp = Temp::new();
    let (plain, fast) = (tmp.join("plain"), tmp.join("fast"));
    settled_content(&plain);
    copy(&plain, &fast);
    let ledger = |root: &Path| js::stringify(&Db::hold(&Api::on(root).env.db).all::<Value>("SELECT person, centipoints, event, subject FROM ledger ORDER BY seq", []).unwrap().into());
    let without = ledger(&plain);
    let people = Db::hold(&Api::on(&plain).env.db).all::<i64>("SELECT DISTINCT person FROM ledger", []).unwrap();
    assert!(people.len() > 2);
    let grants: String = people.iter().map(|id| format!("  - {{ id: {id}, login: p{id}, profile: unrestricted, granted_by: maint, granted_at: \"2026-12-01\", expires: \"2027-06-01\", reason: a test }}\n")).collect();
    std::fs::create_dir_all(fast.join("governance")).unwrap();
    std::fs::write(fast.join("governance/throughput.yaml"), format!("throughput:\n{grants}")).unwrap();
    let api = Api::on(&fast);
    assert_eq!(api.env.app.content.read().governance.throughput.as_ref().map(Vec::len), Some(people.len()));
    assert_eq!(ledger(&fast), without);
}

/// Entries are added, never changed: a correction is an entry of its own.
#[test]
fn the_ledger_and_the_audit_log_only_grow() {
    let tmp = Temp::new();
    let root = tmp.join("content");
    settled_content(&root);
    let env = Api::on(&root).env;
    let db = Db::hold(&env.db);
    for sql in ["UPDATE ledger SET centipoints = 1", "DELETE FROM ledger", "UPDATE audit SET actor = 'x'", "DELETE FROM audit"] {
        assert!(db.run(sql, []).is_err(), "{sql}");
    }
}
