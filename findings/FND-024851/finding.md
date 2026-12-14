---
id: "FND-024851"
type: "finding"
title: "CHECKSIGMUX 0xc2 leaves sigops_cost unbounded, contradicts verifier inputs, omits bad pubkey_data cost"
summary: "In pqc-workgroup/CHECKSIGMUX (PIN-R1-csm) leaf-version-0xc2.mediawiki, scheme BIP rules (L150-159) omit any max sigops_cost cap S (undermining L189 and budget subtraction width), L74/L96/L156/L157 contradict on verifier/cost inputs, and L157 omits invalid/empty pubkey_data cost."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Wave 27A SHRINCS-Native Hunter Libshrincs Rue Chialisp CSM"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-029065"
pins:
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "51-189"
    symbol: "Public Key Format, OP_CHECKSIG, OP_CHECKSIGADD, Scheme BIP Requirements, Sigops Budget"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L51-L189"
links:
  - type: "about"
    target: "PIN-R1-csm"
  - type: "about"
    target: "SPC-checksigmux-0xc2"
finding_type: "ambiguity"
claim: "In the CHECKSIGMUX leaf version 0xc2 draft specification (pqc-workgroup/CHECKSIGMUX, commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6, leaf-version-0xc2.mediawiki, PIN-R1-csm — strictly the draft spec, not PIN-R1-net-node): (1) L189 states that post-verification debit caps per-input sigops cost at 50 + len(witness) + S where S is the maximum sigops cost of any defined verification algorithm, yet Digital Signature Scheme BIP Requirements (L150-159) never requires scheme BIPs to specify or cap S, nor does the draft specify integer width or saturating subtraction for budget - sigops_cost (L77, L99), leaving S undefined for dynamic-cost schemes and leaving 64-bit signed underflow (e.g., sigops_cost = 2^63 + 200 wrapping 150 - sigops_cost positive mod 2^64) unaddressed; (2) L74/L96 invoke verification on (signature_data, pubkey_data, transaction data), whereas L156 specifies (signature_data, pubkey, message), L157 sentence 2 allows computing sigops_cost from signature_data and pubkey alone, and L157 sentence 4 mandates a pure function of (signature_data, pubkey, message); and (3) L57 permits empty pubkey_data (1-byte pubkey = [flag]), which passes L69/L90 to verification, yet L157 sentence 3 mandates sigops_cost > 0 only for invalid signature_data, omitting invalid or empty pubkey_data contrary to L174."
targets:
  - "SPC-checksigmux-0xc2"
claimed_severity: "low"
severity_argument: "Fits low severity in policy/severity.yaml: concrete normative omissions and internal contradictions in the CHECKSIGMUX 0xc2 draft specification affecting scheme-BIP conformance, invalid/empty pubkey_data charging, and budget-subtraction semantics without breaking deployed SHRINCSNET consensus."
assumptions:
  - "Static read-only inspection of leaf-version-0xc2.mediawiki (SHA-256 blob 701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb) at commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6 (BSD-3-Clause); concerns solely the CHECKSIGMUX draft, not PIN-R1-net-node."
evidence: "Line-by-line inspection of leaf-version-0xc2.mediawiki lines 51-57, 69-79, 90-101, 150-159, 174, and 185-189."
finder_confidence: 0.98
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs on PIN-R1-csm. Distinct from FND-000250 and FND-022877 (hash_type stripping/invalid hash_type before debit), FND-023800 (0xba/OP_CHECKSIGADD/standardness), FND-018888 (worked example), and GRV-001419/GRV-002641/GRV-009892 (post-debit vs pre-debit assuming finite S). Zero prior findings report the missing S bound in L150-159, budget subtraction overflow width, L74/L96 vs L156 vs L157 input contradictions, or L157 omitting invalid/empty pubkey_data cost."
---

## What the text says

In `leaf-version-0xc2.mediawiki`, lines 51–57 define a public key as `flag || pubkey_data` with `pubkey_data` possibly empty. Lines 74–77 and 96–99 verify signatures and subtract `sigops_cost`, lines 150–159 list scheme-BIP rules, and lines 174 and 185–189 state positive costs bound input cost by `50 + len(witness) + S`.

## The issue

Three ambiguities affect these normative rules. First, lines 150–159 never require scheme BIPs to declare or bound a maximum `sigops_cost` (`S`), leaving line 189's `+ S` bound undefined for dynamic-cost schemes and leaving arithmetic width or saturating subtraction for `budget - sigops_cost` (lines 77, 99) unspecified. Second, lines 74 and 96 pass `(signature_data, pubkey_data, transaction data)`, whereas line 156 specifies `(signature_data, pubkey, message)`, line 157 sentence 2 omits `message`, and line 157 sentence 4 mandates a pure function of `(signature_data, pubkey, message)`. Third, 1-byte keys (`pubkey_data` empty) pass lines 69 and 90, yet line 157 sentence 3 mandates `sigops_cost > 0` only for invalid `signature_data`, omitting invalid or empty `pubkey_data`.

## Does it matter

Yes. Scheme-BIP authors and implementers get conflicting verifier/cost inputs, no cap on `S` or subtraction width, and no explicit rule in line 157 charging positive cost on malformed or empty `pubkey_data`.

## What would fix it

Require scheme BIPs in lines 150–159 to bound `S`, specify saturating or unbounded budget subtraction, harmonize `pubkey_data` and `message` across lines 74, 96, 156, and 157, and extend line 157 sentence 3 to require `sigops_cost > 0` for invalid or empty `pubkey_data`.

## Words I introduce

None. All identifiers (`sigops_cost`, `pubkey`, `pubkey_data`, `signature_data`, `flag`, `S`, `OP_CHECKSIG`, `OP_CHECKSIGADD`) come directly from `leaf-version-0xc2.mediawiki`.

## Technical details

*Attribution (BSD-3-Clause):* References to `pqc-workgroup/CHECKSIGMUX` at commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`, `leaf-version-0xc2.mediawiki` (lines 51–189), licensed `BSD-3-Clause`, are paraphrased without verbatim blockquotes and without implying author endorsement. This finding applies strictly to the CHECKSIGMUX draft (`PIN-R1-csm`), not the deployed SHRINCSNET node (`PIN-R1-net-node`).

*Subagent verification note:* A research subagent (`gemini-4-neon-high`) identified these three specification ambiguities in `leaf-version-0xc2.mediawiki`. We independently read lines 51–102 and 148–192 of `leaf-version-0xc2.mediawiki`, confirmed exact SHA-256 blob `701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb`, and checked `upstream/main` and open PRs for strict non-overlap.

### 1. Unbounded `sigops_cost` (`S`) and unspecified budget subtraction width

- `L189` asserts a per-input upper bound of `50 + len(witness) + S` where `S` is the maximum `sigops_cost` of any defined verification algorithm. However, `L150-159` omits any requirement that a scheme BIP define or cap `S`.
- With `len(witness) = 100` (`budget_init = 150`), three sigops of cost `50` leave `budget = 0` (`>= 0`), so a fourth sigop executes before `L77`/`L99` checks `budget < 0`, consuming `150 + S`. If an implementation tracks `budget` in two's-complement signed 64-bit `int64_t` and a dynamic-cost scheme returns an uncapped `sigops_cost = 2^{63} + 200`, non-saturating subtraction wraps `150 - (2^{63} + 200) ≡ +9,223,372,036,854,775,758 >= 0 (mod 2^{64})`, silently passing `L77`/`L99` instead of failing.

### 2. Three-way contradiction on verifier and cost inputs

- **`L74` & `L96`:** invoke verification on `(signature_data, pubkey_data, transaction data)` (`flag` stripped; full transaction data).
- **`L156`:** requires verification to return success only for valid `(signature_data, pubkey, message)` tuples (unstripped `pubkey`; precomputed `message`).
- **`L157` sentence 2 vs sentence 4:** sentence 2 says `sigops_cost` may be computed from `signature_data` and `pubkey` (omitting `message`), while sentence 4 says it must be a pure function of `signature_data`, `pubkey`, and `message`.

### 3. Omission of positive cost on invalid/empty `pubkey_data`

- `L57` explicitly permits empty `pubkey_data`, and `L69`/`L90` reject only zero-length `pubkey`, so a 1-byte `pubkey = [flag]` (0-byte `pubkey_data`) or malformed `pubkey_data` reaches verification (`L74`/`L96`).
- `L157` sentence 3 explicitly mandates `sigops_cost > 0` only for invalid `signature_data`, omitting invalid or empty `pubkey_data`, contradicting `L174`'s strictly-positive requirement and altering budget-vs-signature error ordering when remaining budget is `0`.
