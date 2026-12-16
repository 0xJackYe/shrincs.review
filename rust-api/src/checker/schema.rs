//! Record kinds and ID shapes. Mirrors parts of checker/src/schema.ts.
//! Not ported: record validation (part 3).

/// `^LEAD-auto-[A-Z]+-[A-Za-z0-9-]+-\d+$`: the ID of a lead derived from a record's follow-up.
pub fn is_lead_auto_id(s: &str) -> bool {
    let Some((prefix, rest)) = s.strip_prefix("LEAD-auto-").and_then(|r| r.split_once('-')) else { return false };
    let Some((id, n)) = rest.rsplit_once('-') else { return false };
    !prefix.is_empty() && prefix.bytes().all(|b| b.is_ascii_uppercase())
        && !id.is_empty() && id.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-')
        && !n.is_empty() && n.bytes().all(|b| b.is_ascii_digit())
}
