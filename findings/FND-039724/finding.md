---
id: "FND-039724"
type: "finding"
title: "shrincs_fxmss_correct_and_secure overcharges both PRF budgets by +1 via non-protocol dummy pin queries"
summary: "In PIN-R4-libshrincs-full proof/theorem.v (lines 124-127) and proof/audit/statement.v (lines 98-101), shrincs_fxmss_correct_and_secure inflates both PRF budgets by .+1 due to unconditional discarded dummy queries in fxmss_R_prf (cross-domain SF_WOTS_C_GRIND=22) and fxmss_R_prf_msg (0-byte input)."
authors: [51443485]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-048132"
finding_type: "math"
claimed_severity: "low"
severity_argument: "Honest low severity: unnecessary +1 budget looseness and non-protocol cross-domain dummy queries in the standalone FXMSS headline theorem (already eliminated in shrincs_full_correct_and_secure), leaving even a q_s=0 adversary with a non-zero PRF_msg(1) term."
claim: "On PIN-R4-libshrincs-full (SHRINCS/libshrincs@8d3798fe60f0), shrincs_fxmss_correct_and_secure in proof/theorem.v (lines 124-127) and proof/audit/statement.v (lines 98-101) inflates both PRF query budgets by .+1 \u2014 (2^64 * wots_c_chain_count).+1 and q_s.+1 \u2014 unlike shrincs_full_correct_and_secure (proof/theorem.v:205-210) which uses exact budgets with no .+1. In proof/internal/ssprove/fxmss/prf/inputs.v:148-157 and reduction.v:98-99,170-171, fxmss_R_prf and fxmss_R_prf_msg unconditionally issue and discard synthetic dummy queries in GEN: shrincs_fxmss_prf_pin queries sk_seed PRF under SF_WOTS_C_GRIND = 22 (H_grind's domain, never queried to PRF by honest FXMSS), and shrincs_fxmss_prf_msg_pin submits a 0-byte (true, [::]) message, retaining a non-zero AdvOf (PRF_game shrincs_khf_prf_msg 1) term even at q_s = 0."
targets:
  - "COD-libshrincs-full-fxmss-core"
assumptions:
  - "Evaluated strictly on PIN-R4-libshrincs-full proof/theorem.v (lines 124-127, 205-210), proof/audit/statement.v (lines 98-101), and internal files proof/internal/ssprove/fxmss/prf/inputs.v:148-157 and reduction.v:98-99, 170-171."
evidence: "Verbatim inspection of proof/theorem.v:124-127 vs 205-210, proof/audit/statement.v:98-101, and the unconditional dummy GEN queries shrincs_fxmss_prf_pin (SF_WOTS_C_GRIND=22) and shrincs_fxmss_prf_msg_pin ((true, [::])) in proof/internal/ssprove/fxmss/prf/inputs.v and reduction.v."
finder_confidence: 0.99
prior_art: "Searched upstream/main findings/ for shrincs_fxmss_prf_pin, shrincs_fxmss_prf_msg_pin, q_s.+1, and COD-libshrincs-full-fxmss-core plus open PRs: zero matches."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "124-127"
    symbol: "shrincs_fxmss_correct_and_secure PRF budgets (.+1)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L124-L127"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/audit/statement.v"
    blob: "53267efa6edf7b4ee3b9e6f688049ed4e042ae0d"
    lines: "98-101"
    symbol: "Audited FXMSS statement PRF budgets (.+1)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/statement.v#L98-L101"
links:
  - type: "about"
    target: "COD-libshrincs-full-fxmss-core"
  - type: "cites"
    target: "PIN-R4-libshrincs-full"
---

# shrincs_fxmss_correct_and_secure overcharges both PRF budgets by +1 via non-protocol dummy pin queries

## What the text says

In `proof/theorem.v` (lines 124-127) and `proof/audit/statement.v` (lines 98-101), `shrincs_fxmss_correct_and_secure` bounds FXMSS advantage using `PRF_game shrincs_khf_prf (2 ^ 64 * wots_c_chain_count).+1` and `PRF_game shrincs_khf_prf_msg q_s.+1`, whereas `shrincs_full_correct_and_secure` (`proof/theorem.v:205-210`) has no `.+1` slack.

## The issue

The `.+1` slack comes from unconditional discarded dummy queries in `GEN` (`proof/internal/ssprove/fxmss/prf/inputs.v:148-157`, `reduction.v:98-99, 170-171`). `fxmss_R_prf` queries `sk_seed` PRF on `shrincs_fxmss_grind_tweak (0, 0)` (domain `SF_WOTS_C_GRIND = 22`, which honest FXMSS never passes to `PRF`), and `fxmss_R_prf_msg` queries `(true, [::])` (0-byte message, whereas real `PRF_msg_sf` inputs are `>= 43` bytes).

## Does it matter

Yes, at low severity. Even a key-only adversary (`q_s = 0`) retains a non-zero `PRF_game shrincs_khf_prf_msg 1` term, and `fxmss_R_prf` exercises an out-of-domain tweak (`22` vs `21`) that `shrincs_full_correct_and_secure` already avoided via `R_prf_memo`.

## What would fix it

Reuse `R_prf_memo` (as in `shrincs_full_correct_and_secure`) for the standalone FXMSS proof so both `.+1` dummy queries and the cross-domain `SF_WOTS_C_GRIND` pin call are removed.

## Words I introduce

None; all theorem and definition names come from `PIN-R4-libshrincs-full`.

## Evidence

- `SHRINCS/libshrincs` @ `8d3798fe60f03e12ad71669e55e1e993d7737029` (`PIN-R4-libshrincs-full`):
  - `proof/theorem.v:124-127` (`710bd04adfbd5458fadc72343a7237a306c852a5`) & `proof/audit/statement.v:98-101` (`53267efa6edf7b4ee3b9e6f688049ed4e042ae0d`): `(2 ^ 64 * wots_c_chain_count).+1` and `q_s.+1` (contrast `proof/theorem.v:205-210` with no `.+1`).
  - Supporting internal files under `proof/internal/ssprove/fxmss/prf/`: `inputs.v:148-157` (`shrincs_fxmss_prf_pin` using `shrincs_fxmss_grind_tweak (uint U8 0, uint U64 0)` and `shrincs_fxmss_prf_msg_pin := (true, [::])`) and `reduction.v:98-99, 170-171` (unconditional discarded `MQUERY` calls in `GEN`).
