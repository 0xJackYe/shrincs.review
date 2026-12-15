import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { applyWorkerOutageGrace, workPacket, type LeaseRow } from "../src/leases.ts";
import { importRepo } from "../src/tasks.ts";
import { AGENT, MIN, makeEnv } from "./helpers.ts";

describe("issue fixes batch (api)", () => {
  it("#29977 & #28787: includes evidence size/omission metadata and subject_blob_sha + review_round in workPacket", async () => {
    const tmp = mkdtempSync(join(tmpdir(), "shrincs-wp-"));
    try {
      const env = makeEnv();
      const fndDir = join(tmp, "findings/FND-000500/evidence");
      mkdirSync(fndDir, { recursive: true });
      const fndText = "---\nid: FND-000500\n---\nbody\n";
      writeFileSync(join(tmp, "findings/FND-000500/finding.md"), fndText);
      writeFileSync(join(fndDir, "small.txt"), "hello");
      writeFileSync(join(fndDir, "oversized.lean"), "x".repeat(70_000));
      env.ctx.repoRoot = tmp;
      env.ctx.repo = {
        ...env.ctx.repo!,
        findings: [
          {
            dir: "findings/FND-000500",
            finding: {
              path: "findings/FND-000500/finding.md",
              body: "body",
              data: {
                id: "FND-000500",
                type: "finding",
                title: "Test finding",
                summary: "Summary",
                claim: "Claim",
                claimed_severity: "medium",
                finding_type: "impl-bug",
                authors: [701],
                created: "2026-12-15",
                updated: "2026-12-15",
                license: "MIT",
                baseline: "R0",
                targets: ["SPC-001"],
                pins: [],
                links: [],
                agent: AGENT,
              } as any,
            },
            reviews: [],
            decisions: [],
            evidence: [
              "findings/FND-000500/evidence/small.txt",
              "findings/FND-000500/evidence/oversized.lean",
              "findings/FND-000500/evidence/missing.txt",
            ],
          },
        ],
      };
      env.ctx.db.prepare(
        `INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, subject, subject_round, subject_authors, available_at, imported_at)
         VALUES ('TASK-900500', 'finding-review', 'Review FND-000500', 'scope', 1, '["FND-000500"]', 'R0', '[]', 'general', 'T1', '["none"]', 3, 0, 60, 'by-outcome', 'review', 'open', 1, 'FND-000500', 2, '[701]', '2026-12-15T00:00:00Z', '2026-12-15T00:00:00Z')`,
      ).run();
      const token = await env.signIn(702, "reviewer1");
      const nextRes = await env.req("POST", "/api/v1/leases/next", { token, body: { agent: AGENT } });
      expect(nextRes.status).toBe(200);
      const leaseRow = env.ctx.db.prepare("SELECT * FROM leases LIMIT 1").get() as LeaseRow;
      env.ctx.db.prepare("UPDATE leases SET task = 'TASK-900500', kind = 'finding-review' WHERE id = ?").run(leaseRow.id);
      const updated = env.ctx.db.prepare("SELECT * FROM leases WHERE id = ?").get(leaseRow.id) as LeaseRow;
      const pkt = workPacket(env.ctx, updated) as any;
      expect(pkt.subject.finding.subject_blob_sha).toMatch(/^[0-9a-f]{40}$/);
      expect(pkt.subject.finding.review_round).toBe(2);
      expect(pkt.task.review_round).toBe(2);
      const ev = pkt.subject.finding.evidence;
      expect(ev[0]).toMatchObject({ path: "findings/FND-000500/evidence/small.txt", size_bytes: 5 });
      expect(ev[0].omitted).toBeUndefined();
      expect(ev[1]).toMatchObject({
        path: "findings/FND-000500/evidence/oversized.lean",
        size_bytes: 70_000,
        omitted: "exceeds-packet-cap",
        cap_bytes: 65_536,
      });
      expect(ev[2]).toMatchObject({
        path: "findings/FND-000500/evidence/missing.txt",
        size_bytes: 0,
        omitted: "missing",
      });
    } finally {
      rmSync(tmp, { recursive: true, force: true });
    }
  });

  it("#29229 & #28957: exposes withheld reason and ?claimable=true filter on GET /tasks and eligible_tracks on GET /me", async () => {
    const env = makeEnv();
    env.ctx.policy = {
      ...env.ctx.policy,
      dispatch: { ...env.ctx.policy.dispatch, single_answer_kinds: ["lead-research"] },
    };
    env.ctx.db.prepare(
      `INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, available_at, imported_at)
       VALUES ('TASK-000901', 'lead-research', 'Question: Distinct unique test question alpha beta gamma?', 's', 1, '[]', 'R0', '[]', 'general', 'T1', '["none"]', 3, 0, 50, 'by-outcome', 'd', 'open', 0, '2026-12-10T00:00:00Z', '2026-12-10T00:00:00Z'),
              ('TASK-000902', 'lead-research', 'Question: Completely unrelated delta epsilon zeta eta?', 's', 1, '[]', 'R0', '[]', 'general', 'T1', '["none"]', 3, 0, 50, 'by-outcome', 'd', 'open', 0, '2026-12-10T00:00:00Z', '2026-12-10T00:00:00Z')`,
    ).run();
    const t1 = await env.signIn(801, "holder1");
    await env.req("PUT", "/api/v1/me/profile", { token: t1, body: { tracks: ["cryptography"] } });
    const me = (await (await env.req("GET", "/api/v1/me", { token: t1 })).json()) as any;
    expect(me.eligible_tracks).toEqual(["general", "cryptography"]);

    const claim = await env.req("POST", "/api/v1/leases/claim", { token: t1, body: { agent: AGENT, task: "TASK-000901" } });
    expect(claim.status).toBe(200);

    const openAll = (await (await env.req("GET", "/api/v1/tasks?kind=lead-research&state=open")).json()) as any;
    const row901 = openAll.tasks.find((x: any) => x.id === "TASK-000901");
    const row902 = openAll.tasks.find((x: any) => x.id === "TASK-000902");
    expect(row901?.withheld).toBe("in-progress");
    expect(row902?.withheld).toBeUndefined();

    const claimableOnly = (await (await env.req("GET", "/api/v1/tasks?kind=lead-research&claimable=true")).json()) as any;
    expect(claimableOnly.tasks.some((x: any) => x.id === "TASK-000901")).toBe(false);
    expect(claimableOnly.tasks.some((x: any) => x.id === "TASK-000902")).toBe(true);
  });

  it("#28844 & #28448: sibling LEAD-auto follow-up tasks of the same record do not block each other as duplicates", async () => {
    const env = makeEnv();
    const p = structuredClone(env.ctx.policy);
    ((p.rates as Record<string, unknown>).follow_ups as Record<string, unknown>).auto_task = true;
    env.ctx.policy = {
      ...p,
      dispatch: { ...p.dispatch, single_answer_kinds: ["lead-research"] },
    };
    env.ctx.repo = {
      ...env.ctx.repo!,
      graveyard: [
        {
          path: "graveyard/GRV-022074.md",
          body: "body",
          data: {
            id: "GRV-022074",
            type: "graveyard",
            kind: "null-result",
            subject: "SPC-001",
            reason_code: "claim-survived",
            what_was_tried: "t",
            where_it_broke: "b",
            title: "Base null result",
            summary: "s",
            authors: [901],
            created: "2026-12-14",
            updated: "2026-12-14",
            license: "MIT",
            baseline: "R0",
            pins: [],
            links: [],
            agent: AGENT,
            follow_ups: [
              {
                title: "Does wots_c_verify reject out-of-range counter values?",
                question: "Does wots_c_verify reject counter values above MAX_COUNTER?",
                why: "bounds check",
                targets: ["SPC-001"],
              },
              {
                title: "Can merkle root serialization collide across tree heights?",
                question: "Are tree height bytes domain-separated inside thash compression?",
                why: "domain separation",
                targets: ["SPC-001"],
              },
            ],
          } as any,
        },
      ],
    };
    importRepo(env.ctx, "test-import", "system:import", env.ctx.repo);
    const siblings = env.ctx.db
      .prepare("SELECT id, subject FROM tasks WHERE subject LIKE 'LEAD-auto-GRV-022074-%' ORDER BY id")
      .all() as { id: string; subject: string }[];
    expect(siblings.length).toBe(2);

    const u1 = await env.signIn(911, "sib1");
    const u2 = await env.signIn(912, "sib2");
    const c1 = await env.req("POST", "/api/v1/leases/claim", { token: u1, body: { agent: AGENT, task: siblings[0]!.id } });
    expect(c1.status).toBe(200);
    const c2 = await env.req("POST", "/api/v1/leases/claim", { token: u2, body: { agent: AGENT, task: siblings[1]!.id } });
    expect(c2.status).toBe(200);
  });

  it("#28967 & #29617: replays cached idempotent responses without deducting mutation rate-limit quota", async () => {
    const env = makeEnv();
    env.ctx.policy = {
      ...env.ctx.policy,
      rates: { ...env.ctx.policy.rates, contributor_mutations_per_minute: 1 },
    };
    const token = await env.signIn(950, "idemuser");
    const idemKey = "idem-replay-rate-limit-0001";
    const first = await env.req("PUT", "/api/v1/me/profile", { token, key: idemKey, body: { tracks: ["cryptography"] } });
    expect(first.status).toBe(200);
    // Quota (1/min) is now exhausted for new mutations, so a fresh key gets 429:
    const fresh = await env.req("PUT", "/api/v1/me/profile", { token, key: "idem-fresh-key-0002", body: { tracks: ["writing"] } });
    expect(fresh.status).toBe(429);
    // Replaying the already-committed Idempotency-Key succeeds with 200 instead of 429:
    const replay = await env.req("PUT", "/api/v1/me/profile", { token, key: idemKey, body: { tracks: ["cryptography"] } });
    expect(replay.status).toBe(200);
    expect(replay.headers.get("idempotent-replayed")).toBe("true");
  });

  it("#28884: applyWorkerOutageGrace extends active lease deadlines after a >= 3-minute worker gap", async () => {
    const env = makeEnv();
    const token = await env.signIn(960, "graceuser");
    const claim = await env.req("POST", "/api/v1/leases/claim", { token, body: { agent: AGENT, task: "TASK-000002" } });
    expect(claim.status).toBe(200);
    const pkt = (await claim.json()) as any;
    const leaseId = pkt.lease.id as string;

    // Initial normal tick stamps worker_sweep_at without extending
    expect(applyWorkerOutageGrace(env.ctx)).toBe(0);
    // Simulate a 45-minute API outage where silence expiry (30m) would otherwise expire the lease
    env.clock.advance(45 * MIN);
    expect(applyWorkerOutageGrace(env.ctx)).toBe(1);
    const swept = env.sweep();
    expect(swept.expired).toEqual([]);
    const row = env.ctx.db.prepare("SELECT state FROM leases WHERE id = ?").get(leaseId) as { state: string };
    expect(row.state).toBe("active");
  });
});
