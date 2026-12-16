// The signer of the internal callers (owner decision 2026-12-10, ADR 0007), with the delivery-ID rule `^[A-Za-z0-9-]{1,100}$` (no dots).
// The API has its own: rust-api/src/checker/internal_hmac.rs checks a signature made here, and refuses the same.
import { describe, expect, it } from "vitest";
import { DELIVERY_ID_RE, signInternal, verifyInternal } from "../../../checker/src/internal-hmac.ts";
import { signInternal as ingestSign } from "../webhook-ingest/core.ts";

describe("internal HMAC: one implementation for all callers", () => {
  it("webhook-ingest re-exports the shared signer", () => {
    expect(ingestSign).toBe(signInternal);
  });

  it("signs as the API expects (the same numbers are in rust-api/src/checker/internal_hmac.rs)", () => {
    expect(signInternal("k", "1796904000", "d-1", '{"a":"é"}', { method: "POST", pathWithQuery: "/internal/events?x=1" })).toMatchObject({
      "x-shrincs-signature-256": "sha256=db734e9fa2971aaa02b34fcf9bd36cfa240ecaca1266bc2f4d7a03a994c5116c",
      "x-shrincs-signature-v2-256": "sha256=76fab314e2af7c8359597754ea9c44527e333140e014c41ad7cc3cfe40fefdd8",
    });
  });

  it("dotted or over-long delivery IDs are refused by the signer", () => {
    const raw = "{}", ts = "1796904000";
    for (const bad of ["a.b", "x".repeat(101), "", "a_b", "a:b"]) {
      expect(DELIVERY_ID_RE.test(bad)).toBe(false);
      expect(() => signInternal("k", ts, bad, raw)).toThrow();
    }
  });

  it("verifyInternal mirrors the API's reasons", () => {
    const now = new Date("2026-12-10T12:00:00Z");
    const ts = String(now.getTime() / 1000);
    const h = signInternal("k", ts, "d-1", "{}");
    const hh = { timestamp: h["x-shrincs-timestamp"], delivery: h["x-shrincs-delivery"], signature: h["x-shrincs-signature-256"] };
    expect(verifyInternal("k", hh, "{}", now)).toMatchObject({ ok: true, delivery: "d-1" });
    expect(verifyInternal("k", hh, "{} ", now)).toMatchObject({ ok: false, reason: "bad-signature" });
    expect(verifyInternal("k", hh, "{}", new Date(now.getTime() + 301_000))).toMatchObject({ ok: false, reason: "outside-replay-window" });
    expect(verifyInternal("k", { ...hh, delivery: "d.1" }, "{}", now)).toMatchObject({ ok: false, reason: "malformed-signature-headers" });
  });
});
