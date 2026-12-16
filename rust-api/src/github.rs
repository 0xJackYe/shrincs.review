//! GitHub access goes only through these calls (sign-in App 0: device flow + web flow, no repo permissions).
//! Mirrors the `GitHubClient` interface of api/src/github.ts. Not ported: the client itself, `HttpGitHubClient` (part 11).
use crate::{context::Ctx, js::{self, Ms}, util::{Object, Res}};
use serde::Deserialize;
use serde_json::{Value, json};

/// GitHub device flow interval and expiry are in seconds.
#[derive(Deserialize)]
pub struct DeviceFlowStart {
    pub device_code: String,
    pub user_code: String,
    pub verification_uri: String,
    pub interval: i64,
    pub expires_in: i64,
}

#[derive(Deserialize)]
#[serde(tag = "status", rename_all = "snake_case")]
pub enum DeviceFlowPoll {
    Pending,
    SlowDown { interval: i64 },
    Denied,
    Expired,
    Ok { token: String },
}

#[derive(Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Viewer {
    pub database_id: i64,
    pub login: String,
    /// ISO
    pub created_at: String,
    /// Public contribution counts (commits, PRs, issues, reviews) keyed by calendar month "YYYY-MM". Stored and shown as
    /// tier inputs; since tiers-3 they do not gate entry (only the account age does, policy/tiers.yaml `entry_bar`).
    pub contributions_by_month: Object,
}

pub fn start_device_flow(ctx: &Ctx) -> Res<DeviceFlowStart> {
    Ctx::decode(ctx.call("github", "startDeviceFlow", &[])?)
}
pub fn poll_device_flow(ctx: &Ctx, device_code: &str) -> Res<DeviceFlowPoll> {
    Ctx::decode(ctx.call("github", "pollDeviceFlow", &[device_code.into()])?)
}
/// Browser web flow (maintainers, badge confirmations): authorize URL for a given state value.
pub fn web_authorize_url(ctx: &Ctx, state: &str) -> Res<String> {
    Ctx::decode(ctx.call("github", "webAuthorizeUrl", &[state.into()])?)
}
/// The user token, or None when GitHub refuses the code.
pub fn exchange_web_code(ctx: &Ctx, code: &str) -> Res<Option<String>> {
    let v = ctx.call("github", "exchangeWebCode", &[code.into()])?;
    Ok(v.get("token").and_then(Value::as_str).map(str::to_owned))
}
/// GraphQL viewer query with contributionsCollection over the given window. The token is discarded after.
pub fn fetch_viewer(ctx: &Ctx, token: &str, from: Ms, to: Ms) -> Res<Viewer> {
    Ctx::decode(ctx.call("github", "fetchViewer", &[token.into(), json!(js::iso(from)), json!(js::iso(to))])?)
}
/// Public data for a known login (Recheck tier), with a server-side read credential and no user token (ADR 4004).
pub fn fetch_user(ctx: &Ctx, login: &str, from: Ms, to: Ms) -> Res<Viewer> {
    Ctx::decode(ctx.call("github", "fetchUser", &[login.into(), json!(js::iso(from)), json!(js::iso(to))])?)
}
