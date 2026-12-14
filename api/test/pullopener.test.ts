import { describe, expect, it } from "vitest";
import { loadPolicy, type Policy } from "@shrincs/checker";
import { createApp } from "../src/app.ts";
import { setControl } from "../src/controls.ts";
import { defaultConfig } from "../src/context.ts";
import { all, get, openDb, run } from "../src/db.ts";
import { appendAudit } from "../src/audit.ts";
import { refreshAllTiers, refreshTier } from "../src/people.ts";
import {
  BrokerPullOpener,
  type CompareInfo,
  type ForkInfo,
  type LivePull,
  type OpenedPull,
  type PullOpener,
  type UpdatedPull,
} from "../src/pullopener.ts";
import { issuableQuestions } from "../src/replenish.ts";
import { AGENT, FakeClock, FakeGitHub, FIXTURE, POLICY, REAL_ROOT, makeEnv, type TestEnv } from "./helpers.ts";

const SHA1 = "1".repeat(40);
const SHA2 = "2".repeat(40);

class FakePullOpener implements PullOpener {
  pullsWrite = true;
  forks = new Map<string, ForkInfo>();
  compares = new Map<string, CompareInfo>();
  livePulls = new Map<number, LivePull>();
  nextPr = 101;
  openCalls: { title: string; body: string; head: string; base: string }[] = [];
  updateCalls: { pr: number; patch: { title?: string; body?: string; state?: "closed" } }[] = [];

  seedContributorFork(ownerId: number, login: string, headBranch: string, files: { filename: string; previous_filename?: string }[] = [{ filename: "findings/FND-000100/finding.md" }], commits = [{ sha: SHA1 }]) {
    this.forks.set(`${login.toLowerCase()}/shrincs.review`, {
      fork: true,
      ownerId,
      ownerLogin: login,
      parentFullName: "shrincsnet/shrincs.review",
    });
    this.compares.set(`main...${login.toLowerCase()}:${headBranch}`, {
      status: "ahead",
      aheadBy: commits.length,
      commits,
      files,
    });
  }

  async hasPullsWrite(): Promise<boolean> {
    return this.pullsWrite;
  }

  async getFork(owner: string, repoName: string): Promise<ForkInfo | null> {
    return this.forks.get(`${owner.toLowerCase()}/${repoName.toLowerCase()}`) ?? null;
  }

  async compareBranch(baseBranch: string, owner: string, headBranch: string): Promise<CompareInfo | null> {
    return this.compares.get(`${baseBranch}...${owner.toLowerCase()}:${headBranch}`) ?? null;
  }

  async openPull(input: { title: string; body: string; head: string; base: string; owner: string; headBranch: string }): Promise<OpenedPull> {
    this.openCalls.push({ title: input.title, body: input.body, head: input.head, base: input.base });
    const existing = [...this.livePulls.values()].find(
      (p) => p.state === "open" && p.headOwnerLogin?.toLowerCase() === input.owner.toLowerCase() && p.headBranch === input.headBranch,
    );
    if (existing) {
      return { number: existing.number, url: existing.url, headSha: existing.headSha, state: existing.state, alreadyExisted: true };
    }
    const number = this.nextPr++;
    const url = `https://github.com/shrincsnet/shrincs.review/pull/${number}`;
    const cmp = this.compares.get(`${input.base}...${input.owner.toLowerCase()}:${input.headBranch}`);
    const headSha = cmp?.commits[0]?.sha ?? SHA1;
    const fork = this.forks.get(`${input.owner.toLowerCase()}/shrincs.review`);
    this.livePulls.set(number, {
      number,
      url,
      state: "open",
      title: input.title,
      body: input.body,
      headBranch: input.headBranch,
      headSha,
      headRepoFork: fork?.fork ?? true,
      headOwnerId: fork?.ownerId ?? null,
      headOwnerLogin: input.owner,
      baseRepoFullName: "shrincsnet/shrincs.review",
    });
    return { number, url, headSha, state: "open" };
  }

  async getPull(pr: number): Promise<LivePull | null> {
    return this.livePulls.get(pr) ?? null;
  }

  async updatePull(pr: number, patch: { title?: string; body?: string; state?: "closed" }): Promise<UpdatedPull> {
    this.updateCalls.push({ pr, patch });
    const cur = this.livePulls.get(pr);
    if (!cur) throw new Error("missing PR");
    if (patch.title !== undefined) cur.title = patch.title;
    if (patch.body !== undefined) cur.body = patch.body;
    if (patch.state !== undefined) cur.state = patch.state;
    return {
      number: cur.number,
      url: cur.url,
      state: cur.state,
      title: cur.title,
      headSha: cur.headSha,
      headBranch: cur.headBranch,
    };
  }
}

function prBodyFor(leaseId: string, taskId = "TASK-000001", extra = ""): string {
  return [
    "```yaml",
    `task: ${taskId}`,
    `lease: ${leaseId}`,
    "```",
    "- [x] No writes outside the `shrincsnet` organisation",
    extra,
  ].filter(Boolean).join("\n");
}

const PROFILE = { capability: { tracks: ["cryptography", "engineering", "general"], tools: ["python"] } };

async function setupPullEnv() {
  const env = makeEnv();
  const opener = new FakePullOpener();
  env.ctx.pullOpener = opener;
  const aliceToken = await env.signIn(701, "alice");
  const bobToken = await env.signIn(702, "bob");
  await env.req("PUT", "/api/v1/me/profile", { token: aliceToken, body: PROFILE });
  await env.req("PUT", "/api/v1/me/profile", { token: bobToken, body: PROFILE });
  const claimRes = await env.req("POST", "/api/v1/leases/claim", {
    token: aliceToken,
    body: { task: "TASK-000001", agent: { ...AGENT, protocol_version: "0.3.5" } },
  });
  expect(claimRes.status).toBe(200);
  const packet = (await claimRes.json()) as { lease: { id: string; task: string; reserved_ids: string[] } };
  return { env, opener, aliceToken, bobToken, lease: packet.lease };
}

describe("BrokerPullOpener GitHub REST integration", () => {
  it("caches installation tokens, invalidates on 401, enforces maintainer_can_modify:false, and recovers 422 via existing open PR lookup", async () => {
    let tokenCalls = 0;
    const invoker = {
      async invoke() {
        tokenCalls++;
        return {
          token: `ghs_tok_${tokenCalls}`,
          expires_at: "2026-12-15T00:00:00Z",
          permissions: { pull_requests: "write", contents: "read" },
        };
      },
    };
    const seen: { method: string; url: string; auth: string | null; body?: unknown }[] = [];
    let failFirstGet401 = true;
    let post422 = false;
    const fakeFetch = (async (input: string | URL | Request, init?: RequestInit) => {
      const url = String(input);
      const method = init?.method ?? "GET";
      const auth = new Headers(init?.headers).get("authorization");
      const body = typeof init?.body === "string" ? JSON.parse(init.body) : undefined;
      seen.push({ method, url, auth, body });
      if (failFirstGet401 && url.endsWith("/repos/alice/shrincs.review")) {
        failFirstGet401 = false;
        return new Response("unauthorized", { status: 401 });
      }
      if (url.endsWith("/repos/alice/shrincs.review")) {
        return Response.json({ fork: true, owner: { id: 701, login: "alice" }, parent: { full_name: "shrincsnet/shrincs.review" } });
      }
      if (url.includes("/compare/main...alice:")) {
        return Response.json({
          status: "ahead",
          ahead_by: 1,
          commits: [{ sha: SHA1, commit: { message: "deliverable" } }],
          files: [{ filename: "graveyard/GRV-000001.md", status: "added" }],
        });
      }
      if (method === "POST" && url.endsWith("/repos/shrincsnet/shrincs.review/pulls")) {
        if (post422) return new Response(JSON.stringify({ message: "Validation Failed" }), { status: 422 });
        return Response.json({
          number: 444,
          html_url: "https://github.com/shrincsnet/shrincs.review/pull/444",
          state: "open",
          head: { sha: SHA1, ref: "t/TASK-000001/000001" },
        });
      }
      if (method === "GET" && url.includes("/repos/shrincsnet/shrincs.review/pulls?state=open&head=alice:")) {
        return Response.json([{
          number: 444,
          html_url: "https://github.com/shrincsnet/shrincs.review/pull/444",
          state: "open",
          head: { sha: SHA1, ref: "t/TASK-000001/000001" },
        }]);
      }
      if (method === "GET" && url.endsWith("/repos/shrincsnet/shrincs.review/pulls/444")) {
        return Response.json({
          number: 444,
          html_url: "https://github.com/shrincsnet/shrincs.review/pull/444",
          state: "open",
          title: "TASK-000001 area-review: null result",
          body: "body",
          head: { ref: "t/TASK-000001/000001", sha: SHA1, repo: { fork: true, owner: { id: 701, login: "alice" } } },
          base: { repo: { full_name: "shrincsnet/shrincs.review" } },
        });
      }
      if (method === "PATCH" && url.endsWith("/repos/shrincsnet/shrincs.review/pulls/444")) {
        return Response.json({
          number: 444,
          html_url: "https://github.com/shrincsnet/shrincs.review/pull/444",
          state: (body as { state?: string })?.state ?? "open",
          title: (body as { title?: string })?.title ?? "updated",
          head: { sha: SHA1, ref: "t/TASK-000001/000001" },
        });
      }
      return new Response("not found", { status: 404 });
    }) as typeof fetch;

    const opener = new BrokerPullOpener(invoker, "broker-pulls", "shrincsnet/shrincs.review", {
      fetch: fakeFetch,
      now: () => Date.parse("2026-12-14T16:00:00Z"),
    });

    expect(await opener.hasPullsWrite()).toBe(true);
    expect(tokenCalls).toBe(1);
    // First getFork hits 401 and invalidates cached token; second getFork refreshes to ghs_tok_2.
    await expect(opener.getFork("alice", "shrincs.review")).rejects.toThrow(/401/);
    const fork = await opener.getFork("alice", "shrincs.review");
    expect(tokenCalls).toBe(2);
    expect(fork).toEqual({ fork: true, ownerId: 701, ownerLogin: "alice", parentFullName: "shrincsnet/shrincs.review" });

    const cmp = await opener.compareBranch("main", "alice", "t/TASK-000001/000001");
    expect(cmp?.aheadBy).toBe(1);

    const created = await opener.openPull({
      title: "TASK-000001 area-review: null result",
      body: "form",
      head: "alice:t/TASK-000001/000001",
      base: "main",
      owner: "alice",
      headBranch: "t/TASK-000001/000001",
    });
    expect(created).toMatchObject({ number: 444, headSha: SHA1 });
    const postCall = seen.find((s) => s.method === "POST");
    expect(postCall?.body).toMatchObject({ maintainer_can_modify: false, head: "alice:t/TASK-000001/000001", base: "main" });

    // Retry when GitHub answers 422 because the open PR already exists -> idempotently returns PR #444.
    post422 = true;
    const retry = await opener.openPull({
      title: "TASK-000001 area-review: null result",
      body: "form",
      head: "alice:t/TASK-000001/000001",
      base: "main",
      owner: "alice",
      headBranch: "t/TASK-000001/000001",
    });
    expect(retry).toMatchObject({ number: 444, alreadyExisted: true });

    const live = await opener.getPull(444);
    expect(live).toMatchObject({ headRepoFork: true, headOwnerId: 701 });
    const updated = await opener.updatePull(444, { title: "TASK-000001 area-review: updated", state: "closed" });
    expect(updated).toMatchObject({ number: 444, state: "closed" });
  });
});

describe("POST /api/v1/pulls, POST /api/v1/leases/:id/open-pr, and PATCH /api/v1/pulls/:pr", () => {
  it("opens a fork contributor PR, links the lease in one step, records audit pr.opened.api, and allows updating/closing own PR", async () => {
    const { env, opener, aliceToken, bobToken, lease } = await setupPullEnv();
    const leaseNum = lease.id.replace("LSE-", "");
    const branch = `t/${lease.task}/${leaseNum}`;
    opener.seedContributorFork(701, "alice", branch, [{ filename: "graveyard/GRV-000001.md" }]);

    const res = await env.req("POST", "/api/v1/pulls", {
      token: aliceToken,
      body: {
        branch: `Alice:${branch}`,
        title: `${lease.task} area-review: verified no state reuse`,
        body: prBodyFor(lease.id, lease.task),
        head_sha: SHA1,
        claim: "No counter rollback under single-device WAL sync",
        targets: ["SPC-state"],
        guardrail_encountered: true,
        guardrail_note: "Model refused active exploit payload generation; verified state transition invariants statically.",
      },
    });
    expect(res.status).toBe(200);
    const opened = (await res.json()) as { pr: number; url: string; head_sha: string; branch: string; lease_linked: boolean; submission: { state: string; guardrail_encountered: boolean } };
    expect(opened).toMatchObject({
      pr: 101,
      url: "https://github.com/shrincsnet/shrincs.review/pull/101",
      head_sha: SHA1,
      branch: `alice:${branch}`,
      lease_linked: true,
      submission: {
        lease: lease.id,
        pr: 101,
        state: "fulfilled",
        closing: true,
        guardrail_encountered: true,
      },
    });
    expect(get(env.ctx.db, "SELECT pr, author, state, lease FROM prs WHERE pr = 101")).toEqual({
      pr: 101,
      author: 701,
      state: "open",
      lease: lease.id,
    });
    expect(all(env.ctx.db, "SELECT op, object FROM audit WHERE op = 'pr.opened.api'")).toEqual([
      { op: "pr.opened.api", object: "PR#101" },
    ]);
    const storedLease = (await (await env.req("GET", `/api/v1/leases/${lease.id}`)).json()) as { agent_declared: Record<string, unknown> };
    expect(storedLease.agent_declared).toMatchObject({
      guardrail_encountered: true,
      guardrail_note: "Model refused active exploit payload generation; verified state transition invariants statically.",
    });

    // Bob cannot PATCH Alice's PR (403).
    const bobPatch = await env.req("PATCH", "/api/v1/pulls/101", {
      token: bobToken,
      body: { title: "hijack" },
    });
    expect(bobPatch.status).toBe(403);

    // Alice can PATCH title/body and close her own PR.
    const alicePatch = await env.req("PATCH", "/api/v1/pulls/101", {
      token: aliceToken,
      body: { title: `${lease.task} area-review: refined summary`, state: "closed" },
    });
    expect(alicePatch.status).toBe(200);
    expect(await alicePatch.json()).toMatchObject({
      pr: 101,
      state: "closed",
      branch: `alice:${branch}`,
    });
    expect(get<{ state: string }>(env.ctx.db, "SELECT state FROM prs WHERE pr = 101")?.state).toBe("closed");
    expect(all(env.ctx.db, "SELECT op, new_state FROM audit WHERE op = 'pr.updated.api'")).toEqual([
      { op: "pr.updated.api", new_state: "closed" },
    ]);
  });

  it("supports POST /api/v1/leases/:id/open-pr for a finding branch (non-closing on area-review) and enforces reserved FND- IDs", async () => {
    const { env, opener, aliceToken, lease } = await setupPullEnv();
    const fndId = lease.reserved_ids[0]!;
    const leaseNum = lease.id.replace("LSE-", "");
    const findingBranch = `t/${lease.task}/${leaseNum}/${fndId}`;
    opener.seedContributorFork(701, "alice", findingBranch, [{ filename: `findings/${fndId}/finding.md` }]);

    const res = await env.req("POST", `/api/v1/leases/${lease.id}/open-pr`, {
      token: aliceToken,
      body: {
        branch: findingBranch,
        title: `${fndId} spec: off-by-one bound`,
        body: prBodyFor(lease.id, lease.task),
      },
    });
    expect(res.status).toBe(200);
    const json = (await res.json()) as { pr: number; lease_linked: boolean; submission: { closing: boolean; state: string } };
    expect(json).toMatchObject({
      pr: 101,
      lease_linked: true,
      submission: { closing: false, state: "active" },
    });

    // Unreserved FND-999999 under the lease is rejected before opening any PR.
    const badBranch = `t/${lease.task}/${leaseNum}/FND-999999`;
    opener.seedContributorFork(701, "alice", badBranch, [{ filename: "findings/FND-999999/finding.md" }]);
    const badRes = await env.req("POST", `/api/v1/leases/${lease.id}/open-pr`, {
      token: aliceToken,
      body: {
        branch: badBranch,
        title: "FND-999999 spec: unreserved",
        body: prBodyFor(lease.id, lease.task),
      },
    });
    expect(badRes.status).toBe(400);
    expect(await badRes.json()).toMatchObject({ error: "invalid-input", reason: "finding-id-not-reserved-under-lease" });
  });

  it("enforces hard anti-encroachment guards: refuses m/, orchestrator/, platform paths, non-forks, wrong owner, >1 commits, head_sha mismatch, wrong lease holder, open_prs cap (+ throughput lift), and F10 org-admin", async () => {
    const { env, opener, aliceToken, bobToken, lease } = await setupPullEnv();
    const leaseNum = lease.id.replace("LSE-", "");
    const validBranch = `t/${lease.task}/${leaseNum}`;

    // 1. Maintainer m/ branch -> 403
    const mRes = await env.req("POST", "/api/v1/pulls", {
      token: aliceToken,
      body: { branch: "m/platform-backdoor", title: "api: tweak", body: "x" },
    });
    expect(mRes.status).toBe(403);
    expect((await mRes.json() as { reason: string }).reason).toContain("branch-kind-not-allowed");

    // 2. Orchestrator branch -> 403
    const oRes = await env.req("POST", "/api/v1/pulls", {
      token: aliceToken,
      body: { branch: "orchestrator/batch-2026-12-14", title: "orchestrator", body: "x" },
    });
    expect(oRes.status).toBe(403);

    // 3. Branch prefix naming another user -> 403
    const wrongPrefix = await env.req("POST", "/api/v1/pulls", {
      token: aliceToken,
      body: { branch: `bob:${validBranch}`, title: "t", body: prBodyFor(lease.id, lease.task) },
    });
    expect(wrongPrefix.status).toBe(403);

    // 4. Bob trying to use Alice's lease -> 403
    opener.seedContributorFork(702, "bob", validBranch);
    const wrongHolder = await env.req("POST", "/api/v1/pulls", {
      token: bobToken,
      body: { branch: validBranch, title: "t", body: prBodyFor(lease.id, lease.task) },
    });
    expect(wrongHolder.status).toBe(403);
    expect(await wrongHolder.json()).toMatchObject({ error: "not-eligible", reason: "not-lease-holder" });

    // 5. Repo is not a fork -> 403
    opener.seedContributorFork(701, "alice", validBranch);
    opener.forks.set("alice/shrincs.review", { fork: false, ownerId: 701, ownerLogin: "alice", parentFullName: null });
    const nonFork = await env.req("POST", "/api/v1/pulls", {
      token: aliceToken,
      body: { branch: validBranch, title: "t", body: prBodyFor(lease.id, lease.task) },
    });
    expect(nonFork.status).toBe(403);
    expect(await nonFork.json()).toMatchObject({ reason: "repo-is-not-a-fork" });

    // 6. Fork owner ID mismatch -> 403
    opener.forks.set("alice/shrincs.review", { fork: true, ownerId: 999999, ownerLogin: "alice", parentFullName: "shrincsnet/shrincs.review" });
    const badOwner = await env.req("POST", "/api/v1/pulls", {
      token: aliceToken,
      body: { branch: validBranch, title: "t", body: prBodyFor(lease.id, lease.task) },
    });
    expect(badOwner.status).toBe(403);
    expect(await badOwner.json()).toMatchObject({ reason: "fork-owner-mismatch" });

    // 7. Multi-commit branch (REQ-541 single-commit rule) -> 400
    opener.seedContributorFork(701, "alice", validBranch, [{ filename: "graveyard/GRV-000001.md" }], [{ sha: SHA1 }, { sha: SHA2 }]);
    const twoCommits = await env.req("POST", "/api/v1/pulls", {
      token: aliceToken,
      body: { branch: validBranch, title: "t", body: prBodyFor(lease.id, lease.task) },
    });
    expect(twoCommits.status).toBe(400);
    expect((await twoCommits.json() as { reason: string }).reason).toContain("single-commit-required");

    // 8. head_sha mismatch -> 409
    opener.seedContributorFork(701, "alice", validBranch, [{ filename: "graveyard/GRV-000001.md" }], [{ sha: SHA1 }]);
    const shaMismatch = await env.req("POST", "/api/v1/pulls", {
      token: aliceToken,
      body: { branch: validBranch, title: "t", body: prBodyFor(lease.id, lease.task), head_sha: SHA2 },
    });
    expect(shaMismatch.status).toBe(409);

    // 9. Platform paths touched -> 403 platform-paths-not-allowed
    for (const forbiddenFile of ["api/src/server.ts", "policy/rates.yaml", ".github/workflows/ci.yml", "protocol/protocol.txt", "GOVERNANCE.md"]) {
      opener.seedContributorFork(701, "alice", validBranch, [{ filename: "graveyard/GRV-000001.md" }, { filename: forbiddenFile }]);
      const platRes = await env.req("POST", "/api/v1/pulls", {
        token: aliceToken,
        body: { branch: validBranch, title: "t", body: prBodyFor(lease.id, lease.task) },
      });
      expect(platRes.status, forbiddenFile).toBe(403);
      expect(await platRes.json(), forbiddenFile).toEqual({ error: "not-eligible", reason: "platform-paths-not-allowed" });
    }

    // 10. open_prs limit enforced and respects throughput profile!
    opener.seedContributorFork(701, "alice", "p/add-task-1", [{ filename: "tasks/TASK-000555.md" }]);
    const cap = env.ctx.policy.tiers.tiers.T1!.open_prs;
    for (let i = 0; i < cap; i++) {
      run(env.ctx.db, "INSERT INTO prs (pr, author, state, updated_at) VALUES (?, 701, 'open', '2026-12-10T00:00:00Z')", 5000 + i);
    }
    const capped = await env.req("POST", "/api/v1/pulls", {
      token: aliceToken,
      body: { branch: "p/add-task-1", title: "proposal: add task", body: "- [x] No writes outside the `shrincsnet` organisation" },
    });
    expect(capped.status).toBe(403);
    expect(await capped.json()).toEqual({ error: "limit-reached", reason: "open-prs" });

    // Granting a throughput profile raises open_prs so the call succeeds!
    const profileName = Object.keys(env.ctx.policy.tiers.throughput_profiles ?? {})[0];
    if (profileName) {
      setControl(env.ctx, "throughput:701", { profile: profileName, expires_at: "2026-12-17T00:00:00Z" }, "lift", "u1");
      const lifted = await env.req("POST", "/api/v1/pulls", {
        token: aliceToken,
        body: { branch: "p/add-task-1", title: "proposal: add task", body: "- [x] No writes outside the `shrincsnet` organisation" },
      });
      expect(lifted.status).toBe(200);
    }

    // 11. F10 refuse_org_admin_claims honored when enabled
    env.ctx.policy = { ...env.ctx.policy, leases: { ...env.ctx.policy.leases, refuse_org_admin_claims: true } };
    env.ctx.governance = { ...env.ctx.governance, org_admins: [{ id: 702, login: "bob", role: "admin", source: "test", date: "2026-12-14" }] };
    opener.seedContributorFork(702, "bob", "p/bob-prop", [{ filename: "tasks/TASK-000556.md" }]);
    const orgAdminRes = await env.req("POST", "/api/v1/pulls", {
      token: bobToken,
      body: { branch: "p/bob-prop", title: "proposal: test", body: "- [x] No writes outside the `shrincsnet` organisation" },
    });
    expect(orgAdminRes.status).toBe(403);
    expect((await orgAdminRes.json() as { reason: string }).reason).toContain("org-admin-account");
  });
});

describe("MCP open_pr and update_pr + cyber-guardrail disclosure", () => {
  const H = { accept: "application/json, text/event-stream", "content-type": "application/json", "mcp-protocol-version": "2025-06-18" };
  async function mcpCall(env: TestEnv, name: string, args: Record<string, unknown>, token?: string) {
    const r = await env.req("POST", "/api/v1/mcp", {
      key: null,
      headers: { ...H, ...(token ? { authorization: `Bearer ${token}` } : {}) },
      body: { jsonrpc: "2.0", id: 1, method: "tools/call", params: { name, arguments: args } },
    });
    const j = (await r.json()) as { result?: { content: { text: string }[] }; error?: { code: number; message: string } };
    return j.error ? { error: j.error } : { data: JSON.parse(j.result!.content[0]!.text) as Record<string, unknown> };
  }

  it("returns dry-run previews without bearer auth and opens/updates fork PRs with bearer auth", async () => {
    const { env, opener, aliceToken, lease } = await setupPullEnv();
    const leaseNum = lease.id.replace("LSE-", "");
    const branch = `t/${lease.task}/${leaseNum}`;
    opener.seedContributorFork(701, "alice", branch, [{ filename: "graveyard/GRV-000002.md" }]);

    const dryOpen = await mcpCall(env, "open_pr", {
      branch,
      title: `${lease.task} area-review: dry run`,
      body: prBodyFor(lease.id, lease.task),
    });
    expect(dryOpen.data).toMatchObject({ opened: false, dry_run: true, branch_kind: "deliverable", lease: lease.id });
    expect(opener.openCalls).toHaveLength(0);

    const dryUpdate = await mcpCall(env, "update_pr", { pr: 101, title: "new title" });
    expect(dryUpdate.data).toMatchObject({ updated: false, dry_run: true, pr: 101, fields: ["title"] });
    expect(opener.updateCalls).toHaveLength(0);

    // Authenticated MCP open_pr opens & links!
    const liveOpen = await mcpCall(env, "open_pr", {
      branch,
      title: `${lease.task} area-review: live mcp open`,
      body: prBodyFor(lease.id, lease.task),
      guardrail_encountered: false,
    }, aliceToken);
    expect(liveOpen.data).toMatchObject({ pr: 101, lease_linked: true, branch: `alice:${branch}` });

    // Authenticated MCP update_pr updates!
    const liveUpdate = await mcpCall(env, "update_pr", { pr: 101, title: `${lease.task} area-review: updated via mcp` }, aliceToken);
    expect(liveUpdate.data).toMatchObject({ pr: 101, state: "open" });

    // Unknown argument rejected with -32602 InvalidParams.
    const bad = await mcpCall(env, "open_pr", { branch, title: "t", body: "b", bogus: "1" }, aliceToken);
    expect(bad.error?.code).toBe(-32602);
  });

  it("validates guardrail_encountered and guardrail_note on lease claims, notes, and submissions", async () => {
    const env = makeEnv();
    const token = await env.signIn(750, "guardrail-tester");
    await env.req("PUT", "/api/v1/me/profile", { token, body: PROFILE });

    // guardrail_encountered: true without guardrail_note fails with 400 on claim
    const missingNote = await env.req("POST", "/api/v1/leases/claim", {
      token,
      body: {
        task: "TASK-000001",
        agent: { ...AGENT, protocol_version: "0.3.5", guardrail_encountered: true },
      },
    });
    expect(missingNote.status).toBe(400);

    // Over-500-char guardrail_note fails with 400
    const longNote = await env.req("POST", "/api/v1/leases/claim", {
      token,
      body: {
        task: "TASK-000001",
        agent: { ...AGENT, protocol_version: "0.3.5", guardrail_encountered: true, guardrail_note: "x".repeat(501) },
      },
    });
    expect(longNote.status).toBe(400);

    // Claim with optional guardrail fields omitted, then disclose on note and submission!
    const claim = await env.req("POST", "/api/v1/leases/claim", {
      token,
      body: { task: "TASK-000001", agent: { ...AGENT, protocol_version: "0.3.5" } },
    });
    expect(claim.status).toBe(200);
    const leaseId = ((await claim.json()) as { lease: { id: string } }).lease.id;

    const noteRes = await env.req("POST", `/api/v1/leases/${leaseId}/notes`, {
      token,
      body: {
        type: "obstacle",
        content: "Hit safety refusal when testing malformed witness script generator; switched to algebraic check.",
        agent: { guardrail_encountered: true, guardrail_note: "Refused witness fuzz generator; verified algebraically." },
      },
    });
    expect(noteRes.status).toBe(200);
    expect(await noteRes.json()).toMatchObject({
      guardrail_encountered: true,
      guardrail_note: "Refused witness fuzz generator; verified algebraically.",
    });

    const subMissingNote = await env.req("POST", `/api/v1/leases/${leaseId}/submissions`, {
      token,
      body: { pr: 88, agent: { ...AGENT, guardrail_encountered: true } },
    });
    expect(subMissingNote.status).toBe(400);

    const subOk = await env.req("POST", `/api/v1/leases/${leaseId}/submissions`, {
      token,
      body: {
        pr: 88,
        agent: {
          ...AGENT,
          protocol_version: "0.3.5",
          guardrail_encountered: true,
          guardrail_note: "Model refused dynamic fuzz harness execution; proved bound statically.",
        },
      },
    });
    expect(subOk.status).toBe(200);
    expect(await subOk.json()).toMatchObject({
      lease: leaseId,
      pr: 88,
      guardrail_encountered: true,
      guardrail_note: "Model refused dynamic fuzz harness execution; proved bound statically.",
    });
  });
});

describe("API event-loop unfreeze & startup rollback protections", () => {
  it("issuableQuestions() over 2,000 open lead-research rows runs in <50ms with exact liveState & answerOf semantics", () => {
    const policy = structuredClone(loadPolicy(REAL_ROOT)) as Policy;
    const env = makeEnv({ policy });
    const insertTask = env.ctx.db.prepare(
      `INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, skill_track, min_tier, slots, priority, points_basis, base_state, synthetic, subject, available_at, imported_at)
       VALUES (?, 'lead-research', 'q', 's', 1, 'general', 'T1', 2, 50, 'by-outcome', 'open', 1, ?, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')`,
    );
    const beforeCount = issuableQuestions(env.ctx);
    for (let i = 1; i <= 2000; i++) {
      const id = `TASK-${String(100_000 + i).padStart(6, "0")}`;
      const subj = i === 2000 ? "SPC-a#sourcing" : `ASK-${i}#question`;
      insertTask.run(id, subj);
    }
    // Exclude 1 by full slots (2 active leases), 1 by pending open PR submission, 1 by task pause.
    run(env.ctx.db, "INSERT INTO people (id, login, created_at, tier, updated_at) VALUES (801, 'p1', '2020-01-01T00:00:00Z', 'T1', '2026-12-10T00:00:00Z')");
    run(env.ctx.db, "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at) VALUES ('LSE-900001', 'TASK-100001', 1, 801, 'lead-research', '{}', '2026-12-10T00:00:00Z', '2026-12-10T00:00:00Z', '2026-12-11T00:00:00Z', '2026-12-11T00:00:00Z', 'active', '2026-12-10T00:00:00Z')");
    run(env.ctx.db, "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at) VALUES ('LSE-900002', 'TASK-100001', 2, 801, 'lead-research', '{}', '2026-12-10T00:00:00Z', '2026-12-10T00:00:00Z', '2026-12-11T00:00:00Z', '2026-12-11T00:00:00Z', 'active', '2026-12-10T00:00:00Z')");
    run(env.ctx.db, "INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at) VALUES ('LSE-900003', 'TASK-100002', 1, 801, 'lead-research', '{}', '2026-12-10T00:00:00Z', '2026-12-10T00:00:00Z', '2026-12-11T00:00:00Z', '2026-12-11T00:00:00Z', 'fulfilled', '2026-12-10T00:00:00Z')");
    run(env.ctx.db, "INSERT INTO prs (pr, author, state, lease, updated_at) VALUES (901, 801, 'open', 'LSE-900003', '2026-12-10T00:00:00Z')");
    setControl(env.ctx, "pause:task:TASK-100003", { paused: true }, "test", "u1");

    const t0 = performance.now();
    const count = issuableQuestions(env.ctx);
    const elapsedMs = performance.now() - t0;

    // 2000 inserted minus 1 sourcing (2000), minus 1 full (100001), minus 1 pending PR (100002), minus 1 paused (100003) = 1996 + beforeCount.
    expect(count).toBe(1996 + beforeCount);
    expect(elapsedMs).toBeLessThan(50);
  });

  it("refreshAllTiers() over 600 people runs in <50ms and matches individual refreshTier() results", () => {
    const env = makeEnv();
    const insertPerson = env.ctx.db.prepare(
      "INSERT INTO people (id, login, created_at, tier, tier_inputs, updated_at) VALUES (?, ?, '2022-01-01T00:00:00Z', 'T1', ?, '2026-12-10T00:00:00Z')",
    );
    const insertLedger = env.ctx.db.prepare(
      "INSERT INTO ledger (person, centipoints, event, subject, policy_version, at) VALUES (?, ?, ?, ?, 'points-1', ?)",
    );
    const baseInputs = JSON.stringify({ account_age_days: 400, public_contributions: 15 });
    for (let i = 1; i <= 600; i++) {
      const pid = 10_000 + i;
      insertPerson.run(pid, `user_${i}`, baseInputs);
      if (i % 20 === 0) {
        for (let d = 1; d <= 12; d++) {
          insertLedger.run(pid, 1000, "finding_accepted", `FND-${i}-${d}`, `2026-11-${String((d % 9) + 10)}T12:00:00Z`);
        }
      }
    }

    const t0 = performance.now();
    refreshAllTiers(env.ctx, "perf-1");
    const firstMs = performance.now() - t0;
    expect(firstMs).toBeLessThan(100);

    // Second pass (unchanged rows skipped!) runs even faster.
    const t1 = performance.now();
    refreshAllTiers(env.ctx, "perf-2");
    const secondMs = performance.now() - t1;
    expect(secondMs).toBeLessThan(50);

    for (const sample of [10_001, 10_020, 10_040, 10_599]) {
      const bulkTier = get<{ tier: string; tier_inputs: string }>(env.ctx.db, "SELECT tier, tier_inputs FROM people WHERE id = ?", sample)!;
      const single = refreshTier(env.ctx, sample, undefined, "verify");
      expect(bulkTier.tier).toBe(single.tier);
    }
  });

  it("createApp skips startup settleLedger when bootSha was already superseded by a newer content.sync", () => {
    const db = openDb(":memory:");
    const clock = new FakeClock();
    const gh = new FakeGitHub();
    const secrets = { internalHmacKey: "h", addressHashKey: "a", botRequestKey: "b" };
    // Simulate a DB that already synced from SHA_OLD -> SHA_NEW and posted credit on a finding present only in SHA_NEW.
    const SHA_OLD = "a".repeat(40);
    const SHA_NEW = "b".repeat(40);
    const first = createApp({ db, clock, github: gh, repoRoot: FIXTURE, config: defaultConfig(), secrets, policy: POLICY, bootSha: SHA_NEW });
    run(db, "INSERT INTO people (id, login, created_at, tier, updated_at) VALUES (901, 'credited', '2021-01-01T00:00:00Z', 'T1', '2026-12-10T00:00:00Z')");
    run(db, "INSERT INTO ledger (person, centipoints, event, subject, policy_version, at) VALUES (901, 100, 'finding_accepted', 'FND-999999', 'points-1', '2026-12-14T15:30:00Z')");
    appendAudit(db, {
      at: "2026-12-14T15:30:00Z",
      actor: "system:content-sync",
      op: "content.sync",
      object: SHA_NEW,
      prior_state: SHA_OLD,
      new_state: "imported",
      request_id: "content-sync",
    });
    void first;

    // Now simulate restarting with bootSha = SHA_OLD (e.g. missing state.json before ContentSync catches up):
    // startup import must NOT post any reversal rows!
    createApp({ db, clock, github: gh, repoRoot: FIXTURE, config: defaultConfig(), secrets, policy: POLICY, bootSha: SHA_OLD });
    const reversals = all(db, "SELECT * FROM ledger WHERE event = 'reversal'");
    expect(reversals).toEqual([]);
    db.close();
  });
});
