//! Derived status (REQ-311, REQ-411, REQ-5101, REQ-1108): rules over merged records and policy. Mirrors checker/src/derive.ts.
//! Ported so far: the types, `currentRound` and `isAmnestyPromotedGraveyard`. The rules belong to part 4.
use super::{auto_review::Designation, model::{FindingBundle, RecordFile, RepoContent}, policy::Policy, text::locale_cmp};
use crate::{js::{self, Ms}, util::{Object, Res}};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{rc::Rc, sync::{Arc, LazyLock}};

#[derive(Clone, Debug)]
pub struct ReviewerInfo {
    pub tier: String,
    pub badge: bool,
    /// Listed in the maintainer-curated conflicts register (governance/conflicts.yaml, REQ-204).
    pub conflicted: bool,
}

/// Looks a fact up by review, finding or object ID.
pub type ById<T> = Rc<dyn Fn(&str) -> Res<T>>;
/// The same for one review round of a finding.
pub type ByRound = Rc<dyn Fn(&str, i64) -> Res<bool>>;

/// Everything the rules ask that is not in the records. An absent lookup is None, as `undefined` in TypeScript.
///
/// The lookups read the database, so they can fail, and every function that takes a context returns `Res`. They own what
/// they need (`tasks::derive_ctx` clones the `Ctx` into them). So a context is cheap to clone, and to override:
/// `DeriveContext { require_final_auto_review: false, ..dctx.clone() }`. Never keep one in `ctx.memo`: it would keep itself alive.
#[derive(Clone)]
pub struct DeriveContext {
    pub policy: Arc<Policy>,
    /// Reviewer facts keyed by numeric GitHub ID. Unknown IDs are treated as T1 without badge.
    pub people: Rc<dyn Fn(i64) -> Res<ReviewerInfo>>,
    pub now: Ms,
    /// Count of initial-cohort review leases still active for a finding (wait barrier, §5.11 step 1).
    pub active_review_leases: Option<ById<i64>>,
    /// Whether escalation slots for the round have closed (expired or submitted).
    pub escalation_closed: Option<ByRound>,
    /// Whether escalation slots have been opened for the round. Default true: escalation is immediate (§5.11 step 3).
    pub escalation_opened: Option<ByRound>,
    /// Independence violations discovered after merge (REQ-593 rings/clusters, REQ-596). Returns a reason or None.
    pub not_counted: Option<ById<Option<String>>>,
    /// Reviews flagged `hygiene:echo-review` (REQ-595); each flagged round needs extra independent reviews.
    pub echo_review: Option<ById<bool>>,
    /// Automatic AI designation for a finding or graph object (ADR 0035). Absent = none.
    pub designation: Option<ById<Option<Designation>>>,
    /// Two-stage cumulative classification (owner direction 2026-12-13): when true and `policy.quorum.auto_review_min_swarm_reviews > 0`,
    /// swarm reviews do not finalize a finding before the cumulative automatic Claude review runs; once Claude's designation
    /// lands it makes the final classification (overturnable only by reviews created strictly after the designation or a DEC-).
    pub require_final_auto_review: bool,
    /// Full ISO-8601 timestamp when a review was recorded, by (review, reviewer, subject), allowing post-designation
    /// peer reviews submitted later on the same UTC day as the designation to count toward overturning it.
    #[allow(clippy::type_complexity)]
    pub review_recorded_at: Option<Rc<dyn Fn(&str, i64, &str) -> Res<Option<String>>>>,
    /// Whether the badge holder confirmed this review in the browser (`POST /api/v1/reviews/:id/confirm-human`). The
    /// review's own `human_confirmed: true` is front matter its author writes, so where the confirmations are known (the
    /// Task API) a review counts as the human expert review only with one. Absent: the front matter alone decides.
    #[allow(clippy::type_complexity)]
    pub human_confirmed: Option<Rc<dyn Fn(&str, i64) -> Res<bool>>>,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct CountedReview {
    pub id: String,
    pub verdict: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub duplicate_of: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub level: Option<String>,
    pub counted: bool,
    /// Why not counted: wrong-round, self-review, duplicate-reviewer, autopilot-badge, ...
    #[serde(skip_serializing_if = "Option::is_none")]
    pub reason: Option<String>,
    pub reviewer: i64,
    pub tier: String,
    pub badge: bool,
    /// Badge holder reviewing supervised/manual with confirmation (REQ-512).
    pub human_badge: bool,
    /// Review created date (for withdrawal timing and points).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub created: Option<String>,
    /// Review round the review was filed in.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub review_round: Option<i64>,
}

/// Fields in the order `deriveFinding` writes them.
#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct FindingOutcome {
    pub id: String,
    /// A `FindingState`.
    pub state: String,
    pub verified_severity: Option<String>,
    pub claimed_severity: String,
    pub review_round: i64,
    pub reviews: Vec<CountedReview>,
    pub support: i64,
    pub refute: i64,
    /// Canonical finding ID to the number of reviews that name it.
    pub duplicate: Object,
    pub quorum_needed: f64,
    pub badge_needed: bool,
    pub badge_met: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub duplicate_of: Option<String>,
    pub rescope_proposed: bool,
    pub rule_version: String,
    /// Human-readable explanation of which rule step decided the state.
    pub explanation: String,
    /// DEC- file that set the state, when a decision did.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub decided_by: Option<String>,
    /// Withdrawn after the first refuting review was submitted: full refutation penalty applies (REQ-412).
    #[serde(skip_serializing_if = "Option::is_none")]
    pub withdrawn_after_refutation: Option<bool>,
    /// The round went through escalation.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub escalated: Option<bool>,
    /// ADR 0035: the automatic designation and whether it set the state: `{ verdict, severity, effect, confirmed, at, applied,
    /// overturned, advisory, proof_related, prover_verified }`.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub designation: Option<Value>,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct DerivedGraveyardEntry {
    /// GRV-auto-<subject> for derived entries, GRV-nnnnnn for submitted.
    pub id: String,
    pub kind: String,
    pub subject: String,
    pub reason_code: String,
    pub derived: bool,
    pub authors: Vec<i64>,
    pub summary: String,
    pub at: String,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub struct ReleasedLease {
    pub id: String,
    pub task: String,
    pub holder: i64,
    pub release_reason: String,
    pub outcome_note: Option<String>,
    pub at: String,
    pub targets: Option<Vec<String>>,
}

#[derive(Clone, Debug, Default, Serialize)]
pub struct DerivedAll {
    pub rule_version: String,
    pub findings: Vec<FindingOutcome>,
    /// Status per curated node, deliverable node and submitted GRV- entry, keyed by ID.
    pub nodes: Object,
    pub graveyard: Vec<DerivedGraveyardEntry>,
}

crate::signatures! {
    /// Counted or not, with the reason (§5.10, REQ-203, REQ-204, REQ-593, REQ-596), in (created, id) order.
    pub fn classify_reviews(subject: &str, authors: &[i64], reviews: &[Arc<RecordFile>], round: i64, dctx: &DeriveContext) -> Vec<CountedReview> = "classifyReviews";
    /// A finding's state and verified severity from its merged records (§4.2, §5.11).
    pub fn derive_finding(bundle: &FindingBundle, dctx: &DeriveContext) -> FindingOutcome = "deriveFinding";
    /// A `NodeStatus`. `superseded_by` and `decisions` default to empty lists.
    pub fn derive_node_status(node: &RecordFile, reviews: &[Arc<RecordFile>], dctx: &DeriveContext, superseded_by: &[String], decisions: &[Arc<RecordFile>]) -> &'static str = "deriveNodeStatus";
    /// Derived graveyard entries (REQ-341, REQ-342) and submitted GRV- files.
    pub fn derive_graveyard(repo: &RepoContent, outcomes: &[FindingOutcome], released: &[ReleasedLease]) -> Vec<DerivedGraveyardEntry> = "deriveGraveyard";
    /// `released` defaults to an empty list.
    pub fn derive_all(repo: &RepoContent, dctx: &DeriveContext, released: &[ReleasedLease]) -> DerivedAll = "deriveAll";
}

/// The finding's current review round: the amendment input, raised by every veto/reopen/upheld appeal (REQ-412, REQ-413).
pub fn current_round(bundle: &FindingBundle) -> i64 {
    let changes = |d: &RecordFile| {
        let (kind, outcome) = (d.str("kind"), d.str("outcome"));
        matches!(kind, Some("veto" | "reopen")) || outcome == Some("reopened") || (kind == Some("appeal") && outcome == Some("upheld"))
    };
    let mut decisions: Vec<&Arc<RecordFile>> = bundle.decisions.iter().collect();
    decisions.sort_by(|a, b| by_created(a, b));
    let first = js::integer(bundle.finding.get("review_round")).unwrap_or(1);
    decisions.into_iter().filter(|d| changes(d)).fold(first, |round, d| js::integer(d.get("review_round_new")).unwrap_or(round + 1))
}

/// Order of records by `created`, then `id`.
pub fn by_created(a: &RecordFile, b: &RecordFile) -> std::cmp::Ordering {
    locale_cmp(a.str("created").unwrap_or(""), b.str("created").unwrap_or("")).then_with(|| locale_cmp(a.id(), b.id()))
}

/// Whether a graveyard record has been upgraded into a finding by the owner's separate model track under full
/// guardrail amnesty (`promoted_to_finding: FND-nnnnnn`). Such a record is superseded as a "What Holds" claim
/// (`derive_node_status` gives "deprecated"), while its original `null-result-accepted` payout stands untouched.
pub fn is_amnesty_promoted_graveyard(node: &RecordFile) -> bool {
    static FINDING: LazyLock<regex::Regex> = LazyLock::new(|| regex::Regex::new(r"^FND-[0-9]{6,}$").unwrap());
    node.str("type") == Some("graveyard") && node.str("promoted_to_finding").is_some_and(|f| FINDING.is_match(f))
}
