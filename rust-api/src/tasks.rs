//! Tasks: import, synthesis, live state, answered questions, the public catalog. Mirrors api/src/tasks.ts.
//! Ported so far: the reads that ranking tasks for a person needs (sign-in, /me, next-task). Import, synthesis and settlement
//! of answers belong to part 5. The public catalog goes into task_catalog.rs (part 9).
use crate::{
    checker::{follow_ups::{derive_follow_ups, follow_up_policy}, model::{RecordFile, RepoContent}, schema::is_lead_auto_id},
    context::Ctx, db::Args, dedup::TitleIndex, graveyard_mission::is_misalignment_task, js, util::Res,
};
use indexmap::{IndexMap, IndexSet};
use parking_lot::{MappedMutexGuard, Mutex, MutexGuard};
use regex::Regex;
use rusqlite::params;
use serde_json::{Value, json};
use std::{collections::{HashMap, HashSet}, sync::{Arc, LazyLock}};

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
