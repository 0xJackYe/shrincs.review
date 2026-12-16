// Generated people, sessions, leases, submissions and the rest for a database into which the server has imported CONTENT_ROOT.
// No production data.
//   bun rows.ts CONTENT_ROOT DB
import { createHash } from "node:crypto";
import { DatabaseSync } from "node:sqlite";
import { loadRepo } from "../../checker/src/index.ts";
import { Audit } from "./audit.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const [root, path] = [process.argv[2]!, process.argv[3]!], NOW = Date.now();
const db = new DatabaseSync(path), repo = loadRepo(root);
const sha256 = (t: string) => createHash("sha256").update(t).digest("hex");
let seed = 7;
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647, int = (n: number) => Math.floor(rnd() * n), chance = (p: number) => rnd() < p, pick = <T>(a: readonly T[]): T => a[int(a.length)]!;
const MIN = 60_000, HOUR = 60 * MIN, DAY = 24 * HOUR;
const iso = (t: number) => new Date(t).toISOString(), ago = (max: number) => iso(NOW - int(max / 1000) * 1000);
const puts = new Map<string, any>();
const put = (t: string, r: Record<string, unknown>) => { const k = Object.keys(r), sql = `INSERT OR IGNORE INTO ${t} (${k.join(",")}) VALUES (${k.map(() => "?").join(",")})`; let s = puts.get(sql); if (!s) puts.set(sql, s = db.prepare(sql)); s.run(...Object.values(r)); };
db.exec("BEGIN");
const authors = [...new Set(repo.findings.flatMap((f) => f.finding.data.authors as number[]))];
const people = [...authors, ...Array.from({ length: 300 }, (_, i) => 70_000_000 + i)];
for (const id of people) put("people", { id, login: `user-${id}`, created_at: ago(2000 * DAY), tier: pick(["T0", "T1", "T1", "T2", "T3"]), tier_inputs: JSON.stringify({ accepted_outputs: int(60), matched_reviews: int(50), match_rate: 0.8, findings_accepted: int(5), findings_refuted: int(3) }), tier_checked_at: iso(NOW), updated_at: ago(DAY), probation_started: chance(0.03) ? ago(5 * DAY) : null, suspended_reason: chance(0.01) ? "x" : null });
/** The token is `shr_at_<role>_<id>`. */
const session = (person: number, role: string) => put("sessions", { id: `ses_${role}_${person}`, person, role, channel: "device", access_hash: sha256(`shr_at_${role}_${person}`), access_expires: iso(NOW + DAY), refresh_hash: null, refresh_expires: null, created_at: iso(NOW), authenticated_at: iso(NOW) });
const maintainer = repo.governance.maintainers[0]!.id;
for (const id of [750999, maintainer]) put("people", { id, login: `user-${id}`, created_at: ago(2000 * DAY), tier: "T3", updated_at: ago(DAY), tier_checked_at: iso(NOW) });
session(people[0]!, "contributor"); session(people[people.length - 1]!, "contributor"); session(750999, "contributor"); session(maintainer, "maintainer"); session(0, "orchestrator");
const tasks = (db.prepare("SELECT id, kind FROM tasks WHERE base_state IN ('open', 'done') ORDER BY id").all() as any[]).filter((_, i) => i % 5 < 2);
const models = ["claude-opus-5-5", "openai/gpt-6.1", "gemini-3", "qwen3"];
let prs = 0;
tasks.slice(0, 22_000).forEach((t, i) => {
  const id = `LSE-9${String(i).padStart(6, "0")}`, state = pick(["active", "fulfilled", "fulfilled", "fulfilled", "released", "released", "expired", "revoked"]), issued = NOW - int(i % 3 ? 20 * DAY : 2 * DAY);
  put("leases", { id, task: t.id, slot: 1, holder: pick(people), kind: t.kind, agent: JSON.stringify({ tool: "cc", model: pick(models), autonomy: "supervised", operator_reviewed: true, protocol_version: "0.3.9" }), issued_at: iso(issued), last_heartbeat_at: ago(2 * HOUR), expires_at: iso(NOW + int(3 * HOUR) - HOUR / 4), hard_deadline: iso(NOW + int(DAY) - HOUR / 4), points_locked: int(300), state,
    release_reason: state === "released" ? pick(["guardrail", "submitted", "submitted", "other", "blocked-tool", "blocked-knowledge", "premise-doubtful"]) : null, ended_at: state === "active" ? null : iso(Math.min(NOW, issued + int(DAY))), last_checkpoint_at: iso(issued), public_reason: state === "revoked" ? "stale <work>" : null });
  if (state === "fulfilled" || chance(0.1)) {
    const at = ago(10 * DAY);
    for (let k = 1 + int(2); k > 0; k--) { const pr = ++prs + 100_000; put("prs", { pr, author: pick(people), state: pick(["open", "merged", "merged", "closed"]), failing_since: chance(0.1) ? ago(3 * DAY) : null, lease: chance(0.7) ? id : null, updated_at: ago(5 * DAY) }); put("submissions", { lease: id, pr, pr_url: `https://github.com/shrincsnet/shrincs.review/pull/${pr}`, claim_hash: "h", receipt_time: at, closing: int(2), finding_id: chance(0.1) ? "FND-000001" : null, at }); }
  }
  if (chance(0.3)) put("lease_ids", { id: `REV-9${String(i).padStart(6, "0")}`, lease: id, prefix: "REV", person: 1, at: iso(issued) });
  for (let k = int(3); k > 0; k--) put("notes", { lease: id, task: t.id, author: 1, type: pick(["progress", "obstacle"]), content: pick(["we are blocked on the regtest node", "progress: read the state machine, no flaw yet, next the restore path", "é <b>&"]), at: ago(HOUR) });
});
for (let k = 0; k < 400; k++) put("lease_reservations", { id: `RSV-${k}`, task: pick(tasks).id, holder: 1, state: "pending", created_at: iso(NOW), expires_at: iso(NOW + (k % 2 ? 2 : -1) * MIN) });
for (const [i, f] of repo.findings.slice(-1500).entries()) put("intake", { id: `FND-${900000 + i}`, pr: 100_001 + i, pr_url: `https://github.com/shrincsnet/shrincs.review/pull/${100_001 + i}`, title: String(f.finding.data.title), claim: String(f.finding.data.claim ?? ""), body: f.finding.body, finding_type: String(f.finding.data.finding_type ?? f.finding.data.type ?? "x"), claimed_severity: "high", author: pick(people), author_login: "someone", received_at: ago(3 * DAY), state: pick(["intake", "intake", "withdrawn", "merged", "redacted"]), redaction: '{"category":"secret","content_sha256":"00","reason":"r"}' });
for (const [i, f] of repo.findings.entries()) if (i % 3 === 0) put("designations", { object: f.finding.data.id, kind: "finding", job: "j", content_hash: "c", verdict: pick(["valid", "invalid"]), severity: pick([null, "low", "high"]), confidence: pick([0.9, 0.75, 1]), duplicate_of: null, citations: "[]", reasoning: "Read the code and the specification.", model: "m", cost_micros: 1200, effect: pick(["decides", "provisional"]), confirmed_by: null, at: ago(6 * DAY), proof_related: i % 2, finding_hash: null });
for (let k = 1; k <= 300; k++) { const id = `ASK-${String(k).padStart(6, "0")}`; put("implementer_entries", { id, kind: "question", subject: "general", author: pick(people), version: 1, body: `Does part ${k} of the signer keep its state after a restore?\n\nDetails ${k}.`, at: ago(9 * DAY) }); put("question_reviews", { question: id, decision: pick(["pending", "approved", "rejected"]), queued_at: ago(9 * DAY) }); }
const seq = (db.prepare("SELECT COALESCE(MAX(seq), 0) AS n FROM ledger").get() as any).n;
for (let k = 1; k <= 20_000; k++) put("ledger", { seq: seq + k, person: pick(people), centipoints: int(900), event: "review", subject: `REV-${k}`, policy_version: "points-1", at: iso(NOW - (20_000 - k) * 20_000), agent: JSON.stringify({ model: pick(models) }), reverses: null });
const audit = new Audit(db);
for (let k = 0; k < 6_000; k++) audit.add({ at: iso(NOW - (6_000 - k) * 25_000), actor: `u${pick(people)}`, op: pick(["person.seen", "content.sync"]), object: pick(tasks).id, new_state: "imported", data: { k } });
for (let k = 0; k < 500; k++) { put("merges", { subject: `S${k}`, merged_at: ago(2 * DAY) }); put("deliveries", { id: `D${k}`, at: ago(2 * DAY) }); }
for (let k = 1; k <= 120; k++) {
  const id = pick(repo.findings).finding.data.id, tier = pick(["upstream_maintainer", "implementer", "trusted", "community"]);
  put("mirror_publications", { finding_id: id, mirror_key: "libshrincs", mirror_repo: "shrincsnet/review-libshrincs", kind: "issue", github_number: k, github_url: `https://github.com/shrincsnet/review-libshrincs/issues/${k}`, pinned_commit: "a".repeat(40), state: "open", published_at: ago(9 * DAY), updated_at: ago(DAY) });
  put("mirror_feedback", { id: `MFB-${String(k).padStart(6, "0")}`, finding_id: id, mirror_key: "libshrincs", mirror_repo: "shrincsnet/review-libshrincs", github_number: k, github_event_id: `e${k}`, actor_github_id: 5, actor_login: "m", actor_tier: tier, authoritative: tier === "trusted" || tier === "community" ? 0 : 1, usefulness: pick([null, "useful", "not-useful"]), body: pick(["", "Seen <b>once</b>"]), labels_json: '["useful"]', created_at: ago(9 * DAY) });
}
db.exec("COMMIT");
const count = (t: string) => (db.prepare(`SELECT COUNT(*) AS n FROM ${t}`).get() as any).n;
console.log(Object.fromEntries(["tasks", "leases", "submissions", "notes", "prs", "people", "audit", "ledger", "intake", "designations"].map((t) => [t, count(t)])));
db.exec("PRAGMA wal_checkpoint(TRUNCATE); ANALYZE;");
db.close();
