//! Cache in front of the snapshot build: one build at a time, and no request waits for a rebuild while a recent enough body
//! exists. Mirrors api/src/snapshot-service.ts, `snapshotResponse` of api/src/app.ts and the snapshot job of api/src/read-worker.ts.
//!
//! TypeScript builds in a worker thread over a read-only connection. Here a thread builds over one of the readers. What the
//! build finds missing in the audit log is written afterwards, over the writer.
use crate::{app::share_large_body, context::{App, Ctx}, db::Db, http_boundary::Reply, js::{self, Ms}, people::record_throughput_changes, snapshot::build_snapshot, util::Res};
use flate2::{Compression, write::GzEncoder};
use parking_lot::{Condvar, Mutex};
use std::{io::Write, sync::Arc};

/// A body is refreshed once it is this old, as with the in-process cache (REQ-604).
pub const TTL: Ms = 15_000;
/// A body older than this is not served while a build can still replace it. The site build accepts up to 5 minutes.
const MAX_STALE: Ms = 60_000;
const RETRY: Ms = 5_000;

pub struct BuiltSnapshot {
    raw: Arc<[u8]>,
    gzip: Arc<[u8]>,
    built_at: Ms,
}

#[derive(Default)]
struct State {
    good: Option<Arc<BuiltSnapshot>>,
    building: bool,
    retry_at: Ms,
}

type Open = Box<dyn Fn() -> Db + Send + Sync>;

pub struct SnapshotService {
    state: Mutex<State>,
    built: Condvar,
    /// A read-only connection for a build.
    pub reader: Open,
    pub writer: Open,
}

impl SnapshotService {
    pub fn new(reader: Open, writer: Open) -> SnapshotService {
        SnapshotService { state: Mutex::default(), built: Condvar::new(), reader, writer }
    }

    /// The current body. None only when there is none to serve and building one failed. Call it without holding a connection.
    pub fn get(app: &Arc<App>) -> Option<Arc<BuiltSnapshot>> {
        let (service, now) = (app.snapshots.get()?, app.host.now());
        let mut s = service.state.lock();
        if let Some(good) = s.good.clone() {
            let age = now - good.built_at;
            if age < TTL || (now < s.retry_at && !s.building) {
                return Some(good);
            }
            service.refresh(app, &mut s, now);
            if age < MAX_STALE {
                return Some(good);
            }
        } else {
            service.refresh(app, &mut s, now);
        }
        while s.building {
            service.built.wait(&mut s);
        }
        s.good.clone()
    }

    fn refresh(&self, app: &Arc<App>, s: &mut State, now: Ms) {
        if s.building {
            return;
        }
        s.building = true;
        let app = app.clone();
        // Nested JSON needs more stack than the default.
        let started = std::thread::Builder::new().name("snapshot".into()).stack_size(16 << 20).spawn(move || {
            let Some(service) = app.snapshots.get() else { return };
            let out = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| build(&app, service, now)));
            let mut s = service.state.lock();
            match out {
                Ok(Ok(body)) => s.good = Some(Arc::new(body)),
                failed => {
                    s.retry_at = app.host.now() + RETRY;
                    eprintln!("ALERT api-worker-failed {{\"stage\":\"read-snapshot\"}} {}", failed.err().map_or("build failed", |_| "panic"));
                }
            }
            s.building = false;
            service.built.notify_all();
        });
        if started.is_err() {
            (s.building, s.retry_at) = (false, now + RETRY);
        }
    }
}

fn build(app: &Arc<App>, service: &SnapshotService, now: Ms) -> Res<BuiltSnapshot> {
    let ctx = app.ctx((service.reader)()).deferring_throughput_audit(now);
    // Every table is read from the same committed state: that of the content. The server's readers begin that way; the replay gives
    // an ordinary connection.
    let alone = !ctx.db.is_reader();
    if alone {
        ctx.db.batch("BEGIN")?;
    }
    let out = build_snapshot(&ctx, 500, false);
    if alone {
        ctx.db.batch("COMMIT")?;
    }
    let raw = js::Utf8::into_utf8(js::stringify(&out?));
    let people = ctx.deferred_throughput();
    drop(ctx);
    let mut gz = GzEncoder::new(Vec::with_capacity(raw.len() / 6), Compression::new(4));
    let gzip = gz.write_all(&raw).and_then(|()| gz.finish()).map_err(|e| crate::util::Error::Internal(format!("gzip: {e}")))?;
    if !people.is_empty() {
        // The next read that sees the change reports it again.
        if let Err(e) = record_throughput_changes(&app.ctx((service.writer)()), &people) {
            eprintln!("snapshot: throughput audit: {e:?}");
        }
    }
    Ok(BuiltSnapshot { raw: raw.into(), gzip: gzip.into(), built_at: now })
}

/// `snapshotResponse`
pub fn reply(s: &BuiltSnapshot, accept_encoding: Option<&str>, now: Ms) -> Reply {
    let gzip = accepts_gzip(accept_encoding.unwrap_or(""));
    let max_age = (TTL - (now - s.built_at)).div_euclid(1000).max(0);
    let r = Reply { body: if gzip { s.gzip.clone() } else { s.raw.clone() }, ..Reply::new(200, "application/json", "") }
        .header("cache-control", format!("public, max-age={max_age}")).header("vary", "Accept-Encoding");
    share_large_body(if gzip { r.header("content-encoding", "gzip") } else { r })
}

/// Whether an Accept-Encoding header allows gzip.
fn accepts_gzip(header: &str) -> bool {
    let mut any = false;
    for part in header.split(',') {
        let part = part.to_lowercase();
        let mut words = part.split(';').map(js::trim);
        let coding = words.next().unwrap_or("");
        let q = words.find_map(|p| p.strip_prefix("q=").filter(|n| !n.is_empty() && n.bytes().all(|b| b.is_ascii_digit() || b == b'.')));
        let ok = q.is_none_or(|q| js::to_number(q) > 0.0);
        match coding { "gzip" => return ok, "*" => any = ok, _ => {} }
    }
    any
}

/// A context over the writer, to build without the service after it failed.
pub fn writer_ctx(ctx: &Ctx) -> Option<Ctx> {
    Some(ctx.app.ctx((ctx.app.snapshots.get()?.writer)()))
}

#[cfg(test)]
mod tests {
    use super::accepts_gzip;

    #[test]
    fn encodings() {
        for (h, want) in [("", false), ("br, gzip", true), ("GZIP;q=0", false), ("gzip;q=0.1", true), ("*", true), ("*;q=0, gzip", true), ("*, gzip;q=0.0", false), ("gzip; x=1; q=0", false), ("gzip;q=.", false), ("br", false)] {
            assert_eq!(accepts_gzip(h), want, "{h}");
        }
    }
}
