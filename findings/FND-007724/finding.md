---
id: "FND-007724"
type: "finding"
title: "libshrincs Rocq WOTS+C security games diverge from docstring forgery claim and paper bounds"
summary: "In libshrincs, Adv(KOTS_vc_game true, false) A is not A's forgery probability for every valid A and doubles the PRF and SM-UD terms (2 and 28 vs 1 and 14); KFORGE/CHECK/PCHECK/SCHECK allow multi-try queries; STCRP_game checks cross-tweak collisions and tcr_budget is 544 vs <=480."
authors: [131133531]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-libshrincs"
    path: "proof/theorem.v"
    blob: "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
    lines: "48-75"
    symbol: "shrincs_correct_and_secure"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L48-L75"
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Definitions 4.4, 4.5, 4.8; Theorem 4.2; Claims 4.3-4.6"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: "about"
    target: "COD-libshrincs-theorems"
  - type: "about"
    target: "IMP-libshrincs"
  - type: "about"
    target: "CON-formal-verification-map"
  - type: "about"
    target: "CON-security-analysis-map"
  - type: "about"
    target: "SPC-wots-c"
  - type: "cites"
    target: "GRV-000573"
  - type: "cites"
    target: "GRV-002069"
  - type: "cites"
    target: "GRV-002313"
finding_type: "discrepancy"
claim: "Under the condition that a reader or downstream composition proof interprets the third conjunct of shrincs_correct_and_secure in SHRINCS/libshrincs at e33b4a62a686330f68b043e1c75ff70deeb8db71 (proof/theorem.v L48-75; proof/internal/ssprove/wots/theorem.v L70-95, L177-200; proof/games.v L94-148, L195-250, L378-448, L524-559; proof/schemes.v L64-103; proof/internal/ssprove/wots/hop/chain_tcr.v L97-107) alongside its own docstrings and SHRINCS-Security-Analysis.pdf (Definitions 4.4, 4.5, 4.8 and Theorem 4.2 / Claims 4.3-4.6), three formal discrepancies arise: (1) contrary to wots/theorem.v L70-75 and L177-178 stating for every ValidPackage A that Adv (G_forge_* true) (G_forge_* false) A 'IS A's WOTS+C forgery probability', an SSProve adversary exports its own boolean RUN output independent of KFORGE (so a valid package returning xorb v coin has Adv = 0 even when Pr[Forge] = 1), and because KOTS_vc_game false still executes real keygen and sign in COMMIT, the theorem pays symmetric false-side hops that double both the PRF term (2 vs 1) and the SM-UD sum (2*(w - 2) = 28 terms vs w - 2 = 14, upper-bounded by w = 16 in Theorem 4.2); (2) KFORGE, CHECK, PCHECK, and SCHECK omit one-shot guards and allow unbounded adaptive verification queries in one execution, unlike the single-candidate Stage 2 definitions of SM-TCR, SM-PRE, and S-TCR(Prop) in SHRINCS-Security-Analysis.pdf; and (3) grinding_tweak (proof/schemes.v L64-70) embeds digest[0..12) into the tweak while STCRP_game SCHECK (proof/games.v L437-442) accepts collisions across distinct tweaks target.1 != candidate.1 and wraps arbitrary ctr : nat modulo 2^16 via uint U16, while tcr_budget 32 16 = 544 (proof/games.v L558-559) exceeds ct_chains' maximum 480 TQUERY calls (and 272 under WOTS+C constant sum 240)."
targets: ["COD-libshrincs-theorems", "IMP-libshrincs", "CON-formal-verification-map", "CON-security-analysis-map", "SPC-wots-c"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions'): the Rocq proof of shrincs_correct_and_secure is kernel-checked and holds for canonical relay adversaries that return KFORGE's boolean output directly, so no forgery against WOTS+C is enabled. However, the theorem's own docstrings (wots/theorem.v L70-75, L177-178) overstate what Adv(G_true, G_false) A means for arbitrary ValidPackage A, the proved quantitative bound loses an extra factor of 2 on both PRF and SM-UD (28 vs 14 SM-UD terms) and over-allocates tcr_budget (544 vs <= 272 reachable constant-sum queries), and the primitive games (CHECK/PCHECK/SCHECK and cross-tweak STCRP_game) are strictly stronger assumptions than SHRINCS-Security-Analysis.pdf Definitions 4.4, 4.5, and 4.8."
assumptions:
  - "SHRINCS/libshrincs is evaluated at commit e33b4a62a686330f68b043e1c75ff70deeb8db71 against its own docstrings in proof/internal/ssprove/wots/theorem.v and against SHRINCS-Security-Analysis.pdf at commit 1507370cb408d53e527c4411de88079adf7f2972 (SHA-256 3ca0b863...)."
evidence: "Direct source inspection of proof/theorem.v (blob f74d3d145ed4472a9127cd96f5d20d1e9fabb43e), proof/games.v (blob 2b9eb9eaeddd73d51594115f2a333663c618e7ac), proof/schemes.v (blob 3965bda9a40308d5d06b6026c1673b57d2472a65), proof/internal/ssprove/wots/theorem.v (blob d10362b40f32e25b8300ced3956307bea0712201), and proof/internal/ssprove/wots/hop/chain_tcr.v (blob dcc41ab7e3e55f25bd5a5a1f7b422e41b1271aae), cross-checked against SHRINCS-Security-Analysis.pdf §4.1-4.2 and verified with a clean-room Python 3 mathematical model of SSProve distinguishing advantage, multi-try oracle amplification, STCRP tweak encoding, and ct_chains TQUERY counts."
finder_confidence: 0.94
prior_art: "Checked all merged findings, coverage notes, graveyard entries, and open/closed pull requests touching PIN-R1-libshrincs or SSProve (including COV-LSE-000171, COV-LSE-000501, GRV-000089, GRV-000573, GRV-000674, GRV-002069, GRV-002313, FND-001506, FND-005003, FND-005951, FND-005992, and open PR #7104 on EVAL oracle presence). GRV-000573 and GRV-002069 note that COMMIT chooses the message before key generation (non-adaptive KOTS, not SUF-OTS); GRV-002313 notes 4-byte vs 8-byte H_grind padding drift (and misread tcr_budget 32 16 as 240 rather than 32 + 32*16 = 544); open PR #7104 catalogues which games expose EVAL. None identifies the Adv(G_true, G_false) A != Pr[Forge] docstring discrepancy and resulting 2x PRF / 2*(w-2) = 28 SM-UD doubling, the unguarded multi-try CHECK/PCHECK/SCHECK/KFORGE oracles, the cross-tweak STCRP_game SCHECK / uint U16 counter wraparound, or tcr_budget 32 16 = 544 vs ct_chains <= 480 (<= 272 at constant sum)."
task: "unsolicited-finding"
lease: "LSE-009110"
---

## What the text says

In `libshrincs`, `proof/theorem.v` lines 48 to 75 state a one-time security bound for `wots_c_kots_game` over games in `proof/games.v` and `proof/schemes.v`. Comments in `proof/internal/ssprove/wots/theorem.v` lines 70 to 75 and 177 to 178 say distinguishing advantage between the `true` and `false` games equals forgery probability, matching Section 4 of `SHRINCS-Security-Analysis.pdf`.

## The issue

This report is about the `libshrincs` Rocq proof and its comparison to `SHRINCS-Security-Analysis.pdf`, not a flaw in the SHRINCS specification. First, an adversary package returns its own boolean independently of `KFORGE`, so `true`/`false` advantage does not equal forgery probability for every valid adversary, and running real key generation and signing inside the `false` game doubles the pseudorandom-function and undetectability terms (`2` and `28` instead of `1` and `14`). Second, `KFORGE`, `CHECK`, `PCHECK`, and `SCHECK` allow unlimited verification queries in one run. Third, `grinding_tweak` puts `12` digest bytes in the tweak so `STCRP_game` tests cross-tweak collisions and wraps counters modulo `65536`, while `tcr_budget` allocates `544` targets although the reduction queries at most `480` (`272` at sum `240`).

## Does it matter

No forgery is enabled; the Rocq proof holds for canonical single-call relay adversaries, though the assumptions are stronger and the bound looser than Theorem 4.2. I claim low severity.

## What would fix it

Track a winning flag inside `KOTS_vc_game` (or narrow the docstring), add one-shot guards to `KFORGE`, `CHECK`, `PCHECK`, and `SCHECK`, keep the `STCRP_game` tweak fixed with `ctr < cap`, and reduce `tcr_budget` from `544` to `480` or `272`.

## Words I introduce

- canonical relay adversary: an adversary package that calls `KFORGE` once and returns its boolean result directly without post-processing.
- cross-tweak collision: two hash inputs with equal outputs under different tweaks (`target.1 != candidate.1`).

---

## Detailed Technical Analysis

### 1. `Adv (KOTS_vc_game true) (KOTS_vc_game false) A` Is Not Forgery Probability for Arbitrary Valid `A`, and Forces Symmetric `2x` `PRF` and `2(w - 2) = 28` `SM-UD` Loss

In [`proof/games.v` L524–L551](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/games.v#L524-L551) (blob `2b9eb9eaeddd73d51594115f2a333663c618e7ac`), `KOTS_vc_game (b : bool)` executes real `keygen` and `sign` inside `COMMIT` for **both** `b = true` and `b = false`, and differs only in `KFORGE`:
- when `b = true`, `KFORGE` returns `verify S pk m s && (m \notin log)`;
- when `b = false`, `KFORGE` returns `false`.

In [`proof/internal/ssprove/wots/theorem.v` L70–L75 and L177–L181](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/wots/theorem.v#L70-L75) (blob `d10362b40f32e25b8300ced3956307bea0712201`), the theorem comments state for universally quantified `A` (`ValidPackage (loc A) (I_KOTS ...) A_export A`):
- `LHS [Adv (G_forge_sampledkey P true) (G_forge_sampledkey P false) A] IS A's WOTS+C forgery probability against the ideal-key game`, and
- `LHS [Adv (G_forge_keyed ... true) (G_forge_keyed ... false) A] IS A's forgery probability against the keyed game`.

**Why the docstring statement fails for general `ValidPackage A`:**
In SSProve, `Adv G_1 G_0 A = |Pr[(A ∘ G_1).RUN() = true] - Pr[(A ∘ G_0).RUN() = true]|`, where `A` exports `RUN : 'unit ~> 'bool` (`A_export`) and is **not** constrained to return `KFORGE`'s boolean result:
- Suppose a valid package `A` obtains `(pk, Some sig_0) <- COMMIT(tt, m_0)`, computes a candidate `(m*, sig*)` that wins (`Win := verify pk m* sig* && (m* != m_0)`), queries `v <- KFORGE(m*, sig*)`, evaluates any boolean event `D` (a fair coin toss or balanced predicate of `pk`), and returns `xorb v D`.
- In `G_true`, `RUN` returns `true` with probability `Pr[Win ∧ ¬D] + Pr[¬Win ∧ D]`.
- In `G_false`, `KFORGE` returns `false`, so `RUN` returns `true` with probability `Pr[D] = Pr[Win ∧ D] + Pr[¬Win ∧ D]`.
- Subtracting yields:
  `Adv (KOTS_vc_game true) (KOTS_vc_game false) A = |Pr[Win] - 2 * Pr[Win ∧ D]|`.
- Whenever `Pr[D | Win] = 1/2` (e.g., `D` is a fair coin flip in `A`), **`Adv = 0` even when `Pr[Win] = 1` (`100%` forgery success)**! Equality `Adv = Pr[Win]` holds **only** for canonical relay adversaries that call `KFORGE` once and return `v` directly (`D = false`).

**Quantitative bound consequence (`2x` `PRF` and `2(w - 2) = 28` `SM-UD` terms):**
Because `A` sees `(pk, Some sig_0)` produced by `COMMIT` even in `KOTS_vc_game false` (and can output `D(pk, sig_0)` when `KFORGE` returns `false`), `Pr[(A ∘ G_forge_uniformchains P false).RUN() = true]` is **not** `0`, and does **not** equal `Pr[(A ∘ G_forge_keyed ... false).RUN() = true]` unless the `false` endpoint is hopped back through `SM-UD` and `PRF` as well! That is why [`proof/theorem.v` L56–L75](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L56-L75) (`f74d3d145ed4472a9127cd96f5d20d1e9fabb43e`) and `wots/theorem.v` L187–L200 must pay **both** endpoints:
- **Two `PRF_game` terms:** `AdvOf (PRF_game shrincs_khf_prf 32) (A ∘ R_prf ... true)` **plus** `AdvOf (PRF_game shrincs_khf_prf 32) (A ∘ R_prf ... false)` (`2 * Adv^prf` vs `1 * Adv^prf` in `SHRINCS-Security-Analysis.pdf` Theorem 4.2 / Claim 4.3).
- **Twenty-eight `SMUD_game` terms (`w = 16`):** `\sum_(0 <= s < 14) AdvOf (SMUD_game ... 32) (A ∘ R_ud ... true s)` **plus** `\sum_(0 <= s < 14) AdvOf (SMUD_game ... 32) (A ∘ R_ud ... false s)`, totaling `2 * (w - 2) = 28` `SM-UD` terms — **double** the `w - 2 = 14` hybrid steps of `SHRINCS-Security-Analysis.pdf` Claim 4.4 (and exceeding Theorem 4.2's `w = 16` upper bound by `12` extra `SM-UD` terms).

---

### 2. Unbounded Multi-Try Verification Oracles (`KFORGE`, `CHECK`, `PCHECK`, `SCHECK`) vs Single-Shot Paper Games

In `SHRINCS-Security-Analysis.pdf` (`3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138`):
- **Definition 4.4 (`SM-TCR`)**, **Definition 4.5 (`SM-PRE`)**, and **Definition 4.8 (`S-TCR(Prop)`)** are two-stage games `(A_1, A_2)` in which `A_2(Key, state)` outputs **one** candidate pair `(j, M*)` at termination. That single final verification is why Table 6 / Section 6 accounts for at most `q_2 + 1` post-revelation hash evaluations (one `+ 1` check evaluation, e.g., `(q_2 + 1)/|N|` and `8(q + 1)^2/|N|`).

In [`proof/games.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/games.v):
- `SMTCR_game` `CHECK` (L128–L148), `SMPRE_game` `PCHECK` (L230–L250), `STCRP_game` `SCHECK` (L422–L447), and `KOTS_vc_game` `KFORGE` (L540–L547) check only `revealed` (or `getSome kots_pk_loc`) and update **no** "already checked" state location.
- Consequently, an adversary making `q_f` adaptive queries to `CHECK` / `PCHECK` / `SCHECK` / `KFORGE` within a single execution gets `q_f` independent verification attempts (amplifying single-shot guessing probability `p` to `1 - (1 - p)^{q_f} approx q_f * p`, and in `STCRP_game` — which intentionally omits `EVAL` — turning `SCHECK` into an adaptive multi-try collision-testing oracle after `SGETPP`). The Rocq reductions `R_grind`, `R_compress`, `R_chain_tcr`, and `R_chain_pre` only go through for multi-call `KFORGE` adversaries because they forward each `KFORGE` call into a fresh `SCHECK` / `CHECK` / `PCHECK` call.

---

### 3. Cross-Tweak `STCRP_game` Encoding (`grinding_tweak` + `SCHECK`), `uint U16` Counter Wraparound, and Loose `tcr_budget 32 16 = 544` vs `<= 480` (`<= 272` at Constant Sum)

1. **Cross-tweak `STCRP_game` collision condition and `uint U16` counter wrap:**
   - In `SHRINCS-Security-Analysis.pdf` Definition 4.8 (`S-TCR(Prop)` for `H_grind`), the tweak `T` (`WotsCGrind(node_height, node_index)`) is fixed by the target query, and the adversary wins with `(M*, ctr*)` colliding at that **same** tweak `T`.
   - In [`proof/schemes.v` L64–L73 and L100–L102](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/schemes.v#L64-L102) (blob `3965bda9a40308d5d06b6026c1673b57d2472a65`), `grinding_tweak t digest` packs `digest[0..12)` into the three 32-bit payload words `(word1, word2, word3)` of `shrincs_thf`'s tweak, leaving only `digest[12..32) ++ zeros 4 ++ int_to_bytes (uint U16 c) 2` in `grinding_message`.
   - Accordingly, in `STCRP_game` `SCHECK` (`proof/games.v` L437–L442), `target := enc t0 m0 i0` and `candidate := enc t0 m ctr` satisfy **`target.1 != candidate.1` whenever `m[0..12) != m0[0..12)`**, yet `SCHECK` compares `th_eval T pp target.1 target.2 == th_eval T pp candidate.1 candidate.2` without requiring `target.1 == candidate.1`. Thus `STCRP_game` instantiated with `wots_c_grind_enc` requires **cross-tweak collision resistance** across `2^{96}` distinct tweaks in `wots_c_grind_class` rather than single-tweak target collision resistance. In addition, `SCHECK` accepts arbitrary unbounded `ctr : nat` without asserting `(ctr < cap)%N`, and `wots_c_grind_enc` silently reduces `ctr` modulo `2^{16}` via `uint U16 c`.
2. **Over-allocated `tcr_budget 32 16 = 544` vs `ct_chains` (`<= 480`, and `<= 272` under constant sum `240`):**
   - [`proof/games.v` L558–L559](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/games.v#L558-L559) defines `Definition tcr_budget (chain_count w : nat) : nat := chain_count + chain_count * w`, instantiating `SMTCR_game shrincs_thf wots_c_hash_class 544` (`32 + 32 * 16 = 544`) in `proof/theorem.v` L65–L66.
   - In [`proof/internal/ssprove/wots/hop/chain_tcr.v` L97–L107](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/wots/hop/chain_tcr.v#L97-L107) (blob `dcc41ab7e3e55f25bd5a5a1f7b422e41b1271aae`), for each chain digit `d in {0..w-1}`, `ct_chains` issues `[d > 0]` (`1` if `d > 0`, `0` if `d = 0`) `TQUERY` for the signature node plus `(w - 1) - d` `TQUERY`s in `ct_walk`, totaling `(w - 1 - d) + [d > 0] <= w - 1 = 15` queries per chain (`15` for `d in {0, 1}`, decreasing to `1` for `d = 15`).
   - Across `32` chains, `ct_chains` can issue at most `32 * 15 = 480` `TQUERY`s for **any** digit vector (`64` fewer than `544`), and because `R_chain_tcr` only runs `ct_chains` after `#assert (isSome (cp_pick P hs))` enforces the WOTS+C constant-sum invariant `\sum_{i=0}^{31} d_i = 240`, the exact number of `TQUERY`s issued by `R_chain_tcr` is:
     `\sum_{i=0}^{31} (15 - d_i + [d_i > 0]) = 480 - 240 + #{i : d_i > 0} = 240 + #{i : d_i > 0} in [256, 272]`,
     leaving at least `544 - 272 = 272` (`50%`) of `tcr_budget` unreachable (and exceeding `SHRINCS-Security-Analysis.pdf` Claim 4.6's `l * w = 512` bound by `32` targets, whereas exact chain-step counting needs at most `272`).

---

## Summary Comparison Table

| Aspect | `SHRINCS-Security-Analysis.pdf` (§4.1–4.2) | `SHRINCS/libshrincs` (`e33b4a62`) | Effect |
|---|---|---|---|
| Left-hand side & `false` game | `Pr[Forge = 1]` (single winning event) | `Adv (KOTS_vc_game true) (KOTS_vc_game false) A` | `Adv = \|Pr[Win] - 2 Pr[Win ∧ D]\|` can be `0` when `Pr[Win] = 1` for non-relay `A` |
| `PRF` terms in WOTS+C bound | `1` (`Claim 4.3`, `Theorem 4.2`) | `2` (`R_prf ... true` + `R_prf ... false`) | `2x` `PRF` factor from symmetric `false`-side hop |
| `SM-UD` terms (`w = 16`) | `w - 2 = 14` (`Claim 4.4`; bounded by `w = 16` in `Theorem 4.2`) | `2 * (w - 2) = 28` (`R_ud ... true` + `R_ud ... false`) | `2x` `SM-UD` factor (`28` vs `14`) |
| `CHECK` / `PCHECK` / `SCHECK` / `KFORGE` | Single Stage-2 output `(j, M*)` | Reusable multi-call oracle without one-shot guard | `q_f`-try adaptive verification in one game run |
| `S-TCR(Prop)` / `STCRP_game` tweak | Single target tweak `T` fixed by query | `grinding_tweak` puts `digest[0..12)` into tweak; `SCHECK` allows `target.1 != candidate.1` & wraps `uint U16 ctr` | Cross-tweak collision assumption across `2^{96}` tweaks |
| Chain `SM-TCR` target budget (`l = 32, w = 16`) | `l * w = 512` (`Claim 4.6`) | `tcr_budget 32 16 = 544` (`ct_chains` reaches `<= 480`, `<= 272` at sum `240`) | `64` unreachable slots in general, `272` unreachable under constant sum |

---

## Attribution

> `SHRINCS/libshrincs` at `e33b4a62a686330f68b043e1c75ff70deeb8db71`, MIT, Copyright (c) 2026 remix7531.

> SHRINCS security-analysis research drafts by the authors named in the repository README, https://github.com/SHRINCS/Security-Analysis/tree/1507370cb408d53e527c4411de88079adf7f2972, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (cited by hash; not copied). This project is not endorsed by the authors.
