import { describe, expect, it } from "vitest";
import { isEnvelope } from "@shrincs/checker";
import { all } from "../src/db.ts";
import { settleLedger } from "../src/settle.ts";
import { callTool } from "../src/mcp/tools.ts";
import { FIXTURE, REAL_ROOT, makeEnv } from "./helpers.ts";

const AGENT = { tool: "claude-code", model: "claude-opus-5-5", autonomy: "supervised", operator_reviewed: true, protocol_version: "0.3.4" };

describe("Knowledge Web in lease work packets, MCP, and ledger settlement", () => {
  it("attaches enveloped knowledge_context and tailored MCP calls when an agent claims a lease", async () => {
    const env = makeEnv({ root: FIXTURE });
    const token = await env.signIn(7001, "alice");
    await env.req("PUT", "/api/v1/me/profile", { token, body: { skill_tracks: ["general", "cryptography", "engineering"] } });
    const res = await env.req("POST", "/api/v1/leases/claim", { token, body: { agent: AGENT, task: "TASK-000001" } });
    expect(res.status).toBe(200);
    const pkt = (await res.json()) as {
      knowledge_context: {
        stratum: string;
        atlas_url: string;
        guidance: string;
        topics: { id: string; title: unknown }[];
        recommended_mcp_calls: { tool: string }[];
      };
    };
    expect(pkt.knowledge_context).toBeDefined();
    expect(pkt.knowledge_context.stratum).toBe("core-protocol");
    expect(pkt.knowledge_context.guidance).toMatch(/Consult the Knowledge Web before and during your analysis/);
    expect(pkt.knowledge_context.atlas_url).toContain("/atlas/core-protocol/");
    expect(pkt.knowledge_context.topics.length).toBeGreaterThan(0);
    expect(isEnvelope(pkt.knowledge_context.topics[0]?.title)).toBe(true);
    expect(pkt.knowledge_context.recommended_mcp_calls.map((c) => c.tool)).toContain("topic_synthesis");
    expect(pkt.knowledge_context.recommended_mcp_calls.map((c) => c.tool)).toContain("lineage_tree");
  });

  it("serves segregated 4-stratum atlas_map, topic_synthesis, and lineage_tree on the real repo", () => {
    const env = makeEnv({ root: REAL_ROOT });
    const map = JSON.parse(callTool(env.ctx, "atlas_map", {})) as {
      baseline: string;
      strata: { id: string; counts: { findings: number; graveyard_active_holds: number }; top_topics: { id: string; title: unknown }[] }[];
    };
    expect(map.baseline).toBe("R1");
    expect(map.strata.map((s) => s.id)).toEqual(["core-protocol", "consensus", "implementations-wallets", "accessory-apps"]);
    for (const s of map.strata) {
      expect(s.counts.findings).toBeGreaterThan(0);
      expect(s.counts.graveyard_active_holds).toBeGreaterThan(0);
      expect(isEnvelope(s.top_topics[0]?.title)).toBe(true);
    }

    const topic = JSON.parse(callTool(env.ctx, "topic_synthesis", { target: "COD-net-node-p2mr-witness" })) as {
      stratum: string;
      what_breaks: { total: number };
      what_holds: { total: number };
    };
    expect(topic.stratum).toBe("consensus");
    expect(topic.what_breaks.total).toBeGreaterThan(0);
    expect(topic.what_holds.total).toBeGreaterThan(0);

    const tree = JSON.parse(callTool(env.ctx, "lineage_tree", { id: "FND-000004", depth: 2 })) as {
      id: string;
      stratum: string;
      ancestors: { id: string }[];
    };
    expect(tree.id).toBe("FND-000004");
    expect(tree.stratum).toBe("core-protocol");
    expect(tree.ancestors.some((a) => a.id === "TASK-000007")).toBe(true);
  });

  it("preserves graveyard null-result points in settleLedger when promoted_to_finding is set (full guardrail amnesty)", () => {
    const env = makeEnv({ root: FIXTURE });
    const repo1 = structuredClone(env.ctx.repo!);
    repo1.graveyard.push({
      path: "graveyard/GRV-000901.md",
      data: {
        id: "GRV-000901",
        type: "graveyard",
        title: "Null check on state counter",
        summary: "Counter held.",
        authors: [8801],
        agent: AGENT as never,
        created: "2026-12-12",
        updated: "2026-12-12",
        license: "MIT",
        kind: "null-result",
        subject: "SPC-state",
        reason_code: "claim-survived",
        what_was_tried: "Checked state rollback.",
        where_it_broke: "Held.",
      },
      body: "Null result.",
    });
    settleLedger(env.ctx, repo1, "req-1");
    const rowsBefore = all<{ person: number; centipoints: number; event: string; subject: string }>(
      env.ctx.db,
      "SELECT person, centipoints, event, subject FROM ledger WHERE subject = 'GRV-000901'",
    );
    expect(rowsBefore).toEqual([{ person: 8801, centipoints: 100, event: "null-result-accepted", subject: "GRV-000901" }]);

    // Upgrade GRV-000901 -> FND-000001 on separate model track: zero reversals posted!
    const repo2 = structuredClone(repo1);
    repo2.graveyard.find((g) => g.data.id === "GRV-000901")!.data.promoted_to_finding = "FND-000001";
    const deltaCount = settleLedger(env.ctx, repo2, "req-2");
    expect(deltaCount).toBe(0);
    const rowsAfter = all<{ person: number; centipoints: number; event: string; subject: string }>(
      env.ctx.db,
      "SELECT person, centipoints, event, subject FROM ledger WHERE subject = 'GRV-000901'",
    );
    expect(rowsAfter).toEqual(rowsBefore);
  });
});
