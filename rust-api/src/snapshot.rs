//! The public snapshot, the protocol and the status. Mirrors api/src/snapshot.ts.
//! Ported so far: `protocolInfo`, `lastSignedProtocolVersion`, `statusObject`, `followUpItems`. The rest belongs to part 9.
use crate::{
    checker::{follow_ups::{derive_follow_ups, follow_up_views}, minisign::{MinisignKey, effective_keyring, minisign_verify_keyring, protocol_date}, model::RepoContent},
    context::Ctx, controls::{mode, pauses}, js, util::{Object, Res, sha256}, window::window_status,
};
use parking_lot::Mutex;
use regex::Regex;
use serde_json::{Value, json};
use std::{fs, path::Path, sync::{Arc, LazyLock, Weak}};

/// The key ID of a signature that verifies.
fn verifies(ctx: &Ctx, bytes: &[u8], signature: &str) -> Option<String> {
    let keys = effective_keyring(ctx.config.minisign_keys.clone(), ctx.config.minisign_pubkey.as_deref());
    minisign_verify_keyring(bytes, signature, &keys, protocol_date(&String::from_utf8_lossy(bytes)).as_deref()).ok()
}

/// The `Version: X.Y.Z` header of a protocol text, or None.
pub fn protocol_text_version(text: &str) -> Option<String> {
    static VERSION: LazyLock<Arc<regress::Regex>> = LazyLock::new(|| js::regex(r"^Version:\s*(\d+\.\d+\.\d+)\s*$", "m").unwrap());
    let head = text.split('\n').take(12).collect::<Vec<_>>().join("\n");
    VERSION.find(&head).map(|m| head[m.group(1).unwrap()].to_owned())
}

#[derive(Clone, Debug, serde::Serialize)]
pub struct ProtocolInfo {
    pub version: String,
    pub text: String,
    pub sha256: String,
    pub minisign_signature: Option<String>,
    pub minisign_key_id: Option<String>,
    pub url: String,
}

/// A protocol version's text, hash and minisign signature. The signature is returned only when it verifies against
/// these exact bytes with the configured key (so a signature left over from an earlier text is never served as this
/// version's). A signature may sit beside the file or in the per-release copy `versions/protocol-v<v>.txt.minisig`.
///
/// The version is the one the served text names in its header, never only the configured one: content sync (ADR 0031)
/// moves `protocol/protocol.txt` to a new release while `config.protocol_version` keeps its boot value until the API
/// restarts (issues 855, 908). A named version is served from its own copy in `protocol/versions/`, and from
/// `protocol/protocol.txt` only when that file's header names it. A text without a parsable header falls back to the
/// configured version.
pub fn protocol_info(ctx: &Ctx, version: &str) -> Res<Option<ProtocolInfo>> {
    if version.is_empty() || !version.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'.' || b == b'-') {
        return Ok(None);
    }
    const CURRENT: &str = "protocol/protocol.txt";
    let latest = version == "latest";
    let own = [format!("protocol/versions/protocol-v{version}.txt"), format!("protocol/versions/{version}/protocol.txt")];
    let root = Path::new(&*ctx.repo_root);
    for rel in own.iter().filter(|_| !latest).map(String::as_str).chain([CURRENT]) {
        let path = root.join(rel);
        if !path.exists() {
            continue;
        }
        let bytes = read(&path)?;
        let text = String::from_utf8_lossy(&bytes).into_owned();
        let named = protocol_text_version(&text);
        let v = if latest { named.clone().unwrap_or_else(|| ctx.config.protocol_version.clone()) } else { version.to_owned() };
        // Never serve another release's text under this version's name.
        if named.as_ref().is_some_and(|n| *n != v) || (named.is_none() && rel == CURRENT && v != ctx.config.protocol_version) {
            continue;
        }
        let mut signed = None;
        for file in [root.join(format!("{rel}.minisig")), root.join(format!("protocol/versions/protocol-v{v}.txt.minisig"))] {
            if signed.is_none() && file.exists() {
                let signature = String::from_utf8_lossy(&read(&file)?).into_owned();
                signed = verifies(ctx, &bytes, &signature).map(|key| (signature, key));
            }
        }
        let (minisign_signature, minisign_key_id) = signed.unzip();
        let url = format!("https://github.com/{}/blob/protocol-v{v}/protocol/protocol.txt", ctx.config.content_repo);
        return Ok(Some(ProtocolInfo { version: v, sha256: sha256(&text), text, minisign_signature, minisign_key_id, url }));
    }
    Ok(None)
}

fn read(path: &Path) -> Res<Vec<u8>> {
    fs::read(path).map_err(|e| crate::util::Error::Internal(format!("{}: {e}", path.display())))
}

/// What the last scan read, and what it found.
struct SignedVersion {
    repo_root: Arc<str>,
    repo: Option<Weak<RepoContent>>,
    keys: Vec<MinisignKey>,
    pubkey: Option<String>,
    version: Option<String>,
}

#[derive(Default)]
struct SignedVersionMemo(Mutex<Option<SignedVersion>>);

/// Highest released version whose `versions/protocol-v<v>.txt.minisig` verifies against its own file, or None.
/// /status and MCP call this on every request; the directory scan and minisign checks only rerun when the content
/// checkout (repo_root or the imported repo) or the configured keyring changes.
pub fn last_signed_protocol_version(ctx: &Ctx) -> Res<Option<String>> {
    let memo = ctx.app.state.get(SignedVersionMemo::default);
    let repo = ctx.repo.as_ref().map(Arc::downgrade);
    let same_repo = |known: &Option<Weak<RepoContent>>| match (known, &repo) { (Some(a), Some(b)) => a.ptr_eq(b), (None, None) => true, _ => false };
    if let Some(m) = memo.0.lock().as_ref()
        && m.repo_root == ctx.repo_root && same_repo(&m.repo) && m.keys == ctx.config.minisign_keys && m.pubkey == ctx.config.minisign_pubkey
    {
        return Ok(m.version.clone());
    }
    let version = scan_signed_protocol_version(ctx)?;
    *memo.0.lock() = Some(SignedVersion {
        repo_root: ctx.repo_root.clone(), repo, keys: ctx.config.minisign_keys.clone(), pubkey: ctx.config.minisign_pubkey.clone(), version: version.clone(),
    });
    Ok(version)
}

fn scan_signed_protocol_version(ctx: &Ctx) -> Res<Option<String>> {
    static SIGNATURE: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^(protocol-v([0-9]+)\.([0-9]+)\.([0-9]+)\.txt)\.minisig$").unwrap());
    let dir = Path::new(&*ctx.repo_root).join("protocol/versions");
    let mut signed: Vec<[f64; 3]> = vec![];
    for entry in fs::read_dir(&dir).into_iter().flatten().flatten() {
        let name = entry.file_name().to_string_lossy().into_owned();
        let Some(m) = SIGNATURE.captures(&name) else { continue };
        let file = dir.join(&m[1]);
        if file.exists() && verifies(ctx, &read(&file)?, &String::from_utf8_lossy(&read(&entry.path())?)).is_some() {
            signed.push([2, 3, 4].map(|i| js::to_number(&m[i])));
        }
    }
    signed.sort_by(|a, b| b.partial_cmp(a).unwrap());
    Ok(signed.first().map(|v| v.map(js::number_text).join(".")))
}

pub fn status_object(ctx: &Ctx) -> Res<Value> {
    let now = ctx.now_iso();
    let m = mode(ctx)?;
    let proto = protocol_info(ctx, "latest")?;
    let mut out = Object::new();
    // Active task window (ADR 0041): how many windowed tasks are on offer, active and waiting. No key while it is off.
    if let Some(window) = window_status(ctx)? {
        out.insert("task_window".into(), window);
    }
    // A key that the policy does not have is left out.
    let policy = |keys: &[(&str, &[&str])]| -> Value { keys.iter().filter_map(|(k, path)| Some(((*k).to_owned(), ctx.policy.at(path)?.clone()))).collect::<Object>().into() };
    let mut limits = policy(&[("tiers", &["tiers", "tiers"]), ("rates", &["rates"])]);
    limits["leases"] = policy(&[
        ("ttl_hours", &["leases", "ttl_hours"]), ("max_extensions", &["leases", "max_extensions"]), ("grace_minutes", &["leases", "grace_minutes"]), ("hoarding", &["leases", "hoarding"]),
    ]);
    let (version, url) = proto.as_ref().map_or((ctx.config.protocol_version.as_str(), ""), |p| (p.version.as_str(), p.url.as_str()));
    let rest = json!({
        "generated_at": now,
        "components": [
            { "name": "task-api", "state": match m.as_str() { "normal" => "ok", "paused" => "paused", _ => "degraded" } },
            { "name": "leasing", "state": match m.as_str() { "paused" => "paused", "degraded-no-leases" => "degraded", _ => "ok" } },
        ],
        "mode": m,
        "pauses": pauses(ctx)?,
        "protocol": {
            "version": version, "sha256": proto.as_ref().map_or("", |p| &p.sha256), "minisign_pubkey": ctx.config.minisign_pubkey, "url": url,
            "minisign_signed": proto.as_ref().is_some_and(|p| p.minisign_signature.as_ref().is_some_and(|s| !s.is_empty())),
            "minisign_key_id": proto.as_ref().and_then(|p| p.minisign_key_id.as_ref()), "last_signed_version": last_signed_protocol_version(ctx)?,
        },
        "limits": limits,
        "budget": { "github_api": {}, "llm_month_usd": 0, "llm_cap_usd": 1000, "job_hours_today": 0, "job_hours_cap": 40 },
        "repo": { "size_mb": null, "commits_per_day": null, "open_prs": ctx.db.count("SELECT COUNT(*) AS n FROM prs WHERE state = 'open'", [])? },
        "incidents": [],
    });
    if let Value::Object(rest) = rest {
        out.extend(rest);
    }
    Ok(out.into())
}

/// Every follow-up, enveloped. `boundary`: None draws one, when there is content.
pub fn follow_up_items(ctx: &Ctx, boundary: Option<&str>) -> Vec<Value> {
    ctx.repo.as_ref().map(|repo| follow_up_views(ctx, &derive_follow_ups(repo), boundary)).unwrap_or_default()
}
