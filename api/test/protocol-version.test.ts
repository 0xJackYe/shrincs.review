// The served protocol version is the one its text names (issues 855, 908). Content sync (ADR 0031) moves
// protocol/protocol.txt to a new release while config.protocolVersion keeps its boot value until the API restarts;
// status and the versioned endpoint must never pair one release's name with another release's text or digest.
import { cpSync, mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { protocolTextVersion } from "../src/snapshot.ts";
import { sha256 } from "../src/util.ts";
import { FIXTURE, makeEnv } from "./helpers.ts";

const text = (v: string) => `SHRINCS.REVIEW AGENT PROTOCOL\nVersion: ${v}\nDate: 2026-12-12\n\nbody of ${v}\n`;

/** A content root whose protocol.txt is release `current`, with per-release copies of `copies`. */
function root(current: string, copies: string[]): string {
  const dir = mkdtempSync(join(tmpdir(), "proto-version-"));
  cpSync(FIXTURE, dir, { recursive: true });
  writeFileSync(join(dir, "protocol", "protocol.txt"), text(current));
  mkdirSync(join(dir, "protocol", "versions"), { recursive: true });
  for (const v of copies) writeFileSync(join(dir, "protocol", "versions", `protocol-v${v}.txt`), text(v));
  return dir;
}

type Proto = { version: string; text: string; sha256: string; url: string };
const get = async (env: ReturnType<typeof makeEnv>, path: string) => {
  const r = await env.req("GET", path);
  return { status: r.status, body: (await r.json()) as Proto & { protocol: Proto } };
};

describe("protocol version follows the served text", () => {
  it("reads the Version header", () => {
    expect(protocolTextVersion(text("0.3.4"))).toBe("0.3.4");
    expect(protocolTextVersion("shrincs.review agent protocol\nVersion: 0.1.0 (fixture)\n")).toBeNull();
    expect(protocolTextVersion("no header\n")).toBeNull();
  });

  it("after content sync to a new release, before the API restarts (config still names the old one)", async () => {
    const env = makeEnv({ root: root("0.3.4", ["0.3.3", "0.3.4"]), config: { protocolVersion: "0.3.3" } });
    const status = (await get(env, "/api/v1/status")).body.protocol;
    expect(status).toMatchObject({ version: "0.3.4", sha256: sha256(text("0.3.4")) });
    expect(status.url).toContain("/blob/protocol-v0.3.4/");
    // The previous version's URL keeps serving the previous text.
    const old = (await get(env, "/api/v1/protocol/0.3.3")).body;
    expect(old).toMatchObject({ version: "0.3.3", text: text("0.3.3"), sha256: sha256(text("0.3.3")) });
    expect(old.url).toContain("/blob/protocol-v0.3.3/");
    for (const p of ["/api/v1/protocol/latest", "/api/v1/protocol/0.3.4"]) {
      expect((await get(env, p)).body).toMatchObject({ version: "0.3.4", text: text("0.3.4"), sha256: sha256(text("0.3.4")) });
    }
  });

  it("serves protocol.txt under a version name only when its header names that version", async () => {
    // No per-release copies: the new release is reachable by name, the old one is gone rather than mislabelled.
    const env = makeEnv({ root: root("0.3.4", []), config: { protocolVersion: "0.3.3" } });
    expect((await get(env, "/api/v1/protocol/0.3.4")).body).toMatchObject({ version: "0.3.4", text: text("0.3.4") });
    expect((await get(env, "/api/v1/protocol/0.3.3")).status).toBe(404);
  });

  it("a text without a parsable header keeps the configured version", async () => {
    const env = makeEnv({ config: { protocolVersion: "0.3.3" } });
    expect((await get(env, "/api/v1/status")).body.protocol.version).toBe("0.3.3");
    expect((await get(env, "/api/v1/protocol/0.3.3")).status).toBe(200);
    expect((await get(env, "/api/v1/protocol/0.3.2")).status).toBe(404);
  });
});
