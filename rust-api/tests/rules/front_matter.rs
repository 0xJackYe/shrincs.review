//! Front matter, whole and damaged. How an error of the YAML parser is worded is not compared. Some odd YAML that no
//! record uses, such as a map as a key, is taken by one parser and refused by the other.
use super::Found;
use serde_json::{Value, json};
use shrincs_api::{checker::frontmatter::parse_front_matter, js};

pub fn compare(c: &Value) -> Found {
    let text = c[0].as_str().unwrap();
    let got = match parse_front_matter(text, "P") {
        Ok((data, body)) => json!({ "data": data, "body": body }),
        Err(e) => json!({ "error": if e.contains("invalid YAML") { "P: invalid YAML".to_owned() } else { e } }),
    };
    let invalid = |v: &Value| v.get("error").is_some_and(|e| e == "P: invalid YAML");
    if invalid(&c[1]) != invalid(&got) {
        return Some(super::PARSER.into());
    }
    super::different(&js::slice(text, 0, 1_500), &js::stringify(&c[1]), &js::stringify(&got))
}
