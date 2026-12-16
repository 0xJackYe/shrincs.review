//! Quotation limits (REQ-314, REQ-1106, 02 §3.3, policy/quotes.yaml). Mirrors checker/src/lint-quotes.ts.
//! A quote is a Markdown blockquote (or fenced code block) followed immediately by a Template A or B attribution.
use super::issues::{Issue, err, flag};
use crate::{js::{self, Folded}, util::strings};
use indexmap::IndexMap;
use regex::Regex;
use serde_json::Value;
use std::sync::LazyLock;

pub struct Quote {
    /// 1-based line where the quote starts.
    pub line: usize,
    pub words: usize,
    /// 'A' or 'B'.
    pub template: char,
    /// As resolved: pin license, or the license named in Template A, or CC-BY-4.0.
    pub license: String,
    pub class_name: String,
}

/// Prose words: whitespace-separated tokens containing a letter or digit; long hex strings do not count (REQ-314).
pub fn count_words(text: &str) -> usize {
    static WORD: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"[\p{L}\p{N}]").unwrap());
    static HEXISH: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"^(?:0x)?[0-9a-fA-F]{8,}[,.;:]?$").unwrap());
    text.split(js::is_space).filter(|w| WORD.is_match(w) && !HEXISH.is_match(&w.replace(['`', '*', '_'], ""))).count()
}

fn attribution_template(text: &str) -> Option<char> {
    static TEMPLATE_A: LazyLock<Folded> = LazyLock::new(|| Folded::new(r"^[\s]*quoted from\b"));
    static TEMPLATE_B: LazyLock<Folded> = LazyLock::new(|| Folded::new(r"licensed under cc by 4\.0"));
    if TEMPLATE_B.is_match(text) {
        Some('B')
    } else if TEMPLATE_A.is_match(text) {
        Some('A')
    } else {
        None
    }
}

/// `pins`: their front matter.
fn resolve_license(attr: &str, template: char, pins: &[&Value]) -> String {
    static SHA: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"(?-u:\b)[0-9a-f]{7,64}(?-u:\b)").unwrap());
    if template == 'B' {
        return "CC-BY-4.0".into();
    }
    let attr_text = attr.replace('`', " ");
    if let Some(sha) = SHA.find(&attr_text).map(|m| m.as_str())
        && let Some(pin) = pins.iter().find(|p| p.get("commit").and_then(Value::as_str).is_some_and(|c| c.starts_with(sha)))
    {
        return js::string_of(pin.get("license"));
    }
    stated_license(attr).filter(|s| !s.is_empty() && !s.to_ascii_lowercase().contains("no license")).unwrap_or_else(|| "none".into())
}

/// Same result as `/Licensed as stated in that document:\s*`?([^`.]+?)`?\s*(?:\.|$)/i`, in linear time.
pub fn stated_license(attr: &str) -> Option<String> {
    const PREFIX: &str = "licensed as stated in that document:";
    const MAX: usize = 512;
    let lower = attr.to_ascii_lowercase();
    lower.match_indices(PREFIX).find_map(|(at, _)| {
        let rest = js::slice(&attr[at + PREFIX.len()..], 0, MAX).into_owned();
        let rest = rest.trim_start_matches(js::is_space);
        let rest = rest.strip_prefix('`').unwrap_or(rest);
        let (value, after) = rest.split_at(rest.find(['`', '.']).unwrap_or(rest.len()));
        let after = after.strip_prefix('`').unwrap_or(after).trim_start_matches(js::is_space);
        (!value.is_empty() && (after.is_empty() || after.starts_with('.'))).then(|| js::trim(value).to_owned())
    })
}

/// `quotes.classes`: name, `per_quote`, `per_node` and the licenses.
fn classes(policy: &Value) -> Vec<(&str, f64, f64, Vec<String>)> {
    let number = |c: &Value, k: &str| c.get(k).and_then(Value::as_f64).unwrap_or(f64::NAN);
    policy.get("classes").and_then(Value::as_object).into_iter().flatten().map(|(name, c)| (name.as_str(), number(c, "per_quote"), number(c, "per_node"), strings(c.get("licenses")))).collect()
}

/// Class for a license. Licenses the policy does not list fall into the strictest class (ADR-1004).
pub fn class_for(license: &str, policy: &Value) -> String {
    let classes = classes(policy);
    if let Some(c) = classes.iter().find(|c| c.3.iter().any(|l| l == license)) {
        return c.0.to_owned();
    }
    let (mut strictest, mut min) = ("", f64::INFINITY);
    for c in &classes {
        if c.1 < min {
            (min, strictest) = (c.1, c.0);
        }
    }
    strictest.to_owned()
}

struct Block<'a> {
    start: usize,
    /// Exclusive line index.
    end: usize,
    text: Vec<&'a str>,
    is_quote: bool,
}

/// The line without up to three spaces at its start.
fn unindented(line: &str) -> &str {
    let spaces = line.bytes().take(3).take_while(|b| *b == b' ').count();
    &line[spaces..]
}

/// `/^ {0,3}> ?/`: the text of a line of a blockquote.
fn quoted(line: &str) -> Option<&str> {
    let rest = unindented(line).strip_prefix('>')?;
    Some(rest.strip_prefix(' ').unwrap_or(rest))
}

/// `/^ {0,3}(`{3,}|~{3,})(.*)$/`: the mark, its length and what follows.
fn fence(line: &str) -> Option<(char, usize, &str)> {
    let line = unindented(line);
    let mark = line.chars().next().filter(|c| matches!(c, '`' | '~'))?;
    let rest = line.trim_start_matches(mark);
    let length = line.len() - rest.len();
    (length >= 3).then_some((mark, length, rest))
}

fn blocks<'a>(lines: &[&'a str]) -> Vec<Block<'a>> {
    let mut out = vec![];
    let mut i = 0;
    while i < lines.len() {
        // `.` matches no line end, and JavaScript counts U+2028, U+2029 and a lone carriage return as such.
        if let Some((mark, length, _)) = fence(lines[i]).filter(|(mark, _, rest)| !(rest.contains(['\r', '\u{2028}', '\u{2029}']) || (*mark == '`' && rest.contains('`')))) {
            let closes = |l: &&str| fence(l).is_some_and(|(m, n, rest)| m == mark && n >= length && rest.bytes().all(|b| matches!(b, b' ' | b'\t')));
            let j = lines[i + 1..].iter().position(closes).map_or(lines.len(), |n| i + 1 + n);
            out.push(Block { start: i, end: (j + 1).min(lines.len()), text: lines[i + 1..j].to_vec(), is_quote: false });
            i = j + 1;
        } else if quoted(lines[i]).is_some() {
            let text: Vec<&str> = lines[i..].iter().map_while(|l| quoted(l)).collect();
            let end = i + text.len();
            out.push(Block { start: i, end, text, is_quote: true });
            i = end;
        } else {
            i += 1;
        }
    }
    out
}

/// Find attributed quotes in a Markdown body, and the lines and words of blockquotes without an attribution.
pub fn find_quotes(body: &str, pins: &[&Value], policy: &Value) -> (Vec<Quote>, Vec<(usize, usize)>) {
    let body = body.replace("\r\n", "\n");
    let lines: Vec<&str> = body.split('\n').collect();
    let is_blank = |l: &str| js::trim(l).is_empty();
    let (mut quotes, mut unattributed) = (vec![], vec![]);
    for b in blocks(&lines) {
        let mut content = &b.text[..];
        let mut attr: Option<String> = None;
        if b.is_quote {
            // Attribution as the last paragraph inside the blockquote.
            let end = content.iter().rposition(|l| !is_blank(l)).map_or(0, |k| k + 1);
            let start = content[..end].iter().rposition(|l| is_blank(l)).map_or(0, |p| p + 1);
            let last = content[start..end].join(" ");
            if start > 0 && attribution_template(&last).is_some() {
                attr = Some(last);
                content = &content[..start];
            }
        }
        if attr.is_none() {
            // Attribution immediately after the block (next non-blank line, at most one blank line between).
            let line = |n: usize| lines.get(n).copied().unwrap_or("");
            let next = line(if is_blank(line(b.end)) { b.end + 1 } else { b.end });
            attr = Some(quoted(next).unwrap_or(next).to_owned()).filter(|a| attribution_template(a).is_some());
        }
        let words = count_words(&content.join("\n"));
        let Some(attr) = attr else {
            if b.is_quote {
                unattributed.push((b.start + 1, words));
            }
            continue;
        };
        let template = attribution_template(&attr).unwrap_or('A');
        let license = resolve_license(&attr, template, pins);
        quotes.push(Quote { line: b.start + 1, words, template, class_name: class_for(&license, policy), license });
    }
    (quotes, unattributed)
}

/// Check per-quote and per-node limits by license class. Errors for over-limit and wrong template. `policy`: policy/quotes.yaml.
pub fn lint_quotes(body: &str, path: &str, pins: &[&Value], policy: &Value) -> Vec<Issue> {
    let mut out = vec![];
    let classes = classes(policy);
    let (quotes, unattributed) = find_quotes(body, pins, policy);
    let mut totals: IndexMap<&str, (usize, f64)> = IndexMap::new();
    for q in &quotes {
        let Some((name, per_quote, per_node, _)) = classes.iter().find(|c| c.0 == q.class_name) else { continue };
        if q.words as f64 > *per_quote {
            out.push(err(path, "quote.too-long", format!("line {}: quotation of {} words exceeds {} for {} material (REQ-314)", q.line, q.words, js::number_text(*per_quote), q.license)));
        }
        if q.license == "CC-BY-4.0" && q.template != 'B' {
            out.push(err(path, "quote.template", format!("line {}: CC BY 4.0 material needs Template B", q.line)));
        }
        totals.entry(name).or_insert((0, *per_node)).0 += q.words;
    }
    for (name, (total, per_node)) in totals {
        if total as f64 > per_node {
            out.push(err(path, "quote.node-limit", format!("{total} quoted words of {name} material exceed {} per node (REQ-314, REQ-1106)", js::number_text(per_node))));
        }
    }
    let strict = classes.iter().fold(f64::INFINITY, |min, c| js::min(min, c.1));
    for (line, words) in unattributed.into_iter().filter(|(_, words)| *words as f64 > strict) {
        out.push(flag(path, "quote.unattributed", format!("line {line}: blockquote of {words} words has no Template A/B attribution")));
    }
    out
}
