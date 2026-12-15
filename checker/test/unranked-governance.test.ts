import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { loadGovernance, validateGovernance, type GovernanceRoster } from "../src/index.ts";

const ROOT = resolve(import.meta.dirname, "..", "..");

describe("governance/unranked.yaml", () => {
  it("loads Rob1Ham, Schnitzel, portlandhodl, and nhamilton1 cleanly with zero governance validation errors", () => {
    const g = loadGovernance(ROOT);
    expect(validateGovernance(g)).toEqual([]);
    expect((g.unranked ?? []).map((u) => [u.id, u.login])).toEqual([
      [6456095, "Rob1Ham"],
      [750999, "Schnitzel"],
      [3104223, "portlandhodl"],
      [86306035, "nhamilton1"],
    ]);
  });

  it("rejects duplicate ids or non-maintainer granters in unranked", () => {
    const base: GovernanceRoster = {
      maintainers: [{ id: 6456095, login: "Rob1Ham", since: "2026-12-10", reason: "owner", granted_by: "owner" }],
      badges: [],
      exceptions: [],
      conflicts: [],
      unranked: [
        { id: 750999, login: "Schnitzel", reason: "team", granted_by: "Rob1Ham", date: "2026-12-15" },
        { id: 750999, login: "Schnitzel", reason: "dup", granted_by: "someone-else", date: "2026-12-15" },
      ],
    };
    const rules = validateGovernance(base).map((i) => i.rule);
    expect(rules).toContain("governance.unranked-duplicate");
    expect(rules).toContain("governance.unranked-maintainer");
  });
});
