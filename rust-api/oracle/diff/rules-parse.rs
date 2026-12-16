use serde_json::json;
use shrincs_api::{checker::auto_review::parse_auto_review_output, js};
fn main() {
    let (mut n, mut bad) = (0, 0);
    for l in std::fs::read_to_string("/srv/shrincs-port/diff-a/parse.jsonl").unwrap().lines() {
        // Half of a surrogate pair, where a note is cut: `js::slice` gives U+FFFD.
        let c = js::parse(&l.replace("\\ud83d", "\u{fffd}")).unwrap();
        let got = match parse_auto_review_output(c[0].as_str().unwrap(), c[1].as_str().unwrap(), c[2].as_array().unwrap()) {
            Err(_) => json!("throws"), Ok(Ok(v)) => json!({ "ok": true, "value": v }), Ok(Err(e)) => json!({ "ok": false, "error": e }),
        };
        n += 1;
        if js::stringify(&got) != js::stringify(&c[3]) { bad += 1; if bad < 4 { println!("{}\n  ts   {}\n  rust {}", c[0], js::stringify(&c[3]), js::stringify(&got)); } }
    }
    println!("{n} compared, {bad} differ");
}
