//! `shrincs-api ctl`, as `shrincs-admin` and the timers of the API host run it: on the database of a server, with api.env only.
mod common;
use common::{Temp, content_tree};
use serde_json::{Value, json};
use shrincs_api::{api_config::Env, ctl::{app, parse_control_args, run}, db::{Db, open_db}};
use std::{collections::HashSet, path::PathBuf};

struct Host {
    tmp: Temp,
    env: Env,
}
impl Host {
    fn new() -> Host {
        let tmp = Temp::new();
        content_tree(&tmp.join("release/content"), None);
        let text = |p: PathBuf| p.to_str().unwrap().to_owned();
        let env = Env::from([
            ("CONTENT_ROOT".into(), text(tmp.join("release/content"))), ("CONTENT_STATE_DIR".into(), text(tmp.join("state"))), ("DB_PATH".into(), text(tmp.join("api.sqlite"))),
            ("SITE_ORIGIN".into(), "https://shrincs.review".into()),
        ]);
        drop(open_db(Some(&tmp.join("api.sqlite"))).unwrap());
        Host { tmp, env }
    }
    fn with(mut self, name: &str, value: &str) -> Host {
        self.env.insert(name.into(), value.into());
        self
    }
    fn ctl(&self, args: &[&str]) -> Result<Value, String> {
        run(&args.iter().map(|a| (*a).to_owned()).collect::<Vec<_>>(), &self.env)
    }
    fn rows(&self, sql: &str) -> Vec<Value> {
        Db::hold(&open_db(Some(&self.tmp.join("api.sqlite"))).unwrap()).all::<Value>(sql, []).unwrap()
    }
    fn exec(&self, sql: &str) {
        Db::hold(&open_db(Some(&self.tmp.join("api.sqlite"))).unwrap()).batch(sql).unwrap();
    }
}

#[test]
fn arguments_become_the_http_body() {
    let parse = |args: &[&str]| parse_control_args(&args.iter().map(|a| (*a).to_owned()).collect::<Vec<_>>()).map(|(actor, body)| json!([actor, body]));
    assert_eq!(parse(&["pause", "--reason", "rescoping", "scope=kind:area-review"]).unwrap(), json!(["operator:ssm", { "action": "pause", "reason": "rescoping", "scope": "kind:area-review" }]));
    assert_eq!(parse(&["cap", "--reason", "load", "scope=tier:T1", "leases=1", "--operator", "oncall"]).unwrap(), json!(["operator:oncall", { "action": "cap", "reason": "load", "scope": "tier:T1", "leases": 1 }]));
    assert_eq!(parse(&["--body", r#"{"action":"flag-cluster","members":[1,2]}"#, "--reason", "same ip"]).unwrap()[1], json!({ "action": "flag-cluster", "members": [1, 2], "reason": "same ip" }));
    for (args, error) in [
        (&["pause", "extra"][..], "unexpected argument extra"), (&["pause", "--operator", "Bad Name"], "--operator: lower-case letters, digits and dashes"), (&["--body", "[1]"], "--body must be a JSON object"),
        (&["--nope"], "unknown flag --nope"), (&["pause", "--reason"], "--reason needs a value"), (&["pause", "Bad=1"], "bad key Bad"),
    ] {
        assert_eq!(parse(args).unwrap_err(), error);
    }
}

#[test]
fn controls_are_validated_and_audited() {
    let h = Host::new();
    assert_eq!(h.ctl(&["control", "mode", "--reason", "incident 7", "mode=degraded-no-leases"]).unwrap(), json!({ "action": "mode", "mode": "degraded-no-leases" }));
    let cleared = h.ctl(&["control", "clear-lease-penalty", "--reason", "issue 38501", "person=261454507"]).unwrap();
    assert_eq!((&cleared["person"], &cleared["cleared_cooldown"]), (&json!(261_454_507), &json!(false)));
    assert_eq!(h.ctl(&["control", "clear-lease-penalty", "--reason", "bad id", "person=0"]).unwrap_err(), "invalid-input: person");
    assert!(h.ctl(&["control", "pause", "--reason", "x y", "scope=everything"]).unwrap_err().starts_with("invalid-input: scope"));
    assert!(h.ctl(&["control", "pause", "scope=global"]).is_err());
    h.ctl(&["control", "pause", "--reason", "emergency pause", "scope=global", "--operator", "oncall"]).unwrap();
    let listing = h.ctl(&["controls"]).unwrap();
    let scopes: Vec<_> = listing["controls"].as_array().unwrap().iter().map(|c| (c["scope"].as_str().unwrap(), c["by"].as_str().unwrap())).collect();
    assert_eq!(scopes, [("mode", "operator:ssm"), ("pause:global", "operator:oncall"), ("penalty-reset:261454507", "operator:ssm")]);
    let audit: Vec<_> = listing["operator_audit"].as_array().unwrap().iter().map(|r| (r["actor"].as_str().unwrap(), r["op"].as_str().unwrap(), r["data"]["outcome"].as_str().unwrap())).collect();
    assert_eq!(audit, [
        ("operator:ssm", "operator.control.mode", "ok"), ("operator:ssm", "operator.control.clear-lease-penalty", "ok"), ("operator:ssm", "operator.control.clear-lease-penalty", "refused"),
        ("operator:ssm", "operator.control.pause", "refused"), ("operator:ssm", "operator.control.pause", "refused"), ("operator:oncall", "operator.control.pause", "ok"),
    ]);
    // The public entry names the operator too. Each call has an ID of its own.
    assert_eq!(h.rows("SELECT actor, reason FROM audit WHERE op = 'control.pause'"), [json!({ "actor": "operator:oncall", "reason": "emergency pause" })]);
    let ids: HashSet<String> = h.rows("SELECT request_id FROM operator_audit").iter().map(|r| r["request_id"].as_str().unwrap().to_owned()).collect();
    assert!(ids.len() == 6 && ids.iter().all(|id| id.len() == 39 && id.starts_with("op-") && id.as_bytes()[17] == b'4'), "{ids:?}");
}

#[test]
fn automatic_review_commands() {
    let h = Host::new().with("AUTO_REVIEW_FUNCTION_NAME", "fn").with("AUTO_REVIEW_MODELS", "a,b");
    let status = h.ctl(&["auto-review", "status"]).unwrap();
    assert_eq!((&status["enabled"], &status["model"], &status["function_name"]), (&json!(true), &json!("a,b"), &json!("fn")));
    assert_eq!(h.ctl(&["auto-review", "backfill", "--dry-run"]).unwrap()["dry_run"], true);
    for (args, error) in [
        (&["auto-review"][..], "usage: auto-review status"), (&["auto-review", "nope"], "usage: auto-review status"), (&["auto-review", "confirm"], "auto-review confirm <ID> --reason <text>"),
        (&["auto-review", "confirm", "FND-000001"], "--reason is required"), (&["auto-review", "clear", "FND-999999", "--reason", "x"], "invalid-input: not-found"), (&["auto-review", "retry", "--object"], "--object <ID>"),
        (&["auto-review", "backfill", "--kind", "x"], "--kind must be finding or object"), (&["auto-review", "status", "--operator", "-x"], "--operator must be"), (&["auto-review", "prover-verified", "FND-000001"], "--evidence is required"),
    ] {
        let got = h.ctl(args).unwrap_err();
        assert!(got.starts_with(error), "{args:?}: {got}");
    }
}

/// A command can settle the ledger. Without the gate it would count findings that the server still holds back.
#[test]
fn the_review_gate_is_the_one_of_the_server() {
    let gate = |h: Host| app(&h.env, false).unwrap().flags.read().auto_review_gate;
    let on = || Host::new().with("AUTO_REVIEW_FUNCTION_NAME", "fn");
    assert_eq!((gate(Host::new()), gate(on()), gate(on().with("AUTO_REVIEW", "0"))), (false, true, false));
}

/// The content that the server has synced, unless the release is newer or the sync is off.
#[test]
fn the_content_is_the_one_of_the_server() {
    let h = Host::new();
    let (sha, state) = ("a".repeat(40), h.tmp.join("state"));
    content_tree(&state.join(&sha), None);
    std::fs::write(h.tmp.join("release/release.json"), json!({ "git_commit": "b".repeat(40), "git_commit_date": "2026-12-01T00:00:00Z" }).to_string()).unwrap();
    std::fs::write(state.join("state.json"), json!({ "sha": sha, "date": "2026-12-02T00:00:00Z", "at": "2026-12-02T00:00:00Z" }).to_string()).unwrap();
    let root = |h: &Host| app(&h.env, false).unwrap().content.read().repo_root.to_string();
    assert!(root(&h).ends_with(&sha));
    assert!(root(&h.with("CONTENT_SYNC", "0")).ends_with("release/content"));
}

#[test]
fn the_export_names_every_file_it_writes() {
    let h = Host::new();
    let dir = h.tmp.join("out");
    let out = h.ctl(&["export", "--dir", dir.to_str().unwrap()]).unwrap();
    let manifest = serde_json::from_slice::<Value>(&std::fs::read(dir.join("api-manifest.json")).unwrap()).unwrap();
    let files = manifest["files"].as_array().unwrap();
    assert_eq!((&manifest["schema"], &out["files"]), (&json!("shrincs-api-manifest/1"), &json!(files.len())));
    assert!(files.iter().any(|f| f["kind"] == "status") && files.iter().all(|f| dir.join(f["path"].as_str().unwrap()).exists()));
}

/// Only the server migrates: a timer may run between the install of a release and the start of its server.
#[test]
fn never_creates_or_migrates_a_database() {
    let h = Host::new();
    h.exec("UPDATE schema_version SET version = version - 1");
    let commands = [&["controls"][..], &["control", "pause", "--reason", "x y", "scope=global"], &["auto-review", "status"], &["export", "--dir", "/nonexistent"]];
    // `exec` and `rows` open as the server does, and would migrate it.
    let version = || rusqlite::Connection::open(h.tmp.join("api.sqlite")).unwrap().query_row("SELECT version FROM schema_version", [], |r| r.get::<_, i64>(0)).unwrap();
    let before = version();
    for c in commands {
        assert!(h.ctl(c).unwrap_err().contains("the server of this release has to run first"), "{c:?}");
    }
    assert_eq!(version(), before);
    let missing = Host::new().with("DB_PATH", "/nonexistent/api.sqlite");
    assert!(missing.ctl(&["controls"]).is_err());
    let h = Host::new();
    std::fs::remove_file(h.tmp.join("api.sqlite")).unwrap();
    for c in commands {
        assert!(h.ctl(c).is_err());
    }
    assert!(!h.tmp.join("api.sqlite").exists());
}

/// After `shrincs-release back` this program runs on the database of a newer release, whose migrations only added (ADR 5100).
#[test]
fn works_on_the_database_of_a_newer_release() {
    let h = Host::new();
    h.exec("CREATE TABLE of_the_next_release (id TEXT PRIMARY KEY); UPDATE schema_version SET version = version + 1");
    assert_eq!(h.ctl(&["check"]).unwrap()["ok"], json!(true));
    assert!(h.ctl(&["controls"]).unwrap()["controls"].is_array());
    assert_eq!(h.ctl(&["control", "pause", "--reason", "incident 9", "scope=global"]).unwrap()["action"], json!("pause"));
    assert!(h.ctl(&["auto-review", "status"]).is_ok());
    let dir = h.tmp.join("export");
    assert!(h.ctl(&["export", "--dir", dir.to_str().unwrap()]).unwrap()["files"].as_u64().unwrap() > 0);
}

/// The server holds the writer for a moment: a command waits. It never waits for a reader, and the export never for a writer.
#[test]
fn works_beside_a_server() {
    let h = Host::new();
    let server = rusqlite::Connection::open(h.tmp.join("api.sqlite")).unwrap();
    server.execute_batch("BEGIN IMMEDIATE; INSERT INTO meta (key, value) VALUES ('x', '1')").unwrap();
    h.ctl(&["export", "--dir", h.tmp.join("out").to_str().unwrap()]).unwrap();
    std::thread::scope(|s| {
        let command = s.spawn(|| run(&["control", "pause", "--reason", "x y", "scope=global"].map(str::to_owned), &h.env));
        std::thread::sleep(std::time::Duration::from_millis(700));
        assert!(!command.is_finished());
        server.execute_batch("COMMIT").unwrap();
        command.join().unwrap().unwrap();
    });
}

/// An import holds the writer for longer than the 5 s that a request waits.
#[test]
fn a_control_waits_for_an_import() {
    let h = Host::new();
    let path = h.tmp.join("api.sqlite");
    let (held, wait) = std::sync::mpsc::channel();
    std::thread::scope(|s| {
        s.spawn(move || {
            let importing = rusqlite::Connection::open(path).unwrap();
            importing.execute_batch("BEGIN IMMEDIATE").unwrap();
            held.send(()).unwrap();
            std::thread::sleep(std::time::Duration::from_secs(7));
            importing.execute_batch("COMMIT").unwrap();
        });
        wait.recv().unwrap();
        assert_eq!(h.ctl(&["control", "pause", "--reason", "incident 8", "scope=global"]).unwrap()["action"], json!("pause"));
    });
}

#[test]
fn check_says_whether_the_server_could_start() {
    let h = Host::new();
    let v = h.ctl(&["check"]).unwrap();
    assert_eq!((&v["ok"], &v["content"], v["schema"] == v["database_schema"], &v["note"]), (&json!(true), &json!("release"), true, &Value::Null));
    h.exec("UPDATE schema_version SET version = version + 1");
    assert!(h.ctl(&["check"]).unwrap()["note"].as_str().unwrap().contains("newer release"));
    assert_eq!(Host::new().with("API_PORT", "x").ctl(&["check"]).unwrap_err(), "invalid environment variable API_PORT");
    assert_eq!(Host::new().with("HTTPS_PROXY", "proxy").ctl(&["check"]).unwrap_err(), "invalid environment variable HTTPS_PROXY");
    assert!(Host::new().with("CONTENT_ROOT", "/nonexistent").ctl(&["check"]).is_err());
    assert!(h.ctl(&["nope"]).unwrap_err().starts_with("usage"));
    // The server reads all of its content before it listens, so each of these would stop it.
    for (file, text) in [("governance/maintainers.yaml", "maintainers: [\n"), ("policy/points.yaml", "version: [\n")] {
        let h = Host::new();
        std::fs::create_dir_all(h.tmp.join("release/content").join(file).parent().unwrap()).unwrap();
        std::fs::write(h.tmp.join("release/content").join(file), text).unwrap();
        assert!(h.ctl(&["check"]).is_err(), "{file}");
    }
}
