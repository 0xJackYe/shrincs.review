import { describe, expect, it } from "vitest";
import { checkFindingRecordScope, HAS_SHRINCS_UPGRADE_NEXUS_RE } from "../src/finding-scope.ts";
import { classifyPinKey, classifyRecordMission, classifyTargetIdStratum } from "../src/knowledge-web.ts";
import { DEFAULT_STRATA_POLICY } from "../src/policy.ts";
import { policy } from "./fixtures.ts";

const ECC_PIN_KEYS = [
  "ext-fiat-crypto",
  "ext-aws-lc-p521",
  "ext-openssl-ecc",
  "ext-botan-p521",
  "ext-s2n-bignum-p521",
  "ext-rfc9496-decaf448",
  "ext-libdecaf",
  "ext-schnorr448",
  "ext-golditree-bips",
  "ext-boringssl-p521",
  "ext-go-p521",
  "ext-rustcrypto-p521",
  "ext-noble-curves-p521",
  "ext-pyca-cryptography-p521",
  "ext-mbedtls-p521",
  "ext-wolfssl-p521",
  "ext-bc-java-p521",
  "ext-ring-ecc",
  "ext-libsecp521r1",
] as const;

describe("P-521 & Decaf448 cryptographic primitive review lane", () => {
  it("classifies all ecc-primitives PIN-EXT keys, IMP-* and COD-* targets under core-protocol", () => {
    for (const key of ECC_PIN_KEYS) {
      expect(classifyPinKey(key, "", DEFAULT_STRATA_POLICY), `pin ${key}`).toBe("core-protocol");
      expect(classifyTargetIdStratum(`PIN-EXT-${key}`, DEFAULT_STRATA_POLICY), `PIN-EXT-${key}`).toBe("core-protocol");
      expect(classifyTargetIdStratum(`IMP-${key}`, DEFAULT_STRATA_POLICY), `IMP-${key}`).toBe("core-protocol");
      expect(classifyTargetIdStratum(`COD-${key}-sample`, DEFAULT_STRATA_POLICY), `COD-${key}-sample`).toBe("core-protocol");
    }
  });

  it("recognizes Decaf448, Curve448, RFC 9496, SP 800-186, and FIPS 186-5 in HAS_SHRINCS_UPGRADE_NEXUS_RE", () => {
    for (const phrase of [
      "Decaf448 canonical decoding check",
      "Curve448 Solinas carry propagation",
      "RFC 9496 Section 5 invsqrt edge case",
      "NIST SP 800-186 P-521 domain parameter",
      "FIPS 186-5 scalar validation",
      "schnorr448 C ABI aliasing check",
      "Goldilocks prime reduction",
    ]) {
      expect(HAS_SHRINCS_UPGRADE_NEXUS_RE.test(phrase), phrase).toBe(true);
    }
  });

  it("accepts findings (including unsolicited informational) targeting P-521 and Decaf448 core-protocol pins", () => {
    const data = {
      id: "FND-999901",
      title: "libdecaf encode sign bit differs from RFC 9496 Section 5",
      summary: "Pre-RFC libdecaf in otrv4/libgoldilocks differs from RFC 9496 decaf448 canonical encoding.",
      claim: "goldilocks_448_point_encode produces non-RFC-9496 output on negative-sign field elements.",
      claimed_severity: "informational",
      finding_type: "spec-mismatch",
      task: "unsolicited-finding",
      targets: ["COD-ext-libdecaf-goldilocks", "SPC-rfc9496-decaf448"],
      pins: [
        { pin: "PIN-EXT-ext-libdecaf", path: "src/goldilocks.c", lines: "100-140" },
        { pin: "PIN-EXT-ext-rfc9496-decaf448", path: "draft-irtf-cfrg-ristretto255-decaf448.md", lines: "500-540" },
      ],
      links: [{ type: "about", target: "COD-ext-libdecaf-goldilocks" }],
    };

    const cls = classifyRecordMission(data, undefined, DEFAULT_STRATA_POLICY, policy.points);
    expect(cls.stratum).toBe("core-protocol");
    expect(cls.missionTier).toBe("core-protocol");

    const issues = checkFindingRecordScope("findings/FND-999901/finding.md", data, {
      policy: { ...policy, strata: DEFAULT_STRATA_POLICY },
    });
    expect(issues).toEqual([]);
  });
});
