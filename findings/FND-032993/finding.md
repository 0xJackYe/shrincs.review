---
id: "FND-032993"
type: "finding"
title: "shrincs_eucma_game fixes a global hedged bool, omits per-call opt_rand & fallback, and logs refused calls"
summary: "In PIN-R4-libshrincs-full, shrincs_eucma_game replaces shrincs_sign's per-call opt_rand with a static global hedged: bool, strips automatic stateful-to-stateless fallback, and logs refused/invalid signing queries in ps_log_loc, narrowing EU-CMA coverage relative to PIN-R4-bip."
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
lease: "LSE-039400"
finding_type: "discrepancy"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: the headline EU-CMA security experiment on Tier-1 PIN-R4-libshrincs-full diverges materially from the BIP signer interface (per-call opt_rand, mixed hedged/deterministic signing, automatic fallback, and freshness on refused calls)."
claim: "On PIN-R4-libshrincs-full (8d3798fe60f0), proof/schemes.v:471-505 and proof/games.v:1062-1105 restrict opt_rand to a pre-game global hedged: bool, remove automatic stateful-to-stateless fallback from shrincs_sign_path, and record refused/invalid queries in ps_log_loc before validity checks, weakening EU-CMA relative to PIN-R4-bip shrincs_sign."
targets:
  - "IMP-libshrincs-full"
  - "COD-libshrincs-full-theorems"
assumptions:
  - "Comparing PIN-R4-libshrincs-full (SHRINCS/libshrincs@8d3798fe60f0) proof/schemes.v, proof/games.v, and proof/theorem.v against PIN-R4-bip (SHRINCS/bips@7bfbd444)."
  - "Static inspection only; no upstream code was compiled or executed."
evidence: "Static inspection of PIN-R4-libshrincs-full proof/schemes.v:471-505 (blob aace82b5f521), proof/games.v:1062-1105 (blob d2114609fc00), and proof/theorem.v:156-208 (blob 710bd04adfbd)."
finder_confidence: 0.97
prior_art: "Searched upstream/main findings/ and 300 open PRs for shrincs_eucma_game, shrincs_sign_prepare, hedged, and ps_log_loc; zero prior matches."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/schemes.v"
    blob: "aace82b5f5212531a8e1a7fa1ea01a98eb7cc055"
    lines: "471-505"
    symbol: "shrincs_sign_prepare"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/schemes.v#L471-L505"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/games.v"
    blob: "d2114609fc00094a2eab11cf29e8e3a1cfc6be03"
    lines: "1062-1105"
    symbol: "sign_body"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L1062-L1105"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "185-208"
    symbol: "shrincs_full_correct_and_secure"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L185-L208"
links:
  - type: "about"
    target: "IMP-libshrincs-full"
  - type: "about"
    target: "COD-libshrincs-full-theorems"
  - type: "cites"
    target: "PIN-R4-libshrincs-full"
  - type: "cites"
    target: "PIN-R4-bip"
---

# shrincs_eucma_game fixes a global hedged bool, omits per-call opt_rand & fallback, and logs refused calls

## What the text says

In `proof/theorem.v` (lines 194-197), functional correctness of `shrincs_sign` quantifies over arbitrary caller-supplied `opt_rand`. However, the EU-CMA security experiment (`shrincs_eucma_game`, lines 199-208) delegates signing to `shrincs_sign_prepare` (`proof/schemes.v`, lines 480-496) and `sign_body` (`proof/games.v`, lines 1062-1078). `shrincs_sign_prepare` takes a single pre-game `hedged : bool` that forces either fresh uniform `dBytes 16` or `None` on every stateless call, requires an explicit `stateless : bool` flag via `shrincs_sign_path`, and `sign_body` appends `q.1` to `ps_log_loc` before checking message validity or stateful leaf availability.

## The issue

Three signer behaviors permitted by the BIP are excluded from the proved EU-CMA experiment: (1) per-call caller-supplied or mixed hedged/deterministic `opt_rand` (including worst-case/adversarial randomizer values), (2) automatic stateful-to-stateless fallback when stateful leaves are exhausted, and (3) standard EU-CMA freshness — because `ps_log_loc` logs every attempted query before returning `None` on invalid inputs or exhausted leaves, a forgery on a message the signer never actually signed is disqualified.

## Does it matter

Yes. Real SHRINCS signers support per-call `opt_rand`, mixed hedging, and automatic fallback. Proving EU-CMA only under a fixed global `hedged` mode and weakened refusal-logging freshness leaves hedging-misuse and fallback transitions outside the machine-checked theorem.

## What would fix it

Allow per-query `opt_rand` selection (or mixed hedged/deterministic queries) in the signing oracle, model the automatic fallback policy directly, and insert `q.1` into `ps_log_loc` only when `ps_sign_finish` returns `Some sig`.

## Words I introduce

None; all definitions come directly from the pinned Rocq files.

## Evidence

- `SHRINCS/libshrincs` @ `8d3798fe60f03e12ad71669e55e1e993d7737029` (`PIN-R4-libshrincs-full`, branch `ssprove/shrincs-rom`):
  - `proof/schemes.v:471-496` (blob `aace82b5f5212531a8e1a7fa1ea01a98eb7cc055`): `shrincs_sign_path` replaces automatic fallback with explicit `stateless : bool`; `shrincs_sign_prepare` branches on static global `hedged : bool` (`if hedged then r <- dBytes 16 ;; ret (Some r) else ret None`).
  - `proof/games.v:1066-1078, 1094-1102` (blob `d2114609fc00094a2eab11cf29e8e3a1cfc6be03`): `sign_body` executes `#put ps_log_loc := q.1 :: log` unconditionally before `if ps_message_valid S q.1` and before `ps_sign_finish` can return `None`; `check_body` rejects any forgery with `candidate.1` in `log`.
  - `proof/theorem.v:194-208` (blob `710bd04adfbd5458fadc72343a7237a306c852a5`): correctness quantifies over arbitrary `opt_rand`, while `shrincs_eucma_game` quantifies only over static `hedged : bool`.
