//! The public catalog half of api/src/tasks.ts: `taskPublic`, `readTaskCatalog`, `readTaskSummaries`, `allTasksPublic` and the
//! queries they share. The rest is in tasks.rs.
use crate::{
    context::Ctx, db::FromRow, graveyard_mission::is_misalignment_task, guardrail::{GuardrailPolicy, guardrail_policy, held_task_ids_from_releases, is_guardrail_held}, js,
    tasks::{LIVE_LEASE_SQL, MERGED_LEASE_SQL, SlotCounts, TaskRow, answered_in_catalog, live_state, single_answer_kinds, task_display_title, withheld},
    util::{GUARDRAIL_REASON, Object, Res, parse_json_or}, window::task_window,
};
use rusqlite::{params, types::{FromSql, FromSqlError, FromSqlResult, ValueRef}};
use serde_json::{Value, json};
use std::collections::{HashMap, HashSet};

/// A number column that old front matter can have filled with text (`PublicTaskSlots`). NULL and blobs are refused.
#[derive(Clone, Debug, PartialEq)]
pub enum Loose {
    Number(f64),
    Text(String),
}

impl FromSql for Loose {
    fn column_result(v: ValueRef) -> FromSqlResult<Loose> {
        Ok(match v {
            ValueRef::Integer(n) => Loose::Number(n as f64),
            ValueRef::Real(n) => Loose::Number(n),
            ValueRef::Text(t) => Loose::Text(String::from_utf8_lossy(t).into_owned()),
            ValueRef::Null | ValueRef::Blob(_) => return Err(FromSqlError::InvalidType),
        })
    }
}

impl Loose {
    /// As JSON writes it: an infinity is null.
    pub fn to_json(&self) -> Value {
        match self { Loose::Number(n) => js::num(*n), Loose::Text(s) => s.as_str().into() }
    }
    /// The slots as `live_state` compares them. `"" >= n` compares 0, but a text is never `=== UNBOUNDED`: below every count, it
    /// gives the same answers.
    pub fn slots(&self) -> f64 {
        match self {
            Loose::Number(n) => *n,
            Loose::Text(s) => Some(js::to_number(s)).filter(|n| *n != 0.0).unwrap_or(-1.0),
        }
    }
}

/// A row of the catalog or the snapshot. In `task` only the columns that were read are set.
struct CatalogRow {
    task: TaskRow,
    slots: Loose,
    priority: Loose,
}

const SUMMARY_COLUMNS: &str = "id, base_state, slots, flagged, backlog, kind, title, skill_track, min_tier, priority, targets, synthetic, subject";
const CATALOG_COLUMNS: &str = "id, base_state, slots, flagged, backlog, kind, title, skill_track, min_tier, priority, targets, synthetic, subject, tools, points_basis, baseline, available_at, path";

impl FromRow for CatalogRow {
    fn from_row(r: &rusqlite::Row) -> rusqlite::Result<CatalogRow> {
        let (slots, priority) = (r.get::<_, Loose>(2)?, r.get::<_, Loose>(9)?);
        let mut task = TaskRow {
            id: r.get(0)?, base_state: r.get(1)?, slots: slots.slots(), flagged: r.get(3)?, backlog: r.get(4)?, kind: r.get(5)?, title: r.get(6)?, skill_track: r.get(7)?,
            min_tier: r.get(8)?, targets: r.get(10)?, synthetic: r.get(11)?, subject: r.get(12)?, ..Default::default()
        };
        if r.as_ref().column_count() > 13 {
            (task.tools, task.points_basis, task.baseline, task.available_at, task.path) = (r.get(13)?, r.get(14)?, r.get(15)?, r.get(16)?, r.get(17)?);
        }
        // `Schema.Finite`
        if matches!(priority, Loose::Number(n) if !n.is_finite()) {
            return Err(rusqlite::Error::InvalidColumnType(9, "priority".into(), rusqlite::types::Type::Real));
        }
        Ok(CatalogRow { task, slots, priority })
    }
}

/// Who holds the live leases of one task, in slot order.
#[derive(Default)]
struct Occupancy {
    counts: SlotCounts,
    merged: i64,
    holders: Vec<Value>,
}

/// Occupancy of one task, or of all. One timestamp for counts and holders, and the board's deadline rule for both (issue 13279).
fn read_occupancy(ctx: &Ctx, now: &str, id: Option<&str>) -> Res<HashMap<String, Occupancy>> {
    let filter = if id.is_some() { "AND l.task = ?2" } else { "AND ?2 IS NULL" };
    let counts = ctx.db.all::<(String, i64, i64, i64)>(&format!(
        "SELECT l.task AS task,
    SUM(CASE WHEN {LIVE_LEASE_SQL} THEN 1 ELSE 0 END) AS a,
    SUM(CASE WHEN l.state = 'fulfilled' THEN 1 ELSE 0 END) AS f,
    SUM(CASE WHEN {MERGED_LEASE_SQL} THEN 1 ELSE 0 END) AS m
    FROM leases l, (SELECT ?1 AS now) clock
    WHERE l.state IN ('active', 'fulfilled') {filter} GROUP BY l.task"), params![now, id])?;
    let mut out: HashMap<String, Occupancy> =
        counts.into_iter().map(|(task, active, fulfilled, merged)| (task, Occupancy { counts: SlotCounts { active, fulfilled }, merged, holders: vec![] })).collect();
    for (task, holder, lease, login) in read_holders(ctx, now, id)? {
        out.entry(task).or_default().holders.push(public_holder(holder, login, &lease));
    }
    Ok(out)
}

type Holder = (String, i64, String, Option<String>);

fn read_holders(ctx: &Ctx, now: &str, id: Option<&str>) -> Res<Vec<Holder>> {
    let filter = if id.is_some() { "AND l.task = ?2" } else { "AND ?2 IS NULL" };
    ctx.db.all(&format!(
        "SELECT l.task, l.holder, l.id, p.login FROM leases l
    JOIN (SELECT ?1 AS now) clock LEFT JOIN people p ON p.id = l.holder
    WHERE {LIVE_LEASE_SQL} {filter} ORDER BY l.task, l.slot"), params![now, id])
}

fn public_holder(id: i64, login: Option<String>, lease: &str) -> Value {
    json!({ "id": id, "login": login.unwrap_or_default(), "lease": lease })
}

/// `taskOccupancy`: the state, and the fields that follow it. `waiting`: the task is in the backlog of a window that is on. It is
/// shown as `backlog`, not `open`: it cannot be claimed yet (ADR 0041).
fn task_occupancy(ctx: &Ctx, t: &CatalogRow, window: bool, o: Option<&Occupancy>) -> Res<(String, Object)> {
    let (id, base) = (t.task.id.as_str(), t.task.base_state.as_str());
    let waiting = window && t.task.backlog == 1 && base == "open";
    // Without a preloaded read, apply the same deadline rule as `read_occupancy` and the board.
    let own;
    let (counts, merged, holders) = match o {
        Some(o) => (o.counts, Some(o.merged), &o.holders),
        None => {
            let now = ctx.now_iso();
            let (active, fulfilled) = ctx.db.get::<(Option<i64>, Option<i64>)>(&format!(
                "SELECT SUM(CASE WHEN {LIVE_LEASE_SQL} THEN 1 ELSE 0 END) AS a, SUM(CASE WHEN l.state = 'fulfilled' THEN 1 ELSE 0 END) AS f
     FROM leases l, (SELECT ? AS now) clock WHERE l.task = ?"), [&now, id])?.unwrap_or_default();
            own = read_holders(ctx, &now, Some(id))?.into_iter().map(|(_, holder, lease, login)| public_holder(holder, login, &lease)).collect::<Vec<_>>();
            (SlotCounts { active: active.unwrap_or(0), fulfilled: fulfilled.unwrap_or(0) }, None, &own)
        }
    };
    let state = if waiting { "backlog".to_owned() } else { live_state(ctx, id, base, t.task.slots, Some(counts), merged)? };
    let mut out = Object::new();
    out.insert("slots".into(), t.slots.to_json());
    out.insert("active".into(), counts.active.into());
    out.insert("fulfilled".into(), counts.fulfilled.into());
    out.insert("holders".into(), holders.clone().into());
    out.insert("flagged".into(), (t.task.flagged == 1).into());
    Ok((state, out))
}

/// What the strict issue rule keeps back, read once for the whole list.
struct Strict {
    kinds: Vec<String>,
    answered: HashSet<String>,
    in_review: HashSet<String>,
    held: HashSet<String>,
}

impl Strict {
    fn reason(&self, t: &TaskRow) -> Option<&'static str> {
        if !self.kinds.contains(&t.kind) { None }
        else if self.answered.contains(&t.id) { Some("answered") }
        else if self.in_review.contains(&t.id) { Some("answer-in-review") }
        else if self.held.contains(&t.id) { Some("in-progress") }
        else { None }
    }
}

/// What a list reads once. The default reads per task, as for one task.
#[derive(Default)]
struct Preload {
    window: bool,
    occupancy: Option<HashMap<String, Occupancy>>,
    strict: Option<Strict>,
    guardrail_held: Option<HashSet<String>>,
}

/// The public form of a task. With `strict`, a kind outside it is never withheld for a reservation; without, `withheld` says so.
fn public(ctx: &Ctx, t: &CatalogRow, pre: &Preload) -> Res<Object> {
    let nobody = Occupancy::default();
    let occupancy = pre.occupancy.as_ref().map(|all| all.get(&t.task.id).unwrap_or(&nobody));
    let (state, rest) = task_occupancy(ctx, t, pre.window, occupancy)?;
    let (slots, priority, t) = (rest, &t.priority, &t.task);
    let mut why = None;
    if state == "open" && !is_misalignment_task(t) {
        why = match &pre.strict { Some(s) => s.reason(t), None => withheld(ctx, t, None)?.map(|w| w.text()) };
    }
    if state == "open" && why.is_none() && match &pre.guardrail_held { Some(held) => held.contains(&t.id), None => is_guardrail_held(ctx, &t.id)? } {
        why = Some("guardrail-held");
    }
    let mut out = Object::with_capacity(22);
    let mut put = |k: &str, v: Value| drop(out.insert(k.to_owned(), v));
    put("id", t.id.as_str().into());
    put("kind", t.kind.as_str().into());
    put("title", task_display_title(t).into());
    let backlog = state == "backlog";
    put("state", state.into());
    if backlog {
        put("backlog", true.into());
    }
    if let Some(why) = why {
        put("withheld", why.into());
    }
    for (k, v) in slots {
        put(&k, v);
    }
    put("skill_track", t.skill_track.as_str().into());
    put("min_tier", t.min_tier.as_str().into());
    put("tools_needed", parse_json_or(&t.tools, json!([])));
    put("priority", priority.to_json());
    put("points_basis", t.points_basis.as_str().into());
    put("targets", parse_json_or(&t.targets, json!([])));
    put("baseline", t.baseline.as_str().into());
    put("synthetic", (t.synthetic == 1).into());
    put("subject", json!(t.subject));
    put("available_at", t.available_at.as_str().into());
    put("path", json!(t.path));
    Ok(out)
}

/// `taskPublic(ctx, t)` as the MCP tools call it: occupancy, strict rule and hold are read here.
pub fn task_public(ctx: &Ctx, t: &TaskRow) -> Res<Object> {
    let row = CatalogRow { task: t.clone(), slots: Loose::Number(t.slots), priority: Loose::Number(t.priority) };
    public(ctx, &row, &Preload { window: task_window(ctx).enabled, ..Default::default() })
}

/// `readCatalogWithheldSets`, without the guardrail holds.
fn read_strict(ctx: &Ctx, kinds: Vec<String>) -> Res<Strict> {
    let mut s = Strict { kinds, answered: answered_in_catalog(ctx)?, in_review: HashSet::new(), held: HashSet::new() };
    let rows = ctx.db.all::<(String, String)>(
        "SELECT 'held' AS tag, task FROM leases WHERE state = 'active'
    UNION ALL
    SELECT 'held' AS tag, task FROM lease_reservations WHERE state = 'pending' AND expires_at > ?
    UNION ALL
    SELECT CASE WHEN COALESCE(p.state, 'open') = 'merged' THEN 'answered' ELSE 'pending' END AS tag, l.task AS task
      FROM submissions s JOIN leases l ON l.id = s.lease LEFT JOIN prs p ON p.pr = s.pr
      WHERE (s.closing = 1 OR s.finding_id IS NOT NULL) AND COALESCE(p.state, 'open') IN ('open', 'merged')
    UNION ALL
    SELECT CASE WHEN p.state = 'merged' THEN 'answered' ELSE 'pending' END AS tag, l.task AS task
      FROM prs p JOIN leases l ON l.id = p.lease WHERE p.state IN ('open', 'merged')", [ctx.now_iso()])?;
    for (tag, task) in rows {
        match tag.as_str() { "held" => &mut s.held, "answered" => &mut s.answered, _ => &mut s.in_review }.insert(task);
    }
    Ok(s)
}

fn read_guardrail_held(ctx: &Ctx, pol: &GuardrailPolicy, tasks: &[CatalogRow]) -> Res<HashSet<String>> {
    let mut held = HashSet::new();
    if pol.hold_after_releases > 0.0 {
        let rows = ctx.db.all(
            "SELECT l.task, l.holder, l.agent, p.probation_started, p.suspended_reason
          FROM leases l
          LEFT JOIN people p ON p.id = l.holder
          WHERE l.state = 'released' AND l.release_reason = ?", [GUARDRAIL_REASON])?;
        held.extend(held_task_ids_from_releases(pol, &rows));
    }
    if pol.held_from.is_some() {
        held.extend(tasks.iter().filter(|t| is_misalignment_task(&t.task)).map(|t| t.task.id.clone()));
    }
    Ok(held)
}

/// Bound the public snapshot at the SQL query; exports include the whole backlog.
fn backlog_filter(window: bool, include_backlog: bool) -> &'static str {
    if !include_backlog && window { "WHERE NOT (base_state = 'open' AND backlog = 1)" } else { "" }
}

/// `readTaskCatalog(ctx, undefined, "public", backlog)`
pub fn all_tasks_public(ctx: &Ctx, backlog: bool) -> Res<Vec<Object>> {
    let window = task_window(ctx).enabled;
    let tasks = ctx.db.all::<CatalogRow>(&format!("SELECT {CATALOG_COLUMNS} FROM tasks {} ORDER BY id", backlog_filter(window, backlog)), [])?;
    if tasks.is_empty() {
        return Ok(vec![]);
    }
    let kinds = single_answer_kinds(ctx);
    let pre = Preload {
        window, occupancy: Some(read_occupancy(ctx, &ctx.now_iso(), None)?), strict: if kinds.is_empty() { None } else { Some(read_strict(ctx, kinds)?) },
        guardrail_held: Some(read_guardrail_held(ctx, &guardrail_policy(ctx), &tasks)?),
    };
    tasks.iter().map(|t| public(ctx, t, &pre)).collect()
}

/// `readTaskCatalog(ctx, id, "public")`: the strict rule and the hold are read for this task.
pub fn one_task_public(ctx: &Ctx, id: &str) -> Res<Option<Object>> {
    let Some(t) = ctx.db.get::<CatalogRow>(&format!("SELECT {CATALOG_COLUMNS} FROM tasks WHERE id = ?"), [id])? else { return Ok(None) };
    let pre = Preload { window: task_window(ctx).enabled, occupancy: Some(read_occupancy(ctx, &ctx.now_iso(), Some(id))?), ..Default::default() };
    public(ctx, &t, &pre).map(Some)
}

/// Only generated tasks need board labels in the snapshot; the site reads other labels from task files.
pub fn read_task_summaries(ctx: &Ctx, include_backlog: bool) -> Res<Vec<Value>> {
    let window = task_window(ctx).enabled;
    let tasks = ctx.db.all::<CatalogRow>(&format!("SELECT {SUMMARY_COLUMNS} FROM tasks {} ORDER BY id", backlog_filter(window, include_backlog)), [])?;
    // Unlike the catalog, the snapshot accepts whole numbers only.
    for (i, t) in tasks.iter().enumerate() {
        let expected = match &t.slots { Loose::Text(_) => "number", Loose::Number(n) if js::integer(Some(&js::num(*n))).is_none() => "an integer", _ => continue };
        return Err(crate::util::Error::Internal(format!("Expected {expected}\n  at [{i}][\"slots\"]")));
    }
    let (occupancy, nobody) = (read_occupancy(ctx, &ctx.now_iso(), None)?, Occupancy::default());
    tasks.iter().map(|row| {
        let t = &row.task;
        let (state, rest) = task_occupancy(ctx, row, window, Some(occupancy.get(&t.id).unwrap_or(&nobody)))?;
        let mut out = Object::new();
        out.insert("id".into(), t.id.as_str().into());
        out.insert("state".into(), state.into());
        out.extend(rest);
        if t.synthetic != 1 {
            return Ok(out.into());
        }
        out.insert("title".into(), task_display_title(t).into());
        out.insert("kind".into(), t.kind.as_str().into());
        out.insert("min_tier".into(), t.min_tier.as_str().into());
        if t.skill_track != "general" {
            out.insert("skill_track".into(), t.skill_track.as_str().into());
        }
        let targets = parse_json_or(&t.targets, json!([]));
        // `targets.length > 0`: also of a text. Of null it throws.
        if match &targets { Value::Null => return Err(crate::util::Error::Internal(format!("{}: targets is null", t.id))), Value::Array(a) => !a.is_empty(), Value::String(s) => !s.is_empty(), _ => false } {
            out.insert("targets".into(), targets);
        }
        if row.priority != Loose::Number(0.0) {
            out.insert("priority".into(), row.priority.to_json());
        }
        Ok(out.into())
    }).collect()
}
