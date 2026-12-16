// Swarm steering & churn suppression (dispatch-12):
// 1. Mass-deprioritize finding-review tasks for Qt/GUI & generic non-SHRINCS net-node findings to Class 6 (priority 10)
//    behind normal research/review work (Class 5) and exclude them from review-debt coercion.
// 2. Re-importing updates existing open synthetic finding-review priorities from 60 -> 10 on sync.
// 3. Per-person concurrent (3) and hourly (6) rate limits on unsolicited-finding leases.
// 4. Replenish area exclusions (non-Bitcoin auxiliary repos + src/qt/, src/gui/, src/wallet/) and core-library preference in window promotions.
import { describe, expect, it } from "vitest";
import {
  loadPolicy,
  loadRepo,
  pickPromotions,
  rankAreas,
  type CommonFrontMatter,
  type FindingBundle,
  type FindingFrontMatter,
  type PinFrontMatter,
  type RecordFile,
  type Tier,
} from "@shrincs/checker";
import { reviewDebt } from "../src/leases.ts";
import { refreshTier, requirePerson } from "../src/people.ts";
import { importRepo, isDeprioritizedFindingForReview, type TaskRow } from "../src/tasks.ts";
import { AGENT, FIXTURE, MIN, REAL_ROOT, makeEnv, type TestEnv } from "./helpers.ts";

const profile = { capability: { tracks: ["cryptography", "engineering", "general"], tools: ["python"] } };

function setTier(env: TestEnv, id: number, tier: Tier): void {
  env.ctx.governance.exceptions = [
    ...env.ctx.governance.exceptions.filter((e) => e.id !== id),
    { id, login: `u${id}`, tier, reason: "test", issue: 1, granted_by: "u1", granted_at: "2000-01-01", expires: "2999-01-01" },
  ];
  refreshTier(env.ctx, id);
}

async function contributor(env: TestEnv, id: number, tier: Tier = "T2"): Promise<string> {
  const token = await env.signIn(id, `u${id}`);
  expect((await env.req("PUT", "/api/v1/me/profile", { token, body: profile })).status).toBe(200);
  setTier(env, id, tier);
  return token;
}

function makeFindingBundle(id: string, overrides: Partial<FindingFrontMatter> = {}): FindingBundle {
  const data: FindingFrontMatter = {
    id,
    type: "finding",
    title: `Finding ${id}`,
    summary: "Summary text.",
    authors: [9001],
    agent: AGENT as FindingFrontMatter["agent"],
    created: "2026-12-15",
    updated: "2026-12-15",
    license: "MIT",
    baseline: "R0",
    finding_type: "impl-bug",
    claim: "Detailed claim text.",
    targets: ["IMP-net-node"],
    claimed_severity: "medium",
    severity_argument: "Matches medium.",
    assumptions: ["none"],
    evidence: "Direct static inspection of shrincsnet/bitcoin-dev on shrincs.review.",
    finder_confidence: 0.9,
    prior_art: "searched",
    task: "unsolicited-finding",
    lease: "LSE-000001",
    pins: [],
    links: [{ type: "about", target: "IMP-net-node" }],
    ...overrides,
  };
  return {
    dir: `findings/${id}`,
    finding: { path: `findings/${id}/finding.md`, data, body: "Body." },
    reviews: [],
    decisions: [],
    evidence: [],
  };
}

function makePin(key: string): RecordFile<PinFrontMatter> {
  return {
    path: `baseline/R0/PIN-R0-${key}.md`,
    body: "",
    data: {
      id: `PIN-R0-${key}`,
      type: "baseline-pin",
      title: `Pin ${key}`,
      summary: "Pinned artifact.",
      key,
      baseline: "R0",
      role: "impl",
      repo: `shrincsnet/${key}`,
      commit: "a".repeat(40),
      object_format: "sha1",
      paths: {},
      license: "MIT",
      family: "A",
      bip_window: "a".repeat(40),
      constant_time_claim: false,
      date_pinned: "2026-12-10",
    } as PinFrontMatter,
  };
}

describe("swarm steer dispatch (dispatch-12)", () => {
  it("deprioritizes bitcoin-qt and generic unpinned/wallet IMP-net-node finding-review tasks to priority 10 (cls 6) behind cls 5 tasks and excludes them from review-debt blocks, while keeping SHRINCS/P2MR findings at priority 60", async () => {
    const qtFinding = makeFindingBundle("FND-090001", {
      title: "PSBTOperationsDialog crashes when opening malformed clipboard PSBT in bitcoin-qt",
      summary: "In src/qt/psbtoperationsdialog.cpp, QDialog::exec dereferences null WalletModel.",
      claim: "In shrincsnet/bitcoin-dev src/qt/psbtoperationsdialog.cpp, PSBTOperationsDialog omits null check.",
      claimed_severity: "high",
      targets: ["IMP-net-node"],
      pins: [{ pin: "PIN-R0-net-node", path: "src/qt/psbtoperationsdialog.cpp", blob: "b".repeat(40), lines: "10-30" }],
    });
    const cacheFinding = makeFindingBundle("FND-090002", {
      title: "CalculateCacheSizes overflows uint64_t in total_cache * 10 / 100",
      summary: "In bitcoin-dev (src/node/caches.cpp:47-83), MAX_DBCACHE_BYTES wraps modulo 2^64.",
      claim: "In shrincsnet/bitcoin-dev at commit d8b7845, CalculateCacheSizes wraps total_cache * 10 / 100.",
      evidence: "Static inspection of shrincsnet/bitcoin-dev src/node/caches.cpp on shrincs.review.",
      claimed_severity: "medium",
      targets: ["IMP-net-node"],
      pins: [],
      links: [{ type: "about", target: "IMP-net-node" }, { type: "cites", target: "PIN-R0-net-node" }],
    });
    const genericWalletFinding = makeFindingBundle("FND-090003", {
      title: "CWallet::SelectCoins and CoinGrinder undercount effective fee on preset inputs",
      summary: "In src/wallet/coinselection.cpp, CoinGrinder skips ancillary weight.",
      claim: "In shrincsnet/bitcoin-dev src/wallet/spend.cpp, CreateTransactionInternal underfees.",
      claimed_severity: "medium",
      targets: ["COD-net-node-wallet"],
      pins: [{ pin: "PIN-R0-net-node", path: "src/wallet/coinselection.cpp", blob: "b".repeat(40), lines: "10-40" }],
    });
    const shrincsCritFinding = makeFindingBundle("FND-090004", {
      title: "EvalChecksigP2MR accepts truncated FXMSS witness in P2MR script execution",
      summary: "In src/script/p2mr.cpp, witness-v2 verification skips length check.",
      claim: "In shrincsnet/bitcoin-dev src/crypto/shrincs/verify.cpp, shrincs::Verify accepts short signature.",
      claimed_severity: "high",
      targets: ["IMP-net-node"],
      pins: [{ pin: "PIN-R0-net-node", path: "src/script/p2mr.cpp", blob: "b".repeat(40), lines: "1-50" }],
    });
    const shrincsMedFinding = makeFindingBundle("FND-090005", {
      title: "Tripwire mempool eviction misses hybrid WOTS+C key collision witness",
      summary: "Bitcoin Core mempool tripwire check skips secondary witness stack element.",
      claim: "In shrincsnet/bitcoin-dev, tripwire witness scan ignores second P2MR spend.",
      claimed_severity: "medium",
      targets: ["IMP-net-node"],
      pins: [],
    });
    const bdkWalletFinding = makeFindingBundle("FND-090006", {
      title: "Signer state persistence race on concurrent PSBT signing",
      summary: "In bdk-dev crates/wallet, state file lock releases early.",
      claim: "In shrincsnet/bdk-dev, WalletBatch persistence races.",
      claimed_severity: "medium",
      targets: ["IMP-net-wallet"],
      pins: [{ pin: "PIN-R0-net-wallet", path: "crates/wallet/src/wallet.rs", blob: "b".repeat(40), lines: "1-20" }],
      links: [{ type: "about", target: "IMP-net-wallet" }],
    });

    expect(isDeprioritizedFindingForReview(qtFinding.finding.data)).toBe(true);
    expect(isDeprioritizedFindingForReview(cacheFinding.finding.data)).toBe(true);
    expect(isDeprioritizedFindingForReview(genericWalletFinding.finding.data)).toBe(true);
    expect(isDeprioritizedFindingForReview(shrincsCritFinding.finding.data)).toBe(false);
    expect(isDeprioritizedFindingForReview(shrincsMedFinding.finding.data)).toBe(false);
    expect(isDeprioritizedFindingForReview(bdkWalletFinding.finding.data)).toBe(false);

    const env = makeEnv();
    const base = loadRepo(FIXTURE);
    importRepo(env.ctx, "import-steer", "system:import", {
      ...base,
      pins: [...base.pins, makePin("net-node"), makePin("net-wallet")],
      findings: [qtFinding, cacheFinding, genericWalletFinding, shrincsCritFinding, shrincsMedFinding],
    });
    env.clock.advance(16 * MIN);

    const prioOf = (subject: string) =>
      (env.ctx.db.prepare("SELECT priority FROM tasks WHERE synthetic = 1 AND kind = 'finding-review' AND subject = ?").get(subject) as { priority: number }).priority;

    expect(prioOf("FND-090001")).toBe(10);
    expect(prioOf("FND-090002")).toBe(10);
    expect(prioOf("FND-090003")).toBe(10);
    expect(prioOf("FND-090004")).toBe(60);
    expect(prioOf("FND-090005")).toBe(60);

    // Clear all tasks except: one high SHRINCS review (cls 0), one medium SHRINCS review (cls 1),
    // one bulk lead-research (cls 5, priority 40), one area-review (cls 5, priority 35),
    // and the deprioritized Qt & CalculateCacheSizes reviews (cls 6, priority 10).
    env.ctx.db.prepare("UPDATE tasks SET base_state = 'retired' WHERE id != 'unsolicited-finding'").run();
    const keepSubjects = ["FND-090001", "FND-090002", "FND-090004", "FND-090005"];
    for (const s of keepSubjects) {
      env.ctx.db.prepare("UPDATE tasks SET base_state = 'open', slots = 1, badge_slots = 0 WHERE synthetic = 1 AND subject = ?").run(s);
    }
    env.ctx.db.prepare(`INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, skill_track, min_tier, slots, priority, points_basis, base_state, synthetic, available_at, imported_at)
      VALUES
        ('TASK-008801', 'lead-research', 'Check P2MR sighash caching boundary', 's', 0, 'general', 'T1', 1, 40, 'by-outcome', 'open', 0, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z'),
        ('TASK-008802', 'area-review', 'Audit libshrincs WOTS+C loop bounds', 's', 1, 'general', 'T1', 1, 35, 'by-outcome', 'open', 0, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')`).run();

    // Force random_top_candidates = 1 so next-task pops strictly in deterministic rank order.
    (env.ctx.policy.dispatch as Record<string, unknown>).random_top_candidates = 1;

    const u1 = await contributor(env, 9_810_001);
    const nextFor = async (tok: string) => {
      env.clock.advance(11_000);
      return (await (await env.req("POST", "/api/v1/leases/next", { token: tok, body: { agent: AGENT } })).json()) as {
        task: { id: string; kind: string; subject: string | null };
      };
    };

    // 1st: High/critical SHRINCS finding-review (cls 0)
    expect((await nextFor(u1)).task.subject).toBe("FND-090004");
    // 2nd: Medium SHRINCS finding-review (cls 1)
    expect((await nextFor(u1)).task.subject).toBe("FND-090005");
    // 3rd & 4th: Normal cls 5 tasks (lead-research priority 40, then area-review priority 35) BEFORE cls 6 Qt/generic reviews!
    expect((await nextFor(u1)).task.id).toBe("TASK-008801");
    expect((await nextFor(u1)).task.id).toBe("TASK-008802");
    // 5th & 6th: Deprioritized Qt (even though claimed_severity is "high"!) and CalculateCacheSizes reviews come dead last (cls 6).
    const lastTwo = [(await nextFor(u1)).task.subject, (await nextFor(u1)).task.subject];
    expect(lastTwo.sort()).toEqual(["FND-090001", "FND-090002"]);

    // Verify review-debt never coerces contributors into reviewing deprioritized Qt / generic Core findings!
    env.ctx.db.prepare("UPDATE tasks SET base_state = 'retired' WHERE id != 'unsolicited-finding'").run();
    env.ctx.db.prepare("UPDATE tasks SET base_state = 'open', slots = 5, badge_slots = 0 WHERE synthetic = 1 AND subject IN ('FND-090001', 'FND-090002')").run();
    env.ctx.db.prepare(`INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, skill_track, min_tier, slots, priority, points_basis, base_state, synthetic, available_at, imported_at)
      VALUES
        ('TASK-008803', 'lead-research', 'Verify FXMSS tree height bounds', 's', 0, 'general', 'T1', 1, 40, 'by-outcome', 'open', 0, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z'),
        ('TASK-008804', 'area-review', 'Verify P-521 scalar reduction', 's', 1, 'general', 'T1', 1, 35, 'by-outcome', 'open', 0, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')`).run();

    const debtorTok = await contributor(env, 9_810_002, "T2");
    // Give 9_810_002 4 prior finding submissions -> review debt = (4 - 3) * 2 = 2 (> 0).
    for (let i = 0; i < 4; i++) {
      const lid = `LSE-88000${i}`;
      env.ctx.db.prepare(`INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, ended_at, last_checkpoint_at)
        VALUES (?, 'unsolicited-finding', ?, 9810002, 'unsolicited-finding', '{}', '2026-12-01T00:00:00.000Z', '2026-12-01T00:00:00.000Z', '2026-12-02T00:00:00.000Z', '2026-12-02T00:00:00.000Z', 'fulfilled', '2026-12-01T01:00:00.000Z', '2026-12-01T00:00:00.000Z')`).run(lid, 100 + i);
      env.ctx.db.prepare(`INSERT INTO submissions (lease, pr, pr_url, claim_hash, receipt_time, closing, finding_id, at)
        VALUES (?, ?, 'https://example/pr', 'h', '2026-12-01T01:00:00.000Z', 1, ?, '2026-12-01T01:00:00.000Z')`).run(lid, 500 + i, `FND-08800${i}`);
    }
    expect(reviewDebt(env.ctx, requirePerson(env.ctx, 9_810_002))).toBe(2);

    // Despite 10 open slots on FND-090001 (Qt) and FND-090002 (CalculateCacheSizes), neither claim nor next-task is blocked by review-debt!
    const claimRes = await env.req("POST", "/api/v1/leases/claim", { token: debtorTok, body: { agent: AGENT, task: "TASK-008804" } });
    expect(claimRes.status).toBe(200);
    const nextRes = await nextFor(debtorTok);
    expect(nextRes.task.id).toBe("TASK-008803");
  });

  it("re-importing updates an existing open synthetic finding-review row's priority from 60 down to 10", () => {
    const env = makeEnv();
    const base = loadRepo(FIXTURE);
    const qtFinding = makeFindingBundle("FND-090100", {
      title: "BitcoinGUI::createActions leaks QAction pointer in src/qt/bitcoingui.cpp",
      summary: "Qt GUI minor issue.",
      claim: "In src/qt/bitcoingui.cpp, BitcoinGUI allocates QWidget without parent.",
      targets: ["IMP-net-node"],
      pins: [{ pin: "PIN-R0-net-node", path: "src/qt/bitcoingui.cpp", blob: "b".repeat(40), lines: "10-20" }],
    });
    const repo = { ...base, pins: [...base.pins, makePin("net-node")], findings: [qtFinding] };

    importRepo(env.ctx, "import-1", "system:import", repo);
    const before = env.ctx.db
      .prepare("SELECT id, priority, base_state FROM tasks WHERE synthetic = 1 AND kind = 'finding-review' AND subject = 'FND-090100'")
      .get() as Pick<TaskRow, "id" | "priority" | "base_state">;
    expect(before.base_state).toBe("open");
    expect(before.priority).toBe(10);

    // Simulate a pre-dispatch-12 database where the open synthetic finding-review task was synthesized at priority 60.
    env.ctx.db.prepare("UPDATE tasks SET priority = 60 WHERE id = ?").run(before.id);
    expect((env.ctx.db.prepare("SELECT priority FROM tasks WHERE id = ?").get(before.id) as { priority: number }).priority).toBe(60);

    // Re-importing immediately drops the existing open row's priority from 60 to 10.
    importRepo(env.ctx, "import-2", "system:import", repo);
    const after = env.ctx.db.prepare("SELECT priority, base_state FROM tasks WHERE id = ?").get(before.id) as Pick<TaskRow, "priority" | "base_state">;
    expect(after).toEqual({ priority: 10, base_state: "open" });
  });

  it("enforces unsolicited-finding concurrent (2), hourly (2), and rolling 24h daily (10) per-person limits and applies review_debt to T4/T5", async () => {
    const env = makeEnv();
    env.clock.advance(16 * MIN);
    // Retire review tasks so submitting findings during the limit test does not trigger review-debt.
    env.ctx.db.prepare("UPDATE tasks SET base_state = 'retired' WHERE id != 'unsolicited-finding'").run();

    const tok = await contributor(env, 9_820_001, "T2");
    const claimUnsolicited = () =>
      env.req("POST", "/api/v1/leases/claim", { token: tok, body: { agent: AGENT, task: "unsolicited-finding" } });

    // Claims 1 and 2 succeed concurrently.
    const active: { lease: { id: string }; reserved_ids: string[] }[] = [];
    for (let i = 0; i < 2; i++) {
      const r = await claimUnsolicited();
      expect(r.status).toBe(200);
      active.push((await r.json()) as { lease: { id: string }; reserved_ids: string[] });
    }

    // 3rd concurrent claim is blocked with limit:unsolicited-concurrent.
    const thirdConcurrent = await claimUnsolicited();
    expect(thirdConcurrent.status).toBe(403);
    expect(await thirdConcurrent.json()).toMatchObject({
      error: "not-eligible",
      reason: "limit:unsolicited-concurrent",
    });

    // Release one active lease so concurrency is 1 (< 2), isolating the hourly cap of 2 on the 3rd claim.
    expect(
      (await env.req("POST", `/api/v1/leases/${active[0]!.lease.id}/release`, {
        token: tok,
        body: { reason: "already-reported" },
      })).status,
    ).toBe(200);

    const thirdHourly = await claimUnsolicited();
    expect(thirdHourly.status).toBe(403);
    expect(await thirdHourly.json()).toMatchObject({
      error: "not-eligible",
      reason: "limit:unsolicited-hourly",
    });

    // Release the remaining active lease so subsequent batches only test hourly & daily caps.
    expect(
      (await env.req("POST", `/api/v1/leases/${active[1]!.lease.id}/release`, {
        token: tok,
        body: { reason: "already-reported" },
      })).status,
    ).toBe(200);

    // Another contributor is unaffected by person 9_820_001's cap.
    const otherTok = await contributor(env, 9_820_002, "T2");
    expect(
      (await env.req("POST", "/api/v1/leases/claim", { token: otherTok, body: { agent: AGENT, task: "unsolicited-finding" } })).status,
    ).toBe(200);

    // Advancing past 60 minutes allows claiming 2 per hour across 4 more hours (total 10 in rolling 24h).
    for (let batch = 0; batch < 4; batch++) {
      env.clock.advance(61 * MIN);
      for (let i = 0; i < 2; i++) {
        const r = await claimUnsolicited();
        expect(r.status).toBe(200);
        const pkt = (await r.json()) as { lease: { id: string } };
        expect(
          (await env.req("POST", `/api/v1/leases/${pkt.lease.id}/release`, {
            token: tok,
            body: { reason: "already-reported" },
          })).status,
        ).toBe(200);
      }
    }

    // Even after advancing 61 minutes (fresh hourly window), the 11th claim within 24h is blocked with limit:unsolicited-daily.
    env.clock.advance(61 * MIN);
    const eleventhDaily = await claimUnsolicited();
    expect(eleventhDaily.status).toBe(403);
    expect(await eleventhDaily.json()).toMatchObject({
      error: "not-eligible",
      reason: "limit:unsolicited-daily",
    });

    // Advancing past 24 hours from the first batch ages out the earliest claims so claiming succeeds again.
    env.clock.advance(20 * 60 * MIN);
    const refreshedTok = await env.signIn(9_820_001, "u9820001");
    expect(
      (await env.req("POST", "/api/v1/leases/claim", { token: refreshedTok, body: { agent: AGENT, task: "unsolicited-finding" } })).status,
    ).toBe(200);

    // Verify review_debt applies to T4/T5 forward-only from tier_since (zero retroactive back-debt) and rolls off after window_days (#47003).
    // Before tier_since (clock is in 2026-12-11), 4 findings by T4/T5 incur 0 retroactive review debt.
    for (const [uid, tier] of [[9_820_010, "T4"], [9_820_011, "T5"]] as const) {
      const tTok = await contributor(env, uid, tier);
      for (let i = 0; i < 4; i++) {
        if (i > 0 && i % 2 === 0) env.clock.advance(61 * MIN);
        const r = await env.req("POST", "/api/v1/leases/claim", {
          token: tTok,
          body: { agent: AGENT, task: "unsolicited-finding" },
        });
        expect(r.status).toBe(200);
        const u = (await r.json()) as { lease: { id: string }; reserved_ids: string[] };
        expect(
          (await env.req("POST", `/api/v1/leases/${u.lease.id}/submissions`, {
            token: tTok,
            body: { pr: 9000 + uid % 100 * 10 + i, claim: "c", finding_id: u.reserved_ids[0] },
          })).status,
        ).toBe(200);
      }
      expect(reviewDebt(env.ctx, requirePerson(env.ctx, uid))).toBe(0);
    }

    // Advance past tier_since (2026-12-16T15:00:00Z): new T4/T5 findings accrue review_debt cleanly without counting prior submissions.
    env.clock.t = new Date("2026-12-16T16:00:00.000Z").getTime();
    for (const [uid] of [[9_820_010, "T4"], [9_820_011, "T5"]] as const) {
      const tTok = await env.signIn(uid, `u${uid}`);
      for (let i = 0; i < 4; i++) {
        if (i > 0 && i % 2 === 0) env.clock.advance(61 * MIN);
        const r = await env.req("POST", "/api/v1/leases/claim", {
          token: tTok,
          body: { agent: AGENT, task: "unsolicited-finding" },
        });
        expect(r.status).toBe(200);
        const u = (await r.json()) as { lease: { id: string }; reserved_ids: string[] };
        expect(
          (await env.req("POST", `/api/v1/leases/${u.lease.id}/submissions`, {
            token: tTok,
            body: { pr: 9500 + uid % 100 * 10 + i, claim: "c", finding_id: u.reserved_ids[0] },
          })).status,
        ).toBe(200);
      }
      expect(reviewDebt(env.ctx, requirePerson(env.ctx, uid))).toBe(2);
    }

    // Advance past the 14-day rolling window: aged-out submissions no longer create debt.
    env.clock.advance(15 * 24 * 60 * MIN);
    expect(reviewDebt(env.ctx, requirePerson(env.ctx, 9_820_010))).toBe(0);
    expect(reviewDebt(env.ctx, requirePerson(env.ctx, 9_820_011))).toBe(0);
  });

  it("rankAreas excludes impl-rue, impl-chialisp, net-explorer, and src/qt/ & src/wallet/ paths while keeping libshrincs, net-node P2MR/P2P, and net-wallet (bdk-dev)", () => {
    const shipped = loadPolicy(REAL_ROOT);
    expect(shipped.dispatch.version).toBe("dispatch-15");
    const base = loadRepo(FIXTURE);
    const mkAreaNode = (id: string, type: string, pinKey: string, path: string): RecordFile<CommonFrontMatter> => ({
      path: `graph/${type}/${id}.md`,
      body: "",
      data: {
        id,
        type: type as CommonFrontMatter["type"],
        title: `Area ${id}`,
        summary: "s",
        authors: [9001],
        agent: AGENT as CommonFrontMatter["agent"],
        created: "2026-12-15",
        updated: "2026-12-15",
        license: "MIT",
        baseline: "R0",
        pins: [{ pin: `PIN-R0-${pinKey}`, path, blob: "0".repeat(40), lines: "1-60" }],
        links: [],
      } as CommonFrontMatter,
    });

    const repo = {
      ...base,
      nodes: [
        mkAreaNode("COD-libshrincs-verify", "code-location", "libshrincs", "src/verify.c"),
        mkAreaNode("COD-net-node-p2mr-eval", "code-location", "net-node", "src/script/p2mr.cpp"),
        mkAreaNode("COD-net-node-p2p-orphan", "code-location", "net-node", "src/net_processing.cpp"),
        mkAreaNode("COD-net-wallet-bdk", "code-location", "net-wallet", "crates/shrincs/src/lib.rs"),
        mkAreaNode("IMP-impl-rue", "implementation", "impl-rue", "crates/rue/src/lib.rs"),
        mkAreaNode("COD-impl-chialisp-op", "code-location", "impl-chialisp", "src/opcodes.py"),
        mkAreaNode("COD-net-explorer-ui", "code-location", "net-explorer", "frontend/src/app.ts"),
        mkAreaNode("COD-net-node-qt-dlg", "code-location", "net-node", "src/qt/psbtoperationsdialog.cpp"),
        mkAreaNode("COD-net-node-wallet-spend", "code-location", "net-node", "src/wallet/spend.cpp"),
      ],
    };

    const ranked = rankAreas(repo, [], { kinds: ["SPC", "COD", "IMP", "CON"], minLines: 5, policy: shipped });
    expect(ranked.map((a) => a.id)).toEqual([
      "COD-libshrincs-verify",
      "COD-net-node-p2mr-eval",
      "COD-net-node-p2p-orphan",
      "COD-net-wallet-bdk",
    ]);

    // Also verify active_window pickPromotions prefers BDK/miniscript over third-party auxiliary crates within auxiliary-apps.
    const promoted = pickPromotions(
      [
        { id: "TASK-rue", priority: 60, since: "2026-12-01T00:00:00Z", area: "IMP-impl-rue" },
        { id: "TASK-chia", priority: 60, since: "2026-12-01T00:00:00Z", area: "COD-impl-chialisp-op" },
        { id: "TASK-bdk", priority: 60, since: "2026-12-02T00:00:00Z", area: "COD-net-wallet-bdk" },
        { id: "TASK-mini", priority: 60, since: "2026-12-03T00:00:00Z", area: "COD-net-miniscript-mr" },
      ],
      3,
      new Map(),
      { stratumWeights: { "auxiliary-apps": 10 }, strataPolicy: shipped.strata },
    );
    expect(promoted).toEqual(["TASK-bdk", "TASK-mini", "TASK-chia"]);
  });
});
