//! Automatic AI review and designation (ADR 0035). The API owns the queue, the hard budget, the designation and its
//! effect; a Lambda makes the model call. Mirrors api/src/autoreview.ts.
//! Ported so far: reading designations. Queue, budget, results and the maintainer actions belong to part 8.
use crate::{
    audit::AuditEntry,
    checker::{
        auto_review::{Designation, designation_requires_confirmation, has_unverified_execution_caveat}, model::{FindingBundle, RecordFile, RepoContent}, text::locale_cmp,
    },
    context::Ctx, graveyard_mission::promoted_misalignment_designations, js, util::{Error, Res, sha256},
};
use indexmap::IndexMap;
use parking_lot::Mutex;
use serde_json::{Value, json};
use std::{collections::{HashMap, HashSet}, sync::Arc};

/// Owner decision 2026-12-13: $2,000 a day (raised from $500; $50 initially) and $30,000 a month so auto-review can
/// triage high PR volume without throttling on budget. `AUTO_REVIEW_LIMITS`: per item, per day, per month, in USD.
pub const PER_ITEM_USD: f64 = 2.0;
pub const PER_DAY_USD: f64 = 2000.0;
pub const PER_MONTH_USD: f64 = 30000.0;
/// Default in-flight cap matching Lambda reserved_concurrency so async invocations never pile up into 20-min timeouts.
pub const DEFAULT_MAX_IN_FLIGHT: i64 = 20;
/// µUSD per USD.
pub const M: f64 = 1_000_000.0;

crate::row! {
    pub struct DesignationRow {
        pub object: String,
        /// "finding" | "object"
        pub kind: String,
        pub job: String,
        pub content_hash: String,
        pub verdict: String,
        pub severity: Option<String>,
        pub confidence: f64,
        pub duplicate_of: Option<String>,
        pub citations: String,
        pub reasoning: String,
        pub model: String,
        pub cost_micros: f64,
        pub effect: String,
        pub confirmed_by: Option<String>,
        pub confirmed_at: Option<String>,
        pub at: String,
        pub proof_related: i64,
        pub prover_verified_by: Option<String>,
        pub prover_verified_at: Option<String>,
        pub prover_evidence: Option<String>,
        /// Hash of the finding record the designation judged (`finding_content_hash`); None for objects and older rows.
        pub finding_hash: Option<String>,
    }
}

// ---------------------------------------------------------------- designation reads

pub fn designation_row(ctx: &Ctx, object: &str) -> Res<Option<DesignationRow>> {
    ctx.db.get("SELECT * FROM designations WHERE object = ?", [object])
}

/// Finding ID to its place in `repo.findings`: the first one with the ID, and the last one. TypeScript takes the first for
/// the claimed severity and the last for the hash.
struct FindingIndex(HashMap<String, (usize, usize)>);

fn finding_index(repo: &RepoContent) -> Arc<FindingIndex> {
    repo.memo.get(|| {
        let mut index: HashMap<String, (usize, usize)> = HashMap::new();
        for (i, b) in repo.findings.iter().enumerate() {
            index.entry(b.finding.id().to_owned()).and_modify(|at| at.1 = i).or_insert((i, i));
        }
        FindingIndex(index)
    })
}

/// None when there is no such finding. `repo` is `ctx.repo.as_deref()` in most calls.
pub fn claimed_severity_of(repo: Option<&RepoContent>, object: &str) -> Option<String> {
    let repo = repo?;
    let (first, _) = *finding_index(repo).0.get(object)?;
    repo.findings[first].finding.str("claimed_severity").map(str::to_owned)
}

/// Hash of one record: `JSON.stringify([r.path, r.data, r.body])`.
pub fn hash_record(r: &RecordFile) -> String {
    let mut text = String::from("[");
    js::quote(&r.path, &mut text);
    text.push(',');
    js::write(&r.data, &mut text);
    text.push(',');
    js::quote(&r.body, &mut text);
    text.push(']');
    sha256(text)
}

/// Hash of a finding's own record (path, front matter, body), without its reviews: the content a designation judged.
pub fn finding_content_hash(b: &FindingBundle) -> String {
    hash_record(&b.finding)
}

#[derive(Default)]
struct FindingHashes(Mutex<HashMap<String, String>>);

/// `findingHashLookup(repo)(id)`: computed on first use per ID and kept with the content.
fn finding_hash(repo: Option<&RepoContent>, id: &str) -> Option<String> {
    let repo = repo?;
    let hashes = repo.memo.get(FindingHashes::default);
    if let Some(h) = hashes.0.lock().get(id) {
        return Some(h.clone());
    }
    let (_, last) = *finding_index(repo).0.get(id)?;
    let h = finding_content_hash(&repo.findings[last]);
    hashes.0.lock().insert(id.to_owned(), h.clone());
    Some(h)
}

impl DesignationRow {
    fn designation(&self) -> Designation {
        Designation {
            object: self.object.clone(), verdict: self.verdict.clone(), severity: self.severity.clone(), duplicate_of: self.duplicate_of.clone(), effect: self.effect.clone(),
            confirmed: self.confirmed_by.is_some(), at: self.at.clone(), accepted_since: None, proof_related: self.proof_related == 1,
            prover_verified: self.prover_verified_by.is_some(), confidence: Some(self.confidence), unverified_execution: Some(has_unverified_execution_caveat(&self.reasoning)),
        }
    }
    /// `rowNeedsConfirmation`.
    pub fn needs_confirmation(&self, claimed_severity: Option<&str>) -> bool {
        designation_requires_confirmation(&self.designation(), claimed_severity)
    }
    /// `rowToDesignation`: None when the finding has changed since it was judged.
    fn to_designation(&self, repo: Option<&RepoContent>) -> Option<Designation> {
        if self.kind == "finding" && let Some(judged) = self.finding_hash.as_ref().filter(|h| !h.is_empty())
            && finding_hash(repo, &self.object).is_some_and(|now| now != *judged)
        {
            return None;
        }
        let mut d = self.designation();
        if designation_requires_confirmation(&d, claimed_severity_of(repo, &self.object).as_deref()) {
            d.effect = "provisional".into();
        }
        Some(d)
    }
}

/// The designations as they were when the lookup was made.
pub struct DesignationLookup {
    rows: HashMap<String, DesignationRow>,
    promoted: IndexMap<String, Designation>,
    repo: Option<Arc<RepoContent>>,
}

impl DesignationLookup {
    pub fn get(&self, id: &str) -> Option<Designation> {
        match self.rows.get(id) {
            Some(r) => r.to_designation(self.repo.as_deref()),
            None => self.promoted.get(id).cloned(),
        }
    }
}

/// For `DeriveContext::designation`. Pass `include_promoted_misalignments: false` for ledger settlement guardrail amnesty.
/// `repo` (default `ctx.repo.as_ref()`) is the content being derived: a finding designation bound to a finding hash applies only
/// while that finding's record still hashes the same. An author who amends the finding (for example its
/// `claimed_severity`) after the designation cannot change how the earlier judgement applies; the amended content
/// re-queues the automatic review (its content hash changed) and the next designation is bound to the new record.
/// Rows without a finding hash (objects, designations from before the hash was recorded) apply as before.
pub fn designation_lookup(ctx: &Ctx, include_promoted_misalignments: bool, repo: Option<&Arc<RepoContent>>) -> Res<DesignationLookup> {
    Ok(DesignationLookup {
        rows: ctx.db.all::<DesignationRow>("SELECT * FROM designations", [])?.into_iter().map(|r| (r.object.clone(), r)).collect(),
        promoted: if include_promoted_misalignments { promoted_misalignment_designations(ctx)? } else { IndexMap::new() },
        repo: repo.cloned(),
    })
}

/// Merged effective checker designations from `designations` plus non-overridden promoted misalignments.
pub fn effective_designations(ctx: &Ctx) -> Res<Vec<Designation>> {
    let rows = ctx.db.all::<DesignationRow>("SELECT * FROM designations ORDER BY object", [])?;
    let seen: HashSet<&str> = rows.iter().map(|r| r.object.as_str()).collect();
    let mut out: Vec<Designation> = rows.iter().filter_map(|r| r.to_designation(ctx.repo.as_deref())).collect();
    out.extend(promoted_misalignment_designations(ctx)?.into_values().filter(|d| !seen.contains(d.object.as_str())));
    out.sort_by(|a, b| locale_cmp(&a.object, &b.object));
    Ok(out)
}

/// Cheap fingerprint of live designations and promoted misalignments for Knowledge Atlas cache invalidation.
pub fn designations_fingerprint(ctx: &Ctx) -> Res<String> {
    let part = |sql: &str| -> Res<String> {
        let (n, latest) = ctx.db.get::<(i64, Option<String>)>(sql, [])?.unwrap_or_default();
        Ok(format!("{n}:{}", latest.unwrap_or_default()))
    };
    let designations = part("SELECT COUNT(*) AS n, MAX(COALESCE(confirmed_at, prover_verified_at, at)) AS latest FROM designations")?;
    let promoted = part("SELECT COUNT(*) AS n, MAX(COALESCE(promoted_at, decided_at, created_at)) AS latest FROM misalignments WHERE state = 'promoted'")?;
    Ok(format!("{designations}|{promoted}"))
}

/// Public shape (API, MCP, snapshot, site). `publicDesignation(undefined)` is null: map over the row.
pub fn public_designation(r: &DesignationRow, claimed_severity: Option<&str>) -> Res<Value> {
    let set = |v: &Option<String>| v.as_ref().is_some_and(|v| !v.is_empty());
    let effect = if r.needs_confirmation(claimed_severity) { "provisional" } else { &r.effect };
    let advisory = r.proof_related == 1 && !set(&r.prover_verified_by);
    let status = if advisory { "advisory" } else if effect != "provisional" { "decided" } else if set(&r.confirmed_by) { "confirmed" } else { "provisional" };
    let citations = js::parse(&r.citations).ok_or_else(|| Error::Internal(format!("designation {}: citations are not JSON", r.object)))?;
    Ok(json!({
        "object": r.object, "kind": r.kind, "verdict": r.verdict, "severity": r.severity, "confidence": js::num(r.confidence), "duplicate_of": r.duplicate_of,
        "citations": citations, "reasoning": r.reasoning, "model": r.model, "cost_usd": js::num(r.cost_micros / M), "effect": effect, "status": status,
        "confirmed_by": r.confirmed_by, "confirmed_at": r.confirmed_at, "at": r.at, "automatic": true, "advisory": advisory, "proof_related": r.proof_related == 1,
        "prover_verification": set(&r.prover_verified_by).then(|| json!({ "by": r.prover_verified_by, "at": r.prover_verified_at, "evidence": r.prover_evidence })),
    }))
}

pub fn all_designations(ctx: &Ctx) -> Res<Vec<Value>> {
    let rows = ctx.db.all::<DesignationRow>("SELECT * FROM designations ORDER BY object", [])?;
    rows.iter().map(|r| public_designation(r, claimed_severity_of(ctx.repo.as_deref(), &r.object).as_deref())).collect()
}

/// `{ queued, backlog }` of `enqueueFromImport`.
#[derive(Clone, Copy, Debug, Default)]
pub struct Enqueued {
    pub queued: i64,
    pub backlog: i64,
}

crate::signatures! {
    /// Called by `import_repo` when auto review is configured. New or changed open items are queued; on the first import
    /// after enabling, the backlog is recorded without queueing it.
    pub fn enqueue_from_import(ctx: &Ctx, repo: &RepoContent, request_id: &str) -> Enqueued = "enqueueFromImport";
    /// Rebuild: designations, confirmations, clears. False when the entry is none of these.
    pub fn replay_auto_review(ctx: &Ctx, e: &AuditEntry) -> bool = "replayAutoReview";
}
