// The site's MCP tool list (/llms-full.txt, site/src/lib/agent-context.ts) must name exactly the server's tools.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { QUESTION_TOOLS } from "../src/mcp/server.ts";
import { TOOLS } from "../src/mcp/tools.ts";
import { REAL_ROOT } from "./helpers.ts";

describe("site MCP context", () => {
  it("agent-context.ts lists the server's tools in order", () => {
    const src = readFileSync(join(REAL_ROOT, "site/src/lib/agent-context.ts"), "utf8");
    const block = src.slice(src.indexOf("export const MCP_TOOLS"), src.indexOf("];", src.indexOf("export const MCP_TOOLS")));
    const names = [...block.matchAll(/^\s*\["([a-z_]+)",/gm)].map((m) => m[1]);
    expect(names).toEqual(TOOLS.map((t) => t.name));
    const qStart = src.indexOf("export const MCP_QUESTION_TOOLS");
    const qNames = [...src.slice(qStart, src.indexOf("];", qStart)).matchAll(/^\s*\["([a-z_]+)",/gm)].map((m) => m[1]);
    expect(qNames).toEqual(QUESTION_TOOLS.map((t) => t.name));
  });
  it("AGENTS.md and README.md carry the one-line setup for both servers", () => {
    for (const f of ["AGENTS.md", "README.md"]) {
      const t = readFileSync(join(REAL_ROOT, f), "utf8");
      expect(t, f).toContain("claude mcp add --transport http shrincs-review https://shrincs.review/api/v1/mcp");
      expect(t, f).toContain("claude mcp add --transport http shrincsnet https://mcp.shrincsnet.com/mcp");
    }
  });
});
