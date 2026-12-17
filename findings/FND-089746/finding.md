---
id: "FND-089746"
type: "finding"
title: "Literature map understates P-521 ROM Forking Lemma security as 132.5 bits instead of 196.5 bits"
summary: "Entry [P-194] of the Domain IX literature map (line 175) states P-521 retains '260.5 - 128 = 132.5 proven ROM bits at q_h = 2^128'. Under the Forking Lemma and Seurin's 2012 bound (eps_DL >= eps_S^2 / q_h), t_S / eps_S scales as sqrt(n / q_h), giving 196.5 bits at q_h = 2^128 (173.67 at q_h = t)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-077483"
lease: "LSE-096650"
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-178"
    symbol: "P-521 Schnorr 512-bit SHA-512 challenge and 521-bit order n"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L178"
evidence_receipts:
  - claim: "Substituting Shoup's generic-group DL bound eps_DL <= t_DL^2 / n (t_DL = 2*t_S) into Forking Lemma eps_S^2 / q_h <= eps_DL yields t_S / eps_S >= (1/2)*sqrt(n / q_h) = 2^195.5 (2^196.5 asymptotically) at q_h = 2^128 for n ~ 2^521, 63-64 bits above line 175's 132.5 bits."
    pin_index: 0
    method: "proof"
    result: "supports"
    limitations: "Standard ROM Forking Lemma + Seurin (EUROCRYPT 2012) generic-group scaling; applies identically to 512-bit and 521-bit challenges since q_h / 2^512 is negligible."
  - claim: "At self-consistent q_h = t_S, sqrt(n / q_h) = t_S gives t_S = n^(1/3) = 2^173.67 bits for P-521 (2^85.33 for 256-bit secp256k1), whereas line 175's sqrt(n)/q_h formula gives 132.5 bits for P-521 and collapses to 0 bits for secp256k1 at q_h = 2^128."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Direct algebraic evaluation comparing sqrt(n/q_h) against sqrt(n)/q_h on n ~ 2^521 and n ~ 2^256."
targets: ["CON-lit-d09-bitcoin-pq-p521-shor"]
finding_type: "discrepancy"
claim: "CON-lit-d09-bitcoin-pq-p521-shor ([P-194], line 175) states that under Seurin's ROM tightness loss 'P-521 retains 260.5 - 128 = 132.5 proven ROM bits at q_h = 2^128'. Subtracting log2(q_h) = 128 directly from log2(sqrt(n)) = 260.5 applies a q_h loss to time t (equivalently a q_h^2 loss to eps_DL = t^2 / n), contradicting both the Pointcheval-Stern / Bellare-Neven Forking Lemma (eps_DL >= eps_S^2 / q_h) and Seurin's (EUROCRYPT 2012) Omega(sqrt(q_h)) lower bound on t/eps. Substituting eps_DL <= t_DL^2 / n (t_DL = 2*t_S) gives t_S / eps_S >= (1/2)*sqrt(n / q_h) = 2^195.5 (2^196.5 without the 2x rewinding factor) at q_h = 2^128—63 to 64 bits higher than 132.5—and t_S = n^(1/3) = 2^173.67 at q_h = t_S. Because q_h / 2^512 is negligible, the same sqrt(q_h) loss governs both 512-bit SHA-512 and 521-bit P-521 challenges."
severity_argument: "Informational per policy/severity.yaml: concrete 64-bit algebraic error in a reference bibliography entry understating P-521's proven ROM security level; no defect in pinned P-521 Schnorr verification code."
assumptions: "Standard ROM Forking Lemma (Pointcheval-Stern 2000; Bellare-Neven 2006), Seurin (EUROCRYPT 2012), and Shoup's generic-group DL bound eps_DL <= t^2 / n applied to P-521 order n ~ 2^521 and 512-bit challenge space |C| = 2^512 from doc/p2mr-pqc.md L167-178."
evidence: "Exact algebraic derivation: from eps_S^2 / q_h <= eps_DL <= 4*t_S^2 / n, dividing by eps_S^2 gives t_S / eps_S >= (1/2)*sqrt(n / q_h). For n ~ 2^521 and q_h = 2^128: (521 - 128)/2 = 196.5 bits (195.5 with factor 2), vs line 175's 260.5 - 128 = 132.5 bits (63-64 bit understatement). For q_h = t_S: t_S = n^(1/3) = 2^173.67 bits (P-521) and 2^85.33 bits (256-bit secp256k1), whereas line 175's formula gives 128 - 128 = 0 bits for secp256k1 at q_h = 2^128. Challenge-collision additive term q_h / 2^512 = 2^-384 at q_h = 2^128 is negligible for both 512-bit and 521-bit challenges."
claimed_severity: "informational"
finder_confidence: 0.99
prior_art: "Distinct from prior merged CON-lit-d09-bitcoin-pq-p521-shor record GRV-023756 (one-leaf P2MR trees): no merged finding flagged the 260.5 - 128 = 132.5 Forking Lemma error in [P-194] line 175. Verified non-duplicate via MCP duplicate_check (duplicate: false, nearest 0.192)."
links:
  - type: "about"
    target: "CON-lit-d09-bitcoin-pq-p521-shor"
  - type: "cites"
    target: "GRV-023756"
follow_ups:
  - title: "What proven ROM Forking Lemma bit security does Decaf448 (446-bit order) retain at q_h = 2^128 vs q_h = t?"
    question: "Applying the exact Forking Lemma bound t_S / eps_S ~ sqrt(L / q_h) and self-consistent L^(1/3) to Decaf448's 446-bit prime order L, how do Decaf448's 159.0-bit (at q_h = 2^128) and 148.7-bit (at q_h = t) ROM bounds compare against P-521's 196.5 and 173.7 bits?"
    why: "Gives an apples-to-apples ROM tightness comparison between P-521 and Decaf448 using the corrected sqrt(n / q_h) formula."
    targets: ["CON-lit-d09-bitcoin-pq-p521-shor", "CON-ecc-primitives-p521-vs-decaf448"]
  - title: "Does Bellare-Dai MBDL tight reduction eliminate the sqrt(q_h) ROM loss for multi-user P-521 Schnorr?"
    question: "Entry [P-195] cites Bellare and Dai (INDOCRYPT 2020) for tight SUF-CMA under MBDL; does that reduction avoid Seurin's sqrt(q_h) loss because MBDL is an interactive assumption stronger than DL, and what exact tightness loss remains for P-521?"
    why: "Clarifies the relationship between [P-194] (DL/OMDL sqrt(q_h) loss) and [P-195] (tight MBDL reduction) in the literature map."
    targets: ["CON-lit-d09-bitcoin-pq-p521-shor"]
---

## What the text says

In the Domain IX Bitcoin post-quantum literature map, entry `[P-194]` (line 175) describes the Forking Lemma and Seurin's 2012 ROM tightness result as an `inherent Omega(q_h) ROM tightness loss (where P-521 retains 260.5 - 128 = 132.5 proven ROM bits at q_h = 2^128!)`.

## The issue

This finding is about the proven ROM security figure in the Domain IX literature map, not the SHRINCS signature scheme. Computing `260.5 - 128 = 132.5` subtracts `log2(q_h)` from `log2(sqrt(n))`, dividing time `t` by `q_h` instead of `sqrt(q_h)` (penalizing discrete-log advantage by `q_h^2` rather than `q_h`). Under the Forking Lemma and Seurin's 2012 bound (`eps_DL >= eps_S^2 / q_h`), combining with `eps_DL <= (2*t_S)^2 / n` gives `t_S / eps_S >= (1/2) * sqrt(n / q_h)`. For P-521 at `q_h = 2^128`, this yields `196.5` proven ROM bits (`195.5` with rewinding), and `n^(1/3) = 173.67` bits at `q_h = t_S`. On 256-bit `secp256k1`, line 175's formula collapses to `0` bits instead of `64` or `85.3`.

## Does it matter

The error understates P-521's proven ROM Forking Lemma security by `63-64` bits at `q_h = 2^128` (`41` bits at `q_h = t_S`). No verification code is affected, so severity is informational.

## What would fix it

Replace `260.5 - 128 = 132.5` on line 175 with `sqrt(n / q_h) -> 196.5 bits at q_h = 2^128 (173.7 bits at q_h = t_S)`, noting the `Omega(sqrt(q_h))` loss in `t / eps`.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Exact Forking Lemma and Seurin (2012) Scaling

1. **Forking Lemma (Pointcheval–Stern 2000; Bellare–Neven 2006):**
   A forger running in time `t_S` with `q_h` random-oracle queries and success probability `eps_S` yields a discrete-log solver running in time `t_DL ≈ 2 * t_S` with probability:
   `eps_DL >= eps_S^2 / q_h - 1 / |C|` (equivalently `eps_S <= sqrt(q_h * eps_DL) + q_h / |C|`).
2. **Seurin (EUROCRYPT 2012, Theorem 1) lower bound:**
   Any algebraic reduction from DL (or OMDL) to Schnorr loses at least `Omega(q_h)` in `eps_S^2 / eps_DL`, i.e., **`Omega(sqrt(q_h))` in time-to-advantage ratio `t / eps`**.
3. **Combining with Shoup's Generic Group Model DL bound (`eps_DL <= t_DL^2 / n`):**
   - `eps_S^2 / q_h <= 4 * t_S^2 / n`
   - Rearranging gives the exact proven work-to-advantage ratio:
     **`t_S / eps_S >= (1/2) * sqrt(n / q_h)`** (asymptotically `sqrt(n / q_h)`).

### 2. Quantitative Comparison: Corrected Bound vs. Line 175

| Curve (`log2 n`) | Line 175 formula `log2(sqrt(n)) - log2(q_h)` at `q_h = 2^128` | **True Forking Lemma `sqrt(n / q_h)` at `q_h = 2^128`** (with `1/2` rewinding) | **Self-consistent `n^(1/3)` (`q_h = t_S`)** | Understatement in Line 175 |
|---|---|---|---|---|
| **NIST P-521 (`521`)** | `132.5` bits | **`196.5` bits** (`195.5` bits) | **`173.67` bits** | **`64.0` bits** (`63.0` bits) at `q_h = 2^128` |
| **`secp256k1` (`256`)** | `0.0` bits *(collapses)* | **`64.0` bits** (`63.0` bits) | **`85.33` bits** | **`64.0` bits** (`63.0` bits) at `q_h = 2^128` |

### 3. Answer to `TASK-077483`: 512-Bit vs. 521-Bit Challenges

In `doc/p2mr-pqc.md` (lines 175-177), P-521 Schnorr uses a 512-bit SHA-512 challenge (`|C| = 2^512 < n ≈ 2^521`). Because the Forking Lemma's challenge-collision additive term is `q_h / |C| = 2^{128 - 512} = 2^{-384}` (or `2^{173.67 - 512} = 2^{-338.33}` at `q_h = n^{1/3}`), which is vastly smaller than `sqrt(q_h * t_S^2 / n)`, Seurin's `Omega(sqrt(q_h))` ROM lower bound on `t / eps` applies identically whether the challenge is 512 bits or 521 bits.
