//! Questions to the swarm (ADR 0041): asking, the review queue, the maintainer's decisions. Mirrors api/src/questions.ts.
//! Ported so far: the queue policy. The rest belongs to part 7.
use crate::{context::Ctx, js, util::Object};
use serde_json::Value;

pub const TITLE_MAX: usize = 200;
pub const QUESTION_MAX: usize = 1000;
pub const WHY_MAX: usize = 1000;
/// Audit ops of a queued question and of a decision on one. A rebuild replays them.
pub const QUEUE_OP: &str = "question.queue";
pub const REVIEW_OP: &str = "question.review";

pub struct QueuePolicy {
    /// Questions of these tiers wait for review.
    pub review_tiers: Vec<String>,
    pub queue_per_person_per_day: f64,
    pub queue_max_pending: f64,
}

/// `policy.rates.questions` over the defaults.
pub fn queue_policy(ctx: &Ctx) -> QueuePolicy {
    let key = |k| ["rates", "questions", k];
    let text = |v: &Value| v.as_str().map_or_else(|| js::stringify(v), str::to_owned);
    QueuePolicy {
        review_tiers: ctx.policy.at(&key("review_tiers")).and_then(Value::as_array).map_or_else(|| vec!["T0".into()], |t| t.iter().map(text).collect()),
        queue_per_person_per_day: ctx.policy.num(&key("queue_per_person_per_day")).unwrap_or(10.0),
        queue_max_pending: ctx.policy.num(&key("queue_max_pending")).unwrap_or(500.0),
    }
}

crate::signatures! {
    /// POST /questions and the MCP tool.
    pub fn ask_question(ctx: &Ctx, person: i64, body: &Object, request_id: &str) -> Value = "askQuestion";
    pub fn how_to_ask(ctx: &Ctx) -> Value = "howToAsk";
    /// GET /questions/queue. `boundary`: None draws one.
    pub fn queue_view(ctx: &Ctx, boundary: Option<&str>) -> Value = "queueView";
    /// The `questions` of the snapshot. `boundary`: None draws one.
    pub fn question_views(ctx: &Ctx, boundary: Option<&str>) -> Vec<Value> = "questionViews";
    /// POST /admin/questions/review and the maintainer control.
    pub fn review_questions(ctx: &Ctx, maintainer: i64, body: &Object, request_id: &str) -> Value = "reviewQuestions";
}
