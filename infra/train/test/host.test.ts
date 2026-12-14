import { mkdirSync, mkdtempSync, rmSync } from "node:fs";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterAll, describe, expect, it } from "vitest";
import type { Aws } from "../src/aws.ts";
import { checkRequest } from "../src/checker-main.ts";
import { timeoutFor } from "../src/aws.ts";
import { askChecker, DynamoState, hygieneVerdict, positive, prsFromEvents, readHostEnv } from "../src/host.ts";

const dir = mkdtempSync(join(tmpdir(), "train-host-"));
afterAll(() => rmSync(dir, { recursive: true, force: true }));

describe("host helpers (ADR 5098)", () => {
  it("reads the env contract and refuses a bad mode", () => {
    const env = { TRAIN_MODE: "dry-run", CONTENT_REPO: "o/r", TASK_API_BASE: "https://x", AWS_REGION: "us-east-1", EVENTS_QUEUE_URL: "q", STATE_TABLE: "t", STATUS_BUCKET: "s", BROKER_FUNCTION_NAME: "b", HYGIENE_FUNCTION_NAME: "h", MIRROR_DIR: "m", WORK_DIR: "w", CHECKER_SOCKET: "s" };
    expect(readHostEnv(env).TRAIN_MODE).toBe("dry-run");
    expect(() => readHostEnv({ ...env, TRAIN_MODE: "yolo" })).toThrow();
    expect(() => readHostEnv({ ...env, HYGIENE_FUNCTION_NAME: "" })).toThrow(/HYGIENE_FUNCTION_NAME/);
  });

  it("gives Lambda invokes and SQS long polls their own timeouts", () => {
    expect(timeoutFor("https://lambda.us-east-1.amazonaws.com/2015-03-31/functions/h/invocations")).toBe(330_000);
    expect(timeoutFor("https://sqs.us-east-1.amazonaws.com/")).toBe(40_000);
    expect(timeoutFor("https://dynamodb.us-east-1.amazonaws.com/")).toBe(30_000);
    expect(positive(undefined, 7)).toBe(7);
    expect(() => positive("0", 7)).toThrow();
  });

  it("takes PR numbers from train events, ignoring junk", () => {
    expect(prsFromEvents([JSON.stringify({ pr: { number: 5 } }), JSON.stringify({ check: { pull_requests: [7, "x", -1] } }), "not json", JSON.stringify({ push: {} })]).sort()).toEqual([5, 7]);
    // Reviews, and checks on fork PRs (no PR numbers) by head SHA.
    const byHead = (sha: string) => (sha === "a".repeat(40) ? 11 : undefined);
    expect(prsFromEvents([JSON.stringify({ review: { pr: 9 } }), JSON.stringify({ check: { pull_requests: [], head_sha: "a".repeat(40) } }), JSON.stringify({ check: { head_sha: "b".repeat(40) } })], byHead).sort((a, b) => a - b)).toEqual([9, 11]);
  });

  it("the lock is a conditional put: free, expired, or already ours", async () => {
    const calls: unknown[] = [];
    let fail = false;
    const aws = { ddb: async (op: string, p: unknown) => { calls.push([op, p]); if (fail) throw new Error("ConditionalCheckFailedException: held"); return {}; } } as unknown as Aws;
    const st = new DynamoState(aws, "tbl", () => new Date(1_000_000));
    expect(await st.lock("me")).toBe(true);
    expect(JSON.stringify(calls[0])).toContain("attribute_not_exists(pk) OR #o = :me OR #u < :now");
    fail = true;
    expect(await st.lock("me")).toBe(false);
  });

  it("asks hygiene 10 PRs at a time and treats a failed chunk as unavailable (absent)", async () => {
    const sent: number[][] = [];
    const aws = { invoke: async (_fn: string, req: { train: { prs: { number: number }[] } }) => {
      const nums = req.train.prs.map((p) => p.number);
      sent.push(nums);
      if (nums.includes(21)) throw new Error("throttled");
      return { verdicts: nums.map((n) => ({ number: n, conclusion: "success", reasons: ["ok"] })) };
    } } as unknown as Aws;
    const prs = Array.from({ length: 25 }, (_, i) => ({ number: i + 1, head_sha: "a".repeat(40) }));
    const v = await hygieneVerdict(aws, "h", "o/r")(prs, "train-x");
    expect(sent.map((s) => s.length)).toEqual([10, 10, 5]);
    expect(v.size).toBe(20);
    expect(v.has(21)).toBe(false);
  });

  it("checker accepts only WORK_DIR/batch-<sha12> trees and its own context file", () => {
    const work = join(dir, "work");
    mkdirSync(join(work, "batch-0123456789ab"), { recursive: true });
    expect(checkRequest(JSON.stringify({ tree: join(work, "batch-0123456789ab"), context: join(work, "implementer-context.json") }), work)).toMatchObject({ context: join(work, "implementer-context.json") });
    for (const bad of [{ tree: "/etc" }, { tree: join(work, "../work/batch-0123456789ab/..") }, { tree: join(work, "batch-x") }, { tree: join(work, "batch-0123456789ab"), context: "/etc/shadow" }]) {
      expect(() => checkRequest(JSON.stringify(bad), work), JSON.stringify(bad)).toThrow();
    }
  });

  it("talks to the checker over a Unix socket, one JSON line each way", async () => {
    const sock = join(dir, "c.sock");
    const server = createServer((c) => c.on("data", () => c.end(JSON.stringify({ ok: true, steps: [{ name: "validate", ok: true, code: 0, ms: 1, tail: "" }] }) + "\n")));
    await new Promise<void>((r) => server.listen(sock, r));
    expect(await askChecker(sock, { tree: "t", context: null })).toMatchObject({ ok: true });
    server.close();
  });
});
