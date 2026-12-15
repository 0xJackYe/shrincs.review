// The auto-reviewer's prices are upper bounds: equal to policy/orchestrator.yaml and at or above the list price.
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { parse } from "yaml";
import { DEFAULT_PANEL, LIST_PRICES, LIST_PRICE_OPUS_5_5, PRICES } from "../auto-reviewer/main.ts";
import { ORCHESTRATOR_POLICY } from "../orchestrator/policy.ts";

const policy = parse(readFileSync(new URL("../../../policy/orchestrator.yaml", import.meta.url), "utf8")) as { prices_usd_per_mtok: Record<string, Record<string, number>> };

describe("auto-reviewer prices (ADR 0035)", () => {
  it("match policy/orchestrator.yaml and orchestrator/policy.ts, and cover every default panel member", () => {
    for (const m of DEFAULT_PANEL) expect(PRICES[`bedrock:${m}`], m).toBeDefined();
    for (const [k, v] of Object.entries(PRICES)) {
      expect(policy.prices_usd_per_mtok[k], k).toEqual(v);
      expect(ORCHESTRATOR_POLICY.prices_usd_per_mtok[k], k).toEqual(v);
    }
  });
  it("are at or above list prices for Opus 5.5 and every panel model", () => {
    const opus = PRICES["bedrock:us.anthropic.claude-opus-5-5"]!;
    expect(opus.input).toBeGreaterThanOrEqual(LIST_PRICE_OPUS_5_5.input);
    expect(opus.output).toBeGreaterThanOrEqual(LIST_PRICE_OPUS_5_5.output);
    expect(opus.cache_read).toBeGreaterThanOrEqual(LIST_PRICE_OPUS_5_5.cache_read);
    expect(opus.cache_write).toBeGreaterThanOrEqual(opus.input);
    for (const [k, list] of Object.entries(LIST_PRICES)) {
      const p = PRICES[k]!;
      expect(p.input, k).toBeGreaterThanOrEqual(list.input);
      expect(p.output, k).toBeGreaterThanOrEqual(list.output);
      expect(p.cache_read, k).toBeGreaterThanOrEqual(list.cache_read);
      expect(p.cache_write, k).toBeGreaterThanOrEqual(p.input);
    }
  });
});
