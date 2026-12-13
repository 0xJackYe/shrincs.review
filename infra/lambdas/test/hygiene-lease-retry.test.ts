// The gate's lease lookup waits out a short Task API stall, and never repeats a lookup the API answered.
import { describe, expect, it } from "vitest";
import { LEASE_RETRY_WAITS_MS, verifyLeasePatiently } from "../hygiene/adapters.ts";
import { TaskApiError } from "../lib/task-api.ts";

function fake(outcomes: (Error | { valid: boolean })[]) {
  let calls = 0;
  const waits: number[] = [];
  return {
    lookup: async () => {
      calls++;
      const next = outcomes.shift();
      if (next instanceof Error) throw next;
      return next ?? { valid: true };
    },
    sleep: async (ms: number) => void waits.push(ms),
    waits,
    calls: () => calls,
  };
}
const gateway = () => new TaskApiError(504, "/internal/leases/verify", "http", "");

describe("verifyLeasePatiently", () => {
  it("returns the first answer without waiting", async () => {
    const f = fake([{ valid: true }]);
    await expect(verifyLeasePatiently(f.lookup, f.sleep)).resolves.toEqual({ valid: true });
    expect(f.calls()).toBe(1);
    expect(f.waits).toEqual([]);
  });

  it.each([
    ["a 504", gateway()],
    ["a 429", new TaskApiError(429, "/internal/leases/verify", "rate-limited", "")],
    ["a network error", new TypeError("fetch failed")],
    ["a timeout", new DOMException("The operation was aborted due to timeout", "TimeoutError")],
  ])("asks again after %s and returns the later answer", async (_label, error) => {
    const f = fake([error, error, { valid: false }]);
    await expect(verifyLeasePatiently(f.lookup, f.sleep)).resolves.toEqual({ valid: false });
    expect(f.calls()).toBe(3);
    expect(f.waits).toEqual(LEASE_RETRY_WAITS_MS.slice(0, 2));
  });

  it("gives up after the last wait and throws the last error", async () => {
    const last = gateway();
    const f = fake([gateway(), gateway(), gateway(), last, { valid: true }]);
    await expect(verifyLeasePatiently(f.lookup, f.sleep)).rejects.toBe(last);
    expect(f.calls()).toBe(LEASE_RETRY_WAITS_MS.length + 1);
    expect(f.waits).toEqual([...LEASE_RETRY_WAITS_MS]);
  });

  it.each([400, 401, 403, 404, 409])("does not ask again after an HTTP %i answer", async (status) => {
    const answered = new TaskApiError(status, "/internal/leases/verify", "invalid-input", "");
    const f = fake([answered, { valid: true }]);
    await expect(verifyLeasePatiently(f.lookup, f.sleep)).rejects.toBe(answered);
    expect(f.calls()).toBe(1);
    expect(f.waits).toEqual([]);
  });

  it("waits 17 s in all at most", () => {
    expect(LEASE_RETRY_WAITS_MS.reduce((a, b) => a + b, 0)).toBe(17_000);
  });
});
