//! Records with damaged fields.
use super::Found;
use serde_json::{Value, json};
use shrincs_api::{checker::schema::validate_record, js};

pub fn compare(c: &Value) -> Found {
    let data = js::parse(c[2].as_str().unwrap()).unwrap();
    let got: Value = validate_record(c[0].as_str().unwrap(), c[1].as_str().unwrap(), data.as_object().unwrap()).iter().map(|i| json!({ "path": i.path, "rule": i.rule, "message": i.message, "level": i.level.text() })).collect();
    super::different(&format!("{} {} {}", c[0], c[1], js::slice(c[2].as_str().unwrap(), 0, 1_500)), &js::stringify(&c[3]), &js::stringify(&got))
}
