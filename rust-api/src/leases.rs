//! Leasing lifecycle (01 §3.2, §4.5, §5.4–5.7, §5.10, §6.2): eligibility, dispatch, heartbeat, extend, notes,
//! release, expiry sweep, submissions and ID reservation. Mirrors api/src/leases.ts.
//! Ported so far: everything that ranks tasks for a person without taking a lease (`peekFirstTask`, for sign-in and /me)
//! the attention list, agent declarations and the public form of a lease. Issuing, claims, heartbeats and the rest belong to part 6; `next_task` starts from
//! `rank_candidates`.
use crate::{
    checker::{envelope::envelope, follow_ups::follow_up_policy, model::{AUTONOMY, MAX_SUBAGENTS, Member}, text::{locale_cmp, tokens}}, context::Ctx, controls::{clusters, mode, paused_scopes}, db::Args,
    dedup::TitleIndex, graveyard_mission::is_misalignment_task, js,
    people::{PersonRow, effective_tier, is_badge, is_conflicted, limits, new_account_allowance, person_row, probation},
    replenish::{is_sourcing, sourcing_progress, sourcing_refusal},
    tasks::{
        AnsweredDuplicates, LIVE_LEASE_SQL, SlotCounts, TaskRow, UNBOUNDED, UNSOLICITED, Withheld, WithheldSets, all_slot_counts, answer_of, answer_record_authors,
        answer_record_lease, answered_duplicate_index, answered_or_pending_task_ids, has_pending_answer, single_answer_kinds, task_duplicate_texts, task_row, withheld_sets,
    },
    throughput::is_schnitzel,
    util::{ApiError, Category, DAY, Error, GUARDRAIL_REASON, HOUR, MIN, Ms, Object, Res, fail, iso, numbers, parse_json, parse_json_or, parse_object, sev_rank, string_array, strings, tier_rank},
    window::task_window,
};
use indexmap::IndexMap;
use regex::Regex;
use rusqlite::params;
use serde_json::{Value, json};
use std::{collections::{HashMap, HashSet}, sync::LazyLock};

crate::row! {
    /// Stored lease, before projecting the agent JSON and related records for the public API.
    pub struct LeaseRow {
        pub id: String,
        pub task: String,
        pub slot: i64,
        pub holder: i64,
        pub kind: String,
        pub agent: String,
        pub issued_at: String,
        pub last_heartbeat_at: String,
        pub expires_at: String,
        pub hard_deadline: String,
        pub extensions_used: i64,
        /// The writer converts an unbounded decimal points_basis to Number; SQLite can store it as REAL.
        pub points_locked: Option<f64>,
        /// "active" | "released" | "expired" | "fulfilled" | "revoked"
        pub state: String,
        pub release_reason: Option<String>,
        pub ended_at: Option<String>,
        pub hb_seq: f64,
        pub ext_seq: f64,
        pub last_checkpoint_at: String,
        pub reassigned_at: Option<String>,
        pub public_reason: Option<String>,
        pub exclusive: i64,
        pub picked: i64,
    }
}

pub fn lease_row(ctx: &Ctx, id: &str) -> Res<Option<LeaseRow>> {
    ctx.db.get("SELECT * FROM leases WHERE id = ?", [id])
}

pub fn is_review_kind(ctx: &Ctx, kind: &str) -> bool {
    ctx.policy.lists(&["leases", "review_kinds"], kind)
}
pub fn is_finding_kind(ctx: &Ctx, kind: &str) -> bool {
    ctx.policy.lists(&["leases", "finding_producing_kinds"], kind)
}

// ---- model families -----------------------------------------------------------------------------

/// Model family = vendor of the declared model (REQ-303, REQ-594). Routed IDs name the host first
/// (`openai/gpt-6.1-sol`, `fireworks-ai/accounts/fireworks/models/deepseek-…`, `claude-agent/opus`), so the model is the
/// last `/` segment; its first token is mapped to its vendor (ADR 0024). Unknown names fall back to that first token.
pub fn model_family(model: &str) -> String {
    let m = model.to_lowercase();
    let m = js::trim(&m);
    let last = m.split('/').rfind(|s| !s.is_empty()).unwrap_or(m);
    let token = last.split(|c: char| matches!(c, '-' | '_' | ':' | '.') || c.is_whitespace()).next().filter(|t| !t.is_empty()).unwrap_or(last);
    match token {
        "claude" | "opus" | "sonnet" | "haiku" => "anthropic",
        "gpt" | "o1" | "o3" | "o4" => "openai",
        "gemini" | "gemma" => "google",
        t => t,
    }.to_owned()
}

/// Every family a declaration touched: the primary model plus its subagents (ADR 0024). Used for the dispatch
/// tie-break only. REQ-594's "families represented" counts the primary `model` alone, so one run with subagents
/// never satisfies it by itself. The primary model's family comes first (`rank_candidates` relies on it).
pub fn declared_families(agent: &Value) -> Vec<String> {
    let subagents = agent.get("subagents").and_then(Value::as_array).into_iter().flatten();
    let mut out: Vec<String> = vec![];
    for m in std::iter::once(agent).chain(subagents).filter_map(|a| a.get("model")?.as_str()).filter(|m| !m.is_empty()) {
        let f = model_family(m);
        if !out.contains(&f) {
            out.push(f);
        }
    }
    out
}

/// Dispatch tie-break weight for a caller (`fams` from `declared_families`, primary first) against the declarations
/// already on a task (ADR 0024): 2 when the primary families clash, 1 when any family either side touched clashes
/// (subagents included), 0 otherwise. Lower sorts first, so a long subagent list never outweighs a primary clash.
pub fn family_clash(fams: &[String], on_task: &[Value]) -> u8 {
    let primary = |a: &Value| a.get("model").and_then(Value::as_str).filter(|m| !m.is_empty()).map(model_family);
    if fams.first().is_some_and(|f| on_task.iter().any(|a| primary(a).as_ref() == Some(f))) {
        return 2;
    }
    u8::from(on_task.iter().flat_map(declared_families).any(|f| fams.contains(&f)))
}

// ---- attention list (REQ-531, REQ-532) --------------------------------------------------------

pub struct AttentionItem {
    pub kind: &'static str,
    pub object: String,
    pub since: String,
    pub blocks_leasing: bool,
    pub detail: Option<String>,
}

impl AttentionItem {
    fn to_json(&self) -> Value {
        let mut v = json!({ "kind": self.kind, "object": self.object, "since": self.since, "blocks_leasing": self.blocks_leasing });
        if let Some(d) = &self.detail {
            v["detail"] = d.as_str().into();
        }
        v
    }
}

/// Newest advisory items returned per kind; `total` gives the full count (the table only grows).
pub const ADVISORY_ITEMS_PER_KIND: i64 = 100;

/// What blocks or needs the person's attention now.
pub fn blocking_obligations(ctx: &Ctx, person: i64) -> Res<Vec<AttentionItem>> {
    let now = ctx.now();
    let block_after = js::number_of(ctx.policy.at(&["leases", "attention_block_hours"])) * HOUR as f64;
    let overdue = |at: &str| js::parse_date(at).is_some_and(|t| (now - t) as f64 > block_after);
    let mut items = vec![];
    let failing = ctx.db.all::<(i64, String)>("SELECT pr, failing_since FROM prs WHERE author = ? AND state = 'open' AND failing_since IS NOT NULL", [person])?;
    for (pr, since) in failing {
        items.push(AttentionItem { kind: "failing-pr", object: format!("PR#{pr}"), blocks_leasing: overdue(&since), since, detail: None });
    }
    let interval = js::number_of(ctx.policy.at(&["leases", "heartbeat_interval_minutes"])) * MIN as f64;
    for l in ctx.db.all::<LeaseRow>("SELECT * FROM leases WHERE holder = ? AND state = 'active'", [person])? {
        let due = if l.expires_at < l.hard_deadline { &l.expires_at } else { &l.hard_deadline };
        if *due <= iso(now) {
            items.push(AttentionItem { kind: "overdue-lease", object: l.id.clone(), since: due.clone(), blocks_leasing: overdue(due), detail: Some("finish or release".into()) });
        } else if js::parse_date(&l.last_heartbeat_at).is_some_and(|t| (now - t) as f64 > 2.0 * interval) {
            items.push(AttentionItem {
                kind: "stale-lease", object: l.id.clone(), since: l.last_heartbeat_at.clone(), blocks_leasing: false, detail: Some("heartbeat or release".into()),
            });
        } else if let Some(st) = stuck_state(ctx, &l, now)?.filter(|st| st.attention) {
            let what = if st.blocked { "last note is an obstacle that says blocked or waiting" } else { "no note or submission progress" };
            items.push(AttentionItem {
                kind: "stuck-lease", object: l.id.clone(), since: st.since, blocks_leasing: false,
                detail: Some(format!("{what}; post progress, submit or release before {} (then released as no-progress)", st.release_at)),
            });
        }
        if let Some(t) = task_row(ctx, &l.task)? && let Some(w) = other_answer_warning(ctx, &t, &l)? {
            items.push(AttentionItem { kind: w.kind, object: l.id.clone(), since: w.since.unwrap_or(l.issued_at), blocks_leasing: false, detail: Some(w.detail.into()) });
        }
    }
    Ok(items)
}

/// GET /me/attention: the blocking list, and shared suggestions for everyone (protocol: optional, never blocking),
/// newest first per kind, capped. The suggestions are left out when `advisory` is false.
pub fn attention(ctx: &Ctx, person: i64, advisory: bool) -> Res<Value> {
    let items: Vec<Value> = blocking_obligations(ctx, person)?.iter().map(AttentionItem::to_json).collect();
    let mut queues = vec![];
    let kinds = if advisory { ctx.db.all::<(String, i64)>("SELECT kind, COUNT(*) AS n FROM advisory GROUP BY kind ORDER BY kind", [])? } else { vec![] };
    for (kind, total) in kinds {
        let list = ctx.db.all::<String>("SELECT object FROM advisory WHERE kind = ? ORDER BY at DESC, object LIMIT ?", params![kind, ADVISORY_ITEMS_PER_KIND])?;
        queues.push(json!({ "kind": kind, "items": list, "total": total }));
    }
    Ok(json!({ "blocking_obligations": items, "advisory_queues": queues }))
}

/// Live early-warning for an active lease holder when another contributor has already answered or opened a PR on the
/// same task (or the task's base_state moved to done by someone else). Never warns about the holder's own PR or record.
pub struct TaskWarning {
    pub kind: &'static str,
    pub detail: &'static str,
    /// Only with `task-already-answered`.
    pub answers: Option<Vec<String>>,
    pub prs: Vec<i64>,
    pub since: Option<String>,
}

impl TaskWarning {
    pub fn to_json(&self) -> Value {
        let mut v = json!({ "kind": self.kind, "detail": self.detail });
        if let Some(a) = &self.answers {
            v["answers"] = json!(a);
        }
        v["prs"] = json!(self.prs);
        if let Some(s) = &self.since {
            v["since"] = s.as_str().into();
        }
        v
    }
}

pub fn other_answer_warning(ctx: &Ctx, t: &TaskRow, l: &LeaseRow) -> Res<Option<TaskWarning>> {
    let done = t.base_state == "done";
    if l.state != "active" || is_misalignment_task(t) || (!done && !ctx.policy.lists(&["dispatch", "single_answer_kinds"], &t.kind)) {
        return Ok(None);
    }
    let merged = ctx.db.all::<(i64, String)>(
        "SELECT pr, MIN(updated_at) AS updated_at FROM (
          SELECT p.pr AS pr, p.updated_at AS updated_at
          FROM submissions s JOIN leases l2 ON l2.id = s.lease JOIN prs p ON p.pr = s.pr
          WHERE l2.task = ?1 AND l2.id != ?2 AND (s.closing = 1 OR s.finding_id IS NOT NULL) AND p.state = 'merged'
          UNION ALL
          SELECT p.pr AS pr, p.updated_at AS updated_at
          FROM prs p JOIN leases l2 ON l2.id = p.lease
          WHERE l2.task = ?1 AND l2.id != ?2 AND p.state = 'merged'
        ) GROUP BY pr ORDER BY pr", [&t.id, &l.id],
    )?;
    let own_merged = ctx.db.exists(
        "SELECT p.pr FROM prs p
        WHERE p.state = 'merged' AND (
          p.lease = ?1
          OR p.pr IN (SELECT s.pr FROM submissions s WHERE s.lease = ?1 AND (s.closing = 1 OR s.finding_id IS NOT NULL))
        ) LIMIT 1", [&l.id],
    )?;
    let ans = answer_of(ctx, &t.id, &t.kind)?;
    let is_own = |r: &String| match answer_record_lease(ctx, r) {
        Some(lease) => lease == l.id,
        // Records with an optional `lease` field (e.g. graveyard) may omit it; fall back to author match.
        None => answer_record_authors(ctx, r).contains(&l.holder),
    };
    let (own, other): (Vec<String>, Vec<String>) = ans.as_ref().map(|a| a.records.clone()).unwrap_or_default().into_iter().partition(is_own);
    // Never warn a holder whose own PR or record for this lease already merged (including multi-slot reviews on quorum).
    if own_merged || !own.is_empty() {
        return Ok(None);
    }
    let other_lease = ans.as_ref().is_some_and(|a| a.leases.iter().any(|id| *id != l.id));
    if done || !merged.is_empty() || !other.is_empty() || other_lease {
        let state_at = if done {
            ctx.db.get::<String>("SELECT at FROM audit WHERE object = ? AND op = 'task.state' AND new_state = 'done' ORDER BY seq DESC LIMIT 1", [&t.id])?
        } else { None };
        let times = merged.iter().map(|r| r.1.clone()).chain(ans.and_then(|a| a.merged_at)).chain(state_at);
        return Ok(Some(TaskWarning {
            kind: "task-already-answered", detail: "this task is already answered/done; stop and release with reason already-reported", since: times.filter(|s| !s.is_empty()).min(),
            answers: Some(other), prs: merged.into_iter().map(|r| r.0).collect(),
        }));
    }
    let open = ctx.db.all::<(i64, String)>(
        "SELECT pr, MIN(updated_at) AS updated_at FROM (
          SELECT s.pr AS pr, COALESCE(p.updated_at, s.at) AS updated_at
          FROM submissions s JOIN leases l2 ON l2.id = s.lease LEFT JOIN prs p ON p.pr = s.pr
          WHERE l2.task = ?1 AND l2.id != ?2 AND (s.closing = 1 OR s.finding_id IS NOT NULL) AND COALESCE(p.state, 'open') = 'open'
          UNION ALL
          SELECT p.pr AS pr, p.updated_at AS updated_at
          FROM prs p JOIN leases l2 ON l2.id = p.lease
          WHERE l2.task = ?1 AND l2.id != ?2 AND p.state = 'open'
        ) GROUP BY pr ORDER BY pr", [&t.id, &l.id],
    )?;
    Ok((!open.is_empty()).then(|| TaskWarning {
        kind: "answer-in-review", detail: "another pull request is already open for this task; review before continuing", answers: None,
        since: open.iter().map(|r| r.1.clone()).filter(|s| !s.is_empty()).min(), prs: open.into_iter().map(|r| r.0).collect(),
    }))
}

// ---- stuck leases (session 21) ----------------------------------------------------------------

pub struct StuckState {
    /// The last note says blocked or waiting; otherwise there was no progress.
    pub blocked: bool,
    /// When the lease became stuck: its last blocked/waiting note, or `no_progress_minutes` after its last progress.
    pub since: String,
    pub attention: bool,
    pub release: bool,
    pub release_at: String,
}

/// Whether an active lease is stuck (policy leases.stuck). Progress is a note that does not say blocked/waiting, or a
/// linked submission; heartbeats are not progress. A note says blocked only when its type is in `blocked_note_types`
/// (policy: `obstacle`; absent = every type) and its text matches `blocked_note_pattern`, so a progress note such as
/// "no longer blocked" is progress (issue 356). None when the rule is off, the lease has a submission, or it is not
/// stuck yet.
pub fn stuck_state(ctx: &Ctx, l: &LeaseRow, now: Ms) -> Res<Option<StuckState>> {
    let Some(rule) = ctx.policy.at(&["leases", "stuck"]).filter(|r| js::truthy(Some(r)) && l.state == "active") else { return Ok(None) };
    if ctx.db.exists("SELECT 1 AS x FROM submissions WHERE lease = ? LIMIT 1", [&l.id])? {
        return Ok(None);
    }
    let minutes = |k: &str| (js::number_of(rule.get(k)) * MIN as f64) as i64;
    let notes = ctx.db.all::<(String, String, String)>("SELECT type, content, at FROM notes WHERE lease = ? ORDER BY seq", [&l.id])?;
    let pattern = rule.get("blocked_note_pattern").and_then(Value::as_str).unwrap_or("undefined");
    let pattern = js::regex(pattern, "i").ok_or_else(|| Error::Internal("leases.stuck.blocked_note_pattern: invalid".into()))?;
    let types = rule.get("blocked_note_types").filter(|t| js::truthy(Some(t)));
    let says_blocked = notes.last().filter(|(kind, content, _)| types.is_none_or(|t| strings(Some(t)).contains(kind)) && pattern.find(content).is_some());
    let since = match says_blocked {
        Some((_, _, at)) => js::parse_date(at),
        None => {
            // A question accepted under a question-sourcing lease is progress too (ADR 0040): it stands in for a note.
            // Outage-recovery grace (`applyWorkerOutageGrace`, issue #28884) also advances the no-progress baseline.
            let grace = ctx.db.get_meta(&format!("outage_grace:{}", l.id))?.filter(|g| !g.is_empty());
            let last = std::iter::once(l.issued_at.clone()).chain(grace).chain(notes.iter().map(|n| n.2.clone())).chain(sourcing_progress(ctx, &l.id)?).max();
            last.and_then(|at| js::parse_date(&at)).map(|at| at + minutes("no_progress_minutes"))
        }
    };
    let Some(since) = since.filter(|s| now >= *s) else { return Ok(None) };
    let release_at = since + minutes("release_after_minutes");
    Ok(Some(StuckState {
        blocked: says_blocked.is_some(), since: iso(since), attention: now >= since + minutes("attention_after_minutes"), release: now >= release_at, release_at: iso(release_at),
    }))
}

// ---- eligibility (REQ-542, REQ-593) -------------------------------------------------------------

/// Tool names are free text on both sides: tasks say "Python 3" or "regtest node built from PIN-R1-net-node", profiles
/// say "python" or "regtest". Exact matching hid such tasks from everyone whose profile used another spelling. A tool
/// is compared by a key: the known tools the protocol names (3.6) and the node a regtest task needs are matched by
/// keyword (the first that matches), anything else by its lower-case words. From pull request 1209.
pub fn tool_key(name: &str) -> String {
    static KEYWORDS: LazyLock<Vec<(Regex, &str)>> = LazyLock::new(|| {
        [(r"\bpython\b|\bpython ?[0-9]", "python"), (r"\bregtest\b", "regtest"), (r"\brust\b|\bcargo\b", "rust"), (r"\blean\b", "lean"), (r"\brocq\b|\bcoq\b", "rocq"), (r"\bbun\b", "bun")]
            .map(|(re, key)| (Regex::new(&re.replace(r"\b", r"(?-u:\b)")).unwrap(), key)).into()
    });
    static OTHER: LazyLock<Regex> = LazyLock::new(|| Regex::new("[^a-z0-9]+").unwrap());
    let s = name.to_lowercase();
    let s = js::trim(&s);
    KEYWORDS.iter().find(|(re, _)| re.is_match(s)).map_or_else(|| OTHER.replace_all(s, " ").trim().to_owned(), |(_, key)| (*key).to_owned())
}

/// What a person can work on.
#[derive(Default, serde::Deserialize)]
#[serde(default)]
pub struct Capability {
    pub tracks: Vec<String>,
    pub tools: Vec<String>,
}

/// The stored profile, with the lists of a request's `profile` in place of its own.
pub fn capability_of(p: &PersonRow, request: Option<&Value>) -> Capability {
    let stored = parse_object(&p.capability);
    let list = |k: &str| string_array(request.and_then(|r| r.get(k))).or_else(|| string_array(stored.get(k))).unwrap_or_default();
    Capability { tracks: list("tracks"), tools: list("tools") }
}

/// The person's leases and links, read once for a pass over many tasks.
pub struct EligibilityPreload {
    holder_active_or_fulfilled: HashSet<String>,
    holder_any: HashSet<String>,
    badge_held: bool,
    clusters: Vec<Vec<i64>>,
}

pub fn preload_eligibility(ctx: &Ctx, person: i64) -> Res<EligibilityPreload> {
    let rows = ctx.db.all::<(String, String)>("SELECT task, state FROM leases WHERE holder = ?", [person])?;
    Ok(EligibilityPreload {
        holder_active_or_fulfilled: rows.iter().filter(|r| r.1 == "active" || r.1 == "fulfilled").map(|r| r.0.clone()).collect(),
        holder_any: rows.into_iter().map(|r| r.0).collect(), badge_held: is_badge(ctx, person), clusters: clusters(ctx)?,
    })
}

/// Why `p` cannot take task `t`, or None. Callers that ask about one task make the preload for it.
pub fn ineligible(ctx: &Ctx, p: &PersonRow, t: &TaskRow, cap: &Capability, on_probation: bool, conflicted: bool, pre: &EligibilityPreload) -> Res<Option<String>> {
    let no = |reason: &str| Ok(Some(reason.to_owned()));
    // Launch switch (ADR 0032): every kind and slot is open to T1+; the task keeps its min_tier for later.
    let min = ["T0", "T1", "T2", "T3", "T4", "T5"].iter().position(|x| *x == t.min_tier).unwrap_or(1) as i64;
    let need = if ctx.policy.on(&["tiers", "launch_open_tiers"]) { min.min(1) } else { min };
    if tier_rank(effective_tier(ctx, p)) < need {
        return no("tier");
    }
    if conflicted && t.kind != UNSOLICITED {
        return no("conflict");
    }
    if on_probation && is_finding_kind(ctx, &t.kind) {
        return no("probation");
    }
    if t.skill_track != "general" && !cap.tracks.contains(&t.skill_track) {
        return no("track");
    }
    let have: HashSet<String> = cap.tools.iter().map(|x| tool_key(x)).collect();
    if strings(Some(&parse_json(Some(&t.tools)))).iter().map(|x| tool_key(x)).any(|x| x != "none" && !have.contains(&x)) {
        return no("tools");
    }
    if t.kind == UNSOLICITED {
        let limit = |k: &str| ctx.policy.num(&["dispatch", "unsolicited_finding_limits", k]).filter(|n| *n >= 0.0);
        if let Some(max) = limit("max_concurrent_per_person") {
            let sql = format!("SELECT COUNT(*) AS n FROM leases l, (SELECT ? AS now) clock WHERE l.holder = ? AND l.task = ? AND {LIVE_LEASE_SQL}");
            if ctx.db.count(&sql, params![ctx.now_iso(), p.id, UNSOLICITED])? as f64 >= max {
                return no("limit:unsolicited-concurrent");
            }
        }
        if let Some(max) = limit("max_per_person_per_hour") {
            let n = ctx.db.count("SELECT COUNT(*) AS n FROM leases WHERE holder = ? AND task = ? AND issued_at > ?", params![p.id, UNSOLICITED, iso(ctx.now() - HOUR)])?;
            if n as f64 >= max {
                return no("limit:unsolicited-hourly");
            }
        }
        return Ok(None);
    }
    let authors = numbers(Some(&parse_json(Some(&t.subject_authors))));
    let in_cluster = || pre.clusters.iter().any(|m| m.contains(&p.id) && authors.iter().any(|a| m.contains(a)));
    let subject = t.subject.as_deref().unwrap_or("");
    // ADR 0033: a follow-up's auto task is for others; the asker (subject_authors) cannot claim it.
    // The same holds for an implementer's focus task (`<IMN>#focus`, ADR 0025 item 8) and for a question put to the
    // swarm (`<ASK>#question`, ADR 0039).
    if t.synthetic == 1 && (subject.starts_with("LEAD-auto-") || subject.ends_with("#focus") || subject.ends_with("#question") || is_misalignment_task(t)) {
        if authors.contains(&p.id) {
            return no("independence:own-question");
        }
        if in_cluster() {
            return no("independence:flagged-cluster");
        }
    }
    // Question sourcing (ADR 0040): one person holds few sourcing leases at once and per day (`dispatch.replenish`).
    if let Some(why) = sourcing_refusal(ctx, p.id, t)? {
        return no(why);
    }
    let review = is_review_kind(ctx, &t.kind);
    if if review { &pre.holder_any } else { &pre.holder_active_or_fulfilled }.contains(&t.id) {
        return no("independence:already-holds-slot");
    }
    if !review {
        return Ok(None);
    }
    if authors.contains(&p.id) {
        return no("independence:own-work");
    }
    // A second look or escalation needs independent reviewers: nobody who already reviewed this finding.
    if let Some(finding) = subject.strip_suffix("#second-look").or_else(|| subject.strip_suffix("#escalation")) {
        let before = ctx.db.count("SELECT COUNT(*) AS n FROM review_history WHERE reviewer = ? AND (subject = ? OR subject LIKE ?)", params![p.id, finding, format!("{finding}#%")])?;
        let in_repo = ctx.repo.as_ref().and_then(|r| r.findings.iter().find(|b| b.finding.id() == finding))
            .is_some_and(|b| b.reviews.iter().any(|r| r.get("authors").and_then(|a| a.get(0)).and_then(Value::as_i64) == Some(p.id)));
        if before > 0 || in_repo {
            return no("independence:reviewed-before");
        }
    }
    // Per-author cap (policy quorum.independence.reviewed_author_per_30d; 0 = off, owner decision, ADR 0032).
    let cap30 = ctx.policy.number(&["quorum", "independence", "reviewed_author_per_30d"], 0.0);
    if cap30 > 0.0 {
        let since = iso(ctx.now() - 30 * DAY);
        for a in &authors {
            let n = ctx.db.count("SELECT COUNT(DISTINCT subject) AS n FROM review_history WHERE reviewer = ? AND author = ? AND at >= ?", params![p.id, a, since])?;
            if n as f64 >= cap30 {
                return no("independence:reviewed-author-cap-30d");
            }
        }
    }
    if in_cluster() {
        return no("independence:flagged-cluster");
    }
    if t.badge_slots > 0.0 && !pre.badge_held && !free_slots(ctx, t)?.iter().any(|s| *s as f64 > t.badge_slots) {
        return no("badge-slot-reserved");
    }
    Ok(None)
}

/// Slot numbers without an active or fulfilled lease, from 1.
pub fn free_slots(ctx: &Ctx, t: &TaskRow) -> Res<Vec<i64>> {
    let used = ctx.db.all::<i64>("SELECT slot FROM leases WHERE task = ? AND state IN ('active','fulfilled')", [&t.id])?;
    Ok((1..=t.slots as i64).filter(|s| !used.contains(s)).collect())
}

// ---- duplicates of answered and held work --------------------------------------------------------

/// Per-kind O(tokens) semantic duplicate lookup for `rank_candidates`. Strictly scoped by task `kind` so holding or
/// answering one kind (e.g. `lead-research`) never blocks another kind (e.g. `proof-new`). Answered tasks come from
/// the cached `answered_duplicate_index` (0 SQL rows in steady state / on repo answers), while in-review and
/// held tasks are indexed directly from the active tasks in memory. This is the second half: held and in review.
fn live_duplicate_index(ctx: &Ctx, tasks: &[TaskRow], strict_kinds: &[String], strict: &WithheldSets) -> Res<HashMap<String, TitleIndex>> {
    let mut out: HashMap<String, TitleIndex> = HashMap::new();
    for t in tasks.iter().filter(|t| is_strict(strict_kinds, t) && !strict.answered.contains(&t.id) && (strict.in_review.contains(&t.id) || strict.held.contains(&t.id))) {
        let texts = task_duplicate_texts(ctx, t)?;
        if !texts.is_empty() {
            let idx = out.entry(t.kind.clone()).or_insert_with(|| TitleIndex::new(&ctx.policy));
            texts.iter().for_each(|x| { idx.add(&t.id, x); });
        }
    }
    Ok(out)
}

/// A task one merged answer settles, sourcing and misalignment tasks aside.
fn is_strict(strict_kinds: &[String], t: &TaskRow) -> bool {
    strict_kinds.contains(&t.kind) && !is_sourcing(t) && !is_misalignment_task(t)
}

// ---- next task / claim -------------------------------------------------------------------------

/// Protocol F10: an organisation owner or admin account (governance/org-admins.yaml) can never submit.
pub fn org_admin_entry<'a>(ctx: &'a Ctx, p: &PersonRow) -> Option<&'a Member> {
    ctx.governance.org_admins.iter().find(|a| a.id == p.id || (!p.login.is_empty() && a.login.to_lowercase() == p.login.to_lowercase()))
}

pub const ORG_ADMIN_REFUSAL: &str = "org-admin-account: protocol F10 forbids working with an organisation owner or admin GitHub account, so this account can never submit. \
    Sign in with a separate non-admin GitHub account and declare it in governance/conflicts.yaml (relationship: second account of this login) before claiming tasks.";

pub fn preflight(ctx: &Ctx, p: &PersonRow, want_research: bool) -> Res {
    // Behind policy leases.refuse_org_admin_claims, default off (owner decision 2026-12-11; protocol 0.3.3 draft).
    if ctx.policy.on(&["leases", "refuse_org_admin_claims"]) && org_admin_entry(ctx, p).is_some() {
        return fail(Category::NotEligible, ORG_ADMIN_REFUSAL);
    }
    match mode(ctx)?.as_str() {
        "paused" => return fail(Category::Paused, "global-pause"),
        "degraded-no-leases" if want_research => return fail(Category::Paused, "degraded-no-leases"),
        _ => {}
    }
    if tier_rank(effective_tier(ctx, p)) < 1 && !is_conflicted(ctx, p)? {
        return fail(Category::NotEligible, "tier");
    }
    if !is_schnitzel(ctx, p.id)? {
        let blocking: Vec<String> = blocking_obligations(ctx, p.id)?.iter().filter(|i| i.blocks_leasing).map(|i| format!("{}:{}", i.kind, i.object)).collect();
        if !blocking.is_empty() {
            return fail(Category::AttentionRequired, blocking.join(","));
        }
    }
    let lim = limits(ctx, p)?;
    if ctx.db.count("SELECT COUNT(*) AS n FROM leases WHERE holder = ? AND state = 'active'", [p.id])? as f64 >= lim.leases {
        return fail(Category::LimitReached, "concurrent-leases");
    }
    if let Some(a) = new_account_allowance(ctx, p)?.filter(|a| a.used >= a.total) {
        return fail(Category::LimitReached, format!(
            "new-account-leases: a GitHub account under {} days old can take {} leases in all. The limit ends when one of your outputs is accepted (tier T2) or a maintainer extends it: file an eligibility exception request.",
            js::number_text(a.under_days), js::number_text(a.total),
        ));
    }
    Ok(())
}

/// REQ-216 cooldown: a Next-task cooldown (ADR 4005). It is checked by next-task (and its sign-in peek) only: claims
/// take no review task (`review-tasks-are-assigned-only`), so a cooldown has no bearing on them (issue 356).
pub fn check_cooldown(ctx: &Ctx, p: &PersonRow) -> Res {
    let now = ctx.now();
    let Some(until) = p.cooldown_until.as_ref().filter(|u| !u.is_empty() && **u > iso(now)) else { return Ok(()) };
    if is_schnitzel(ctx, p.id)? {
        return Ok(());
    }
    let wait = (js::parse_date(until).unwrap_or(now) - now) as f64 / 1000.0;
    Err(ApiError::new(Category::LimitReached, "cannot-assess-cooldown").retry(wait.ceil()).into())
}

/// REQ-546 review debt; waived whenever open eligible review slots < active callers.
pub fn review_debt(ctx: &Ctx, p: &PersonRow) -> Res<f64> {
    let rule = |k: &str| js::number_of(ctx.policy.at(&["dispatch", "review_debt", k]));
    if !ctx.policy.lists(&["dispatch", "review_debt", "applies_to_tiers"], effective_tier(ctx, p)) || is_badge(ctx, p.id) {
        return Ok(0.0);
    }
    let findings = ctx.db.count("SELECT COUNT(DISTINCT s.finding_id) AS n FROM submissions s JOIN leases l ON l.id = s.lease WHERE l.holder = ? AND s.finding_id IS NOT NULL", [p.id])?;
    let mut a = Args::default();
    let sql = format!("SELECT COUNT(*) AS n FROM leases WHERE holder = {} AND state = 'fulfilled' AND kind IN {}", a.put(p.id), a.list(ctx.policy.strings(&["leases", "review_kinds"])));
    let reviews = ctx.db.count(&sql, a.params())?;
    Ok(((findings as f64 - rule("free_findings")) * rule("reviews_per_finding") - reviews as f64).max(0.0))
}

/// REQ-546 (ADR 4005): with review debt, finding-producing kinds are withheld unless the free slots on review tasks
/// open to the caller are fewer than the distinct active lease holders (+1 for the caller). Next-task and claim both
/// decide here, from the same slot count (issue 356).
pub fn review_debt_withholds(ctx: &Ctx, p: &PersonRow, open_review_slots: impl FnOnce() -> Res<usize>) -> Res<bool> {
    if review_debt(ctx, p)? <= 0.0 {
        return Ok(false);
    }
    let callers = ctx.db.count("SELECT COUNT(DISTINCT holder) AS n FROM leases WHERE state = 'active' AND holder != ?", [p.id])? + 1;
    Ok(open_review_slots()? as i64 >= callers)
}

/// A directed question (ADR 0037 amendment of 2026-12-12, `dispatch-2`): while the launch switch `launch_open_tiers`
/// is on, a task of a `dispatch.directed_kinds` kind (any kind when the key is absent) whose priority is at least
/// `dispatch.directed_priority_min`. Next-task offers its free slots before ordinary reviews (only high/critical
/// finding reviews come first), and review debt (REQ-546) does not withhold it. Without the key, or with the launch
/// switch off, no task is directed and the ADR 4005 order applies unchanged.
/// A question already answered by a merged deliverable (`answer_of`, ADR 0037 amendment, dispatch-3) is not directed:
/// it ranks as ordinary work, so the directed slots go to unanswered questions first. Without `id` that is not checked.
pub fn is_directed(ctx: &Ctx, id: Option<&str>, kind: &str, priority: f64) -> Res<bool> {
    let Some(min) = directed_min(ctx) else { return Ok(false) };
    if priority < min || directed_kinds(ctx).is_some_and(|k| !k.iter().any(|k| k == kind)) {
        return Ok(false);
    }
    let Some(id) = id else { return Ok(true) };
    Ok(answer_of(ctx, id, kind)?.is_none() && !has_pending_answer(ctx, id, kind)?)
}
fn directed_min(ctx: &Ctx) -> Option<f64> {
    ctx.policy.num(&["dispatch", "directed_priority_min"]).filter(|_| ctx.policy.on(&["tiers", "launch_open_tiers"]))
}
fn directed_kinds(ctx: &Ctx) -> Option<Vec<String>> {
    ctx.policy.at(&["dispatch", "directed_kinds"]).filter(|v| v.is_array()).map(|v| strings(Some(v)))
}

/// Tasks next-task does not offer `person` again (ADR 0037 amendment, dispatch-3; issues 1139, 1155): those on which
/// they released a lease with a reason in `dispatch.no_reoffer_release_reasons`. They found the work done, the premise
/// doubtful or the scope wrong; offering the same task again only costs another release. A claim by name still works.
pub fn declined_tasks(ctx: &Ctx, person: i64) -> Res<HashSet<String>> {
    let listed = ctx.policy.at(&["dispatch", "no_reoffer_release_reasons"]).filter(|v| v.is_array());
    let mut reasons = listed.map_or_else(|| ["already-reported", "premise-doubtful", "out-of-scope"].map(str::to_owned).into(), |v| strings(Some(v)));
    // A guardrail release (ADR 0043) always counts: the same model would stop on the same task again.
    reasons.push(GUARDRAIL_REASON.into());
    let mut a = Args::default();
    let sql = format!("SELECT DISTINCT task FROM leases WHERE holder = {} AND state = 'released' AND release_reason IN {}", a.put(person), a.list(reasons));
    Ok(ctx.db.all::<String>(&sql, a.params())?.into_iter().collect())
}

/// Open, unpaused tasks the dispatcher can hand out now (the standing unsolicited-finding task is claimed by name). With the
/// active task window on (ADR 0041) only active tasks are read, through tasks_active_available. That index holds no
/// backlog row, so the backlog is never scanned, whatever its size.
pub fn dispatchable_tasks(ctx: &Ctx) -> Res<Vec<TaskRow>> {
    let paused = paused_scopes(ctx)?;
    if paused.global {
        return Ok(vec![]);
    }
    let sql = if task_window(ctx).enabled {
        "SELECT * FROM tasks INDEXED BY tasks_active_available WHERE base_state = 'open' AND backlog = 0 AND available_at <= ? AND id != ?"
    } else {
        "SELECT * FROM tasks WHERE base_state = 'open' AND available_at <= ? AND id != ?"
    };
    let mut rows = ctx.db.all::<TaskRow>(sql, params![ctx.now_iso(), UNSOLICITED])?;
    rows.retain(|t| !paused.kinds.contains(&t.kind) && !paused.tasks.contains(&t.id));
    Ok(rows)
}

/// Whether a synthetic `finding-review` task carries `deprioritized_review_priority` (Class 6, excluded from review-debt coercion).
fn is_deprioritized_review_task(ctx: &Ctx, t: &TaskRow) -> bool {
    let floor = ctx.policy.num(&["dispatch", "deprioritized_review_priority"]).unwrap_or(-1.0);
    t.kind == "finding-review" && floor >= 0.0 && if floor > 0.0 { t.priority > 0.0 && t.priority <= floor } else { t.priority == 0.0 }
}

pub struct Candidate {
    pub t: TaskRow,
    /// 0 high/critical finding review, 1 other finding review (priority 60),
    /// 2 starved other review (statement-check/object-review idle with 0 active holders >= review_starvation_hours),
    /// 3 directed question (>= 50), 4 other review, 5 newcomer track, 6 the rest (incl. bulk lead-research capped < 50),
    /// 7 deprioritized finding review.
    pub class: u8,
    ratio: f64,
    same_family: u8,
    /// Share of the task's slots already fulfilled: reviews closer to quorum are preferred on a tie (issue 356);
    /// non-review tasks prefer fewer fulfilled slots so untouched questions are offered first.
    done: f64,
    review: bool,
    deprioritized_review: bool,
    directed: bool,
}

#[derive(Default)]
pub struct Ranked {
    /// Best first (REQ-591 order).
    pub eligible: Vec<Candidate>,
    /// How many tasks each rule excluded, in the order the rules first applied.
    pub reasons: IndexMap<String, usize>,
}

/// Eligible open tasks for `p`, best first, plus exclusion counts. Takes no lease. `fams`: `declared_families` of the caller.
/// `guardrail_held`: tasks on hold from the caller's model (ADR 0043).
pub fn rank_candidates(ctx: &Ctx, p: &PersonRow, cap: &Capability, fams: &[String], guardrail_held: Option<&HashSet<String>>) -> Res<Ranked> {
    let mut out = Ranked::default();
    let degraded = mode(ctx)? == "degraded-no-leases";
    let on_probation = probation(ctx, p)?.is_some();
    let newcomer = !ctx.db.exists("SELECT 1 FROM leases WHERE holder = ? AND state = 'fulfilled'", [p.id])?;
    let newcomer_track = ctx.policy.str(&["dispatch", "newcomer_first_track"]).unwrap_or("general");
    let mut agents: HashMap<String, Vec<Value>> = HashMap::new();
    if !fams.is_empty() {
        for (task, agent) in ctx.db.all::<(String, String)>("SELECT task, agent FROM leases WHERE state IN ('active','fulfilled')", [])? {
            agents.entry(task).or_default().push(parse_json(Some(&agent)));
        }
    }
    let last_review: HashMap<String, Option<String>> = ctx.db.all::<(String, Option<String>)>(
        "SELECT task, MAX(COALESCE(ended_at, issued_at)) AS last_at FROM leases WHERE kind IN ('object-review', 'statement-check') GROUP BY task", [],
    )?.into_iter().collect();
    let starvation = Some(js::number_of(ctx.policy.at(&["dispatch", "review_starvation_hours"])) * HOUR as f64).filter(|h| h.is_finite() && *h > 0.0);
    let declined = declined_tasks(ctx, p.id)?;
    let counts_map = all_slot_counts(ctx)?;
    let preload = preload_eligibility(ctx, p.id)?;
    let strict_kinds = single_answer_kinds(ctx);
    let strict = withheld_sets(ctx, answered_or_pending_task_ids(ctx)?)?;
    let (directed_min, directed_kinds) = (directed_min(ctx), directed_kinds(ctx));
    let tasks = dispatchable_tasks(ctx)?;

    // Duplicates are looked up only when a task that could be offered has a title long enough to compare.
    let min_tokens = follow_up_policy(&ctx.policy).min_tokens;
    let withheld_now = |t: &TaskRow| strict.answered.contains(&t.id) || strict.in_review.contains(&t.id) || strict.held.contains(&t.id);
    let mut check = false;
    if !(strict.answered.is_empty() && strict.in_review.is_empty() && strict.held.is_empty()) {
        for t in tasks.iter().filter(|t| is_strict(&strict_kinds, t) && !withheld_now(t)) {
            if task_duplicate_texts(ctx, t)?.iter().any(|x| tokens(x).len() as f64 >= min_tokens) {
                check = true;
                break;
            }
        }
    }
    let cache = ctx.app.state.get(AnsweredDuplicates::default);
    let live = if check { live_duplicate_index(ctx, &tasks, &strict_kinds, &strict)? } else { HashMap::new() };
    let answered = if check && !strict.answered.is_empty() { Some(answered_duplicate_index(ctx, &cache, &strict_kinds, &strict.answered, &tasks)?) } else { None };

    for t in tasks {
        let review = is_review_kind(ctx, &t.kind);
        if degraded && !review {
            continue;
        }
        let mut exclude = |why: &str| *out.reasons.entry(why.to_owned()).or_insert(0) += 1;
        if declined.contains(&t.id) {
            exclude("released-before");
            continue;
        }
        // ADR 0043: a task on hold after guardrail releases is not offered to the models the hold covers.
        if guardrail_held.is_some_and(|h| h.contains(&t.id)) {
            exclude("guardrail-held");
            continue;
        }
        let counts = counts_map.get(&t.id).copied().unwrap_or(SlotCounts::default());
        if t.slots != UNBOUNDED && (counts.active + counts.fulfilled) as f64 >= t.slots {
            continue;
        }
        // Strict issue rule (dispatch-5) + active 3-minute reservations: a task with a live reservation is never offered by next-task.
        let why = if strict.reserved.contains(&t.id) {
            Some(Withheld::InProgress)
        } else if !strict_kinds.contains(&t.kind) || is_misalignment_task(&t) {
            None
        } else if strict.answered.contains(&t.id) {
            Some(Withheld::Answered)
        } else if strict.in_review.contains(&t.id) {
            Some(Withheld::AnswerInReview)
        } else {
            strict.held.contains(&t.id).then_some(Withheld::InProgress)
        };
        if let Some(why) = why {
            exclude(why.text());
            continue;
        }
        if check && is_strict(&strict_kinds, &t) {
            let texts = task_duplicate_texts(ctx, &t)?;
            if answered.as_ref().and_then(|a| a.get(&t.kind)).is_some_and(|i| i.find_any(&texts, Some(&t.id)).is_some()) {
                exclude("duplicate-answered");
                continue;
            }
            if live.get(&t.kind).is_some_and(|i| i.find_any(&texts, Some(&t.id)).is_some()) {
                exclude("duplicate-in-progress");
                continue;
            }
        }
        if let Some(why) = ineligible(ctx, p, &t, cap, on_probation, false, &preload)? {
            exclude(&why);
            continue;
        }
        let deprioritized_review = review && is_deprioritized_review_task(ctx, &t);
        let finding_review = review && !deprioritized_review && t.kind == "finding-review";
        let high = finding_review && sev_rank(t.subject_severity.as_deref().unwrap_or("")) >= 3;
        let last = last_review.get(&t.id).cloned().flatten().and_then(|at| js::parse_date(&at)).into_iter().chain(js::parse_date(&t.available_at)).max().unwrap_or(0);
        let starved = review && !deprioritized_review && t.kind != "finding-review" && counts.active == 0 && starvation.is_some_and(|s| (ctx.now() - last) as f64 >= s);
        let directed = directed_min.is_some_and(|min| t.priority >= min) && directed_kinds.as_ref().is_none_or(|k| k.contains(&t.kind))
            && !strict.answered.contains(&t.id) && !strict.in_review.contains(&t.id);
        let class = if deprioritized_review { 7 } else if high { 0 } else if finding_review { 1 } else if starved { 2 } else if directed { 3 } else if review { 4 }
            else if newcomer && t.skill_track == newcomer_track { 5 } else { 6 };
        let share = |n: i64| if t.slots == 0.0 { 0.0 } else { n as f64 / t.slots };
        out.eligible.push(Candidate {
            class, ratio: share(if review { counts.active } else { counts.active + counts.fulfilled }), done: share(counts.fulfilled),
            same_family: agents.get(&t.id).map_or(0, |a| family_clash(fams, a)), review, deprioritized_review, directed, t,
        });
    }
    drop(answered);
    // Review debt (REQ-546): finding-producing kinds blocked until debt is paid, unless waived. The eligible non-deprioritized
    // review candidates are exactly the set `openReviewSlotsFor` counts for a claim. Directed questions are never withheld.
    let open_slots = || out.eligible.iter().filter(|c| c.review && !c.deprioritized_review).try_fold(0, |n, c| Ok(n + free_slots(ctx, &c.t)?.len()));
    if review_debt_withholds(ctx, p, open_slots)? {
        let before = out.eligible.len();
        out.eligible.retain(|c| !is_finding_kind(ctx, &c.t.kind) || c.directed);
        if before != out.eligible.len() {
            out.reasons.insert("review-debt".into(), before - out.eligible.len());
        }
    }
    out.eligible.sort_by(|a, b| {
        a.class.cmp(&b.class).then(a.ratio.total_cmp(&b.ratio)).then(b.t.priority.total_cmp(&a.t.priority)).then(a.same_family.cmp(&b.same_family))
            .then(if a.review && b.review { b.done.total_cmp(&a.done) } else { a.done.total_cmp(&b.done) }).then_with(|| locale_cmp(&a.t.id, &b.t.id))
    });
    Ok(out)
}

/// Kinds suggested as a first task (ADR 0019): documentation and graph curation, when one is available.
pub const FIRST_TASK_KINDS: [&str; 2] = ["explainer-module", "graph-curation"];

/// Read-only peek for the sign-in result (ADR 0019): the task next-task would rank first for this person, preferring
/// FIRST_TASK_KINDS. Takes no lease, no randomness; None when nothing is eligible or the person can't lease now.
pub fn peek_first_task(ctx: &Ctx, p: &PersonRow) -> Res<Option<TaskRow>> {
    let peek = || {
        preflight(ctx, p, false)?;
        check_cooldown(ctx, p)?;
        if is_conflicted(ctx, p)? {
            return Ok(None);
        }
        let mut eligible = rank_candidates(ctx, p, &capability_of(p, None), &[], None)?.eligible;
        let first = eligible.iter().position(|c| FIRST_TASK_KINDS.contains(&c.t.kind.as_str())).unwrap_or(0);
        Ok((!eligible.is_empty()).then(|| eligible.swap_remove(first).t))
    };
    match peek() {
        Err(Error::Api(_)) => Ok(None),
        r => r,
    }
}


// ---- agent declaration ------------------------------------------------------------------------------------------------

const AGENT_FIELDS: &str = "agent needs tool, model, autonomy, operator_reviewed, protocol_version";

fn bad_input<T>(reason: String) -> Res<T> {
    fail(Category::InvalidInput, reason)
}

/// "yes" and "no" are accepted too (protocol.txt 6.5). None when it is neither and no boolean.
fn yes_no(v: &Value) -> Option<bool> {
    match v.as_str() { Some("yes") => Some(true), Some("no") => Some(false), _ => v.as_bool() }
}

/// `guardrail_encountered`. `at` is put before the name of the field in the refusal: "agent." or "", and `end` after it:
/// "; agent needs ..." or "".
pub fn parse_guardrail_flag(v: Option<&Value>, at: &str, end: &str) -> Res<Option<bool>> {
    let Some(v) = v else { return Ok(None) };
    match yes_no(v) { Some(b) => Ok(Some(b)), None => bad_input(format!("{at}guardrail_encountered: true | false (or \"yes\" | \"no\"){end}")) }
}

/// `guardrail_note`, trimmed. Required when a guardrail was encountered. `at` and `end` as in `parse_guardrail_flag`.
pub fn parse_guardrail_note(v: Option<&Value>, encountered: Option<bool>, at: &str, end: &str) -> Res<Option<String>> {
    let required = encountered == Some(true);
    let want = if required { "required string of 1-500 characters when guardrail_encountered is true" } else { "a string of 1-500 characters" };
    let bad = |want: &str| bad_input(format!("{at}guardrail_note: {want}{end}"));
    match v {
        None | Some(Value::Null) => if required { bad(want) } else { Ok(None) },
        Some(Value::String(s)) if s.is_empty() && !required => Ok(None),
        Some(Value::String(s)) => {
            let note = js::trim(s);
            if note.is_empty() || note.chars().count() > 500 { bad(want) } else { Ok(Some(note.to_owned())) }
        }
        Some(_) => bad("a string of 1-500 characters"),
    }
}

/// Optional `agent.subagents` (protocol 6.5, ADR 0024): closed entries, same limits as the checker's schema.
fn parse_subagents(v: Option<&Value>) -> Res<Vec<Value>> {
    let list = match v {
        None | Some(Value::Null) => return Ok(vec![]),
        Some(Value::Array(a)) if a.len() <= MAX_SUBAGENTS => a,
        Some(_) => return bad_input(format!("agent.subagents: a list of at most {MAX_SUBAGENTS}")),
    };
    // Code points, like the checker's maxLen.
    let short = |v: &Value| v.as_str().is_some_and(|s| !js::trim(s).is_empty() && s.chars().count() <= 100);
    list.iter().enumerate().map(|(i, s)| {
        let Some(e) = s.as_object() else { return bad_input(format!("agent.subagents[{i}]")) };
        if e.keys().any(|k| !matches!(k.as_str(), "model" | "tool" | "role")) {
            return bad_input(format!("agent.subagents[{i}]: only model, tool, role"));
        }
        let mut out = Object::new();
        for k in ["model", "tool", "role"] {
            match e.get(k) {
                Some(v) if short(v) => { out.insert(k.into(), v.clone()); }
                None if k != "model" => {}
                _ => return bad_input(format!("agent.subagents[{i}].{k}")),
            }
        }
        Ok(out.into())
    }).collect()
}

/// The declaration a request sends, checked: `{ tool, model, autonomy, operator_reviewed, protocol_version,
/// guardrail_encountered?, guardrail_note?, subagents? }`.
pub fn parse_agent(v: Option<&Value>) -> Res<Object> {
    let Some(a) = v.and_then(Value::as_object) else { return bad_input(format!("agent declaration required: {AGENT_FIELDS}")) };
    let end = format!("; {AGENT_FIELDS}");
    let text = |field: &str, ok: &dyn Fn(&str) -> bool, want: &str| -> Res<Value> {
        match a.get(field) { Some(Value::String(s)) if ok(s) => Ok(s.as_str().into()), _ => bad_input(format!("agent.{field}: {want}{end}")) }
    };
    let name = |s: &str| !s.is_empty() && js::len(s) <= 100;
    let mut out = Object::new();
    out.insert("tool".into(), text("tool", &name, "a string of 1-100 characters")?);
    out.insert("model".into(), text("model", &name, "a string of 1-100 characters")?);
    out.insert("autonomy".into(), text("autonomy", &|s| AUTONOMY.contains(&s), "autopilot | supervised | manual")?);
    let Some(reviewed) = a.get("operator_reviewed").and_then(yes_no) else { return bad_input(format!("agent.operator_reviewed: true | false (or \"yes\" | \"no\"){end}")) };
    out.insert("operator_reviewed".into(), reviewed.into());
    out.insert("protocol_version".into(), text("protocol_version", &|s| !s.is_empty(), "a string such as the version of the protocol you fetched")?);
    let encountered = parse_guardrail_flag(a.get("guardrail_encountered"), "agent.", &end)?;
    let note = parse_guardrail_note(a.get("guardrail_note"), encountered, "agent.", &end)?;
    if let Some(b) = encountered {
        out.insert("guardrail_encountered".into(), b.into());
    }
    if let Some(n) = note {
        out.insert("guardrail_note".into(), n.into());
    }
    let subagents = parse_subagents(a.get("subagents"))?;
    if !subagents.is_empty() {
        out.insert("subagents".into(), subagents.into());
    }
    Ok(out)
}

// ---- public form --------------------------------------------------------------------------------------------------------

/// Shared detail and listing fields; list-only notes precede the optional public reason.
pub fn lease_fields(l: &LeaseRow, login: &str, reserved: &[String], submissions: &[String]) -> Object {
    let fields = json!({
        "id": l.id, "task": l.task, "slot": l.slot, "holder": l.holder, "holder_login": login, "kind": l.kind,
        "agent_declared": parse_json_or(&l.agent, json!({})), "issued_at": l.issued_at, "last_heartbeat_at": l.last_heartbeat_at,
        "expires_at": l.expires_at, "hard_deadline": l.hard_deadline, "extensions_used": l.extensions_used, "points_locked": l.points_locked.map(js::num),
        "state": l.state, "release_reason": l.release_reason, "reserved_ids": reserved, "submissions": submissions,
    });
    match fields { Value::Object(o) => o, _ => unreachable!() }
}

/// `boundary`: None leaves the public reason as it is, without an envelope.
pub fn lease_public(ctx: &Ctx, l: &LeaseRow, boundary: Option<&str>) -> Res<Object> {
    let reserved = ctx.db.all::<String>("SELECT id FROM lease_ids WHERE lease = ? ORDER BY id", [&l.id])?;
    let submissions = ctx.db.all::<String>("SELECT pr_url FROM submissions WHERE lease = ? ORDER BY at", [&l.id])?;
    let login = ctx.db.get::<String>("SELECT login FROM people WHERE id = ?", [l.holder])?.unwrap_or_default();
    let mut out = lease_fields(l, &login, &reserved, &submissions);
    if let Some(reason) = l.public_reason.as_deref().filter(|r| !r.is_empty()) {
        out.insert("public_reason".into(), match boundary { Some(b) => envelope(ctx, reason, &l.id, None, Some(b)), None => reason.into() });
    }
    Ok(out)
}

pub fn in_grace(ctx: &Ctx, l: &LeaseRow, now: Ms) -> bool {
    let grace = js::number_of(ctx.policy.at(&["leases", "grace_minutes"])) * MIN as f64;
    l.ended_at.as_deref().and_then(js::parse_date).is_some_and(|ended| now as f64 <= ended as f64 + grace)
}

/// Whether `holder` may hold one more active lease: the claim-time limit, for a lease that is put back to active.
pub fn has_active_lease_room(ctx: &Ctx, holder: i64) -> Res<bool> {
    let Some(p) = person_row(ctx, holder)? else { return Ok(false) };
    let active = ctx.db.count("SELECT COUNT(*) AS n FROM leases WHERE holder = ? AND state = 'active'", [holder])?;
    Ok((active as f64) < limits(ctx, &p)?.leases)
}

// ---- called by other parts, not ported ------------------------------------------------------------------------------------

/// What a sweep changed: lease IDs.
#[derive(Clone, Debug, Default, serde::Serialize)]
pub struct Swept {
    pub expired: Vec<String>,
    pub released: Vec<String>,
}

crate::signatures! {
    /// Expire and release every due lease, refill the window and the question pool. `now` defaults to `ctx.now()`.
    /// `request_id`: None is `sweep-<now as ISO time>`.
    pub fn sweep(ctx: &Ctx, now: Ms, request_id: Option<&str>) -> Swept = "sweep";
    /// `sweep`, when the last one is longer ago than `REQUEST_SWEEP_MIN_INTERVAL_MS`.
    pub fn sweep_if_stale(ctx: &Ctx) -> () = "sweepIfStale";
    /// What a sweep does, for one lease only. `now` and `request_id` as in `sweep`.
    pub fn settle_lease(ctx: &Ctx, lease: &str, now: Ms, request_id: Option<&str>) -> () = "settleLease";
    /// Link a pull request to a lease (REQ-733). Also called for a `lease.link` event.
    pub fn link_submission(ctx: &Ctx, actor: &str, l: &LeaseRow, body: &Object, request_id: &str) -> Value = "linkSubmission";
    /// Drop links to a pull request from anyone but its author. Returns the leases whose state changed.
    pub fn void_foreign_submissions(ctx: &Ctx, pr: i64, author: i64, request_id: &str, actor: &str) -> Vec<String> = "voidForeignSubmissions";
}
