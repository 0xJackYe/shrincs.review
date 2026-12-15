import { describe, expect, it } from "vitest";
import { failingRecordPaths, failureLine, recordGroupSteps } from "../src/checks.ts";

describe("failingRecordPaths", () => {
  const added = ["graveyard/GRV-000001.md", "graveyard/GRV-000002.md", "graveyard/GRV-000003.md", "findings/FND-000001/finding.md"];

  it("blames the path of a validate error, not records its message or a warning names", () => {
    const tail = [
      "error graveyard/GRV-000002.md: [prior-work.citation-required] already has prior swarm records (GRV-000001); a finding's sections",
      "flag  graveyard/GRV-000003.md: [content.imperative] follow_ups[0]",
      "FAIL: 1 error(s), 1 flag(s)",
    ].join("\n");
    const named = failingRecordPaths({ name: "validate", tail }, added);
    expect([...named.keys()]).toEqual(["graveyard/GRV-000002.md"]);
    expect(named.get("graveyard/GRV-000002.md")).toContain("[prior-work.citation-required]");
    expect(failureLine({ tail })).toMatch(/^error graveyard\/GRV-000002\.md: /);
  });

  it("names nothing when the error is on a record the batch did not add", () => {
    expect(failingRecordPaths({ name: "validate", tail: "error graveyard/GRV-000009.md: bad" }, added).size).toBe(0);
  });

  it("takes a full path from the output of a step without error lines", () => {
    const named = failingRecordPaths({ name: "seed-baseline", tail: "FAIL findings/FND-000001/finding.md\na finding" }, added);
    expect([...named.keys()]).toEqual(["findings/FND-000001/finding.md"]);
  });

  it("runs validate without its warnings", () => {
    expect(recordGroupSteps("/w/ic.json")[0]!.argv).toEqual(["bun", "run", "validate", "--quiet-flags", "--implementer-context=/w/ic.json"]);
  });
});
