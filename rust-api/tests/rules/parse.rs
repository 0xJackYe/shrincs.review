//! The answer of the automatic reviewer.
use super::Found;
use serde_json::{Value, json};
use shrincs_api::{checker::auto_review::parse_auto_review_output, js};

pub fn compare(c: &Value) -> Found {
    let got = match parse_auto_review_output(c[0].as_str().unwrap(), c[1].as_str().unwrap(), c[2].as_array().unwrap(), c[4].as_u64().unwrap() as usize) {
        Err(_) => json!("throws"),
        Ok(Ok(v)) => json!({ "ok": true, "value": v }),
        Ok(Err(e)) => json!({ "ok": false, "error": e }),
    };
    super::different(&c[0].to_string(), &js::stringify(&c[3]), &js::stringify(&got))
}
