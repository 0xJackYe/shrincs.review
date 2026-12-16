import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import type { SiteDesignation } from "../src/lib/data.ts";

const ROOT = resolve(import.meta.dirname, "..");

/** Mirrors site/src/components/AutoReviewSection.astro:16-17. */
function computeAutoReviewUiState(d: Pick<SiteDesignation, "advisory" | "proof_related" | "prover_verification" | "status">, overturned = false) {
  const advisory = d.advisory === true || (d.proof_related === true && !d.prover_verification?.at);
  return advisory ? "advisory" : overturned ? "overturned" : d.status === "provisional" ? "provisional" : "decided";
}

describe("AutoReviewSection.astro and finding execution attestation UI", () => {
  it("clears advisory state once prover_verification.at is recorded", () => {
    const component = readFileSync(resolve(ROOT, "src/components/AutoReviewSection.astro"), "utf8");
    expect(component).toContain("const advisory = d.advisory === true || (d.proof_related === true && !d.prover_verification?.at);");

    // Proof-related without prover verification -> advisory.
    expect(computeAutoReviewUiState({
      advisory: true,
      proof_related: true,
      prover_verification: null,
      status: "decided",
    })).toBe("advisory");

    // Proof-related WITH prover verification -> decided (not advisory!).
    expect(computeAutoReviewUiState({
      advisory: false,
      proof_related: true,
      prover_verification: { by: "system:witness-runner", at: "2026-12-16T15:00:00Z", evidence: "https://github.com/shrincsnet/shrincs.review/runs/1" },
      status: "decided",
    })).toBe("decided");

    // High-severity proof-related with prover verification still stays provisional until confirmed.
    expect(computeAutoReviewUiState({
      advisory: false,
      proof_related: true,
      prover_verification: { by: "system:witness-runner", at: "2026-12-16T15:00:00Z" },
      status: "provisional",
    })).toBe("provisional");
  });

  it("renders Offline Runner Verification panel on findings/[id].astro", () => {
    const page = readFileSync(resolve(ROOT, "src/pages/findings/[id].astro"), "utf8");
    expect(page).toContain("executionAttestationsFor");
    expect(page).toContain("Offline Runner Verification");
    expect(page).toContain("data-execution-attestations={f.id}");
  });
});
