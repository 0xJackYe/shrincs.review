import { existsSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { INFRA, read } from "./hcl.ts";

const MODULES = ["network", "web-host", "egress-proxy", "runner-fleet", "orchestrator", "github-app-broker", "dns", "observability", "github", "auto-reviewer", "merge-train", "mirror-bridge"];

describe("repo layout (03 §4.2)", () => {
  it("has exactly the expected modules", () => {
    expect(readdirSync(join(INFRA, "modules")).sort()).toEqual([...MODULES].sort());
  });

  for (const m of MODULES) {
    it(`module ${m} has main.tf, variables.tf, outputs.tf and README.md`, () => {
      for (const f of ["main.tf", "variables.tf", "outputs.tf", "README.md"]) {
        expect(existsSync(join(INFRA, "modules", m, f)), `${m}/${f}`).toBe(true);
      }
    });

    it(`module ${m} README cites a spec section`, () => {
      expect(read(join(INFRA, "modules", m, "README.md"))).toMatch(/03 §\d/);
    });
  }

  it("has the top-level documents and roots", () => {
    for (const f of ["README.md", "THREAT-MODEL.md", "bootstrap/main.tf", "envs/prod/main.tf", "envs/prod/backend.tf", "envs/prod/versions.tf", "tests/isolation/README.md"]) {
      expect(existsSync(join(INFRA, f)), f).toBe(true);
    }
  });

  it("prod backend is S3 with use_lockfile = true", () => {
    const b = read(join(INFRA, "envs/prod/backend.tf"));
    expect(b).toMatch(/backend\s+"s3"/);
    expect(b).toMatch(/use_lockfile\s*=\s*true/);
    expect(b).toMatch(/encrypt\s*=\s*true/);
  });
});
