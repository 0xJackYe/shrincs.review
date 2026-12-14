import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { parseArgs } from "../package/cli.ts";
import { loadNodePin, nodeFromTarball } from "../package/train.ts";

const ROOT = join(import.meta.dirname, "../..");

describe("merge-train release packaging (ADR 5098)", () => {
  it("pins Node 22 for arm64 from nodejs.org, as ci.yml's node-version 22", () => {
    const pin = loadNodePin(join(ROOT, "infra/train-host/pins.json"));
    expect(pin.version).toMatch(/^22\./);
    expect(pin.url).toBe(`https://nodejs.org/dist/v${pin.version}/node-v${pin.version}-linux-arm64.tar.xz`);
    expect(readFileSync(join(ROOT, ".github/workflows/ci.yml"), "utf8")).toContain('node-version: "22"');
  });

  it("refuses a tarball that does not match the pin", () => {
    const pin = loadNodePin(join(ROOT, "infra/train-host/pins.json"));
    expect(() => nodeFromTarball(Buffer.from("not node"), pin)).toThrow(/REFUSING/);
  });

  it("--train-only is its own mode", () => {
    expect(parseArgs(["--train-only"]).trainOnly).toBe(true);
    expect(() => parseArgs(["--train-only", "--host-only"])).toThrow(/exclusive/);
  });
});
