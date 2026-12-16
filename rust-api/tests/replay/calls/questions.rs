//! Direct calls of the functions that were in questions.ts.
use super::Call;
use serde_json::json;
use shrincs_api::questions;

pub const CALLS: &[Call] = &[
    ("questions.askQuestion", |ctx, a| questions::ask_question(ctx, a.get(0)?, &a.get(1)?, &a.get::<String>(2)?)),
    ("questions.duplicateOf", |ctx, a| Ok(json!(questions::duplicate_of(ctx, &a.get::<String>(0)?, &a.get::<String>(1)?, a.get::<Option<String>>(2)?.as_deref())?))),
    ("questions.howToAsk", |ctx, _| questions::how_to_ask(ctx)),
    ("questions.questionViews", |ctx, a| Ok(questions::question_views(ctx, a.get::<Option<String>>(0)?.as_deref(), a.get::<Option<String>>(1)?.as_deref())?.into())),
    ("questions.questionViewsPage", |ctx, a| {
        let filter = a.at(1);
        let (text, whole) = (|k: &str| filter.and_then(|f| f.get(k)?.as_str()), |k: &str| filter.and_then(|f| f.get(k)?.as_u64()).map(|n| n as usize));
        Ok(questions::question_views_page(ctx, a.get::<Option<String>>(0)?.as_deref(), text("target"), text("id"), whole("offset").unwrap_or(0), whole("limit"))?.into())
    }),
    ("questions.queueView", |ctx, a| questions::queue_view(ctx, a.get::<Option<String>>(0)?.as_deref())),
    ("questions.reviewQuestions", |ctx, a| questions::review_questions(ctx, a.get(0)?, &a.get(1)?, &a.get::<String>(2)?)),
];
