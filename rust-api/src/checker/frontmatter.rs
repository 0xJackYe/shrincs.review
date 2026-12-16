//! Front matter and YAML. Mirrors checker/src/frontmatter.ts.
//! Not ported: refusing forbidden characters, duplicate keys and aliases as the TypeScript does (part 3).
use crate::js;
use serde_json::Value;

/// A YAML document as JSON, with JavaScript's numbers.
pub fn parse_yaml(text: &str) -> Result<Value, String> {
    let mut v: Value = serde_yaml::from_str(text).map_err(|e| format!("invalid YAML: {e}"))?;
    js::normalise(&mut v);
    Ok(v)
}

/// The front matter and the body of a record. Error texts name `path`.
pub fn parse_front_matter(text: &str, path: &str) -> Result<(Value, String), String> {
    let normal;
    let text = if text.contains('\r') {
        normal = text.replace("\r\n", "\n").replace('\r', "\n");
        &normal
    } else {
        text
    };
    let rest = text.strip_prefix("---\n").ok_or_else(|| format!("{path}: missing front matter"))?;
    let end = rest.find("\n---").ok_or_else(|| format!("{path}: unterminated front matter"))?;
    // With its line end, so that a block scalar on the last line keeps its final newline as in Bun's parser.
    let data = parse_yaml(&rest[..=end]).map_err(|e| format!("{path}: {e}"))?;
    if !data.is_object() {
        return Err(format!("{path}: front matter is not a mapping"));
    }
    let body = rest[end + 1..].find('\n').map(|i| rest[end + 1 + i + 1..].to_owned()).unwrap_or_default();
    Ok((data, body))
}
