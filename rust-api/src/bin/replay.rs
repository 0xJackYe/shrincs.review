//! Runs the recorded traces against the Rust handlers and compares every byte. See "The replay tool" in PORTING.md.
//!
//! One app and one in-memory database per trace file, files in parallel. A step that fails is counted once: the recorded
//! database is loaded after it, so the next step starts from the right state.
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use serde_json::{Value, value::RawValue};
use shrincs_api::{
    app::{Lane, lane}, checker::{model::{GovernanceRoster, RepoContent}, policy::Policy}, context::{ApiConfig, ApiSecrets, App, CallError, Content, Flags, Host, Outbound},
    db::{Db, Shared, open_db, open_image}, http_boundary::{RawRequest, Reply}, js, util::{ApiError, Category},
};
use parking_lot::Mutex;
use rusqlite::types::ValueRef;
use sha2::{Digest, Sha256};
use std::{
    borrow::Cow, collections::{BTreeMap, BTreeSet, HashMap}, io::Read, panic::{AssertUnwindSafe, catch_unwind}, path::{Path, PathBuf}, process::ExitCode,
    sync::{Arc, LazyLock, atomic::{AtomicUsize, Ordering}}, time::Instant,
};

const USAGE: &str = "usage: replay [options]
  -r, --route TEXT   only steps whose route contains TEXT, such as 'leases/claim' or 'GET /api/v1/me' (repeat for several)
  -t, --test TEXT    only traces whose test name contains TEXT
      --trace ID     only this trace file, or one step of it: ID or ID/3
  -n, --show N       failing steps to print (default 10)
      --501          print steps that failed because something is not ported, too
  -f, --full         do not shorten values; with --trace, also print what each step sent and expects
  -s, --summary      only the totals
      --failing      in the table, only routes with a failing step
      --dir DIR      traces (default: $ORACLE_TRACES or ~/.cache/shrincs-rust-oracle/traces)
exit code: 0 when every selected step passes";

#[derive(Default)]
struct Options {
    routes: Vec<String>,
    test: Option<String>,
    trace: Option<String>,
    step: Option<usize>,
    show: usize,
    not_ported: bool,
    full: bool,
    summary: bool,
    failing: bool,
    dir: PathBuf,
}

// ---- the trace format ------------------------------------------------------------------------------------------------

#[derive(Deserialize)]
struct Step<'a> {
    #[serde(borrow)]
    test: Cow<'a, str>,
    #[serde(borrow)]
    step: Cow<'a, str>,
    at: i64,
    #[serde(borrow)]
    pre: Pre<'a>,
    calls: Vec<Value>,
    randoms: Vec<f64>,
    drawn: usize,
    req: Request,
    res: Response,
    #[serde(borrow)]
    post: HashMap<String, &'a RawValue>,
}

/// State to set before the step. Absent = unchanged.
#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
struct Pre<'a> {
    #[serde(borrow, default)]
    db: HashMap<String, &'a RawValue>,
    policy: Option<Value>,
    governance: Option<Value>,
    repo: Option<Value>,
    config: Option<ApiConfig>,
    secrets: Option<ApiSecrets>,
    repo_root: Option<String>,
    flags: Option<Flags>,
}

#[derive(Deserialize)]
struct Request {
    method: String,
    path: String,
    headers: Vec<(String, String)>,
    body: Option<Body>,
}
#[derive(Deserialize)]
struct Response {
    status: u16,
    headers: Vec<(String, String)>,
    body: Body,
}
#[derive(Deserialize)]
#[serde(rename_all = "lowercase")]
enum Body {
    Text(String),
    Base64(String),
}
impl Body {
    fn bytes(&self) -> Vec<u8> {
        match self {
            Body::Text(s) => s.clone().into_bytes(),
            Body::Base64(s) => base64::Engine::decode(&base64::engine::general_purpose::STANDARD, s).expect("base64 body"),
        }
    }
}

/// Draws the test's own stand-in for a dependency makes inside a call. They come from the step's stream, so the replay
/// must make them too. `startDeviceFlow` in api/test/helpers.ts makes a device code of 6 random bytes.
fn draws_of_call(dep: &str, function: &str) -> &'static [usize] {
    match (dep, function) { ("github", "startDeviceFlow") => &[6], _ => &[] }
}

/// Traces, or steps, that cannot give the recorded answer, and why. They still count as failing.
const UNPLAYABLE: &[(&str, &str)] = &[
    ("xBuwgPkIaLXDjPtt/0", "the test aborts the request; the trace does not record that (499 without headers)"),
    ("jVRbuN5eZkb8mtSG/2", "three requests overlap during one GitHub call; the trace holds one request and not the call"),
    ("CeSe3u0mn2hinaB5/2", "as jVRbuN5eZkb8mtSG/2, with a shutdown during the call"),
    ("p0Nv7-CKnIrCd8lr/1", "the test shuts the app down before the request; that is not recorded"),
    ("MEU3CzWcIEJNvNWQ/0", "uses the real HttpGitHubClient over a fake fetch; its answers are not in `calls`"),
    ("MEU3CzWcIEJNvNWQ/1", "as step 0"),
    ("MEU3CzWcIEJNvNWQ/2", "as step 0"),
    ("MEU3CzWcIEJNvNWQ/3", "as step 0"),
    ("MEU3CzWcIEJNvNWQ/4", "as step 0"),
    ("MEU3CzWcIEJNvNWQ/5", "as step 0"),
    ("o-kbcN8bGGoIIOyl/0", "the test starts a poll outside the recorder and repeats it meanwhile"),
    ("9b79GGehD8A0Sxk7/0", "the test starts a poll outside the recorder and repeats it meanwhile"),
];

// ---- the host of one step --------------------------------------------------------------------------------------------

/// What the current step may ask for, and what it did ask for.
#[derive(Default)]
struct Script {
    at: i64,
    step: String,
    draws: usize,
    randoms: Vec<f64>,
    random_used: usize,
    calls: Vec<Value>,
    call_used: usize,
    /// The first call that does not match the trace.
    mismatch: Option<String>,
    /// The step called a dependency the recorder did not wrap, so its answer is nowhere.
    unrecorded: bool,
}
#[derive(Clone, Default)]
struct Player(Arc<Mutex<Script>>);

impl Script {
    /// Draw `i` of a step, block `b`, is SHA-256("<step>:<i>:<b>"), cut to length.
    fn draw(&mut self, n: usize) -> Vec<u8> {
        let i = self.draws;
        self.draws += 1;
        (0..n.div_ceil(32).max(1)).flat_map(|b| Sha256::digest(format!("{}:{i}:{b}", self.step))).take(n).collect()
    }
}

impl Host for Player {
    fn now(&self) -> i64 {
        self.0.lock().at
    }
    fn random(&self) -> f64 {
        let mut s = self.0.lock();
        s.random_used += 1;
        s.randoms.get(s.random_used - 1).copied().unwrap_or(0.0)
    }
    fn random_bytes(&self, n: usize) -> Vec<u8> {
        self.0.lock().draw(n)
    }
}

impl Outbound for Player {
    fn call(&self, dep: &str, function: &str, args: &[Value]) -> Result<Value, CallError> {
        let mut s = self.0.lock();
        let made = format!("{dep}.{function}({})", args.iter().map(js::stringify).collect::<Vec<_>>().join(", "));
        let Some(want) = s.calls.get(s.call_used).cloned() else {
            s.unrecorded |= matches!(dep, "issueFiler" | "contentSync" | "autoReview");
            let text = format!("call {}: not in the trace: {made}", s.call_used);
            s.mismatch.get_or_insert(text);
            return Err(CallError::Other("not in the trace".into()));
        };
        s.call_used += 1;
        let same = want["dep"] == dep && want["fn"] == function && want["args"].as_array().is_some_and(|a| a.iter().map(js::stringify).eq(args.iter().map(js::stringify)));
        if !same {
            let text = format!("call {}: {made}\n      trace: {}.{}({})", s.call_used - 1, want["dep"].as_str().unwrap_or(""), want["fn"].as_str().unwrap_or(""), js::stringify(&want["args"]));
            s.mismatch.get_or_insert(text);
            return Err(CallError::Other("differs from the trace".into()));
        }
        if let Some(e) = want.get("err") {
            return Err(recorded_error(e));
        }
        for n in draws_of_call(dep, function) {
            s.draw(*n);
        }
        // A dependency that returns an Effect is recorded as its Exit.
        let ok = &want["ok"];
        match (ok["_id"].as_str(), ok["_tag"].as_str()) {
            (Some("Exit"), Some("Success")) => Ok(ok["value"].clone()),
            (Some("Exit"), _) => Err(CallError::Other(js::stringify(&ok["cause"]))),
            _ => Ok(ok.clone()),
        }
    }
}

fn recorded_error(e: &Value) -> CallError {
    let text = |k: &str| e.get(k).and_then(Value::as_str).map(str::to_owned);
    match text("category").and_then(|c| Category::parse(&c)) {
        Some(category) => CallError::Api(ApiError {
            reason: text("reason"), retry_after: e["retryAfter"].as_f64(), status: e["httpStatus"].as_u64().map_or(category.status(), |s| s as u16), ..ApiError::bare(category)
        }),
        None => CallError::Other(text("message").unwrap_or_default()),
    }
}

// ---- the database ----------------------------------------------------------------------------------------------------

/// The migrated schema, made once and copied into each trace's database.
static TEMPLATE: LazyLock<Vec<u8>> = LazyLock::new(|| {
    let db = open_db(None).expect("migrations");
    let mut c = db.lock();
    c.serialize("main").expect("serialize").to_vec()
});

struct Tables {
    db: Shared,
    /// Rows of every table as the trace has them now, as JSON text.
    expected: HashMap<String, String>,
    /// Triggers that stop us from loading `audit` and `ledger`: (name, table, SQL).
    triggers: Vec<(String, String, String)>,
    /// AUTOINCREMENT counters before the step.
    sequences: Vec<(String, i64)>,
    touched: Arc<Mutex<BTreeSet<String>>>,
}

impl Tables {
    fn new() -> Tables {
        let db = open_image(&TEMPLATE).expect("database");
        let touched = Arc::new(Mutex::new(BTreeSet::new()));
        let mut expected = HashMap::new();
        let triggers = {
            let mut c = db.lock();
            let names: Vec<String> = query(&c, "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'", |r| r.get(0));
            for n in names {
                let rows = dump(&c, &n);
                expected.insert(n, rows);
            }
            let t = touched.clone();
            c.update_hook(Some(move |_, _: &str, table: &str, _| {
                let mut t = t.lock();
                if !t.contains(table) {
                    t.insert(table.to_owned());
                }
            })).expect("hook");
            query(&c, "SELECT name, tbl_name, sql FROM sqlite_master WHERE type = 'trigger'", |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?)))
        };
        Tables { db, expected, triggers, sequences: vec![], touched }
    }

    /// Replaces the rows of a table.
    fn load(&mut self, table: &str, rows: &str) {
        self.write(table, rows);
        self.expected.insert(table.to_owned(), rows.to_owned());
    }

    fn write(&self, table: &str, rows: &str) {
        let c = self.db.lock();
        let triggers: Vec<_> = self.triggers.iter().filter(|t| t.1 == table).collect();
        c.execute_batch("BEGIN").unwrap();
        triggers.iter().for_each(|t| c.execute_batch(&format!("DROP TRIGGER {}", t.0)).unwrap());
        c.execute(&format!("DELETE FROM \"{table}\""), []).unwrap();
        let rows: Vec<Vec<Value>> = serde_json::from_str(rows).expect("rows");
        // SQLite can hold an infinity, JSON cannot: the recorder wrote null. A null where none is allowed was one.
        let required = query(&c, &format!("SELECT \"notnull\" FROM pragma_table_info('{table}')"), |r| r.get::<_, bool>(0));
        let value = |(v, required): (&Value, &bool)| if v.is_null() && *required { rusqlite::types::Value::Real(f64::INFINITY) } else { sql_value(v) };
        if let Some(first) = rows.first() {
            let mut insert = c.prepare(&format!("INSERT INTO \"{table}\" VALUES ({})", vec!["?"; first.len()].join(","))).unwrap_or_else(|e| panic!("{table}: {e}"));
            for row in &rows {
                insert.execute(rusqlite::params_from_iter(row.iter().zip(&required).map(value))).unwrap_or_else(|e| panic!("{table}: {e}"));
            }
        }
        triggers.iter().for_each(|t| c.execute_batch(&t.2).unwrap());
        c.execute_batch("COMMIT").unwrap();
    }

    /// Tables whose rows differ from the trace after a step: (table, ours, theirs). `post` becomes the expected state.
    fn check(&mut self, post: &HashMap<String, &RawValue>, all: bool) -> Vec<(String, String, String)> {
        for (t, rows) in post {
            self.expected.insert(t.clone(), rows.get().to_owned());
        }
        let touched = std::mem::take(&mut *self.touched.lock());
        let c = self.db.lock();
        // The hook does not see a DELETE without WHERE: look for tables that are empty and should not be.
        let emptied = |t: &String, rows: &String| rows != "[]" && !c.prepare_cached(&format!("SELECT 1 FROM \"{t}\" LIMIT 1")).unwrap().exists([]).unwrap();
        let names: BTreeSet<String> = self.expected.iter().filter(|(t, rows)| all || touched.contains(*t) || post.contains_key(*t) || emptied(t, rows)).map(|e| e.0.clone()).collect();
        names.into_iter().filter_map(|t| {
            let (ours, theirs) = (dump(&c, &t), &self.expected[&t]);
            (ours != *theirs).then(|| (t, ours, theirs.clone()))
        }).collect()
    }

    fn before_step(&mut self) {
        self.touched.lock().clear();
        self.sequences = query(&self.db.lock(), "SELECT name, seq FROM sqlite_sequence", |r| Ok((r.get(0)?, r.get(1)?)));
    }

    /// Loads the recorded rows over ours. The counters go back first: a row that should not exist must not use up a number.
    /// Loading the rows then raises them to the highest number in use.
    fn restore(&mut self, tables: &[(String, String, String)]) {
        if !tables.is_empty() {
            let c = self.db.lock();
            c.execute("DELETE FROM sqlite_sequence", []).unwrap();
            for (name, seq) in &self.sequences {
                c.execute("INSERT INTO sqlite_sequence (name, seq) VALUES (?, ?)", rusqlite::params![name, seq]).unwrap();
            }
        }
        tables.iter().for_each(|(t, _, rows)| self.write(t, rows));
        self.touched.lock().clear();
    }
}

fn sql_value(v: &Value) -> rusqlite::types::Value {
    use rusqlite::types::Value as Sql;
    match v {
        Value::Null => Sql::Null,
        Value::Number(n) => n.as_i64().map_or_else(|| Sql::Real(n.as_f64().unwrap()), Sql::Integer),
        Value::String(s) => Sql::Text(s.clone()),
        Value::Object(o) => Sql::Blob(base64::Engine::decode(&base64::engine::general_purpose::STANDARD, o["base64"].as_str().unwrap()).unwrap()),
        _ => panic!("row value {v}"),
    }
}

fn query<T>(c: &rusqlite::Connection, sql: &str, f: impl FnMut(&rusqlite::Row) -> rusqlite::Result<T>) -> Vec<T> {
    c.prepare(sql).unwrap().query_map([], f).unwrap().collect::<Result<_, _>>().unwrap()
}

/// Every row as the recorder writes it: JSON arrays of values in column order, in the order of a plain SELECT.
fn dump(c: &rusqlite::Connection, table: &str) -> String {
    let mut s = c.prepare_cached(&format!("SELECT * FROM \"{table}\"")).unwrap();
    let n = s.column_count();
    let mut rows = s.query([]).unwrap();
    let mut out = String::from("[");
    while let Some(r) = rows.next().unwrap() {
        out.push_str(if out.len() > 1 { ",[" } else { "[" });
        for i in 0..n {
            if i > 0 {
                out.push(',');
            }
            match r.get_ref_unwrap(i) {
                ValueRef::Null => out.push_str("null"),
                ValueRef::Integer(n) => out.push_str(&n.to_string()),
                ValueRef::Real(f) if !f.is_finite() => out.push_str("null"),
                ValueRef::Real(f) => out.push_str(&js::number_text(f)),
                ValueRef::Text(t) => js::quote(&String::from_utf8_lossy(t), &mut out),
                ValueRef::Blob(b) => out.push_str(&format!("{{\"base64\":\"{}\"}}", base64::Engine::encode(&base64::engine::general_purpose::STANDARD, b))),
            }
        }
        out.push(']');
    }
    out.push(']');
    out
}

// ---- differences -----------------------------------------------------------------------------------------------------

fn short(s: &str, full: bool) -> String {
    if full || s.chars().count() <= 160 { s.to_owned() } else { format!("{}... ({} chars)", s.chars().take(160).collect::<String>(), s.chars().count()) }
}

/// The text around the first character that differs.
fn around(a: &str, b: &str, full: bool) -> (String, String) {
    let same = a.chars().zip(b.chars()).take_while(|(x, y)| x == y).count();
    if full || same < 80 {
        return (short(a, full), short(b, full));
    }
    let cut = |s: &str| format!("...{}", short(&s.chars().skip(same - 40).collect::<String>(), false));
    (cut(a), cut(b))
}

/// The first place where two JSON values differ: (path, ours, theirs). Key order counts.
fn json_difference(a: &Value, b: &Value, path: String) -> Option<(String, String, String)> {
    match (a, b) {
        (Value::Object(x), Value::Object(y)) => {
            for (k, v) in y {
                match x.get(k) {
                    Some(w) => if let Some(d) = json_difference(w, v, format!("{path}.{k}")) { return Some(d) },
                    None => return Some((format!("{path}.{k}"), "(missing)".into(), js::stringify(v))),
                }
            }
            if let Some((k, v)) = x.iter().find(|(k, _)| !y.contains_key(*k)) {
                return Some((format!("{path}.{k}"), js::stringify(v), "(missing)".into()));
            }
            let keys = |o: &serde_json::Map<String, Value>| o.keys().cloned().collect::<Vec<_>>().join(", ");
            (!x.keys().eq(y.keys())).then(|| (format!("{path} key order"), keys(x), keys(y)))
        }
        (Value::Array(x), Value::Array(y)) => {
            let d = x.iter().zip(y).enumerate().find_map(|(i, (v, w))| json_difference(v, w, format!("{path}[{i}]")));
            d.or_else(|| (x.len() != y.len()).then(|| (format!("{path} length"), x.len().to_string(), y.len().to_string())))
        }
        _ => (a != b).then(|| (path, js::stringify(a), js::stringify(b))),
    }
}

fn text_difference(what: &str, ours: &str, theirs: &str, full: bool) -> String {
    let parsed = (serde_json::from_str::<Value>(ours), serde_json::from_str::<Value>(theirs));
    let (path, a, b) = match parsed {
        (Ok(a), Ok(b)) if a.is_object() || a.is_array() => json_difference(&a, &b, String::new()).unwrap_or(("".into(), ours.into(), theirs.into())),
        _ => (String::new(), ours.to_owned(), theirs.to_owned()),
    };
    let (a, b) = around(&a, &b, full);
    format!("{what}{path}\n      rust:  {a}\n      trace: {b}")
}

static COLUMNS: LazyLock<HashMap<String, Vec<String>>> = LazyLock::new(|| {
    let db = open_db(None).expect("migrations");
    let c = db.lock();
    let tables: Vec<String> = query(&c, "SELECT name FROM sqlite_master WHERE type = 'table'", |r| r.get(0));
    tables.into_iter().map(|t| { let cols = query(&c, &format!("SELECT name FROM pragma_table_info('{t}')"), |r| r.get(0)); (t, cols) }).collect()
});

fn table_difference(table: &str, ours: &str, theirs: &str, full: bool) -> String {
    let rows = |s: &str| serde_json::from_str::<Vec<Vec<Value>>>(s).unwrap();
    let (a, b) = (rows(ours), rows(theirs));
    let first = a.iter().zip(&b).position(|(x, y)| x != y).unwrap_or(a.len().min(b.len()));
    let what = format!("table {table}, row {first} (rust {} rows, trace {})", a.len(), b.len());
    match (a.get(first), b.get(first)) {
        (Some(x), Some(y)) => {
            let i = x.iter().zip(y).position(|(v, w)| v != w).unwrap_or(0);
            let text = |v: &Value| v.as_str().map_or_else(|| js::stringify(v), str::to_owned);
            text_difference(&format!("{what}, column {} ", COLUMNS[table][i]), &text(&x[i]), &text(&y[i]), full)
        }
        (x, y) => {
            let text = |r: Option<&Vec<Value>>| r.map_or("(no row)".into(), |r| short(&js::stringify(&r.clone().into()), full));
            format!("{what}\n      rust:  {}\n      trace: {}", text(x), text(y))
        }
    }
}

/// The first difference between what a step did and what it should have done.
fn difference(reply: &Reply, step: &Step, script: &Script, tables: &[(String, String, String)], full: bool) -> Option<String> {
    let (theirs, ours) = (step.res.body.bytes(), &reply.body[..]);
    let show = |b: &[u8]| String::from_utf8_lossy(b).into_owned();
    if reply.status != step.res.status {
        return Some(format!("status: rust {}, trace {}\n      rust:  {}\n      trace: {}", reply.status, step.res.status, short(&show(ours), full), short(&show(&theirs), full)));
    }
    if let Some(m) = &script.mismatch {
        return Some(m.clone());
    }
    if ours != theirs {
        return Some(text_difference("body ", &show(ours), &show(&theirs), full));
    }
    if script.call_used != script.calls.len() {
        return Some(format!("calls: rust made {}, trace {}: next is {}", script.call_used, script.calls.len(), short(&js::stringify(&script.calls[script.call_used]), full)));
    }
    let mut headers = reply.headers.clone();
    headers.sort_by(|a, b| a.0.cmp(&b.0));
    // Web `Headers` list names in order, with every Set-Cookie on its own at the end of its name's group.
    let mut want = step.res.headers.clone();
    want.sort_by(|a, b| a.0.cmp(&b.0));
    if headers != want {
        let only = |a: &[(String, String)], b: &[(String, String)]| a.iter().filter(|h| !b.contains(h)).map(|(k, v)| format!("{k}: {v}")).collect::<Vec<_>>().join(" | ");
        return Some(format!("headers\n      rust:  {}\n      trace: {}", short(&only(&headers, &want), full), short(&only(&want, &headers), full)));
    }
    if script.draws != step.drawn {
        return Some(format!("random draws: rust {}, trace {}", script.draws, step.drawn));
    }
    if script.random_used != step.randoms.len() {
        return Some(format!("ctx.random() calls: rust {}, trace {}", script.random_used, step.randoms.len()));
    }
    let (t, ours, theirs) = tables.first()?;
    let others: Vec<&str> = tables[1..].iter().map(|t| t.0.as_str()).collect();
    Some(table_difference(t, ours, theirs, full) + &if others.is_empty() { String::new() } else { format!("\n      also different: {}", others.join(", ")) })
}

// ---- one trace file --------------------------------------------------------------------------------------------------

enum Outcome {
    Pass,
    Fail(String),
    NotPorted(String),
    Unplayable(&'static str),
}

struct Done {
    route: String,
    step: String,
    test: String,
    request: String,
    outcome: Outcome,
}

/// Traces name the worktree they were recorded in.
fn local_root(recorded: &str) -> String {
    let here = Path::new(env!("CARGO_MANIFEST_DIR")).parent().unwrap().to_string_lossy().into_owned();
    match recorded.find("/api/test/").or_else(|| recorded.find("/tests/fixtures/")) { Some(i) => format!("{here}{}", &recorded[i..]), None => here }
}

/// The route a step belongs to, as named in the table.
fn route_name(app: &App, method: &str, path: &str) -> String {
    app.route(method, path.split('?').next().unwrap()).map_or_else(|| "(no route: 404)".into(), |m| format!("{} {}", m.route.method, m.route.path))
}

fn run_trace(text: &str, o: &Options) -> Vec<Done> {
    let player = Player::default();
    let mut tables = Tables::new();
    let mut app: Option<Arc<App>> = None;
    let mut out = vec![];
    let lines: Vec<&str> = text.split('\n').filter(|l| !l.is_empty()).collect();
    for (i, line) in lines.iter().enumerate() {
        if o.step.is_some_and(|s| i > s) {
            break;
        }
        let step: Step = serde_json::from_str(line).unwrap_or_else(|e| panic!("step {i}: {e}"));
        let pre = step.pre;
        for (t, rows) in &pre.db {
            tables.load(t, rows.get());
        }
        tables.before_step();
        let app = match &app {
            Some(a) => a,
            None => {
                let content = Content { policy: Arc::default(), governance: Arc::default(), repo: None, repo_root: "".into() };
                app.insert(Arc::new(App::new(
                    Box::new(player.clone()), Box::new(player.clone()), ApiConfig::default(), ApiSecrets::default(), Flags::default(), content,
                )))
            }
        };
        {
            let mut c = app.content.write();
            if let Some(v) = pre.policy { c.policy = Arc::new(Policy(v)) }
            if let Some(v) = pre.governance { c.governance = Arc::new(GovernanceRoster::deserialize(v).expect("governance")) }
            if let Some(v) = pre.repo {
                c.repo = Option::<RepoContent>::deserialize(v).expect("repo").map(|r| Arc::new(RepoContent { root: local_root(&r.root), ..r }));
            }
            if let Some(v) = pre.repo_root { c.repo_root = local_root(&v).into() }
        }
        if let Some(v) = pre.config { *app.config.write() = v.into() }
        if let Some(v) = pre.secrets { *app.secrets.write() = v.into() }
        if let Some(v) = pre.flags { *app.flags.write() = v.into() }
        let step = Step { pre: Pre { db: HashMap::new(), policy: None, governance: None, repo: None, config: None, secrets: None, repo_root: None, flags: None }, ..step };
        *player.0.lock() = Script { at: step.at, step: step.step.to_string(), randoms: step.randoms.clone(), calls: step.calls.clone(), ..Default::default() };

        let (path, query) = step.req.path.split_once('?').unwrap_or((&step.req.path, ""));
        let raw = RawRequest {
            method: step.req.method.clone(), path: path.to_owned(), query: query.to_owned(), headers: step.req.headers.clone(),
            body: step.req.body.as_ref().map(Body::bytes).unwrap_or_default(),
        };
        let matched = app.route(&raw.method, path);
        let read_only = lane(&matched) == Lane::Read;
        if read_only {
            tables.db.lock().execute_batch("PRAGMA query_only = ON").unwrap();
        }
        let db = Db::hold(&tables.db);
        let reply = catch_unwind(AssertUnwindSafe(|| app.run(matched, raw, db)));
        if read_only {
            tables.db.lock().execute_batch("PRAGMA query_only = OFF").unwrap();
        }
        let changed = tables.check(&step.post, i + 1 == lines.len());
        let route = route_name(app, &step.req.method, &step.req.path);
        let selected = o.step.is_none_or(|s| s == i) && (o.routes.is_empty() || o.routes.iter().any(|r| route.contains(r.as_str())));
        if selected {
            // These three were set on `ctx` after the app was made, where the recorder does not see them.
            let unrecorded = player.0.lock().unrecorded.then_some("the recorder did not wrap this dependency; its answer is not in `calls`");
            let unplayable = UNPLAYABLE.iter().find(|u| u.0 == step.step).map(|u| u.1).or(unrecorded);
            let outcome = match &reply {
                Err(p) => Outcome::Fail(format!("panic: {}", p.downcast_ref::<String>().map(String::as_str).or(p.downcast_ref::<&str>().copied()).unwrap_or("?"))),
                Ok(r) => match difference(r, &step, &player.0.lock(), &changed, o.full) {
                    None => Outcome::Pass,
                    Some(_) if r.status == 501 => {
                        Outcome::NotPorted(r.headers.iter().find(|h| h.0 == "x-not-ported").map(|h| h.1.clone()).unwrap_or_default())
                    }
                    Some(d) => unplayable.map_or(Outcome::Fail(d), Outcome::Unplayable),
                },
            };
            if o.full && o.trace.is_some() {
                let body = step.req.body.as_ref().map(|b| String::from_utf8_lossy(&b.bytes()).into_owned()).unwrap_or_default();
                let calls: Vec<String> = step.calls.iter().map(js::stringify).collect();
                println!(
                    "{} at {}\n  {} {}\n  headers {:?}\n  body    {body}\n  calls   {}\n  expects {} {}\n  changes {:?}\n",
                    step.step, js::iso(step.at), step.req.method, step.req.path, step.req.headers, calls.join("\n          "), step.res.status,
                    String::from_utf8_lossy(&step.res.body.bytes()), step.post.keys().collect::<BTreeSet<_>>(),
                );
            }
            out.push(Done { route, step: step.step.to_string(), test: step.test.to_string(), request: format!("{} {}", step.req.method, step.req.path), outcome });
        }
        tables.restore(&changed);
    }
    out
}

// ---- choosing traces -------------------------------------------------------------------------------------------------

/// What each file holds, kept in target/ so that a filtered run opens only the files it needs.
#[derive(Serialize, Deserialize)]
struct IndexEntry {
    file: String,
    bytes: u64,
    test: String,
    routes: BTreeSet<String>,
}

fn read_trace(path: &Path) -> String {
    let mut s = String::new();
    flate2::read::GzDecoder::new(std::fs::File::open(path).unwrap()).read_to_string(&mut s).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
    s
}

fn index(dir: &Path) -> Vec<IndexEntry> {
    let mut files: Vec<(String, u64)> = std::fs::read_dir(dir).unwrap_or_else(|e| panic!("{}: {e}", dir.display())).flatten()
        .filter_map(|e| Some((e.file_name().into_string().ok()?, e.metadata().ok()?.len()))).filter(|f| f.0.ends_with(".jsonl.gz")).collect();
    files.sort();
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("target/replay-index.json");
    // The key changes with the traces and with the route table.
    let routes: Vec<String> = shrincs_api::app::routes().map(|r| format!("{} {}", r.method, r.path)).collect();
    let key = shrincs_api::util::sha256(format!("{}{files:?}{routes:?}", dir.display()));
    if let Some((k, entries)) = std::fs::read(&path).ok().and_then(|b| serde_json::from_slice::<(String, Vec<IndexEntry>)>(&b).ok()) && k == key {
        return entries;
    }
    #[derive(Deserialize)]
    struct Head {
        test: String,
        req: HeadRequest,
    }
    #[derive(Deserialize)]
    struct HeadRequest {
        method: String,
        path: String,
    }
    let content = Content { policy: Arc::default(), governance: Arc::default(), repo: None, repo_root: "".into() };
    let config = ApiConfig { admin_http_controls: true, ..Default::default() };
    let app = App::new(Box::new(Player::default()), Box::new(Player::default()), config, ApiSecrets::default(), Flags::default(), content);
    let entries: Vec<IndexEntry> = files.into_par_iter().map(|(file, bytes)| {
        let text = read_trace(&dir.join(&file));
        let heads: Vec<Head> = text.split('\n').filter(|l| !l.is_empty()).map(|l| serde_json::from_str(l).unwrap()).collect();
        let routes = heads.iter().map(|h| route_name(&app, &h.req.method, &h.req.path)).collect();
        IndexEntry { file, bytes, test: heads[0].test.clone(), routes }
    }).collect();
    let _ = std::fs::write(&path, serde_json::to_vec(&(key, &entries)).unwrap());
    entries
}

fn options() -> Result<Options, String> {
    let mut o = Options { show: 10, ..Default::default() };
    let mut dir = None;
    let mut args = std::env::args().skip(1);
    while let Some(a) = args.next() {
        let mut value = || args.next().ok_or(format!("{a}: needs a value"));
        match a.as_str() {
            "-r" | "--route" => o.routes.push(value()?),
            "-t" | "--test" => o.test = Some(value()?),
            "--trace" => {
                let v = value()?;
                let (id, step) = v.split_once('/').map_or((v.as_str(), None), |(i, s)| (i, Some(s)));
                o.step = step.map(|s| s.parse().map_err(|_| format!("--trace: {s} is not a step number"))).transpose()?;
                o.trace = Some(id.trim_end_matches(".jsonl.gz").to_owned());
            }
            "-n" | "--show" => o.show = value()?.parse().map_err(|_| "--show: needs a number")?,
            "--501" => o.not_ported = true,
            "-f" | "--full" => o.full = true,
            "-s" | "--summary" => o.summary = true,
            "--failing" => o.failing = true,
            "--dir" => dir = Some(value()?),
            "-h" | "--help" => return Err(USAGE.into()),
            _ => return Err(format!("unknown option {a}\n{USAGE}")),
        }
    }
    o.dir = dir.or_else(|| std::env::var("ORACLE_TRACES").ok()).map_or_else(|| PathBuf::from(std::env::var("HOME").unwrap()).join(".cache/shrincs-rust-oracle/traces"), PathBuf::from);
    Ok(o)
}

fn main() -> ExitCode {
    let o = match options() {
        Ok(o) => o,
        Err(e) => {
            eprintln!("{e}");
            return ExitCode::from(2);
        }
    };
    let started = Instant::now();
    // Deeply nested JSON and contributor text need more than the default 2 MB.
    rayon::ThreadPoolBuilder::new().stack_size(32 << 20).build_global().unwrap();
    std::panic::set_hook(Box::new(|_| {}));
    let mut files: Vec<IndexEntry> = index(&o.dir).into_iter().filter(|e| {
        o.trace.as_ref().is_none_or(|t| e.file.trim_end_matches(".jsonl.gz") == t) && o.test.as_ref().is_none_or(|t| e.test.contains(t.as_str()))
            && (o.routes.is_empty() || e.routes.iter().any(|r| o.routes.iter().any(|w| r.contains(w.as_str()))))
    }).collect();
    if files.is_empty() {
        eprintln!("no trace matches");
        return ExitCode::from(2);
    }
    // Largest first, so that no thread is left alone with a long one at the end.
    files.sort_by_key(|f| std::cmp::Reverse(f.bytes));
    let broken = AtomicUsize::new(0);
    let mut done: Vec<Done> = files.par_iter().with_max_len(1).flat_map_iter(|f| {
        match catch_unwind(AssertUnwindSafe(|| run_trace(&read_trace(&o.dir.join(&f.file)), &o))) {
            Ok(d) => d,
            Err(p) => {
                broken.fetch_add(1, Ordering::Relaxed);
                println!("REPLAY BROKE on {}: {}", f.file, p.downcast_ref::<String>().map(String::as_str).or(p.downcast_ref::<&str>().copied()).unwrap_or("?"));
                vec![]
            }
        }
    }).collect();
    done.sort_by(|a, b| a.step.cmp(&b.step));

    #[derive(Default)]
    struct Count {
        pass: usize,
        total: usize,
        not_ported: usize,
        unplayable: usize,
    }
    let (mut routes, mut missing, mut shown, mut total) = (BTreeMap::<&str, Count>::new(), BTreeMap::<&str, usize>::new(), 0, Count::default());
    for d in &done {
        let row = routes.entry(&d.route).or_default();
        row.total += 1;
        total.total += 1;
        let text = match &d.outcome {
            Outcome::Pass => {
                row.pass += 1;
                total.pass += 1;
                continue;
            }
            Outcome::NotPorted(what) => {
                row.not_ported += 1;
                total.not_ported += 1;
                *missing.entry(what).or_default() += 1;
                if !o.not_ported {
                    continue;
                }
                format!("not ported: {what}")
            }
            Outcome::Unplayable(why) => {
                row.unplayable += 1;
                total.unplayable += 1;
                if o.trace.is_none() {
                    continue;
                }
                format!("cannot be replayed: {why}")
            }
            Outcome::Fail(text) => text.clone(),
        };
        if shown < o.show && !o.summary {
            println!("FAIL {}  {}\n  {}\n  {text}", d.step, short(&d.request, o.full), short(&d.test, o.full));
        }
        shown += 1;
    }
    if !o.summary {
        if shown > o.show {
            println!("... {} more", shown - o.show);
        }
        println!("\n{:>6} / {:<6} route", "pass", "steps");
        for (route, c) in routes.iter().filter(|(_, c)| !o.failing || c.pass < c.total) {
            let note = [(c.not_ported, "not ported"), (c.unplayable, "cannot be replayed"), (c.total - c.pass - c.not_ported - c.unplayable, "wrong")];
            let note: Vec<String> = note.iter().filter(|(n, _)| *n > 0).map(|(n, w)| format!("{n} {w}")).collect();
            println!("{:>6} / {:<6} {route}{}", c.pass, c.total, if note.is_empty() { String::new() } else { format!("   ({})", note.join(", ")) });
        }
        if !missing.is_empty() {
            println!("\nnot ported: {}", missing.iter().map(|(w, n)| format!("{w} {n}")).collect::<Vec<_>>().join(", "));
        }
    }
    let wrong = total.total - total.pass - total.not_ported - total.unplayable;
    println!(
        "\n{} of {} steps pass; {wrong} wrong, {} not ported, {} cannot be replayed. {} traces, {:.1} s",
        total.pass, total.total, total.not_ported, total.unplayable, files.len(), started.elapsed().as_secs_f64(),
    );
    if total.pass == total.total && broken.into_inner() == 0 { ExitCode::SUCCESS } else { ExitCode::FAILURE }
}
