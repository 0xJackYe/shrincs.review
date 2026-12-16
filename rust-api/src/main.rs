//! The API server: axum in front of the same `App` the replay runs. Mirrors api/src/server.ts.
//!
//! Every request runs on a blocking thread. A route of the write lane waits for the one writer; a read takes a connection
//! from the pool. Not ported (part 11): startup import, outbound clients, content sync, the workers (sweep, review
//! dispatch, export, PR reconciliation) and a drained shutdown.
#[global_allocator]
static ALLOC: mimalloc::MiMalloc = mimalloc::MiMalloc;

use axum::{Router, body::{Body, to_bytes}, extract::{Request, State}, http::{HeaderMap, Method}, response::Response};
use serde_json::Value;
use shrincs_api::{
    app::{self, Lane}, checker::{frontmatter::parse_yaml, loader}, context::{ApiConfig, ApiSecrets, App, CallError, Content, DiskLoader, Flags, Host, Outbound}, db::{Db, Shared, open_db, open_reader},
    http_boundary::{INTERNAL_BODY_LIMIT, RawRequest, Reply}, js,
};
use std::{path::{Path, PathBuf}, sync::{Arc, atomic::{AtomicUsize, Ordering}}, time::{Instant, SystemTime, UNIX_EPOCH}};

struct System {
    /// A fixed clock, for comparisons.
    now: Option<i64>,
}
impl Host for System {
    fn now(&self) -> i64 {
        self.now.unwrap_or_else(|| SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_millis() as i64)
    }
    fn random(&self) -> f64 {
        (u64::from_le_bytes(self.random_bytes(8).try_into().unwrap()) >> 11) as f64 / (1u64 << 53) as f64
    }
    fn random_bytes(&self, n: usize) -> Vec<u8> {
        let mut b = vec![0; n];
        getrandom::fill(&mut b).expect("random source");
        b
    }
}

struct NoClients;
impl Outbound for NoClients {
    fn call(&self, _: &str, _: &str, _: &[Value]) -> Result<Value, CallError> {
        Err(CallError::NotPorted("outbound clients"))
    }
}

struct Server {
    app: Arc<App>,
    writer: Shared,
    readers: Vec<Shared>,
    next: AtomicUsize,
}

impl Server {
    fn reader(&self) -> Db {
        // A free one if there is one, else wait for the next in turn.
        let turn = self.next.fetch_add(1, Ordering::Relaxed);
        let n = self.readers.len();
        let free = (0..n).map(|i| &self.readers[(turn + i) % n]).find(|r| !r.is_locked());
        Db::hold(free.unwrap_or(&self.readers[turn % n]))
    }

    fn answer(&self, raw: RawRequest) -> Reply {
        if raw.path == "/healthz" && (raw.method == "GET" || raw.method == "HEAD") {
            return self.healthz(&raw);
        }
        let matched = self.app.route(&raw.method, &raw.path);
        let db = match app::lane(&matched) { Lane::Write => Db::hold(&self.writer), Lane::Read => self.reader() };
        self.app.run(matched, raw, db)
    }

    /// Probes SQLite outside the app's rate limits (ADR 5013).
    fn healthz(&self, raw: &RawRequest) -> Reply {
        let ctx = self.app.ctx(self.reader());
        let xff = raw.headers.iter().find(|h| h.0 == "x-forwarded-for").map(|h| h.1.as_str());
        let reply = |status, body: &str| Reply::new(status, "application/json", if raw.method == "HEAD" { "" } else { body })
            .header("cache-control", "no-store").header("x-content-type-options", "nosniff");
        if !app::healthz_allowed(&ctx, xff) {
            return reply(429, "{\"error\":\"rate-limited\"}\n").header("retry-after", "5");
        }
        match ctx.db.exists("SELECT 1", []) { Ok(true) => reply(200, "{\"ok\":true}\n"), _ => reply(503, "{\"ok\":false}\n") }
    }
}

fn headers(h: &HeaderMap) -> Vec<(String, String)> {
    // Header bytes are Latin-1 to `Headers`.
    h.iter().map(|(k, v)| (k.as_str().to_owned(), v.as_bytes().iter().map(|b| char::from(*b)).collect())).collect()
}

async fn handle(State(server): State<Arc<Server>>, req: Request) -> Response {
    let (parts, body) = req.into_parts();
    let has_body = parts.method != Method::GET && parts.method != Method::HEAD;
    // One byte more than the largest limit tells the handler that the body is too large. The rest is not read.
    let body = if has_body { read_up_to(body, INTERNAL_BODY_LIMIT + 1).await } else { vec![] };
    let raw = RawRequest {
        method: parts.method.as_str().to_owned(), path: parts.uri.path().to_owned(), query: parts.uri.query().unwrap_or("").to_owned(), headers: headers(&parts.headers), body,
    };
    let reply = tokio::task::spawn_blocking(move || server.answer(raw)).await.unwrap_or_else(|_| {
        Reply::new(503, "application/json", "{\"error\":\"unavailable\",\"reason\":\"internal-error\"}").header("cache-control", "no-store")
    });
    let mut r = Response::builder().status(reply.status);
    for (k, v) in &reply.headers {
        r = r.header(k, v);
    }
    r.body(Body::from(reply.body.to_vec())).expect("reply headers")
}

async fn read_up_to(body: Body, limit: usize) -> Vec<u8> {
    // A larger or broken body is replaced by one that every limit refuses.
    to_bytes(body, limit).await.map_or_else(|_| vec![b' '; limit], Vec::from)
}

/// config/project.json, with the host's overrides.
fn project(root: &Path) -> Result<ApiConfig, String> {
    let env = |k: &str| std::env::var(k).ok();
    let file = std::fs::read_to_string(root.join("config/project.json")).map_err(|_| "cannot read config/project.json")?;
    let file = parse_yaml(&file)?;
    let text = |var: &str, key: &str| env(var).or_else(|| file.get(key)?.as_str().map(str::to_owned)).filter(|s| !js::trim(s).is_empty()).ok_or(format!("invalid config/project.json: {key}"));
    let d = ApiConfig::default();
    Ok(ApiConfig {
        site_origin: text("SITE_ORIGIN", "siteOrigin")?, api_base: text("API_BASE", "apiBase")?, protocol_version: text("PROTOCOL_VERSION", "protocolVersion")?,
        content_repo: text("CONTENT_REPO", "contentRepo")?, minisign_pubkey: text("MINISIGN_PUBKEY", "minisignPubkey").ok(),
        exception_template: file.get("exceptionTemplate").and_then(Value::as_str).filter(|s| !s.is_empty()).map_or(d.exception_template.clone(), str::to_owned),
        admin_http_controls: env("ADMIN_HTTP_CONTROLS").as_deref() == Some("1"),
        job_quota_per_day: env("JOB_QUOTA_PER_DAY").map_or(Ok(d.job_quota_per_day), |s| s.parse().map_err(|_| "invalid environment variable JOB_QUOTA_PER_DAY"))?,
        ..d
    })
}

fn start() -> Result<(Server, u16), String> {
    let env = |k: &str| std::env::var(k).ok().filter(|v| !v.is_empty());
    let need = |k: &str| env(k).ok_or(format!("missing required environment variable {k}"));
    let t = Instant::now();
    let root = PathBuf::from(need("CONTENT_ROOT")?);
    let db = PathBuf::from(need("DB_PATH")?);
    let port = env("PORT").map_or(Ok(8080), |p| p.parse().map_err(|_| "invalid environment variable PORT"))?;
    let secrets = ApiSecrets { internal_hmac_key: need("INTERNAL_HMAC_KEY")?, address_hash_key: need("ADDRESS_HASH_KEY")?, bot_request_key: need("BOT_REQUEST_KEY")? };
    let now = env("FIXED_NOW").map(|s| js::parse_date(&s).ok_or("invalid environment variable FIXED_NOW")).transpose()?;
    let content = Content {
        policy: loader::load_policy(&root)?.into(), governance: loader::load_governance(&root)?.into(), repo: Some(loader::load_repo(&root)?.into()),
        repo_root: root.to_string_lossy().into(),
    };
    let host = System { now };
    let flags = Flags { started_at: js::iso(host.now()), issue_filer_absence: Some("unconfigured".into()), ..Default::default() };
    let writer = open_db(Some(&db)).map_err(|e| format!("{e:?}"))?;
    let threads = std::thread::available_parallelism().map_or(4, usize::from);
    let readers = (0..threads).map(|_| open_reader(&db)).collect::<Result<_, _>>().map_err(|e| format!("{e:?}"))?;
    let app = Arc::new(App::new(Box::new(host), Box::new(NoClients), Box::new(DiskLoader), project(&root)?, secrets, flags, content));
    eprintln!("content and database ready after {:.1?}", t.elapsed());
    Ok((Server { app, writer, readers, next: AtomicUsize::new(0) }, port))
}

fn main() {
    let (server, port) = start().unwrap_or_else(|e| {
        eprintln!("task api failed to start: {e}");
        std::process::exit(1)
    });
    let router = Router::new().fallback(handle).with_state(Arc::new(server));
    // Deeply nested JSON needs more stack than the default. Waiting writers hold a thread each.
    let runtime = tokio::runtime::Builder::new_multi_thread().enable_all().thread_stack_size(16 << 20).max_blocking_threads(256).build().unwrap();
    runtime.block_on(async {
        // An experiment: never on a public address.
        let l = tokio::net::TcpListener::bind(("127.0.0.1", port)).await.expect("bind");
        println!("task api listening on {}", l.local_addr().unwrap());
        axum::serve(l, router).with_graceful_shutdown(async { let _ = tokio::signal::ctrl_c().await; }).await.unwrap();
    });
}
