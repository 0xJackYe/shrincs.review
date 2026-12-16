//! Tasks: import, synthesis, live state, answered questions, the public catalog. Mirrors api/src/tasks.ts.
//! Ported so far: the reads that ranking tasks for a person needs (sign-in, /me, next-task), IDs, generated tasks and the
//! derivation context. Import and settlement of answers belong to part 5. The public catalog goes into task_catalog.rs (part 9).
use crate::{
    audit::{AuditInput, append_audit}, autoreview::designation_lookup,
    checker::{
        derive::{ById, DeriveContext, ReviewerInfo}, follow_ups::{derive_follow_ups, follow_up_policy}, ids::GENERATED_TASK_ID_FLOOR, model::{RecordFile, RepoContent},
        schema::is_lead_auto_id,
    },
    context::Ctx, db::{Args, number}, dedup::TitleIndex, graveyard_mission::is_misalignment_task, js, linked_accounts::linked_account_not_counted,
    people::{is_badge, is_conflicted, is_implementer_id, person_row},
    util::{Category, Error, MIN, Ms, Object, Res, fail, format_id, iso, numbers, parse_id_number, parse_json, parse_json_or},
    window::{Windowable, place_new_task},
};
use indexmap::{IndexMap, IndexSet};
use parking_lot::{MappedMutexGuard, Mutex, MutexGuard};
use regex::Regex;
use rusqlite::params;
use serde_json::{Value, json};
use std::{cell::{OnceCell, RefCell}, collections::{HashMap, HashSet}, rc::Rc, sync::{Arc, LazyLock}};

crate::row! {
    pub struct TaskRow {
        pub id: String,
        pub kind: String,
        pub title: String,
        pub scope: String,
        pub scope_by_maintainer: i64,
        pub targets: String,
        pub baseline: String,
        pub pins: String,
        pub skill_track: String,
        pub min_tier: String,
        pub tools: String,
        /// 0 is unbounded.
        pub slots: f64,
        pub badge_slots: f64,
        pub priority: f64,
        pub points_basis: String,
        pub deliverable: String,
        pub base_state: String,
        pub synthetic: i64,
        pub subject: Option<String>,
        pub subject_round: Option<i64>,
        pub subject_authors: String,
        pub subject_severity: Option<String>,
        pub available_at: String,
        pub flagged: i64,
        pub path: Option<String>,
        pub imported_at: String,
        /// Active task window (ADR 0041): 1 while an open task waits in the backlog and is not on offer; 0 otherwise.
        pub backlog: i64,
        /// Optional parameterized external-repo campaign slug (`campaigns/<slug>/campaign.yaml`).
        pub campaign: Option<String>,
        /// Parent task ID when this task was spawned as a bounded follow-up or child task.
        pub parent_task: Option<String>,
        /// Follow-up depth in a bounded fan-out tree (0 = seed, 1 = depth-1 follow-up, ...).
        pub follow_up_depth: i64,
        /// Maximum follow-up depth allowed from this task (inclusive); None = unbounded.
        pub max_follow_up_depth: Option<i64>,
        /// Minimum `follow_ups` required on a deliverable answering this task; None = optional.
        pub follow_up_min: Option<i64>,
        /// Maximum `follow_ups` allowed on a deliverable answering this task; None = global policy cap.
        pub follow_up_max: Option<i64>,
    }
}

/// The standing task for findings nobody asked for; it is claimed by name.
pub const UNSOLICITED: &str = "unsolicited-finding";
/// `slots` of a task without a limit.
pub const UNBOUNDED: f64 = 0.0;

pub fn task_row(ctx: &Ctx, id: &str) -> Res<Option<TaskRow>> {
    ctx.db.get("SELECT * FROM tasks WHERE id = ?", [id])
}

#[derive(Clone, Copy, Default)]
pub struct SlotCounts {
    pub active: i64,
    pub fulfilled: i64,
}

/// Bulk slot counts for synchronous dispatch inside the lease transaction. A task that is absent has no active or fulfilled lease.
pub fn all_slot_counts(ctx: &Ctx) -> Res<HashMap<String, SlotCounts>> {
    let rows = ctx.db.all::<(String, i64, i64)>(
        "SELECT task, SUM(CASE WHEN state = 'active' THEN 1 ELSE 0 END) AS a, SUM(CASE WHEN state = 'fulfilled' THEN 1 ELSE 0 END) AS f
        FROM leases WHERE state IN ('active','fulfilled') GROUP BY task", [],
    )?;
    Ok(rows.into_iter().map(|(task, active, fulfilled)| (task, SlotCounts { active, fulfilled })).collect())
}

/// `readSlotCounts(undefined, now)`: without `now`, as `all_slot_counts`. With it, an active lease past its heartbeat or hard
/// deadline is not counted, as on the board: the public task reads pass it, so that the task detail, the task list and the
/// board agree in the seconds before the sweep marks the lease expired (issue 13279).
pub fn live_slot_counts(ctx: &Ctx, now: &str) -> Res<HashMap<String, SlotCounts>> {
    let rows = ctx.db.all::<(String, i64, i64)>(&format!(
        "SELECT task, SUM(CASE WHEN {LIVE_LEASE_SQL} THEN 1 ELSE 0 END) AS a, SUM(CASE WHEN state = 'fulfilled' THEN 1 ELSE 0 END) AS f
        FROM leases l, (SELECT ? AS now) clock WHERE state IN ('active','fulfilled') GROUP BY task"), [now])?;
    Ok(rows.into_iter().map(|(task, active, fulfilled)| (task, SlotCounts { active, fulfilled })).collect())
}

pub fn slot_counts(ctx: &Ctx, task: &str) -> Res<SlotCounts> {
    let r = ctx.db.get::<(Option<i64>, Option<i64>)>(
        "SELECT SUM(CASE WHEN state = 'active' THEN 1 ELSE 0 END) AS a, SUM(CASE WHEN state = 'fulfilled' THEN 1 ELSE 0 END) AS f FROM leases WHERE task = ?", [task],
    )?;
    let (active, fulfilled) = r.unwrap_or_default();
    Ok(SlotCounts { active: active.unwrap_or(0), fulfilled: fulfilled.unwrap_or(0) })
}

/// Shared by the board and single-task queries; `l` is the lease being counted.
pub const MERGED_LEASE_SQL: &str = "l.state = 'fulfilled'
  AND EXISTS (SELECT 1 FROM submissions s JOIN prs p ON p.pr = s.pr WHERE s.lease = l.id AND s.closing = 1 AND p.state = 'merged')
  AND NOT EXISTS (SELECT 1 FROM submissions s JOIN prs p ON p.pr = s.pr WHERE s.lease = l.id AND p.state = 'open')";

/// Fulfilled leases of a task whose work is merged: a closing submission's pull request is recorded as merged (the
/// `pr.merged` webhook event sets `prs.state`) and no pull request linked to the lease is still open (an area review
/// or lead research may link finding pull requests beside its closing one).
pub fn merged_slots(ctx: &Ctx, task: &str) -> Res<i64> {
    ctx.db.count(&format!("SELECT COUNT(*) AS n FROM leases l WHERE l.task = ? AND {MERGED_LEASE_SQL}"), [task])
}

/// Only tasks with at least one merged fulfilled lease appear in this map.
pub fn all_merged_slots(ctx: &Ctx) -> Res<HashMap<String, i64>> {
    Ok(ctx.db.all::<(String, i64)>(&format!("SELECT l.task, COUNT(*) AS n FROM leases l WHERE {MERGED_LEASE_SQL} GROUP BY l.task"), [])?.into_iter().collect())
}

/// Live task state (§4.1): stored base state plus the automatic open/full/awaiting-outcome/done moves (REQ-402).
/// A task whose slots are all fulfilled is `awaiting-outcome` while a submitted pull request is still open, and
/// `done` once every slot's work is merged (REQ-403). A slot whose only pull request was closed unmerged keeps the
/// task in `awaiting-outcome`: no policy says when such a slot is offered again.
/// `slots` is the number, or NaN for legacy text; `counts` are read when not given, and `merged` with them.
pub fn live_state(ctx: &Ctx, id: &str, base_state: &str, slots: f64, counts: Option<SlotCounts>, merged: Option<i64>) -> Res<String> {
    if base_state != "open" || slots == UNBOUNDED {
        return Ok(base_state.to_owned());
    }
    let counts = match counts { Some(c) => c, None => slot_counts(ctx, id)? };
    Ok(if counts.fulfilled as f64 >= slots {
        let merged = match merged { Some(n) => n, None => merged_slots(ctx, id)? };
        if merged as f64 >= slots { "done" } else { "awaiting-outcome" }
    } else if (counts.active + counts.fulfilled) as f64 >= slots {
        "full"
    } else {
        "open"
    }.to_owned())
}

/// An active lease that neither deadline has ended yet; `l` is the lease and `clock.now` the time of the read.
pub const LIVE_LEASE_SQL: &str = "l.state = 'active' AND l.expires_at > clock.now AND l.hard_deadline > clock.now";

// ---- answered questions (ADR 0037 amendment "answered questions leave the directed class", dispatch-3) ----------

/// Task kinds that ask a question: a merged deliverable that cites such a task answers it.
pub const ANSWERABLE_KINDS: [&str; 1] = ["lead-research"];

type Names = IndexMap<String, IndexSet<String>>;

/// Records on `main` that can answer a task, indexed once per loaded repo. A withdrawn finding answers nothing.
#[derive(Default)]
struct AnswerIndex {
    /// Task ID → records whose `subject` (graveyard) or `task` (finding, coverage note) names it.
    by_task: Names,
    /// Lease ID → records whose `lease` field names it.
    by_lease: Names,
    /// Record ID → its `lease` field.
    lease_of: HashMap<String, String>,
    /// Record ID → its explicit `TASK-...` ID (from `task` or `subject`), when one is named.
    task_of: HashMap<String, String>,
    /// Record ID → its author GitHub user IDs, used when a record omits the optional `lease` field.
    authors_of: HashMap<String, Vec<i64>>,
}

impl AnswerIndex {
    fn put(m: &mut Names, key: &str, id: &str) {
        if !key.is_empty() {
            m.entry(key.to_owned()).or_default().insert(id.to_owned());
        }
    }

    fn add(&mut self, r: &RecordFile, task: Option<&str>) {
        let Some(id) = r.str("id") else { return };
        let lease = r.str("lease").unwrap_or("");
        Self::put(&mut self.by_task, task.unwrap_or(""), id);
        Self::put(&mut self.by_lease, lease, id);
        if !lease.is_empty() {
            self.lease_of.insert(id.to_owned(), lease.to_owned());
        }
        if let Some(t) = task.filter(|t| t.starts_with("TASK-")) {
            self.task_of.insert(id.to_owned(), t.to_owned());
        }
        if r.get("authors").is_some_and(Value::is_array) {
            self.authors_of.insert(id.to_owned(), r.authors());
        }
    }

    fn build(repo: &RepoContent) -> AnswerIndex {
        let mut idx = AnswerIndex::default();
        for g in &repo.graveyard {
            // A record written under one task that names another task as its `subject` (a misalignment cross-check names
            // the older task its graveyard record was about) answers only its own task. The gate cannot tie that `subject`
            // to the branch, so counting it would let any holder of a generated task retire any open task.
            let own = g.str("task").filter(|t| t.starts_with("TASK-"));
            let subject = g.str("subject");
            let foreign = own.is_some() && subject.is_some_and(|s| s.starts_with("TASK-") && Some(s) != own);
            idx.add(g, subject.filter(|_| !foreign));
            if let Some(own) = own {
                Self::put(&mut idx.by_task, own, g.id());
                idx.task_of.insert(g.id().to_owned(), own.to_owned());
            }
        }
        for b in repo.findings.iter().filter(|b| b.withdrawal.is_none()) {
            idx.add(&b.finding, b.finding.str("task"));
        }
        for c in &repo.coverage {
            idx.add(c, c.str("task"));
        }
        idx
    }

    /// Whether a record that names a lease of `task` in its `lease` field answers that task. A record that names the
    /// task itself does (the gate ties a new record's `task` to its branch). One that names another task does not. One
    /// that names no task (an unsolicited finding, or an older record) does only when the lease's holder is one of its
    /// authors: `lease` is front matter no gate ties to the pull request author, so without this anyone could name a
    /// lease on any open task and have that task retired as answered.
    fn lease_record_answers(&self, record: &str, task: &str, holder: i64) -> bool {
        match self.task_of.get(record) {
            Some(explicit) => explicit == task,
            None => self.authors_of.get(record).is_some_and(|a| a.contains(&holder)),
        }
    }
}

fn answer_index(ctx: &Ctx) -> Option<Arc<AnswerIndex>> {
    ctx.repo.as_ref().map(|repo| repo.memo.get(|| AnswerIndex::build(repo)))
}

/// Lease recorded on a merged repo record, if any. Used to distinguish a holder's own answer from another's.
pub fn answer_record_lease(ctx: &Ctx, record: &str) -> Option<String> {
    answer_index(ctx)?.lease_of.get(record).cloned()
}

/// Author user IDs recorded on a merged repo record. Fallback when a record (e.g. graveyard) omits `lease`.
pub fn answer_record_authors(ctx: &Ctx, record: &str) -> Vec<i64> {
    answer_index(ctx).and_then(|i| i.authors_of.get(record).cloned()).unwrap_or_default()
}

/// Repo task ID → (kind, title), so answered repo tasks need no SQLite read.
struct RepoTaskMeta(HashMap<String, (String, String)>);

fn repo_task_meta(repo: &RepoContent) -> Arc<RepoTaskMeta> {
    repo.memo.get(|| RepoTaskMeta(repo.tasks.iter().filter_map(|t| Some((t.str("id")?.to_owned(), (t.str("kind")?.to_owned(), t.str("title")?.to_owned())))).collect()))
}

/// Follow-up lead ID → its title and question.
struct FollowUpTexts(HashMap<String, Vec<String>>);

/// Semantic texts used for duplicate-work screening on a task (`#28844`, `#28448`, `#27745`).
/// Synthetic `LEAD-auto-*` and `ASK-*`/`IMN-*` tasks store placeholder display titles (`"Follow-up: LEAD-auto-..."`,
/// `"Question: ASK-..."`) for envelope safety, so duplicate checks must compare their underlying follow-up/question text
/// rather than matching unrelated sibling tasks on their shared placeholder tokens.
pub fn task_duplicate_texts(ctx: &Ctx, t: &TaskRow) -> Res<Vec<String>> {
    static ENTRY: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^((?:ASK|IMN)-[0-9]+)#(?:question|focus)$").unwrap());
    static BLANK_LINE: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"\n\s*\n").unwrap());
    if let Some(subject) = t.subject.as_deref().filter(|_| t.synthetic == 1 && t.kind == "lead-research") {
        if is_lead_auto_id(subject) {
            let texts = ctx.repo.as_ref().map(|repo| repo.memo.get(|| FollowUpTexts(
                derive_follow_ups(repo).into_iter().map(|d| (d.id, [d.title, d.question].into_iter().filter(|s| !s.is_empty()).collect())).collect(),
            )));
            return Ok(texts.and_then(|t| t.0.get(subject).cloned()).unwrap_or_default());
        }
        if let Some(entry) = ENTRY.captures(subject) {
            let body = ctx.db.get::<String>("SELECT body FROM implementer_entries WHERE id = ?", [&entry[1]])?.unwrap_or_default();
            let parts: Vec<&str> = BLANK_LINE.split(&body).map(js::trim).filter(|s| !s.is_empty()).collect();
            return Ok(match parts.split_first() {
                Some((first, rest)) if !rest.is_empty() => vec![(*first).to_owned(), rest.join(" ")],
                _ => parts.into_iter().map(str::to_owned).collect(),
            });
        }
    }
    Ok(vec![t.title.clone()])
}

/// Per-kind index of answered `single_answer_kinds` tasks, kept between requests and updated incrementally.
#[derive(Default)]
struct AnsweredDupCache {
    policy_key: String,
    /// Task IDs already reflected in `by_kind` (including non-matching / non-task IDs so they are never re-queried).
    indexed: HashSet<String>,
    by_kind: HashMap<String, TitleIndex>,
}

/// A sourcing or misalignment task: many answers are expected, so it duplicates nothing.
fn is_sourcing_task(t: &TaskRow) -> bool {
    t.synthetic == 1 && t.subject.as_ref().is_some_and(|s| s.ends_with("#sourcing") || s.ends_with("#misalignment"))
}

/// The index, brought up to date with `answered`. Resolves repo tasks from `ctx.repo` and active tasks from memory first,
/// so steady-state next-task and claim read no answered rows from the `tasks` table (ADR 0041 O(window) bounds).
/// Holds a lock: drop it before calling this again.
pub fn answered_duplicate_index<'a>(
    ctx: &Ctx, cache: &'a AnsweredDuplicates, strict_kinds: &[String], answered: &IndexSet<String>, active: &[TaskRow],
) -> Res<MappedMutexGuard<'a, HashMap<String, TitleIndex>>> {
    let pol = follow_up_policy(&ctx.policy);
    let key = format!("{}|{}|{}", strict_kinds.join(","), js::number_text(pol.min_tokens), js::number_text(pol.similarity));
    let mut cache = cache.0.lock();
    if cache.policy_key != key || cache.indexed.iter().any(|id| !answered.contains(id)) {
        *cache = AnsweredDupCache { policy_key: key, ..Default::default() };
    }
    let missing: Vec<String> = answered.iter().filter(|id| !cache.indexed.contains(*id)).cloned().collect();
    let by_kind = &mut cache.by_kind;
    let mut add = |kind: &str, id: &str, texts: &[String]| {
        if strict_kinds.iter().any(|k| k == kind) && !texts.is_empty() {
            let idx = by_kind.entry(kind.to_owned()).or_insert_with(|| TitleIndex::new(&ctx.policy));
            texts.iter().for_each(|t| { idx.add(id, t); });
        }
    };
    if !missing.is_empty() {
        let by_id: HashMap<&str, &TaskRow> = active.iter().map(|t| (t.id.as_str(), t)).collect();
        let meta = ctx.repo.as_deref().map(repo_task_meta);
        let mut unknown = vec![];
        for id in &missing {
            if let Some(t) = by_id.get(id.as_str()) {
                if !is_sourcing_task(t) {
                    add(&t.kind, id, &task_duplicate_texts(ctx, t)?);
                }
            } else if let Some((kind, title)) = meta.as_ref().and_then(|m| m.0.get(id)) {
                add(kind, id, std::slice::from_ref(title));
            } else if id.starts_with("TASK-") {
                unknown.push(id.as_str());
            }
        }
        if !unknown.is_empty() {
            let mut a = Args::default();
            let sql = format!(
                "SELECT * FROM tasks WHERE id IN (SELECT value FROM json_each({})) AND kind IN {} ORDER BY id",
                a.put(js::stringify(&json!(unknown))), a.list(strict_kinds.iter().cloned()),
            );
            for t in ctx.db.all::<TaskRow>(&sql, a.params())?.iter().filter(|t| !is_sourcing_task(t)) {
                add(&t.kind, &t.id, &task_duplicate_texts(ctx, t)?);
            }
        }
        cache.indexed.extend(missing);
    }
    Ok(MutexGuard::map(cache, |c| &mut c.by_kind))
}

/// Get it with `ctx.app.state.get(AnsweredDuplicates::default)`.
#[derive(Default)]
pub struct AnsweredDuplicates(Mutex<AnsweredDupCache>);

/// Kinds one merged answer settles (policy dispatch.single_answer_kinds).
pub fn single_answer_kinds(ctx: &Ctx) -> Vec<String> {
    ctx.policy.strings(&["dispatch", "single_answer_kinds"])
}

/// Whether a task kind can be settled by a single merged deliverable: `ANSWERABLE_KINDS` ∪ `single_answer_kinds`.
pub fn is_answerable_kind(ctx: &Ctx, kind: &str) -> bool {
    ANSWERABLE_KINDS.contains(&kind) || ctx.policy.lists(&["dispatch", "single_answer_kinds"], kind)
}

pub struct Answer {
    /// Records on `main` that answer the task: graveyard `subject`, finding or coverage `task`, or a `lease` on it.
    pub records: Vec<String>,
    /// Leases whose work is the answer: the records' leases, and leases of the task with a merged answer pull request.
    pub leases: Vec<String>,
    /// When the answer merged: the earlier of the first merged pull request of those leases and the import's `task.answered`.
    pub merged_at: Option<String>,
}

/// The merged deliverables that answer a single-deliverable/question task (ADR 0037 amendment, dispatch-3), or None
/// when nothing does or the kind is not answerable. A record answers when it is on `main` and its `subject` or `task`
/// is the task ID or its `lease` is one of the task's leases; a lease of the task whose closing submission, finding
/// submission, or gate-linked pull request (`prs.lease`) is merged answers too.
pub fn answer_of(ctx: &Ctx, id: &str, kind: &str) -> Res<Option<Answer>> {
    if !is_answerable_kind(ctx, kind) {
        return Ok(None);
    }
    let idx = answer_index(ctx).unwrap_or_default();
    let mut records: Vec<String> = idx.by_task.get(id).into_iter().flatten().cloned().collect();
    for (lease, holder) in ctx.db.all::<(String, i64)>("SELECT id, holder FROM leases WHERE task = ?", [id])? {
        records.extend(idx.by_lease.get(&lease).into_iter().flatten().filter(|r| idx.lease_record_answers(r, id, holder)).cloned());
    }
    records.sort_by(|a, b| js::cmp(a, b));
    records.dedup();
    let mut leases: Vec<String> = records.iter().filter_map(|r| idx.lease_of.get(r).cloned()).collect();
    leases.extend(ctx.db.all::<String>(
        "SELECT DISTINCT s.lease FROM submissions s JOIN leases l ON l.id = s.lease JOIN prs p ON p.pr = s.pr
         WHERE l.task = ?1 AND (s.closing = 1 OR s.finding_id IS NOT NULL) AND p.state = 'merged'
         UNION
         SELECT DISTINCT p.lease AS lease FROM prs p JOIN leases l ON l.id = p.lease
         WHERE l.task = ?1 AND p.state = 'merged'", [id],
    )?);
    leases.sort_by(|a, b| js::cmp(a, b));
    leases.dedup();
    if records.is_empty() && leases.is_empty() {
        return Ok(None);
    }
    let pr_merged = if leases.is_empty() { None } else {
        let mut a = Args::default();
        let list = a.list(leases.iter().cloned());
        ctx.db.get::<Option<String>>(&format!(
            "SELECT MIN(m) AS m FROM (
               SELECT p.updated_at AS m FROM submissions s JOIN prs p ON p.pr = s.pr WHERE p.state = 'merged' AND s.lease IN {list}
               UNION ALL
               SELECT p.updated_at AS m FROM prs p WHERE p.state = 'merged' AND p.lease IN {list}
             )"), a.params())?.flatten()
    };
    let seen = ctx.db.get::<String>("SELECT at FROM audit WHERE object = ? AND op = 'task.answered' ORDER BY seq DESC LIMIT 1", [id])?;
    Ok(Some(Answer { records, leases, merged_at: pr_merged.into_iter().chain(seen).min() }))
}

/// Whether an answer to the task waits in an open pull request.
pub fn has_pending_answer(ctx: &Ctx, id: &str, kind: &str) -> Res<bool> {
    Ok(is_answerable_kind(ctx, kind) && has_open_answer(ctx, id)?)
}

fn has_open_answer(ctx: &Ctx, task: &str) -> Res<bool> {
    Ok(ctx.db.exists(
        "SELECT 1 AS n FROM leases l JOIN submissions s ON s.lease = l.id LEFT JOIN prs p ON p.pr = s.pr
         WHERE l.task = ? AND (s.closing = 1 OR s.finding_id IS NOT NULL) AND COALESCE(p.state, 'open') = 'open' LIMIT 1", [task],
    )? || ctx.db.exists("SELECT 1 AS n FROM leases l JOIN prs p ON p.lease = l.id WHERE l.task = ? AND p.state = 'open' LIMIT 1", [task])?)
}

/// Tasks a merged deliverable answers, and tasks with an answer in an open pull request.
#[derive(Default)]
pub struct AnsweredOrPending {
    pub answered: IndexSet<String>,
    pub pending: IndexSet<String>,
}

pub fn answered_or_pending_task_ids(ctx: &Ctx) -> Res<AnsweredOrPending> {
    let mut out = AnsweredOrPending::default();
    if let Some(idx) = answer_index(ctx) {
        out.answered.extend(idx.by_task.keys().cloned());
        if !idx.by_lease.is_empty() {
            let ids = js::stringify(&json!(idx.by_lease.keys().collect::<Vec<_>>()));
            for (lease, task, holder) in ctx.db.all::<(String, String, i64)>("SELECT id, task, holder FROM leases WHERE id IN (SELECT value FROM json_each(?))", [ids])? {
                if idx.by_lease.get(&lease).into_iter().flatten().any(|r| idx.lease_record_answers(r, &task, holder)) {
                    out.answered.insert(task);
                }
            }
        }
    }
    let submitted = ctx.db.all::<(String, String)>(
        "SELECT l.task, COALESCE(p.state, 'open') AS pstate
         FROM submissions s
         JOIN leases l ON l.id = s.lease
         LEFT JOIN prs p ON p.pr = s.pr
         WHERE (s.closing = 1 OR s.finding_id IS NOT NULL) AND COALESCE(p.state, 'open') IN ('open', 'merged')", [],
    )?;
    let linked = ctx.db.all::<(String, String)>("SELECT DISTINCT l.task, p.state FROM prs p JOIN leases l ON l.id = p.lease WHERE p.state IN ('open', 'merged')", [])?;
    for (task, state) in submitted.into_iter().chain(linked) {
        if state == "merged" { out.answered.insert(task) } else { out.pending.insert(task) };
    }
    Ok(out)
}

/// Why the strict issue rule (dispatch-5) keeps a task back.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Withheld {
    Answered,
    AnswerInReview,
    InProgress,
}

impl Withheld {
    pub fn text(self) -> &'static str {
        match self { Withheld::Answered => "answered", Withheld::AnswerInReview => "answer-in-review", Withheld::InProgress => "in-progress" }
    }
}

/// Whether the strict issue rule withholds this task now. `exclude_holder`: a reservation of this person does not count.
pub fn withheld(ctx: &Ctx, t: &TaskRow, exclude_holder: Option<i64>) -> Res<Option<Withheld>> {
    let reserved = ctx.db.exists(
        "SELECT 1 AS x FROM lease_reservations WHERE task = ?1 AND state = 'pending' AND expires_at > ?2 AND (?3 < 0 OR holder != ?3) LIMIT 1",
        params![t.id, ctx.now_iso(), exclude_holder.unwrap_or(-1)],
    )?;
    if !ctx.policy.lists(&["dispatch", "single_answer_kinds"], &t.kind) {
        return Ok(reserved.then_some(Withheld::InProgress));
    }
    if is_misalignment_task(t) {
        return Ok(None);
    }
    if answer_of(ctx, &t.id, &t.kind)?.is_some() {
        return Ok(Some(Withheld::Answered));
    }
    if has_open_answer(ctx, &t.id)? {
        return Ok(Some(Withheld::AnswerInReview));
    }
    let held = reserved || ctx.db.exists("SELECT 1 AS x FROM leases WHERE task = ? AND state = 'active' LIMIT 1", [&t.id])?;
    Ok(held.then_some(Withheld::InProgress))
}

/// The same rule for every task at once.
pub struct WithheldSets {
    pub answered: IndexSet<String>,
    pub in_review: IndexSet<String>,
    /// Tasks with an active lease or a live reservation.
    pub held: IndexSet<String>,
    pub reserved: IndexSet<String>,
}

pub fn withheld_sets(ctx: &Ctx, pre: AnsweredOrPending) -> Res<WithheldSets> {
    let mut held: IndexSet<String> = ctx.db.all("SELECT DISTINCT task FROM leases WHERE state = 'active'", [])?.into_iter().collect();
    let reserved: IndexSet<String> =
        ctx.db.all("SELECT DISTINCT task FROM lease_reservations WHERE state = 'pending' AND expires_at > ?", [ctx.now_iso()])?.into_iter().collect();
    held.extend(reserved.iter().cloned());
    Ok(WithheldSets { answered: pre.answered, in_review: pre.pending, held, reserved })
}

/// Titles of generated tasks name their record only: its text is a contributor's.
pub fn task_display_title(t: &TaskRow) -> String {
    static ENTRY: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^(?:(ASK-[0-9]+)#question|(IMN-[0-9]+)#focus)$").unwrap());
    if let Some(subject) = t.subject.as_deref().filter(|_| t.synthetic != 0 && t.kind == "lead-research") {
        if let Some(m) = ENTRY.captures(subject) {
            return m.get(1).map_or_else(|| format!("Implementer focus: {}", &m[2]), |ask| format!("Question: {}", ask.as_str()));
        }
        if is_lead_auto_id(subject) {
            return format!("Follow-up: {subject}");
        }
    }
    t.title.clone()
}

// ---- IDs ----------------------------------------------------------------------------------------------------------

/// Counter key for the IDs of generated tasks. Their IDs are still `TASK-<n>`, with n above GENERATED_TASK_ID_FLOOR.
const GENERATED_COUNTER: &str = "TASKGEN";

fn counter(ctx: &Ctx, prefix: &str) -> Res<Option<i64>> {
    ctx.db.get("SELECT next FROM counters WHERE prefix = ?", [prefix])
}

pub fn next_id(ctx: &Ctx, prefix: &str) -> Res<String> {
    let mut next = counter(ctx, prefix)?;
    if prefix == "TASK" && next.is_some_and(|n| n > GENERATED_TASK_ID_FLOOR) {
        // A `TASK` ID handed out here is for a repo task file and must stay at or below GENERATED_TASK_ID_FLOOR
        // (validator rule task.id-range, issue 3363). A counter past the floor is repaired now, not at the next import.
        repair_task_counters(ctx)?;
        next = counter(ctx, prefix)?;
    }
    let n = next.unwrap_or(1);
    // Every ID up to the floor is in use: refuse, never hand out an ID in the generated range.
    if prefix == "TASK" && n > GENERATED_TASK_ID_FLOOR {
        return fail(Category::LimitReached, "task-id-range-exhausted");
    }
    ctx.db.run("INSERT INTO counters (prefix, next) VALUES (?, ?) ON CONFLICT(prefix) DO UPDATE SET next = excluded.next", params![prefix, n + 1])?;
    Ok(format_id(prefix, n))
}

pub fn bump_counter(ctx: &Ctx, prefix: &str, used: i64) -> Res {
    // A used task ID moves the counter of the range it is in (repo files and reservations, or generated tasks).
    let prefix = if prefix == "TASK" && used > GENERATED_TASK_ID_FLOOR { GENERATED_COUNTER } else { prefix };
    match counter(ctx, prefix)? {
        None => { ctx.db.run("INSERT INTO counters (prefix, next) VALUES (?, ?)", params![prefix, used + 1])?; }
        Some(next) if next <= used => { ctx.db.run("UPDATE counters SET next = ? WHERE prefix = ?", params![used + 1, prefix])?; }
        Some(_) => {}
    }
    Ok(())
}

/// The next ID for a task the API generates. It has its own counter, so reserving a `TASK` ID for a repo file
/// (`/ids/reserve`) never hands out an ID in the generated range, and synthesis never moves the reservation counter.
fn next_generated_task_id(ctx: &Ctx) -> Res<String> {
    bump_counter(ctx, GENERATED_COUNTER, GENERATED_TASK_ID_FLOOR)?;
    let n = counter(ctx, GENERATED_COUNTER)?.unwrap_or(1);
    ctx.db.run("UPDATE counters SET next = ? WHERE prefix = ?", params![n + 1, GENERATED_COUNTER])?;
    Ok(format_id("TASK", n))
}

/// Keeps the two task counters in their ranges. A database from before the split, or one where the shared counter was
/// pushed past the floor (release 372b570, 2026-12-13), has its `TASK` counter above the floor: reservations would then
/// fail the validator's task.id-range rule. The generated counter takes over from there, and the `TASK` counter goes
/// back to one past the highest ID in use at or below the floor (task rows and reserved IDs).
pub fn repair_task_counters(ctx: &Ctx) -> Res {
    let mut used = ctx.db.all::<String>("SELECT id FROM tasks WHERE id LIKE 'TASK-%'", [])?;
    used.extend(ctx.db.all::<String>("SELECT id FROM lease_ids WHERE prefix = 'TASK'", [])?);
    let next = counter(ctx, "TASK")?;
    let (low, generated): (Vec<i64>, Vec<i64>) = used.iter().map(|id| parse_id_number(id).unwrap_or(0)).partition(|n| *n <= GENERATED_TASK_ID_FLOOR);
    if let Some(top) = generated.into_iter().max() {
        bump_counter(ctx, GENERATED_COUNTER, top)?;
    }
    // `next` itself is the ID the next reservation gets, so floor + 1 is already out of range (issue 3363).
    if let Some(next) = next.filter(|n| *n > GENERATED_TASK_ID_FLOOR) {
        if next - 1 > GENERATED_TASK_ID_FLOOR {
            bump_counter(ctx, GENERATED_COUNTER, next - 1)?;
        }
        ctx.db.run("UPDATE counters SET next = ? WHERE prefix = 'TASK'", [low.into_iter().max().unwrap_or(0) + 1])?;
    }
    Ok(())
}

// ---- escalation and the derivation context ------------------------------------------------------------------------

/// Subject suffix of the synthetic finding-review task that holds a finding's escalation slots (§5.11 step 3).
pub const ESCALATION_SUFFIX: &str = "#escalation";

/// Whether a finding's escalation slots for a review round have closed, so the post-escalation supermajority can run
/// (01 §5.11 step 4; ADR 1002 item 4).
///
/// Closed here means submitted: every slot of the round's escalation task has a fulfilled lease, and the review each
/// of those leases produced (its `lease:` field) is among the round's reviews of the finding in `repo`. The second
/// condition keeps step 4 from running before the escalation reviews it has to count are merged: a lease is fulfilled
/// when its pull request is linked, which is before the review is on `main`. No rule closes a slot nobody fills: no
/// document gives escalation slots a deadline, so an escalation with a free slot stays `escalated-review`.
/// `escalationClosedLookup(ctx, repo)(finding, round)`; callers pass `ctx.repo.as_deref()`, the default.
pub fn escalation_closed(ctx: &Ctx, repo: Option<&RepoContent>, finding: &str, round: i64) -> Res<bool> {
    let task = ctx.db.get::<(String, f64)>(
        "SELECT id, slots FROM tasks WHERE synthetic = 1 AND kind = 'finding-review' AND subject = ? AND subject_round = ?",
        params![format!("{finding}{ESCALATION_SUFFIX}"), round],
    )?;
    let Some((task, slots)) = task.filter(|t| t.1 > 0.0) else { return Ok(false) };
    let fulfilled = ctx.db.all::<String>("SELECT id FROM leases WHERE task = ? AND state = 'fulfilled'", [&task])?;
    if (fulfilled.len() as f64) < slots {
        return Ok(false);
    }
    let bundle = repo.and_then(|r| r.findings.iter().find(|b| b.finding.id() == finding));
    let on_main: HashSet<&str> = bundle.iter().flat_map(|b| &b.reviews).filter(|r| js::integer(r.get("review_round")).unwrap_or(1) == round).filter_map(|r| r.str("lease")).collect();
    Ok(fulfilled.iter().filter(|l| on_main.contains(l.as_str())).count() as f64 >= slots)
}

/// The (finding, round) pairs whose escalation slots have closed, for the public snapshot (the site derives states from it).
pub fn closed_escalations(ctx: &Ctx) -> Res<Vec<(String, i64)>> {
    let tasks = ctx.db.all::<(String, i64)>(
        "SELECT subject, subject_round FROM tasks WHERE synthetic = 1 AND kind = 'finding-review' AND subject LIKE ? ORDER BY subject, subject_round",
        [format!("%{ESCALATION_SUFFIX}")],
    )?;
    let mut out = vec![];
    for (subject, round) in tasks {
        let finding = &subject[..subject.len() - ESCALATION_SUFFIX.len()];
        if escalation_closed(ctx, ctx.repo.as_deref(), finding, round)? {
            out.push((finding.to_owned(), round));
        }
    }
    Ok(out)
}

pub fn require_final_auto_review(ctx: &Ctx) -> bool {
    (ctx.flags.auto_review.is_some() || ctx.flags.auto_review_gate) && ctx.policy.number(&["quorum", "auto_review_min_swarm_reviews"], 0.0) > 0.0
}

/// The derivation context for `repo`: pass `ctx.repo.as_ref()` unless you derive other content. `repo` is where review
/// IDs are resolved to their reviewer and subject authors for the linked-account rule.
pub fn derive_ctx(ctx: &Ctx, repo: Option<&Arc<RepoContent>>) -> Res<DeriveContext> {
    let designations = designation_lookup(ctx, true, repo)?;
    Ok(DeriveContext { designation: Some(Rc::new(move |id| Ok(designations.get(id)))), ..derive_ctx_without_designations(ctx, repo) })
}

/// The value of a cell, made on first use. A failure is not kept.
fn once<T>(cell: &OnceCell<T>, make: impl FnOnce() -> Res<T>) -> Res<&T> {
    if cell.get().is_none() {
        let _ = cell.set(make()?);
    }
    Ok(cell.get().unwrap())
}

#[derive(Default)]
struct ReviewTimes {
    by_review: HashMap<String, String>,
    by_pair: HashMap<(i64, String), String>,
}

impl ReviewTimes {
    fn read(ctx: &Ctx) -> Res<ReviewTimes> {
        fn latest<K: std::hash::Hash + Eq>(m: &mut HashMap<K, String>, key: K, at: String) {
            let slot = m.entry(key).or_default();
            if at > *slot {
                *slot = at;
            }
        }
        let mut out = ReviewTimes::default();
        let reserved = ctx.db.all::<(String, Option<String>)>(
            "SELECT i.id, COALESCE(MAX(s.at), l.ended_at) AS recorded_at
            FROM lease_ids i
            JOIN leases l ON l.id = i.lease
            LEFT JOIN submissions s ON s.lease = l.id
            WHERE i.id LIKE 'REV-%'
            GROUP BY i.id, l.id, l.ended_at", [],
        )?;
        for (id, at) in reserved {
            if let Some(at) = at.filter(|at| !at.is_empty()) {
                latest(&mut out.by_review, id, at);
            }
        }
        for (reviewer, subject, at) in ctx.db.all::<(i64, String, String)>("SELECT reviewer, subject, at FROM review_history WHERE at LIKE '%T%'", [])? {
            latest(&mut out.by_pair, (reviewer, subject.split('#').next().unwrap().to_owned()), at);
        }
        Ok(out)
    }
}

/// Automatic review evaluates peer evidence without reading prior designations.
pub fn derive_ctx_without_designations(ctx: &Ctx, repo: Option<&Arc<RepoContent>>) -> DeriveContext {
    let own = || ctx.clone();
    DeriveContext {
        policy: ctx.policy.clone(),
        now: ctx.now(),
        people: { let ctx = own(); Rc::new(move |id| {
            let row = person_row(&ctx, id)?;
            let conflicted = match &row { Some(p) => is_conflicted(&ctx, p)?, None => is_implementer_id(&ctx, id)? };
            Ok(ReviewerInfo { tier: row.map_or_else(|| "T1".into(), |p| p.tier), badge: is_badge(&ctx, id), conflicted })
        }) },
        designation: None,
        // Independence (REQ-593, REQ-596, REQ-204): a review by an account linked to an author of its subject (flagged
        // cluster, recorded violation, declared second account) does not count toward quorum. Without links nothing changes.
        not_counted: Some(linked_account_not_counted(ctx, repo)),
        require_final_auto_review: require_final_auto_review(ctx),
        review_recorded_at: Some({ let (ctx, times) = (own(), OnceCell::new()); Rc::new(move |review, reviewer, subject| {
            let times = once(&times, || ReviewTimes::read(&ctx))?;
            Ok(times.by_review.get(review).or_else(|| times.by_pair.get(&(reviewer, subject.to_owned()))).cloned())
        }) }),
        human_confirmed: Some({ let (ctx, known) = (own(), OnceCell::new()); Rc::new(move |review, reviewer| {
            let known: &HashMap<String, i64> = once(&known, || Ok(ctx.db.all::<(String, i64)>("SELECT review, person FROM human_confirmations", [])?.into_iter().collect()))?;
            Ok(known.get(review) == Some(&reviewer))
        }) }),
        active_review_leases: Some({ let ctx = own(); Rc::new(move |finding| {
            ctx.db.count("SELECT COUNT(*) AS n FROM leases l JOIN tasks t ON t.id = l.task WHERE t.subject = ? AND l.state = 'active'", [finding])
        }) }),
        // As in TypeScript, the app's own content, also when `repo` is another.
        escalation_closed: Some({ let ctx = own(); Rc::new(move |finding, round| escalation_closed(&ctx, ctx.repo.as_deref(), finding, round)) }),
        escalation_opened: None,
        echo_review: None,
    }
}

/// `dctx` with its per-person and per-finding reads remembered. Only for a pass that writes nothing between its first and
/// last derivation: settlement and the auto-review enqueue derive every finding and asked for the same few hundred people
/// tens of thousands of times per import.
pub fn memoized_reads(dctx: DeriveContext) -> DeriveContext {
    let (people, leases) = (dctx.people, dctx.active_review_leases);
    let known_people: RefCell<HashMap<i64, ReviewerInfo>> = RefCell::default();
    let remembered: Rc<dyn Fn(i64) -> Res<ReviewerInfo>> = Rc::new(move |id| {
        if let Some(p) = known_people.borrow().get(&id) {
            return Ok(p.clone());
        }
        let p = people(id)?;
        known_people.borrow_mut().insert(id, p.clone());
        Ok(p)
    });
    let leases = leases.map(|read| {
        let known: RefCell<HashMap<String, i64>> = RefCell::default();
        let f: ById<i64> = Rc::new(move |finding| {
            if let Some(n) = known.borrow().get(finding) {
                return Ok(*n);
            }
            let n = read(finding)?;
            known.borrow_mut().insert(finding.to_owned(), n);
            Ok(n)
        });
        f
    });
    DeriveContext { people: remembered, active_review_leases: leases, ..dctx }
}

// ---- generated tasks ----------------------------------------------------------------------------------------------

/// Rebuild only: the exact task ID and availability to restore instead of drawing the next one.
#[derive(Clone, Debug, serde::Deserialize)]
pub struct Restore {
    pub id: String,
    pub available_at: String,
}

/// A task to generate: `SynthSpec { kind: .., subject: .., ..Default::default() }`. `round` has no default in TypeScript.
#[derive(Clone, Debug, serde::Deserialize)]
#[serde(rename_all = "camelCase", default)]
pub struct SynthSpec {
    pub restore: Option<Restore>,
    /// Skip review slot jitter so the synthetic task is claimable immediately.
    pub immediate: bool,
    pub kind: String,
    pub subject: String,
    pub round: i64,
    pub title: String,
    pub slots: f64,
    pub badge_slots: f64,
    pub min_tier: String,
    pub track: String,
    pub authors: Vec<i64>,
    pub severity: Option<String>,
    pub targets: Vec<String>,
    pub baseline: String,
    /// Pin IDs the subject cites (issue 948). None: the task's pins are left as they are.
    pub pins: Option<Vec<String>>,
    /// ADR 0033 follow-up tasks: their own scope and deliverable text (review tasks use the defaults).
    pub scope: Option<String>,
    pub deliverable: Option<String>,
    /// Claim-order priority (0 for a new task when None). Implementer focus tasks set it (ADR 0025 item 8).
    pub priority: Option<f64>,
    /// False when title or scope embeds contributor-written text (forces the Part 8 envelope).
    pub scope_by_maintainer: bool,
    /// True when a newly synthesized task must bypass backlog deferral and enter the active window immediately.
    pub unwindowed: bool,
    /// Extra fields for the `task.synthesize` audit entry, for tasks a rebuild restores from it (question sourcing, ADR 0040).
    pub audit: Object,
    /// Campaign and bounded follow-up lineage metadata.
    pub campaign: Option<String>,
    pub parent_task: Option<String>,
    pub follow_up_depth: i64,
    pub max_follow_up_depth: Option<i64>,
    pub follow_up_min: Option<i64>,
    pub follow_up_max: Option<i64>,
}

impl Default for SynthSpec {
    fn default() -> SynthSpec {
        SynthSpec {
            restore: None, immediate: false, kind: String::new(), subject: String::new(), round: 1, title: String::new(), slots: 0.0, badge_slots: 0.0,
            min_tier: String::new(), track: String::new(), authors: vec![], severity: None, targets: vec![], baseline: String::new(), pins: None, scope: None,
            deliverable: None, priority: None, scope_by_maintainer: true, unwindowed: false, audit: Object::new(), campaign: None, parent_task: None, follow_up_depth: 0,
            max_follow_up_depth: None, follow_up_min: None, follow_up_max: None,
        }
    }
}

/// `JSON.stringify(list)`.
fn json_text<T: serde::Serialize>(v: &T) -> String {
    js::stringify(&json!(v))
}

crate::row! {
    struct ExistingTask {
        id: String, slots: f64, badge_slots: f64, priority: f64, base_state: String, subject_authors: String, baseline: String, pins: String,
    }
}

/// Makes the generated task of (kind, subject, round), or brings an existing one up to date. True when it made one.
pub fn ensure_synthetic(ctx: &Ctx, spec: &SynthSpec, request_id: &str, actor: &str) -> Res<bool> {
    let existing = ctx.db.get::<ExistingTask>(
        "SELECT id, slots, badge_slots, priority, base_state, subject_authors, baseline, pins FROM tasks WHERE synthetic = 1 AND kind = ? AND subject = ? AND subject_round = ?",
        params![spec.kind, spec.subject, spec.round],
    )?;
    if let Some(t) = existing {
        update_synthetic(ctx, spec, &t, request_id, actor)?;
        return Ok(false);
    }
    let now = ctx.now();
    let merged = ctx.db.get::<String>("SELECT merged_at FROM merges WHERE subject = ?", [spec.subject.split('#').next()])?;
    let bound = |i: usize| js::number_of(ctx.policy.at(&["quorum", "review_slot_jitter_minutes"]).and_then(|v| v.get(i)));
    // Drawn also where it is not used.
    let jitter = (bound(0) + ctx.random() * (bound(1) - bound(0))) * MIN as f64;
    let available = match &spec.restore {
        Some(r) => r.available_at.clone(),
        None if spec.immediate => iso(now),
        None => {
            let base = match merged.filter(|m| !m.is_empty()) { Some(m) => js::parse_date(&m), None => Some(now) };
            let at = base.map(|b| b as f64 + jitter).filter(|at| at.is_finite()).ok_or_else(|| Error::Internal("review slot: invalid time".into()))?;
            iso(at as Ms)
        }
    };
    // Generated tasks take IDs above GENERATED_TASK_ID_FLOOR from their own counter; repo task files stay at or below it
    // (validator rule task.id-range), so the two can never meet.
    let id = match &spec.restore {
        Some(r) => {
            bump_counter(ctx, "TASK", parse_id_number(&r.id).unwrap_or(0))?;
            r.id.clone()
        }
        None => next_generated_task_id(ctx)?,
    };
    let (kind, subject, round) = (&spec.kind, &spec.subject, spec.round);
    let scope = spec.scope.clone().unwrap_or_else(|| format!("Assigned {kind} of {subject} (review round {round}). Follow protocol/templates/{kind}.md."));
    // Active task window (ADR 0041): a generated question enters the backlog when the active set is full.
    let backlog = place_new_task(ctx, &Windowable { kind, synthetic: true, subject: Some(subject), slots: spec.slots, unwindowed: spec.unwindowed })?;
    let deliverable = spec.deliverable.as_deref().unwrap_or(if kind == "finding-review" { "One review file: findings/<FND>/reviews/<REV>.md" } else { "One review file: reviews/<REV>.md" });
    let imported_at = iso(now);
    ctx.db.run(
        "INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority,
          points_basis, deliverable, base_state, synthetic, subject, subject_round, subject_authors, subject_severity, available_at, imported_at, backlog,
          campaign, parent_task, follow_up_depth, max_follow_up_depth, follow_up_min, follow_up_max)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]', ?, ?, ?, 'by-outcome', ?, 'open', 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        params![
            id, kind, spec.title, scope, spec.scope_by_maintainer, json_text(&spec.targets), spec.baseline, json_text(&spec.pins.as_deref().unwrap_or_default()), spec.track,
            spec.min_tier, number(spec.slots), number(spec.badge_slots), number(spec.priority.unwrap_or(0.0)), deliverable, subject, round, json_text(&spec.authors), spec.severity,
            available, imported_at, backlog, spec.campaign, spec.parent_task, spec.follow_up_depth, spec.max_follow_up_depth, spec.follow_up_min, spec.follow_up_max,
        ],
    )?;
    let mut data = json!({ "kind": kind, "subject": subject, "round": round, "slots": js::num(spec.slots), "available_at": available });
    for (k, v) in &spec.audit {
        data[k] = v.clone();
    }
    if backlog {
        data["backlog"] = true.into();
    }
    append_audit(ctx, AuditInput {
        at: imported_at, actor: actor.into(), op: "task.synthesize", object: id, new_state: Some("open".into()), request_id: request_id.into(),
        reason: Some(format!("{kind} for {subject} round {round}")), data, ..Default::default()
    })?;
    Ok(true)
}

fn update_synthetic(ctx: &Ctx, spec: &SynthSpec, t: &ExistingTask, request_id: &str, actor: &str) -> Res {
    let audit = |op: &'static str, state: Option<&str>, reason: &str, data: Value| append_audit(ctx, AuditInput {
        at: ctx.now_iso(), actor: actor.into(), op, object: t.id.clone(), prior_state: state.map(str::to_owned), new_state: state.map(str::to_owned),
        request_id: request_id.into(), reason: Some(reason.into()), data,
    });
    // A subject can gain authors after its task was made: a graph-curation PR adds its curator to the node's authors.
    // Keep the stored list current so the own-work check (eligibleFor, protocol 7.1) sees them. Never drop an author:
    // whoever was an author once stays excluded from reviewing it.
    let mut authors = numbers(Some(&parse_json(Some(&t.subject_authors))));
    let added: Vec<i64> = spec.authors.iter().copied().filter(|a| !authors.contains(a)).collect();
    if !added.is_empty() {
        authors.extend(&added);
        ctx.db.run("UPDATE tasks SET subject_authors = ? WHERE id = ?", params![json_text(&authors), t.id])?;
        audit("task.authors", None, "subject authors changed", json!({ "added": added, "subject_authors": authors }))?;
    }
    if t.base_state != "open" {
        return Ok(());
    }
    // The subject moves to a new baseline or new pins after its task was made (a baseline-update PR, issue 948): an
    // open task follows it, so a lease names what the reviewer must check now. A done task keeps what it was reviewed at.
    let pins = spec.pins.as_ref().map_or_else(|| t.pins.clone(), json_text);
    if t.baseline != spec.baseline || t.pins != pins {
        ctx.db.run("UPDATE tasks SET baseline = ?, pins = ? WHERE id = ?", params![spec.baseline, pins, t.id])?;
        let list = |text: &str| parse_json_or(text, json!([]));
        audit("task.rebaseline", Some("open"), "subject baseline or pins changed", json!({
            "baseline": spec.baseline, "pins": list(&pins), "prior": { "baseline": t.baseline, "pins": list(&t.pins) },
        }))?;
    }
    // Policy changes (ADR 0032) reach open tasks: more slots (never fewer) and badge reservations dropped.
    if t.slots < spec.slots || t.badge_slots > spec.badge_slots {
        let (slots, badge_slots) = (t.slots.max(spec.slots), t.badge_slots.min(spec.badge_slots));
        ctx.db.run("UPDATE tasks SET slots = ?, badge_slots = ? WHERE id = ?", params![number(slots), number(badge_slots), t.id])?;
        audit("task.reslot", Some("open"), "policy", json!({ "slots": js::num(slots), "badge_slots": js::num(badge_slots) }))?;
    }
    if let Some(priority) = spec.priority.filter(|p| *p != t.priority) {
        ctx.db.run("UPDATE tasks SET priority = ? WHERE id = ?", params![number(priority), t.id])?;
    }
    Ok(())
}

// ---- answered tasks -----------------------------------------------------------------------------------------------

/// Reasons of `task.state` audit entries. A rebuild replays them.
pub const SUBJECT_DECIDED: &str = "subject-decided";
pub const SUBJECT_UNDECIDED: &str = "subject-undecided";
pub const ROUND_SUPERSEDED: &str = "round-superseded";
pub const FOLLOW_UP_REMOVED: &str = "follow-up-promoted-or-removed";
pub const FOLLOW_UP_RESTORED: &str = "follow-up-restored";
pub const ANSWERED_RETIRED: &str = "answered-retired";
pub const ANSWER_REVERTED: &str = "answer-reverted";

fn last_state_change(ctx: &Ctx, task: &str) -> Res<Option<(Option<String>, Option<String>)>> {
    ctx.db.get("SELECT reason, data FROM audit WHERE object = ? AND op = 'task.state' ORDER BY seq DESC LIMIT 1", [task])
}

/// Whether the task's last recorded state change is the import closing it for a decided subject.
pub fn closed_as_decided(ctx: &Ctx, task: &str) -> Res<bool> {
    Ok(last_state_change(ctx, task)?.is_some_and(|c| c.0.as_deref() == Some(SUBJECT_DECIDED)))
}

/// The retire rule of a task's latest `task.state` entry if it was retired as answered, or None otherwise.
pub fn last_answered_retire_rule(ctx: &Ctx, task: &str) -> Res<Option<String>> {
    let Some((_, data)) = last_state_change(ctx, task)?.filter(|c| c.0.as_deref() == Some(ANSWERED_RETIRED)) else { return Ok(None) };
    Ok(Some(parse_json(data.as_deref()).get("rule").and_then(Value::as_str).unwrap_or("answered-merged").to_owned()))
}

/// Whether the task's last recorded state change is its retirement as answered (so a revert of the answer reopens it).
pub fn retired_as_answered(ctx: &Ctx, task: &str) -> Res<bool> {
    Ok(last_answered_retire_rule(ctx, task)?.is_some())
}

/// Direct human-asked swarm questions (`ASK-*#question` not produced by a `#sourcing` batch).
pub fn is_direct_asked_question(ctx: &Ctx, t: &TaskRow) -> Res<bool> {
    let Some(entry) = t.subject.as_deref().filter(|_| t.synthetic == 1).and_then(|s| s.strip_suffix("#question")) else { return Ok(false) };
    Ok(ctx.db.get::<String>("SELECT subject FROM implementer_entries WHERE id = ? LIMIT 1", [entry])?.is_some_and(|s| !s.starts_with("sourcing:")))
}

pub struct Embargo {
    pub unlock_at: String,
    pub retry_after_seconds: f64,
}

/// 2-hour `/leases/next`-only anti-snipe window on newly asked human questions (`policy/dispatch.yaml question_pick_delay_minutes`):
/// when the question can be picked, while it is still within its queue-only head start. `now` defaults to `ctx.now()`.
pub fn question_pick_embargo(ctx: &Ctx, t: &TaskRow, now: Ms) -> Res<Option<Embargo>> {
    let delay = ctx.policy.number(&["dispatch", "question_pick_delay_minutes"], 0.0);
    if delay.is_nan() || delay <= 0.0 || !is_direct_asked_question(ctx, t)? {
        return Ok(None);
    }
    let unlock = js::parse_date(&t.available_at).map(|at| at as f64 + delay * MIN as f64);
    Ok(unlock.filter(|at| (now as f64) < *at).map(|at| Embargo { unlock_at: iso(at as Ms), retry_after_seconds: ((at - now as f64) / 1000.0).ceil().max(1.0) }))
}

// ---- review history -----------------------------------------------------------------------------------------------

/// `matched` defaults to None.
pub fn record_review_history(ctx: &Ctx, reviewer: Option<i64>, authors: &[i64], subject: &str, at: &str, source: &str, matched: Option<i64>) -> Res {
    let Some(reviewer) = reviewer else { return Ok(()) };
    for a in authors.iter().filter(|a| **a != reviewer) {
        ctx.db.run(
            "INSERT OR IGNORE INTO review_history (reviewer, author, subject, at, matched, source) VALUES (?, ?, ?, ?, ?, ?)", params![reviewer, a, subject, at, matched, source],
        )?;
    }
    Ok(())
}

/// Matched reviews from the decided outcome, on every import (ADR 0032). Before this, matched was only ever set by a
/// `review.result` event that nothing sent, so matched_reviews stayed 0 and T3 was unreachable. A review matches when
/// its verdict points the same way as the outcome. An explicit review.result (matched already set) is never overridden.
/// `side`: "support" | "refute" | "duplicate"; `reviews`: reviewer and verdict.
pub fn mark_matched(ctx: &Ctx, subject: &str, side: Option<&str>, reviews: &[(i64, Option<String>)]) -> Res {
    let Some(side) = side else { return Ok(()) };
    for (reviewer, verdict) in reviews {
        let points_to = match verdict.as_deref() {
            Some("valid" | "valid-narrower") => "support",
            Some("invalid" | "not-reproducible" | "out-of-scope") => "refute",
            Some("duplicate-of") => "duplicate",
            _ => "",
        };
        ctx.db.run("UPDATE review_history SET matched = ? WHERE reviewer = ? AND subject = ? AND matched IS NULL", params![side == points_to, reviewer, subject])?;
    }
    Ok(())
}

// ---- called by other parts, not ported ------------------------------------------------------------------------------

#[derive(Clone, Copy, Debug, Default, serde::Serialize)]
pub struct ImportResult {
    pub imported: i64,
    pub changed: i64,
    pub retired: i64,
    pub synthesized: i64,
    pub ledger_posted: i64,
}

crate::signatures! {
    /// Import task definitions and synthesize review slots from a checkout of `main`, then settle answered tasks and the
    /// ledger. `actor` defaults to "system:import". `repo`: None loads `ctx.repo_root`. `settle`: `opts.settle`, true by default;
    /// a rebuild passes false.
    /// It loads the governance of `ctx.repo_root` and puts both in force with `ctx.replace_content`. Your `ctx` keeps the old
    /// content: go on with `let ctx = &ctx.current();`.
    pub fn import_repo(ctx: &Ctx, request_id: &str, actor: &str, repo: Option<Arc<RepoContent>>, settle: bool) -> ImportResult = "importRepo";
    /// Retire an answered task ("retired"), or reopen one whose answer left `main` ("reopened"). None: nothing changed.
    /// `duplicate_match`: `opts.duplicateMatch`; None when the key is absent (the rule looks itself), Some(None) for null.
    pub fn settle_answered(ctx: &Ctx, task: &str, request_id: &str, actor: &str, duplicate_match: Option<Option<&str>>) -> Option<&'static str> = "settleAnswered";
}
