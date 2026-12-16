//! JavaScript semantics the TypeScript relies on: JSON text, numbers, dates, UTF-16 lengths, URI decoding, sorting.
//! Every function here gives the same result as the built-in it is named after. Use these instead of the Rust
//! equivalents wherever a result is stored, hashed, sent or compared.
use serde_json::Value;
use std::{borrow::Cow, cmp::Ordering, collections::HashMap, sync::{Arc, LazyLock}};

/// Milliseconds since 1970, what `Date.getTime()` returns.
pub type Ms = i64;

const MAX_SAFE: f64 = 9_007_199_254_740_991.0;
/// Deeper JSON than this is refused, to bound the stack. Bun has no limit (see PORTING.md, differences kept).
const MAX_DEPTH: usize = 2_000;

// ---- numbers --------------------------------------------------------------------------------------

/// `String(n)`.
pub fn number_text(n: f64) -> String {
    ryu_js::Buffer::new().format(n).to_owned()
}

/// A JSON value for a computed number: `3.0` becomes the integer 3, so that it equals a parsed `3`.
pub fn num(n: f64) -> Value {
    if n.fract() == 0.0 && n.abs() <= MAX_SAFE { (n as i64).into() } else { serde_json::Number::from_f64(n).map_or(Value::Null, Value::Number) }
}

/// `Math.round`: halves go up.
pub fn round(n: f64) -> f64 {
    let f = n.floor();
    if n - f >= 0.5 { f + 1.0 } else { f }
}

/// `Math.min(a, b)`: NaN when either is NaN, where `f64::min` gives the other one.
pub fn min(a: f64, b: f64) -> f64 {
    if a.is_nan() || b.is_nan() { f64::NAN } else { a.min(b) }
}

/// `Math.max(a, b)`: NaN when either is NaN.
pub fn max(a: f64, b: f64) -> f64 {
    if a.is_nan() || b.is_nan() { f64::NAN } else { a.max(b) }
}

/// `Number(s)`; NaN when it is not a number.
pub fn to_number(s: &str) -> f64 {
    let t = trim(s);
    if t.is_empty() {
        return 0.0;
    }
    let radix = |p: &str, r| t.strip_prefix(p).or_else(|| t.strip_prefix(&p.to_uppercase())).map(|d| {
        if d.is_empty() || !d.chars().all(|c| c.is_digit(r)) { return f64::NAN }
        d.chars().fold(0.0, |n, c| n * f64::from(r) + f64::from(c.to_digit(r).unwrap()))
    });
    if let Some(n) = radix("0x", 16).or_else(|| radix("0o", 8)).or_else(|| radix("0b", 2)) {
        return n;
    }
    match t {
        "Infinity" | "+Infinity" => f64::INFINITY,
        "-Infinity" => f64::NEG_INFINITY,
        _ if t.bytes().all(|b| b.is_ascii_digit() || b"+-.eE".contains(&b)) => t.parse().unwrap_or(f64::NAN),
        _ => f64::NAN,
    }
}

/// `#[serde(serialize_with = "js::serialize_num")]`: an `f64` field as `num` writes it.
pub fn serialize_num<S: serde::Serializer>(n: &f64, s: S) -> Result<S::Ok, S::Error> {
    serde::Serialize::serialize(&num(*n), s)
}

/// `Number(v)` of a JSON value; a missing key (`undefined`) is NaN.
pub fn number_of(v: Option<&Value>) -> f64 {
    match v {
        None => f64::NAN,
        Some(Value::Null) => 0.0,
        Some(Value::Bool(b)) => f64::from(u8::from(*b)),
        Some(Value::Number(n)) => n.as_f64().unwrap_or(f64::NAN),
        Some(Value::String(s)) => to_number(s),
        Some(Value::Array(a)) => match a.as_slice() {
            [] => 0.0,
            [one @ (Value::String(_) | Value::Number(_))] => number_of(Some(one)),
            [Value::Null] => 0.0,
            _ => f64::NAN,
        },
        Some(Value::Object(_)) => f64::NAN,
    }
}

/// `${v}` of a JSON value: what a missing key, a number or a list gives in a template.
pub fn text_of(v: Option<&Value>) -> Cow<'_, str> {
    match v {
        None => "undefined".into(),
        Some(Value::String(s)) => Cow::Borrowed(s),
        Some(Value::Array(a)) => a.iter().map(|x| if x.is_null() { "".into() } else { text_of(Some(x)) }).collect::<Vec<_>>().join(",").into(),
        Some(Value::Object(_)) => "[object Object]".into(),
        Some(v) => stringify(v).into(),
    }
}

/// `Boolean(v)`.
pub fn truthy(v: Option<&Value>) -> bool {
    match v {
        None | Some(Value::Null) => false,
        Some(Value::Bool(b)) => *b,
        Some(Value::Number(n)) => n.as_f64().is_some_and(|n| n != 0.0),
        Some(Value::String(s)) => !s.is_empty(),
        Some(_) => true,
    }
}

/// `String(v)`; a missing key (`undefined`) is "undefined".
pub fn string_of(v: Option<&Value>) -> String {
    match v {
        None => "undefined".into(),
        Some(Value::Null) => "null".into(),
        Some(Value::Bool(b)) => b.to_string(),
        Some(Value::Number(n)) => number_text(n.as_f64().unwrap_or(f64::NAN)),
        Some(Value::String(s)) => s.clone(),
        Some(Value::Array(a)) => a.iter().map(|x| if x.is_null() { String::new() } else { string_of(Some(x)) }).collect::<Vec<_>>().join(","),
        Some(Value::Object(_)) => "[object Object]".into(),
    }
}

/// `typeof v === "number" && Number.isInteger(v)`.
pub fn integer(v: Option<&Value>) -> Option<i64> {
    let n = v?.as_f64()?;
    (n.fract() == 0.0 && n.abs() <= MAX_SAFE).then_some(n as i64)
}

// ---- JSON -----------------------------------------------------------------------------------------

/// A key JavaScript keeps before all others, in ascending order.
fn index_key(k: &str) -> Option<u32> {
    let b = k.as_bytes();
    (matches!(b.len(), 1..=10) && b.iter().all(u8::is_ascii_digit) && (b.len() == 1 || b[0] != b'0'))
        .then(|| k.parse().ok().filter(|n| *n != u32::MAX)).flatten()
}

/// Gives a parsed document JavaScript's numbers (doubles) and key order (integer keys first).
pub fn normalise(v: &mut Value) {
    match v {
        Value::Number(n) => {
            if let Some(f) = n.as_f64() && (n.is_f64() || f.abs() > MAX_SAFE) {
                *v = num(f);
            }
        }
        Value::Array(a) => a.iter_mut().for_each(normalise),
        Value::Object(o) => {
            o.values_mut().for_each(normalise);
            if o.keys().any(|k| index_key(k).is_some()) {
                let (mut ints, rest): (Vec<_>, Vec<_>) = std::mem::take(o).into_iter().partition(|(k, _)| index_key(k).is_some());
                ints.sort_by_key(|(k, _)| index_key(k));
                o.extend(ints.into_iter().chain(rest));
            }
        }
        _ => {}
    }
}

/// `JSON.parse`; None where it throws.
pub fn parse(text: &str) -> Option<Value> {
    let (mut depth, mut deepest, mut quoted, mut escaped) = (0usize, 0, false, false);
    for b in text.bytes() {
        if quoted {
            (quoted, escaped) = (b != b'"' || escaped, b == b'\\' && !escaped);
        } else {
            match b {
                b'"' => quoted = true,
                b'[' | b'{' => { depth += 1; deepest = deepest.max(depth) }
                b']' | b'}' => depth = depth.saturating_sub(1),
                _ => {}
            }
        }
    }
    if deepest > MAX_DEPTH {
        return None;
    }
    let mut de = serde_json::Deserializer::from_str(text);
    de.disable_recursion_limit();
    let mut v: Value = serde::Deserialize::deserialize(&mut de).ok()?;
    de.end().ok()?;
    normalise(&mut v);
    Some(v)
}

pub fn quote(s: &str, out: &mut String) {
    out.push('"');
    let mut from = 0;
    for (i, b) in s.bytes().enumerate() {
        let short = match b {
            b'"' => "\\\"", b'\\' => "\\\\", b'\n' => "\\n", b'\r' => "\\r", b'\t' => "\\t", 8 => "\\b", 12 => "\\f",
            0..=31 => "",
            _ => continue,
        };
        out.push_str(&s[from..i]);
        if short.is_empty() { out.push_str(&format!("\\u{b:04x}")) } else { out.push_str(short) }
        from = i + 1;
    }
    out.push_str(&s[from..]);
    out.push('"');
}

pub fn write_number(n: &serde_json::Number, out: &mut String) {
    if n.is_f64() { out.push_str(ryu_js::Buffer::new().format(n.as_f64().unwrap())) } else { out.push_str(&n.to_string()) }
}

pub fn write(v: &Value, out: &mut String) {
    match v {
        Value::Null => out.push_str("null"),
        Value::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
        Value::Number(n) => write_number(n, out),
        Value::String(s) => quote(s, out),
        Value::Array(a) => {
            out.push('[');
            for (i, x) in a.iter().enumerate() {
                if i > 0 { out.push(',') }
                write(x, out);
            }
            out.push(']');
        }
        Value::Object(o) => {
            out.push('{');
            for (i, (k, x)) in o.iter().enumerate() {
                if i > 0 { out.push(',') }
                quote(k, out);
                out.push(':');
                write(x, out);
            }
            out.push('}');
        }
    }
}

/// `JSON.stringify(v)`.
pub fn stringify(v: &Value) -> String {
    let mut out = String::with_capacity(128);
    write(v, &mut out);
    out
}

/// `JSON.stringify(v, null, width)`.
pub fn stringify_indented(v: &Value, width: usize) -> String {
    fn put(v: &Value, depth: usize, width: usize, out: &mut String) {
        let line = |out: &mut String, depth: usize| { out.push('\n'); out.extend(std::iter::repeat_n(' ', depth * width)) };
        match v {
            Value::Array(a) if !a.is_empty() => {
                for (i, x) in a.iter().enumerate() {
                    out.push(if i > 0 { ',' } else { '[' });
                    line(out, depth + 1);
                    put(x, depth + 1, width, out);
                }
                line(out, depth);
                out.push(']');
            }
            Value::Object(o) if !o.is_empty() => {
                for (i, (k, x)) in o.iter().enumerate() {
                    out.push(if i > 0 { ',' } else { '{' });
                    line(out, depth + 1);
                    quote(k, out);
                    out.push_str(": ");
                    put(x, depth + 1, width, out);
                }
                line(out, depth);
                out.push('}');
            }
            _ => write(v, out),
        }
    }
    let mut out = String::with_capacity(512);
    put(v, 0, width, &mut out);
    out
}

// ---- strings --------------------------------------------------------------------------------------

/// `s.length`.
pub fn len(s: &str) -> usize {
    if s.is_ascii() { s.len() } else { s.encode_utf16().count() }
}

/// `s.slice(from, to)` for indices from the start. Half of a surrogate pair becomes U+FFFD, as it does when written as UTF-8.
pub fn slice(s: &str, from: usize, to: usize) -> Cow<'_, str> {
    if s.is_ascii() {
        let to = to.min(s.len());
        return Cow::Borrowed(&s[from.min(to)..to]);
    }
    let units: Vec<u16> = s.encode_utf16().skip(from).take(to.saturating_sub(from)).collect();
    Cow::Owned(String::from_utf16_lossy(&units))
}

/// `\s` of a regular expression, which is also what `trim` removes.
pub fn is_space(c: char) -> bool {
    matches!(c, '\t'..='\r' | ' ' | '\u{a0}' | '\u{1680}' | '\u{2000}'..='\u{200a}' | '\u{2028}' | '\u{2029}' | '\u{202f}' | '\u{205f}' | '\u{3000}' | '\u{feff}')
}

/// `s.trim()`.
pub fn trim(s: &str) -> &str {
    s.trim_matches(is_space)
}

/// The default order of `sort()`: by UTF-16 unit.
pub fn cmp(a: &str, b: &str) -> Ordering {
    if a.is_ascii() || b.is_ascii() { a.cmp(b) } else { a.encode_utf16().cmp(b.encode_utf16()) }
}

/// `s.padStart(n, "0")` of a number.
pub fn pad(n: i64, width: usize) -> String {
    format!("{n:0width$}")
}

/// A compiled JavaScript regular expression without the `u` flag.
///
/// With the `i` flag, `regress` lets `ſ` (U+017F) and `ı` (U+0131) match `s` and `i`, and the Kelvin sign (U+212A) `k`.
/// JavaScript does not: without `u`, no other character matches an ASCII letter. So these three are replaced in the text
/// before the search, by characters of the same length that are no letter in any case: ranges stay valid.
///
/// `regress` also takes two things that JavaScript does not, and `scan` handles them: a repeated `\b`, and `\u{61}`,
/// which without `u` means the letter u 61 times.
pub struct Regex {
    re: regress::Regex,
    disguise: bool,
}

impl Regex {
    fn new(pattern: &str, flags: &str) -> Option<Regex> {
        let Scanned { pattern, .. } = scan(pattern).filter(|s| !s.unsafe_here)?;
        Some(Regex { re: regress::Regex::with_flags(&pattern, flags).ok()?, disguise: flags.contains('i') && highest_char(&pattern) < 0x131 })
    }
    /// The text to search.
    fn text<'t>(&self, text: &'t str) -> Cow<'t, str> {
        const SAME: [(char, &str); 3] = [('\u{17f}', "\u{2c7}"), ('\u{131}', "\u{2c7}"), ('\u{212a}', "\u{2190}")];
        let mut out = Cow::Borrowed(text);
        if self.disguise && !text.is_ascii() {
            for (c, like) in SAME.iter().filter(|(c, _)| text.contains(*c)) {
                out = Cow::Owned(out.replace(*c, like));
            }
        }
        out
    }
    /// Whether it matches anywhere: `re.test(text)`.
    pub fn is_match(&self, text: &str) -> bool {
        self.find(text).is_some()
    }
    /// The first match; its ranges are byte positions in `text`.
    pub fn find(&self, text: &str) -> Option<regress::Match> {
        self.re.find(&self.text(text))
    }
    /// The first match that starts at byte `from` or later. Lookbehind sees the text before it.
    pub fn find_from(&self, text: &str, from: usize) -> Option<regress::Match> {
        self.re.find_from(&self.text(text), from).next()
    }
    pub fn find_all(&self, text: &str) -> Vec<regress::Match> {
        self.re.find_iter(&self.text(text)).collect()
    }
    /// `text.replace(re, with)` for a regular expression with the `g` flag and a `with` without `$`.
    pub fn replace_all(&self, text: &str, with: &str) -> String {
        let (mut out, mut from) = (String::with_capacity(text.len()), 0);
        for m in self.find_all(text) {
            out.push_str(&text[from..m.start()]);
            out.push_str(with);
            from = m.end();
        }
        out + &text[from..]
    }
}

/// The highest character a pattern names, as itself or as an escape. A range covers nothing above it.
fn highest_char(pattern: &str) -> u32 {
    let escapes = pattern.match_indices("\\u").filter_map(|(i, _)| u32::from_str_radix(pattern.get(i + 2..i + 6)?, 16).ok());
    pattern.chars().map(u32::from).chain(escapes).max().unwrap_or(0)
}

/// The quantifier at the start of `s`: its length and its minimum.
fn quantifier(s: &str) -> Option<(usize, usize)> {
    match s.as_bytes().first()? {
        b'*' | b'?' => Some((1, 0)),
        b'+' => Some((1, 1)),
        b'{' => {
            let (inner, _) = s[1..].split_once('}')?;
            let (min, max) = inner.split_once(',').unwrap_or((inner, ""));
            let digits = |d: &str| d.bytes().all(|b| b.is_ascii_digit());
            (!min.is_empty() && digits(min) && digits(max)).then(|| (inner.len() + 2, min.parse().unwrap_or(usize::MAX)))
        }
        _ => None,
    }
}

/// `regress` writes out each loop with a minimum of up to 5, and loops in loops multiply. A pattern that comes to more
/// terms than this is refused: compiling it can take all memory.
const MAX_TERMS: usize = 20_000;

/// What `scan` finds out about a pattern.
struct Scanned {
    /// With `\u{` as `u{`.
    pattern: String,
    /// JavaScript takes it, but `regress` could use all memory on it: it has too many terms, or it repeats a group that
    /// can match nothing, as in `(a?)*`, on which `regress` can loop without end.
    unsafe_here: bool,
}

/// Whether a pattern that JavaScript accepts is refused here. The policy loader stops at such a pattern.
pub fn is_unsafe_pattern(pattern: &str) -> bool {
    scan(pattern).is_some_and(|s| s.unsafe_here)
}

/// None for a repeated `\b` or `\B`, which JavaScript refuses and `regress` does not.
fn scan(pattern: &str) -> Option<Scanned> {
    /// An open group: its terms, whether the current alternative can match nothing, and whether an earlier one can.
    struct Group {
        terms: usize,
        empty: bool,
        earlier: bool,
        lookaround: bool,
    }
    let group = |lookaround| Group { terms: 0, empty: true, earlier: false, lookaround };
    let (mut open, mut class, mut unsafe_here) = (vec![group(false)], false, false);
    let mut out = String::with_capacity(pattern.len());
    let mut rest = pattern;
    while let Some(c) = rest.chars().next() {
        let mut len = c.len_utf8();
        let escaped = if c == '\\' { rest[1..].chars().next() } else { None };
        len += escaped.map_or(0, char::len_utf8);
        if escaped == Some('u') && rest[len..].starts_with('{') {
            out.push('u');
        } else {
            out.push_str(&rest[..len]);
        }
        rest = &rest[len..];
        // The term that ends here: its size, and whether it can match nothing.
        let (terms, empty) = match c {
            '[' if !class => { class = true; continue }
            ']' if class => { class = false; (1, false) }
            _ if class => continue,
            '(' => {
                open.push(group(["?=", "?!", "?<=", "?<!"].iter().any(|p| rest.starts_with(p))));
                // The rest of `(?:`, `(?=` or `(?<name>` is no term.
                let prefix = if rest.starts_with("?<") && !rest.starts_with("?<=") && !rest.starts_with("?<!") { rest.find('>').map_or(0, |i| i + 1) }
                    else if rest.starts_with("?<") { 3 } else if rest.starts_with('?') { 2.min(rest.len()) } else { 0 };
                if let Some(p) = rest.get(..prefix) {
                    out.push_str(p);
                    rest = &rest[prefix..];
                }
                continue;
            }
            '|' => {
                if let Some(g) = open.last_mut() {
                    g.earlier |= g.empty;
                    g.empty = true;
                }
                continue;
            }
            ')' if open.len() > 1 => open.pop().map_or((1, false), |g| (g.terms.saturating_add(1), g.empty || g.earlier || g.lookaround)),
            '^' | '$' => (1, true),
            _ => {
                let boundary = matches!(escaped, Some('b' | 'B'));
                if boundary && quantifier(rest).is_some() {
                    return None;
                }
                (1, boundary || escaped.is_some_and(|e| matches!(e, '1'..='9' | 'k')))
            }
        };
        let (mut terms, mut empty) = (terms, empty);
        if let Some((len, min)) = quantifier(rest) {
            unsafe_here |= empty && &rest[..len] != "?";
            empty |= min == 0;
            if (1..=5).contains(&min) {
                terms = terms.saturating_mul(min + 1);
            }
            out.push_str(&rest[..len]);
            rest = &rest[len..];
            if let Some(lazy) = rest.strip_prefix('?') {
                out.push('?');
                rest = lazy;
            }
        }
        if let Some(g) = open.last_mut() {
            g.terms = g.terms.saturating_add(terms);
            g.empty &= empty;
        }
    }
    let terms = open.iter().fold(0usize, |n, g| n.saturating_add(g.terms));
    Some(Scanned { pattern: out, unsafe_here: unsafe_here || terms > MAX_TERMS })
}

/// A JavaScript regular expression, compiled once per process. `None` when the pattern is invalid.
pub fn regex(pattern: &str, flags: &str) -> Option<Arc<Regex>> {
    type Cache = HashMap<(String, String), Option<Arc<Regex>>>;
    static CACHE: LazyLock<parking_lot::Mutex<Cache>> = LazyLock::new(Default::default);
    CACHE.lock().entry((pattern.to_owned(), flags.to_owned())).or_insert_with(|| Regex::new(pattern, flags).map(Arc::new)).clone()
}

/// A fixed JavaScript pattern with the `i` flag, for rules that read every record: it runs in linear time, several times
/// faster than `regex`. The pattern is ASCII, has no lookaround and no back-references, no escape with a capital letter, and
/// `\s` only within `[...]`. `i` then means: compare ASCII letters without regard to case, and nothing else.
pub struct Folded(regex::Regex);

impl Folded {
    /// Panics when the pattern is invalid.
    pub fn new(pattern: &str) -> Folded {
        const SPACE: &str = r"\t-\r \x{a0}\x{1680}\x{2000}-\x{200a}\x{2028}\x{2029}\x{202f}\x{205f}\x{3000}\x{feff}";
        assert!(pattern.is_ascii() && !pattern.contains("(?=") && !pattern.contains("(?!") && !pattern.contains("(?<"), "{pattern}");
        let pattern = pattern.to_ascii_lowercase().replace(r"\/", "/").replace(r"\b", r"(?-u:\b)").replace(r"\d", "[0-9]").replace(r"\s", SPACE);
        Folded(regex::Regex::new(&pattern).expect("a valid pattern"))
    }
    pub fn is_match(&self, text: &str) -> bool {
        self.0.is_match(&text.to_ascii_lowercase())
    }
    /// `is_match` for a text that is in lowercase already.
    pub fn is_match_lower(&self, text: &str) -> bool {
        self.0.is_match(text)
    }
    /// `text.replace(re, " ")` with the `g` flag, in lowercase.
    pub fn blank(&self, text: &str) -> String {
        self.0.replace_all(&text.to_ascii_lowercase(), " ").into_owned()
    }
}

// ---- dates ----------------------------------------------------------------------------------------

pub const MIN: Ms = 60_000;
pub const HOUR: Ms = 60 * MIN;
pub const DAY: Ms = 24 * HOUR;

fn days(y: i64, m: i64, d: i64) -> i64 {
    let y = if m <= 2 { y - 1 } else { y };
    let (era, yoe) = (y.div_euclid(400), y.rem_euclid(400));
    era * 146_097 + yoe * 365 + yoe / 4 - yoe / 100 + (153 * ((m + 9) % 12) + 2) / 5 + d - 1 - 719_468
}

/// `new Date(ms).toISOString()`.
pub fn iso(ms: Ms) -> String {
    let (day, t) = (ms.div_euclid(DAY), ms.rem_euclid(DAY));
    let z = day + 719_468;
    let (era, doe) = (z.div_euclid(146_097), z.rem_euclid(146_097));
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let (d, m) = (doy - (153 * mp + 2) / 5 + 1, if mp < 10 { mp + 3 } else { mp - 9 });
    let y = yoe + era * 400 + i64::from(m <= 2);
    let year = if (0..=9999).contains(&y) { format!("{y:04}") } else { format!("{}{:06}", if y < 0 { '-' } else { '+' }, y.abs()) };
    format!("{year}-{m:02}-{d:02}T{:02}:{:02}:{:02}.{:03}Z", t / HOUR, t / MIN % 60, t / 1000 % 60, t % 1000)
}

/// `Date.parse(s)` for the ISO forms; None is NaN. A date alone is UTC. A time without a zone is local time, which is
/// UTC on the API host. Other forms JavaScript accepts ("Dec 3 2026") are not covered and give None.
pub fn parse_date(s: &str) -> Option<Ms> {
    let b = s.as_bytes();
    let n = |from: usize, to: usize| -> Option<i64> {
        let p = b.get(from..to)?;
        p.iter().all(u8::is_ascii_digit).then(|| p.iter().fold(0, |n, d| n * 10 + i64::from(d - b'0')))
    };
    let (y, mut at, mut mo, mut d) = (n(0, 4)?, 4, 1, 1);
    if b.get(at) == Some(&b'-') {
        (mo, at) = (n(at + 1, at + 3)?, at + 3);
        if b.get(at) == Some(&b'-') {
            (d, at) = (n(at + 1, at + 3)?, at + 3);
        }
    }
    // JavaScriptCore takes day 31 in every month and rolls it over: 2026-02-30 is 2 March.
    if !(1..=12).contains(&mo) || !(1..=31).contains(&d) {
        return None;
    }
    let date = days(y, mo, d) * DAY;
    if at == b.len() {
        return Some(date);
    }
    if !matches!(b[at], b'T' | b't' | b' ') || b.get(at + 3) != Some(&b':') {
        return None;
    }
    let (h, mi) = (n(at + 1, at + 3)?, n(at + 4, at + 6)?);
    at += 6;
    let (mut sec, mut ms) = (0, 0);
    if b.get(at) == Some(&b':') {
        (sec, at) = (n(at + 1, at + 3)?, at + 3);
        if b.get(at) == Some(&b'.') {
            let digits = b[at + 1..].iter().take_while(|c| c.is_ascii_digit()).count();
            if digits == 0 {
                return None;
            }
            ms = (0..3).fold(0, |v, i| v * 10 + if i < digits { i64::from(b[at + 1 + i] - b'0') } else { 0 });
            at += 1 + digits;
        }
    }
    if h > 24 || mi > 59 || sec > 59 || (h == 24 && (mi, sec, ms) != (0, 0, 0)) {
        return None;
    }
    let zone = match b.get(at) {
        None => 0,
        Some(b'Z' | b'z') if at + 1 == b.len() => 0,
        Some(sign @ (b'+' | b'-')) => {
            let colon = usize::from(b.get(at + 3) == Some(&b':'));
            if at + 5 + colon != b.len() {
                return None;
            }
            let off = n(at + 1, at + 3)? * HOUR + n(at + 3 + colon, at + 5 + colon)? * MIN;
            if *sign == b'+' { off } else { -off }
        }
        _ => return None,
    };
    Some(date + h * HOUR + mi * MIN + sec * 1000 + ms - zone)
}

/// `new Date(x).toISOString().slice(0, 10)`.
pub fn utc_day(ms: Ms) -> String {
    let mut s = iso(ms);
    s.truncate(s.len() - 14);
    s
}

/// `new Date(ms).toUTCString()`.
pub fn utc_string(ms: Ms) -> String {
    const DAYS: [&str; 7] = ["Thu", "Fri", "Sat", "Sun", "Mon", "Tue", "Wed"];
    const MONTHS: [&str; 12] = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    let t = iso(ms);
    let [date, time] = [&t[..t.len() - 14], &t[t.len() - 13..t.len() - 5]];
    let (rest, day) = date.rsplit_once('-').unwrap();
    let (year, month) = rest.rsplit_once('-').unwrap();
    format!("{}, {day} {} {year} {time} GMT", DAYS[ms.div_euclid(DAY).rem_euclid(7) as usize], MONTHS[month.parse::<usize>().unwrap() - 1])
}

// ---- URIs -----------------------------------------------------------------------------------------

fn escape(b: &[u8], i: usize) -> Option<u8> {
    let h = |c: u8| (c as char).to_digit(16).map(|d| d as u8);
    (b.get(i) == Some(&b'%')).then(|| Some(h(*b.get(i + 1)?)? << 4 | h(*b.get(i + 2)?)?)).flatten()
}

/// `decodeURI` (`keep` = the reserved characters that stay escaped) or `decodeURIComponent` (`keep` empty); None where it throws.
fn decode(s: &str, keep: &[u8]) -> Option<String> {
    let b = s.as_bytes();
    let mut out = Vec::with_capacity(b.len());
    let mut i = 0;
    while i < b.len() {
        if b[i] != b'%' {
            out.push(b[i]);
            i += 1;
            continue;
        }
        let first = escape(b, i)?;
        let n = match first { 0..=0x7f => 1, 0xc2..=0xdf => 2, 0xe0..=0xef => 3, 0xf0..=0xf4 => 4, _ => return None };
        if n == 1 && keep.contains(&first) {
            out.extend(&b[i..i + 3]);
        } else {
            let run: Vec<u8> = (0..n).map(|k| escape(b, i + 3 * k)).collect::<Option<_>>()?;
            std::str::from_utf8(&run).ok()?;
            out.extend(run);
        }
        i += 3 * n;
    }
    String::from_utf8(out).ok()
}

pub fn decode_uri(s: &str) -> Option<String> {
    decode(s, b";/?:@&=+$,#")
}
pub fn decode_uri_component(s: &str) -> Option<String> {
    decode(s, b"")
}

/// `RegExp.source` of a pattern: a `/` outside a class is escaped.
pub fn regex_source(pattern: &str) -> String {
    let (mut out, mut escaped, mut class) = (String::with_capacity(pattern.len()), false, false);
    for c in pattern.chars() {
        match c {
            '/' if !escaped && !class => out.push('\\'),
            '[' if !escaped => class = true,
            ']' if !escaped => class = false,
            _ => {}
        }
        escaped = c == '\\' && !escaped;
        out.push(c);
    }
    out
}

/// `Buffer.from(s, "base64")`: both alphabets, characters outside them skipped, the end at `=`, padding not needed.
pub fn base64_decode(s: &str) -> Vec<u8> {
    let text: String = s.chars().take_while(|c| *c != '=').filter_map(|c| match c {
        'A'..='Z' | 'a'..='z' | '0'..='9' | '+' | '/' => Some(c),
        '-' => Some('+'),
        '_' => Some('/'),
        _ => None,
    }).collect();
    let config = base64::engine::general_purpose::GeneralPurposeConfig::new().with_decode_allow_trailing_bits(true).with_decode_padding_mode(base64::engine::DecodePaddingMode::RequireNone);
    let engine = base64::engine::GeneralPurpose::new(&base64::alphabet::STANDARD, config);
    // One character left over holds no byte.
    let whole = if text.len() % 4 == 1 { &text[..text.len() - 1] } else { &text };
    base64::Engine::decode(&engine, whole).unwrap_or_default()
}

/// `encodeURIComponent(s)`.
pub fn encode_uri_component(s: &str) -> String {
    s.bytes().fold(String::with_capacity(s.len()), |mut out, b| {
        if b.is_ascii_alphanumeric() || b"-_.!~*'()".contains(&b) { out.push(b as char) } else { out.push_str(&format!("%{b:02X}")) }
        out
    })
}

/// `new URLSearchParams(query)`, in order, for a query without its "?".
pub fn search_params(query: &str) -> Vec<(String, String)> {
    let text = |s: &str| {
        let b = s.as_bytes();
        let (mut out, mut i) = (Vec::with_capacity(b.len()), 0);
        while i < b.len() {
            match escape(b, i) {
                Some(x) => { out.push(x); i += 3 }
                None => { out.push(if b[i] == b'+' { b' ' } else { b[i] }); i += 1 }
            }
        }
        String::from_utf8_lossy(&out).into_owned()
    };
    query.split('&').filter(|p| !p.is_empty()).map(|p| { let (k, v) = p.split_once('=').unwrap_or((p, "")); (text(k), text(v)) }).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn json() {
        let same = |s: &str| assert_eq!(stringify(&parse(s).unwrap()), s);
        same("{\"b\":1,\"a\":[1.5,1e+21,\"\\u0001\\né\u{2028}\"]}");
        same(r#"{"a":"\u001f\b\f","z":0.1}"#);
        assert_eq!(stringify(&parse(r#"{"b":1.0,"10":2,"2":-0,"01":1e2}"#).unwrap()), r#"{"2":0,"10":2,"b":1,"01":100}"#);
        assert_eq!(stringify(&parse("12345678901234567890").unwrap()), "12345678901234567000");
        assert!(parse("[1,]").is_none() && parse(&"[".repeat(5000)).is_none() && parse("1 2").is_none());
    }

    #[test]
    fn texts() {
        let v = parse(r#"{"a":[1,{"b":[]}],"c":{},"d":null}"#).unwrap();
        assert_eq!(stringify_indented(&v, 1), "{\n \"a\": [\n  1,\n  {\n   \"b\": []\n  }\n ],\n \"c\": {},\n \"d\": null\n}");
        assert_eq!([None, v.get("a"), v.get("d")].map(string_of), ["undefined", "1,[object Object]", "null"]);
    }

    #[test]
    fn numbers() {
        assert_eq!(["", " 12 ", "0x10", "1e3", ".5"].map(to_number), [0.0, 12.0, 16.0, 1000.0, 0.5]);
        assert!(["abc", "1_0", "inf", "nan", "1 2", "--1"].iter().all(|s| to_number(s).is_nan()));
        assert_eq!((round(2.5), round(-2.5), round(0.49999999999999994), round(4503599627370497.0)), (3.0, -2.0, 0.0, 4503599627370497.0));
        assert!(min(1.0, f64::NAN).is_nan() && max(f64::NAN, 1.0).is_nan() && (min(1.0, 2.0), max(1.0, 2.0)) == (1.0, 2.0));
    }

    #[test]
    fn dates() {
        for s in ["2026-12-15T22:00:00.000Z", "2024-02-29T23:59:59.999Z", "1970-01-01T00:00:00.000Z"] {
            assert_eq!(iso(parse_date(s).unwrap()), s);
        }
        assert_eq!(parse_date("2026-12-15"), Some(1_797_292_800_000));
        assert_eq!(parse_date("2026-12-15T22:00:00+02:00"), parse_date("2026-12-15T20:00Z"));
        assert_eq!(parse_date("2026-02-30"), parse_date("2026-03-02"));
        assert!(["2026-02-32", "2026-13-01", "x", "2026-12-15T25:00Z", ""].iter().all(|s| parse_date(s).is_none()));
        assert_eq!(utc_day(1_797_372_000_000), "2026-12-15");
        assert_eq!(utc_string(1_797_372_000_000), "Tue, 15 Dec 2026 22:00:00 GMT");
    }

    #[test]
    fn regexes() {
        let test = |p: &str, t: &str| regex(p, "i").unwrap().is_match(t);
        assert!(test("^secret$", "SECRET") && !test("^secret$", "\u{17f}ecret") && !test("^[a-z]$", "\u{212a}") && !test("^i$", "\u{131}"));
        assert!(test(r"^\W$", "\u{17f}") && test("^[^a-z]$", "\u{212a}") && test("^\u{17f}$", "\u{17f}") && test(r"^\u017f$", "\u{17f}") && test("^.$", "\u{131}"));
        assert_eq!(regex("a|\u{e9}", "i").unwrap().replace_all("xA\u{17f}\u{c9}", "-"), "x-\u{17f}-");
        assert_eq!([r"\u017f", r"\u00e9f", "a\u{e9}", "a\\u\u{e9}b"].map(highest_char), [0x17f, 0xe9, 0xe9, 0xe9]);
        // What JavaScript refuses, and what it takes.
        assert!([r"\b+", r"a\B{2}", r"\b{1,}x", r"\u{61}+", "a**"].iter().all(|p| regex(p, "i").is_none()));
        assert!([r"\b{", r"\b{a}", r"[\b]+", r"\\b+", "a{2}?b+?", r"(?:a+)+"].iter().all(|p| regex(p, "i").is_some()));
        assert!(test(r"^\u{3}$", "uuu") && !test(r"^\u{61}$", "a") && test(r"^[\u{61}]+$", "u{61}"));
        // `regress` loops without end on the first, and nested repeats multiply.
        assert!([r"(K?|(x?)*$){2,3}\\", "(a?)*", "(?:|a)+", "(?:^)*", "(?=a)+"].iter().all(|p| is_unsafe_pattern(p) && regex(p, "i").is_none()));
        assert!(["(a?)?", "(?:a|b?c)*", "(?<n>a)+", "(?:[?]*x)+", "(^|x)o"].iter().all(|p| !is_unsafe_pattern(p)));
        let nested = |n: usize| format!("{}a{}", "(?:".repeat(n), "){5}".repeat(n));
        assert!(!is_unsafe_pattern(&nested(3)) && is_unsafe_pattern(&nested(12)) && regex(&nested(12), "").is_none() && !is_unsafe_pattern(r"\b+"));
    }

    #[test]
    fn folded() {
        let re = Folded::new(r#"\bAb\d\/|[\s"]x"#);
        assert!(["-aB7/", "\u{e9}ab7/", "\u{a0}X", "\u{feff}x", "\"x"].iter().all(|t| re.is_match(t)));
        assert!(["_ab7/", "ab\u{663}/", "\u{85}x", "a\u{17f}x"].iter().all(|t| !re.is_match(t)));
        assert_eq!(re.blank("É AB1/ab2/ X"), "É    ");
    }

    #[test]
    fn strings() {
        assert_eq!(parse(r#"[[1,null,["x",true]],{},null]"#).unwrap().as_array().unwrap().iter().map(|v| text_of(Some(v))).collect::<Vec<_>>(), ["1,,x,true", "[object Object]", "null"]);
        assert_eq!((len("a😀"), slice("a😀b", 3, 9)), (3, "b".into()));
        assert_eq!(trim("\u{feff} a\u{85}"), "a\u{85}");
        assert_eq!(decode_uri("%41%2F%E0%A4%85").as_deref(), Some("A%2Fअ"));
        assert!(decode_uri("%E0%A4%A").is_none() && decode_uri("%FF").is_none());
        assert_eq!(search_params("a=1&a=%zz+b&&c"), [("a", "1"), ("a", "%zz b"), ("c", "")].map(|(k, v)| (k.to_owned(), v.to_owned())));
    }
}
