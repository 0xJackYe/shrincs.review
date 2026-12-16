//! The API server. Mirrors `import.meta.main` of api/src/server.ts; see server.rs, and api_config.rs for the environment.
#[global_allocator]
static ALLOC: mimalloc::MiMalloc = mimalloc::MiMalloc;

use shrincs_api::{api_config::load_api_config, server::{BLOCKING_THREADS, Parts, print, serve}};
use tokio::signal::unix::{SignalKind, signal};

/// The first SIGTERM or SIGINT. Later ones are handled too, so that they do not end the process in the middle of the shutdown.
fn signals() -> impl Future<Output = &'static str> + Send + 'static {
    let mut term = signal(SignalKind::terminate()).expect("signal handler");
    let mut int = signal(SignalKind::interrupt()).expect("signal handler");
    let (first, name) = tokio::sync::oneshot::channel();
    tokio::spawn(async move {
        let mut first = Some(first);
        loop {
            let name = tokio::select! { _ = term.recv() => "SIGTERM", _ = int.recv() => "SIGINT" };
            match first.take() {
                Some(f) => drop(f.send(name)),
                None if name == "SIGTERM" => print("ignoring duplicate SIGTERM during shutdown"),
                None => {}
            }
        }
    });
    async { name.await.unwrap_or("SIGTERM") }
}

fn main() {
    // Deeply nested JSON needs more stack than the default.
    let runtime = tokio::runtime::Builder::new_multi_thread().enable_all().thread_stack_size(16 << 20).max_blocking_threads(BLOCKING_THREADS).build().expect("runtime");
    let out = runtime.block_on(async {
        // First, so that a signal during the startup is seen.
        let signals = signals();
        let env = std::env::vars_os().filter_map(|(k, v)| Some((k.into_string().ok()?, v.into_string().ok()?))).collect();
        serve(load_api_config(&env, &print)?, Parts::default(), signals).await
    });
    // At once: after a missed deadline, handlers may still use the database, and a commit that is cut is rolled back by SQLite.
    std::process::exit(match out {
        Ok(_) => 0,
        Err(e) => {
            eprintln!("task api failed to start: {e}");
            1
        }
    });
}
