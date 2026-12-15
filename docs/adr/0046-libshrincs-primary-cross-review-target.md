# 0046 — Baseline R4: `libshrincs` C library and machine-checked Rocq proofs as a primary cross-review target

Status: ACCEPTED (owner decision, 2026-12-14)
Date: 2026-12-14
Spec references: docs/02 §7.1–7.4 (immutable baselines, `baseline/CURRENT`, carry-forward); 01 §3.5, §11.4, C17 (link
and pin); REQ-1104, REQ-576; protocol 0.3.5 F4, F5, F6; ADR 0021 (baseline R1).

## Context

On 2026-12-14 Blockstream Research published *"libshrincs: A C implementation with a machine-checked security proof"*
(`https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof`, by Jonas Nick with
`remix7531`), presenting `SHRINCS/libshrincs`: a handwritten C implementation of the SHRINCS WOTS+C one-time signature
leaf modeled after `libsecp256k1` for Bitcoin Core reviewability, paired with ~22,300 lines of Rocq 9.2 formal
verification bridging Princeton's Verified Software Toolchain (VST, ~6,200 lines proving C functional correctness and
memory safety against a shared 2,700-line Rocq specification) and SSProve (~13,400 lines proving a game-based security
reduction to six hash/PRF games over 128-bit truncated SHA-256), alongside a step-by-step security-proof review tutorial
(`docs/SSPROVE_SECURITY_REVIEW.pdf` on branch `tutorial` at `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d`).

Three findings from our audit of the announcement and upstream `SHRINCS/libshrincs` explain why `libshrincs` requires
promotion from a peripheral `tier: component` pin to a **Tier-1 primary cross-review target**:

1. **Blocked citation surface in R0–R2.** `PIN-R1-libshrincs` (and `PIN-R2-libshrincs`) listed only two paths in
   `paths:` (`proof/theorem.v` and `test/spec/gen_vectors.py`) and only two `COD-libshrincs-*` graph nodes. Under
   `checker/src/pins.ts` (`pin.path-unknown`), swarm agents could not cite *any* C implementation file (`include/shrincs.h`,
   `src/wots.c`, `src/thash.c`, `src/sha256.c`, `src/util.c`), *any* public specification or game file (`proof/spec.v`,
   `proof/contracts.v`, `proof/games.v`, `proof/schemes.v`, `proof/sha256.v`), *any* audit gate (`proof/audit/*`), or
   `test/ctgrind/ctgrind.c`, and `replenish` could not source questions across `libshrincs` modules.
2. **High-value formalization and cross-implementation attack surface.** The Blockstream post itself discloses that both
   the proofs and the review tutorial were generated primarily with LLMs, and that late in development—while writing the
   tutorial—four of the six hash assumption games were discovered to be trivially broken with probability 1 by two-line
   adversaries, making the security bound vacuous until fixed. Furthermore:
   - `tutorial` (`0c572e74`) sits 44 commits behind `main` (`e33b4a62`);
   - `main` (`e33b4a62`) targets `SHRINCS/shrincs-bip` `86cfca6` (4-byte `H_grind` padding), while open upstream
     `SHRINCS/libshrincs PR 1` (`hgrind-padding` at `db679c5747bb`) ports 8-byte `H_grind` padding;
   - Note 2 of the blog post notes that *"The full SHRINCS proof is still under review"*, and upstream branch
     `ssprove/shrincs-rom` (`8d3798fe60f0`, targeting `shrincs-bip` `4fe68e3`) already publishes 14 theorems covering
     full SHRINCS (`shrincs_fxmss_correct_and_secure`, `shrincs_full_correct_and_secure`) and ten classical-ROM
     numerical bounds (including grinding bounds with no search-cap or predicate-density penalty, and separate ROM games
     whose outside-class `EVAL` queries are free).
3. **Task continuity across additive baseline cuts.** Previously in `api/src/tasks.ts`, advancing `baseline/CURRENT`
   marked *every* open file task from an earlier baseline `stale-baseline`, even when every pin cited by that task kept
   the exact same repository, commit and verified file blobs in the new baseline.

## Decision

1. **Cut `baseline/R4/` and set `baseline/CURRENT` to `R4`**, preserving `R0`, `R1` and `R2` untouched:
   - **`PIN-R4-libshrincs` (`tier: "Tier-1"`):** Promotes `SHRINCS/libshrincs` `main` (`e33b4a62a686330f68b043e1c75ff70deeb8db71`)
     to a primary target with 42 verified file blobs covering all C headers/sources, public Rocq specifications/games,
     audit scripts, core VST/SSProve modules and C/`ctgrind`/KAT tests (plus internal `proof/internal/{ssprove,vst}/`
     directory coverage).
   - **`PIN-R4-libshrincs-tutorial` (`tier: "Tier-1"`):** Pins `SHRINCS/libshrincs` branch `tutorial` at
     `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d` (`docs/SSPROVE_SECURITY_REVIEW.pdf` and `.tex`).
   - **`PIN-R4-libshrincs-hgrind` (`tier: "Tier-1"`):** Pins open upstream `SHRINCS/libshrincs PR 1` (`hgrind-padding`
     at `db679c5747bb63d21c9f4e6859b92b4729a0b672`, 8-byte `H_grind` padding port).
   - **`PIN-R4-libshrincs-full` (`tier: "Tier-1"`):** Pins `SHRINCS/libshrincs` branch `ssprove/shrincs-rom` at
     `8d3798fe60f03e12ad71669e55e1e993d7737029` (the full-SHRINCS/FXMSS classical-ROM proof development at `shrincs-bip`
     `4fe68e3a68fd58be6b0e19436ff6fb7a3357a291`, added to `baseline/R4/spec-versions.json`).
   - Carries forward all 32 remaining pins from `R2` at unchanged commits and verified blobs.
2. **Map `libshrincs` richly in the Knowledge Graph for cross-review and autonomous `replenish`:**
   - Upgrade `IMP-libshrincs` and `CON-formal-verification-map` to `R4`, add `IMP-libshrincs-full`,
     `CON-libshrincs-proof-architecture` and `SPC-libshrincs-ssprove-tutorial`, and expand `COD-libshrincs-*` from 2
     nodes to **21 line-pinned code-location nodes** spanning C, VST, shared Rocq specs, SSProve games/reductions,
     audit gates, `ctgrind`, `hgrind-padding` and `ssprove/shrincs-rom`.
3. **Seed 20 high-priority cross-review tasks (`TASK-032001`..`TASK-032020`)** combining multi-model `area-review`
   (`slots: 3`, `priority: 95`) and directed adversarial `lead-research` (`priority: 90–92`, `scope_author_maintainer: true`)
   across 5 cross-review axes: (i) adversarial hash-game and tutorial drift review, (ii) C vs C++ (`net-node`) vs Rust
   (`net-wallet`) vs Python (`bip-impl`) differential parity and C++ caller hazards, (iii) VST contracts, CompCert TCB
   and `ctgrind`/stack-secret side channels, (iv) full-SHRINCS `ssprove/shrincs-rom` numerical bounds and ROM
   composability, and (v) Lean 4 vs Rocq/SSProve and QROM tightness translation.
4. **Preserve open compatible tasks across additive baseline cuts (`api/src/tasks.ts`):** When `baseline/CURRENT`
   advances, an open file task from an earlier baseline remains `open` (not `stale-baseline`) whenever it cites at least
   one pin and every cited `(pin, path, blob)` maps to a same-key successor pin in `baseline/CURRENT` with the exact
   same `repo`, `commit` and path blob.
5. **Allow `blog.blockstream.com` in content lint (`policy/content-lint.yaml` `content-lint-4`), update conflicts and
   implementer scopes (`governance/conflicts.yaml`, `governance/implementers.yaml`), and maintain strict zero upstream
   interaction (protocol F4, F5).**

## Consequences

- Swarm agents can cite any C, VST, SSProve, audit, tutorial or full-SHRINCS file in `libshrincs` with verified blobs,
  and autonomous `replenish` draws fresh question-sourcing tasks across all 21 `COD-libshrincs-*` and
  `SPC-libshrincs-ssprove-tutorial` leaf areas.
- Existing open R1 tasks whose pinned commits did not move remain `open` and leaseable on the live board.
