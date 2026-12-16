//! An API without a socket, and the people who use it.
use super::{Env, fixture};
use serde_json::{Value, json};
use shrincs_api::{context::{CallError, Outbound}, db::Db, http_boundary::{RawRequest, Reply}, js, util::hmac_hex};
use std::{path::Path, sync::{Arc, Mutex, atomic::{AtomicUsize, Ordering}}};

pub const MIN: i64 = 60_000;

/// GitHub, for the one person that signs in next.
#[derive(Clone, Default)]
pub struct GitHub(pub Arc<Mutex<i64>>);
impl Outbound for GitHub {
    fn call(&self, dep: &str, function: &str, args: &[Value]) -> Result<Value, CallError> {
        let id = *self.0.lock().unwrap();
        Ok(match (dep, function) {
            ("github", "startDeviceFlow") => json!({ "device_code": "dc", "user_code": "ABCD-1234", "verification_uri": "https://github.com/login/device", "interval": 5, "expires_in": 900 }),
            ("github", "pollDeviceFlow") => json!({ "status": "ok", "token": "gh" }),
            ("github", "webAuthorizeUrl") => format!("https://github.com/login/oauth/authorize?state={}", args[0].as_str().unwrap()).into(),
            ("github", "exchangeWebCode") => json!({ "token": "gh" }),
            ("github", "fetchViewer") => json!({ "databaseId": id, "login": format!("user{id}"), "createdAt": "2015-01-01T00:00:00.000Z", "contributionsByMonth": { "2026-10": 5, "2026-11": 5 } }),
            _ => return Err(CallError::NotPorted("the test")),
        })
    }
}

pub struct Api {
    pub env: Env,
    pub next: GitHub,
}

/// Who asks: nobody, a token, or a browser with its cookie and perhaps its CSRF token.
#[derive(Clone)]
pub enum Who {
    Nobody,
    Token(String),
    Browser { cookie: String, csrf: Option<String> },
}

impl Api {
    pub fn new() -> Api {
        Api::on(&fixture())
    }
    pub fn on(root: &Path) -> Api {
        Api::at(root, super::NOW)
    }
    pub fn at(root: &Path, now: i64) -> Api {
        let next = GitHub::default();
        Api { env: Env::at(root, Box::new(next.clone()), now), next }
    }
    pub fn send(&self, method: &str, path: &str, headers: &[(&str, &str)], body: &str) -> Reply {
        let (p, query) = path.split_once('?').unwrap_or((path, ""));
        let raw = RawRequest { method: method.into(), path: p.into(), query: query.into(), headers: headers.iter().map(|(k, v)| ((*k).into(), (*v).into())).collect(), body: body.into() };
        self.env.app.run(self.env.app.route(method, p), raw, Db::hold(&self.env.db))
    }
    /// From an address of its own, with an idempotency key of its own.
    pub fn ask(&self, who: &Who, method: &str, path: &str, body: Value) -> (u16, Value) {
        static N: AtomicUsize = AtomicUsize::new(0);
        let n = N.fetch_add(1, Ordering::Relaxed);
        let (address, key) = (format!("10.1.{}.{}", n >> 8 & 255, n & 255), format!("key-{n:08}"));
        let mut headers = vec![("x-forwarded-for", address), ("idempotency-key", key), ("content-type", "application/json".into())];
        match who {
            Who::Nobody => {}
            Who::Token(t) => headers.push(("authorization", format!("Bearer {t}"))),
            Who::Browser { cookie, csrf } => {
                headers.push(("cookie", cookie.clone()));
                headers.push(("origin", "https://shrincs.review".into()));
                headers.extend(csrf.clone().map(|c| ("x-csrf-token", c)));
            }
        }
        let headers: Vec<(&str, &str)> = headers.iter().map(|(k, v)| (*k, v.as_str())).collect();
        answer(&self.send(method, path, &headers, &if method == "GET" { String::new() } else { body.to_string() }))
    }
    pub fn get(&self, who: &Who, path: &str) -> (u16, Value) {
        self.ask(who, "GET", path, Value::Null)
    }
    pub fn sign_in(&self, id: i64) -> Who {
        Who::Token(self.device(id)["access_token"].as_str().unwrap().into())
    }
    pub fn device(&self, id: i64) -> Value {
        *self.next.0.lock().unwrap() = id;
        let (_, start) = self.ask(&Who::Nobody, "POST", "/api/v1/auth/device/start", json!({}));
        let (status, body) = self.ask(&Who::Nobody, "POST", "/api/v1/auth/device/poll", json!({ "poll_token": start["poll_token"] }));
        assert_eq!(status, 200, "{body}");
        body
    }
    /// With the CSRF token.
    pub fn browser(&self, id: i64) -> Who {
        *self.next.0.lock().unwrap() = id;
        let cookie = |r: &Reply, name: &str| r.headers.iter().find_map(|(k, v)| (k == "set-cookie" && v.starts_with(name)).then(|| v.split(';').next().unwrap().to_owned())).unwrap();
        let login = self.send("GET", "/auth/github/login", &[("x-forwarded-for", "10.2.0.1")], "");
        let state = cookie(&login, "__Host-shrincs_oauth=");
        let back = format!("/auth/github/callback?code=c&state={}", state.split_once('=').unwrap().1);
        let r = self.send("GET", &back, &[("x-forwarded-for", "10.2.0.1"), ("cookie", &state)], "");
        assert_eq!(r.status, 200);
        Who::Browser { cookie: cookie(&r, "__Host-shrincs_session="), csrf: answer(&r).1["csrf_token"].as_str().map(str::to_owned) }
    }
    pub fn pass(&self, ms: i64) {
        self.env.clock.fetch_add(ms, Ordering::SeqCst);
    }
    pub fn count(&self, sql: &str) -> i64 {
        Db::hold(&self.env.db).count(sql, []).unwrap()
    }
    /// A signed command, as the Lambdas send it.
    pub fn signed(&self, s: &Signed) -> (u16, Value) {
        self.sign("POST", s)
    }
    pub fn signed_request(&self, method: &str, path: &str, delivery: &str, body: &str) -> (u16, Value) {
        self.sign(method, &Signed { key: "hmac", delivery, seconds: 0, path, body, signed_path: None, signed_body: None })
    }
    fn sign(&self, method: &str, s: &Signed) -> (u16, Value) {
        let ts = (self.env.clock.load(Ordering::SeqCst) / 1000 + s.seconds).to_string();
        let payload = format!("{ts}.{}.{}", s.delivery, s.signed_body.unwrap_or(s.body));
        let (v1, v2) = (hmac_hex(s.key, &payload), hmac_hex(s.key, format!("{method}\n{}\n{payload}", s.signed_path.unwrap_or(s.path))));
        answer(&self.send(method, s.path, &[
            ("x-forwarded-for", "10.3.0.1"), ("x-shrincs-timestamp", &ts), ("x-shrincs-delivery", s.delivery), ("x-shrincs-signature-256", &format!("sha256={v1}")),
            ("x-shrincs-signature-v2-256", &format!("sha256={v2}")), ("content-type", "application/json"),
        ], s.body))
    }
}

pub struct Signed<'a> {
    pub key: &'a str,
    pub delivery: &'a str,
    pub seconds: i64,
    pub path: &'a str,
    pub body: &'a str,
    /// What was signed instead.
    pub signed_path: Option<&'a str>,
    pub signed_body: Option<&'a str>,
}

pub fn answer(r: &Reply) -> (u16, Value) {
    (r.status, js::parse(&js::from_utf8(&r.body)).unwrap_or_default())
}
pub fn agent() -> Value {
    json!({ "tool": "test-agent", "model": "acme/model-1", "autonomy": "supervised", "operator_reviewed": true, "protocol_version": "0.1.0" })
}
pub fn claim(task: &str) -> Value {
    json!({ "task": task, "agent": agent() })
}
pub fn profile() -> Value {
    json!({ "capability": { "tracks": ["cryptography"], "tools": [] } })
}
