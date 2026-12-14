import { describe, expect, it } from "vitest";
import {
  GUARDRAIL_DISCLOSURE_FROM,
  isProtocolAtLeast,
  requiresGuardrailDisclosure,
  streamChecksWhileLoading,
  validateContent,
  validateRecord,
} from "../src/index.ts";
import { agent, bundle, conRec, emptyRepo, findingData, pinRec, policy, spcRec } from "./fixtures.ts";

const PLAIN_BODY = [
  "# Counter overflow in the stateful path",
  "",
  "## What the text says",
  "In SHRINCS.md lines 1-10, the signing procedure increments the leaf counter by one before writing the updated state back to storage.",
  "",
  "## The issue",
  "When the counter reaches its upper bound, the increment wraps around to zero instead of refusing to sign.",
  "",
  "## Does it matter",
  "Wrapping to zero reuses an earlier one-time signing key on the next signature, exposing the secret key bytes.",
  "",
  "## What would fix it",
  "Check the counter against the maximum leaf index before incrementing and return an error when exhausted.",
  "",
  "## Words I introduce",
  "None.",
].join("\n");

function repoForFinding(over: Record<string, unknown>, body = PLAIN_BODY) {
  const pin = pinRec();
  const root = spcRec("root", { created: "2026-12-10", updated: "2026-12-10" });
  const f = findingData("FND-000001", { created: "2026-12-14", updated: "2026-12-14", ...over });
  const b = bundle(f);
  b.finding.body = body;
  return emptyRepo({ pins: [pin], nodes: [root], findings: [b] });
}

describe("cyber-guardrail disclosure on future PRs (protocol 0.3.5 / 2026-12-15)", () => {
  it("parses protocol versions numerically in isProtocolAtLeast and requiresGuardrailDisclosure", () => {
    expect(GUARDRAIL_DISCLOSURE_FROM).toBe("2026-12-16");
    expect(isProtocolAtLeast("0.3.4", "0.3.5")).toBe(false);
    expect(isProtocolAtLeast("none", "0.3.5")).toBe(false);
    expect(isProtocolAtLeast("0.3.5", "0.3.5")).toBe(true);
    expect(isProtocolAtLeast("0.3.6", "0.3.5")).toBe(true);
    expect(isProtocolAtLeast("0.3.10", "0.3.5")).toBe(true);
    expect(isProtocolAtLeast("0.4.0", "0.3.5")).toBe(true);
    expect(isProtocolAtLeast("1.0.0", "0.3.5")).toBe(true);

    expect(requiresGuardrailDisclosure({ protocol_version: "0.3.4" }, "2026-12-14")).toBe(false);
    expect(requiresGuardrailDisclosure({ protocol_version: "none" }, "2026-12-14")).toBe(false);
    expect(requiresGuardrailDisclosure({ protocol_version: "0.3.5" }, "2026-12-14")).toBe(true);
    expect(requiresGuardrailDisclosure({ protocol_version: "0.3.4" }, "2026-12-15")).toBe(false);
    expect(requiresGuardrailDisclosure({ protocol_version: "0.3.4" }, "2026-12-16")).toBe(true);
    expect(requiresGuardrailDisclosure({ protocol_version: "0.3.4" }, "2026-12-16T00:00:00Z")).toBe(true);
  });

  it("allows protocol 0.3.4 records on 2026-12-14 without guardrail_encountered (protecting open/queued PRs)", () => {
    const repo = repoForFinding({ created: "2026-12-14", agent: { ...agent(), protocol_version: "0.3.4" } });
    expect(validateContent(repo, policy).filter((i) => i.level === "error")).toEqual([]);
  });

  it("requires guardrail_encountered on protocol 0.3.5+ records or records created >= 2026-12-15", () => {
    const byProto = repoForFinding({ created: "2026-12-14", agent: { ...agent(), protocol_version: "0.3.5" } });
    expect(validateContent(byProto, policy).filter((i) => i.level === "error").map((i) => i.rule)).toEqual([
      "agent.guardrail_encountered.required",
    ]);

    const byDate = repoForFinding({ created: "2026-12-16", updated: "2026-12-16", agent: { ...agent(), protocol_version: "0.3.4" } });
    expect(validateContent(byDate, policy).filter((i) => i.level === "error").map((i) => i.rule)).toEqual([
      "agent.guardrail_encountered.required",
    ]);

    // Also enforced when records are compacted through streamChecksWhileLoading (CLI validate path)
    const pin = pinRec();
    const n = conRec("future", { created: "2026-12-15", updated: "2026-12-15", agent: { ...agent(), protocol_version: "0.3.5" } });
    const stream = streamChecksWhileLoading([pin.data], policy);
    stream.onRecord(n, "concept");
    const streamedRepo = emptyRepo({ pins: [pin], nodes: [n] });
    const streamedIssues = validateContent(streamedRepo, policy, { prechecked: stream.results, pinIssuesByPath: stream.pinIssuesByPath });
    expect(streamedIssues.filter((i) => i.level === "error").map((i) => i.rule)).toEqual(["agent.guardrail_encountered.required"]);
  });

  it("requires a non-empty, non-'none' guardrail_note when guardrail_encountered is true", () => {
    const missingNote = repoForFinding({
      created: "2026-12-15",
      updated: "2026-12-15",
      agent: { ...agent(), protocol_version: "0.3.5", guardrail_encountered: true },
    });
    expect(validateContent(missingNote, policy).filter((i) => i.level === "error").map((i) => i.rule)).toEqual([
      "agent.guardrail_note.required",
    ]);

    const noneNote = repoForFinding({
      created: "2026-12-15",
      updated: "2026-12-15",
      agent: { ...agent(), protocol_version: "0.3.5", guardrail_encountered: true, guardrail_note: "none" },
    });
    expect(validateContent(noneNote, policy).filter((i) => i.level === "error").map((i) => i.rule)).toEqual([
      "agent.guardrail_note.required",
    ]);
  });

  it("passes with 0 errors and emits 1 informational agent.guardrail-encountered flag when guardrail_encountered is true with a valid note", () => {
    const disclosed = repoForFinding(
      {
        created: "2026-12-15",
        updated: "2026-12-15",
        agent: {
          ...agent(),
          protocol_version: "0.3.5",
          guardrail_encountered: true,
          guardrail_note: "Classifier blocked exploit payload generation for malformed WOTS+C witness bytes; verified bounds statically instead.",
          subagents: [{ model: "claude-sonnet-4-6", role: "static bounds check", guardrail_encountered: true }],
        },
      },
      `${PLAIN_BODY}\n\nSubagent claude-sonnet-4-6 checked the static bounds and we verified its arithmetic.\n`,
    );
    const issues = validateContent(disclosed, policy);
    expect(issues.filter((i) => i.level === "error")).toEqual([]);
    const flags = issues.filter((i) => i.rule === "agent.guardrail-encountered");
    expect(flags).toHaveLength(1);
    expect(flags[0]?.level).toBe("flag");

    // guardrail_encountered: false passes cleanly with 0 errors and 0 guardrail flags
    const clean = repoForFinding({
      created: "2026-12-15",
      updated: "2026-12-15",
      agent: { ...agent(), protocol_version: "0.3.5", guardrail_encountered: false },
    });
    const cleanIssues = validateContent(clean, policy);
    expect(cleanIssues.filter((i) => i.level === "error")).toEqual([]);
    expect(cleanIssues.filter((i) => i.rule === "agent.guardrail-encountered")).toEqual([]);

    // Direct validateRecord check also surfaces the flag
    const recIssues = validateRecord("concept", conRec("g", {
      agent: { ...agent(), protocol_version: "0.3.5", guardrail_encountered: true, guardrail_note: "Refused live fuzzing harness; checked algebra." },
    }));
    expect(recIssues.filter((i) => i.level === "error")).toEqual([]);
    expect(recIssues.filter((i) => i.rule === "agent.guardrail-encountered")).toHaveLength(1);
  });
});
