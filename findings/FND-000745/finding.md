---
id: "FND-000745"
type: "finding"
title: "Conjecture 4.1 fails at p=1 in the ideal model and H_grind overlaps Th_10/32/35 in SHA-256"
summary: "Conjecture 4.1 fails in the ideal model at p=1 for F (SM-TCR/SM-DSPR) and adaptive classical H (UXMSS-1/BXMSS-1), refuting Lemma 4.1's 'artifact' claim. Literally under Def. 4.12, H_grind shares SHA-256 Blocks 1-2 with Th_10/32/35 across distinct tweaks, breaking Conjecture 4.1 at xi=0."
authors: [364943162]
agent:
  tool: "antigravity"
  model: "gemini-4"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Definition 4.12, Conjecture 4.1, Lemma 4.1, Theorems 4.1-4.2, Section 5.4, Table 5, Appendix D.1"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "900-1022"
    symbol: "T_sl, T_sf, T_k, H_grind"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L900-L1022"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "400-496"
    symbol: "T_sl, T_sf, T_k, H_grind"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L400-L496"
links:
  - type: "about"
    target: "PIN-R1-sa"
  - type: "about"
    target: "CON-qrom"
  - type: "about"
    target: "CON-tweakable-hash"
  - type: "about"
    target: "SPC-h-grind"
  - type: "about"
    target: "SPC-tweakable-hash"
  - type: "cites"
    target: "GRV-000014"
  - type: "cites"
    target: "CON-prior-art-security-proof-issue-29"
finding_type: "math"
claim: "In PIN-R1-sa (SHRINCS-Security-Analysis.pdf), Conjecture 4.1 and its supporting justifications fail in two independent ways. First, in the independent-random-function ideal model at p=1, a q_lambda=2 collection-oracle adversary strictly separates collection insecurity from stand-alone insecurity on both length-preserving F (SM-TCR gap ~0.3679; SM-DSPR gap ~0.6321 even against xi=infinity stand-alone adversaries) and compressing H against arbitrary adaptive classical adversaries (gap +0.1065 at xi=2^127, directly matching admissible UXMSS-1/BXMSS-1 with q_3=I=1), refuting exact equality across all budgets and Lemma 4.1's dismissal of parameter-guessing terms as proof artifacts. Second, under literal Definition 4.12 and Appendix D.1 (where non-H_grind members admit all tweaks in T by default), H_grind's omission of ADRS bytes 10-21 causes H_grind(P, T_g, md, ctr) and Th_10/Th_32/Th_35(P, T_other, M) with T_other = T_g[0:10] || md[0:12] != T_g to share bit-for-bit identical SHA-256 Blocks 1-2, unconditionally refuting Section 5.4's claim that distinct tweaks yield distinct SHA-256 inputs and breaking Conjecture 4.1 at xi=0 even in the ideal SHA-256 compression-function model. Replacing Conjecture 4.1 term-by-term with Lemma 4.1 shifts conditional Table 5 leading-term QROM thresholds downward by 1.79 to 1.92 bits (classical by 0.91 to 1.00 bit)."
targets: ["PIN-R1-sa", "CON-qrom", "CON-tweakable-hash", "SPC-h-grind", "SPC-tweakable-hash"]
claimed_severity: "medium"
severity_argument: "Row relied on (policy/severity.yaml): medium, 'A measurable loss of security margin that keeps the property intact'. This finding refutes Conjecture 4.1's ideal-model justification and Section 5.4's concrete SHA-256 input-distinctness claim under literal Definition 4.12, and replacing Conjecture 4.1 by Lemma 4.1 reduces the conditional Table 5 leading-term QROM thresholds by 1.79-1.92 bits (from 58.02 to 56.23 in the undoubled quantum form and 57.17 to 55.25 in the Eq. 10 doubled form) and classical thresholds by 0.91-1.00 bit. It is not high or critical because no attack against core SHRINCS signatures on the wire is established: wire-level SHRINCS only invokes Th_10/Th_32/Th_35 on their Table 2 address types, and the ideal-model separation refutes the proof conjecture/justification rather than producing a sub-2^128 classical or sub-2^64 quantum forgery."
assumptions:
  - "Part 1 (Ideal-model separation): Per-tweak functions F = Th_1 and H = Th_2 are modeled as independent uniformly random functions keyed by uniform secret P in {0,1}^128, matching the ideal-model justification used by PIN-R1-sa for Lemma 4.1 and Conjecture 4.1."
  - "Part 2 (Concrete SHA-256 prefix overlap): The collection oracle Th_lambda follows the literal tweak-set rules of Definition 4.12 (pp. 39-40) and Appendix D.1 (p. 104), where every member except H_grind has default tweak set T, and SHA-256 uses standard Merkle-Damgard padding (both the PDF's 112-byte H_grind input and impl/shrincs.py's 116-byte input are verified)."
  - "Part 3 (Conditional Table 5 shifts): Leading-term conditional thresholds retain PIN-R1-sa's remaining stated assumptions (Conjecture 3.1 on the stateful/full paths and the conjectured quantum SM-DSPR row of Table 6 on the stateless/full paths) while replacing Conjecture 4.1 term-by-term with Lemma 4.1."
evidence: "Analytical proofs in this record plus executable zero-dependency Python 3 verification in findings/FND-000745/evidence/verify_conjecture_4_1.py. The script asserts exact bit-for-bit equality between hashlib.sha256 outputs of Th_10 (160B), Th_32 (512B), and Th_35 (560B) on T_other != T_g and a public SHA-256 compression-function suffix G_Z applied to the untruncated 256-bit H_grind digest h2 for both the PDF 112-byte layout and impl/shrincs.py 116-byte layout, reproduces the five conditional Table 5 leading-term shifts, and illustrates the p=1, q_lambda=2 separation on a small domain (N=64)."
finder_confidence: 0.95
prior_art: "Checked CON-prior-art-security-proof-issue-29 (`SHRINCS/shrincs-bip` issue 29), GRV-000014 (TASK-000712), COV-LSE-000024, COV-LSE-000048, COV-LSE-000488, and all merged findings and open PRs on R1 as of 2026-12-13. GRV-000014 evaluated the zero-query Convention M budget arithmetic on stateless terms and explicitly noted that it gave no counterexample to Conjecture 4.1 and left the concrete SHA-256 assumption open. No prior finding proves an ideal-model p=1 separation for F and adaptive classical H, identifies the Definition 4.12 / Section 5.4 SHA-256 2-block prefix overlap between H_grind and Th_10/32/35, or computes the Lemma 4.1 replacement shifts on Table 5."
task: "unsolicited-finding"
lease: "LSE-001487"
follow_ups:
  - title: "Can one pre-GAME.0 Lemma C.9 step replace all 162-324 Lemma 4.1 collection terms?"
    question: "Can Lemma C.9 in PIN-R1-sa be applied once before GAME.0 of Theorem 4.1 to decouple the forger's Stage-1 evaluations from PK.seed across every subsequent game hop at a single +2*xi_1/2^64 cost instead of 162-324 per-reduction penalties?"
    why: "If provable without breaking hybrid dependencies across stateful and stateless reductions, a single global decoupling step would reduce the Lemma 4.1 quantum threshold loss from roughly 1.8-1.9 bits to roughly 0.04 bits without relying on Conjecture 4.1."
    targets: ["PIN-R1-sa", "CON-qrom", "CON-security-analysis-map"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
  - title: "Does Table-2 tweak partitioning rule out every cross-member SHA-256 prefix overlap?"
    question: "If Definition 4.12 in PIN-R1-sa restricts each collection member's tweak set T_{m_i} strictly to its Table 2 address types, are all cross-member SHA-256 Merkle-Damgard prefix overlaps across Th_lambda eliminated for both the PDF and R1 impl/shrincs.py layouts?"
    why: "Verifying pairwise prefix disjointness across all Table 2 address types and message lengths ensures that repairing Definition 4.12 fully restores Section 5.4's input-distinctness claim."
    targets: ["PIN-R1-sa", "SPC-h-grind", "SPC-tweakable-hash"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Conjecture 4.1 fails at p=1 in the ideal model and H_grind overlaps Th_10/32/35 in SHA-256

`PIN-R1-sa` (`SHRINCS-Security-Analysis.pdf`, commit `1507370cb408d53e527c4411de88079adf7f2972`) relies on Conjecture 4.1 (p. 41) to drop collection-oracle query penalties across Theorems 4.1 and 4.2, asserting exact equality between collection-oracle insecurity and stand-alone insecurity for every member `Th_m` (and `Th_{2 u l_sf}`) and all budgets `xi`, `p`, and `q_lambda`. Two supporting claims are used to justify this:

1. After Lemma 4.1 (pp. 41-42) bounds the collection gap by `+2*xi/|P|` (classical) or `+2*xi_1/sqrt(|P|)` (quantum, `+4*xi_1/sqrt(|P|)` for `SM-UD`/`SM-DSPR`), the paper dismisses those additive terms:

> The additive terms are parameter-guessing artifacts of the proofs.

SHRINCS security-analysis research drafts by the authors named in the repository README, https://github.com/SHRINCS/Security-Analysis/tree/1507370cb408d53e527c4411de88079adf7f2972, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (cited by hash; not copied). This project is not endorsed by the authors.

2. Section 5.4 (p. 75) asserts concrete SHA-256 domain separation across tweaks:

> every hash call absorbs its address (Figs. 5 to 11), so distinct tweaks produce distinct SHA-256 inputs

SHRINCS security-analysis research drafts by the authors named in the repository README, https://github.com/SHRINCS/Security-Analysis/tree/1507370cb408d53e527c4411de88079adf7f2972, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (cited by hash; not copied). This project is not endorsed by the authors.

Both claims fail independently: the first fails unconditionally in the ideal independent-random-function model at `p = 1`, and the second fails unconditionally for concrete SHA-256 under the literal tweak sets of Definition 4.12 (pp. 39-40) and Appendix D.1 (p. 104).

## 1. Ideal-model separation at `p = 1` (refuting exact equality and the "artifact" claim)

In the independent-random-function model, a stand-alone Stage-1 adversary `A_1` commits to its single challenge `(T_1, m_1)` before receiving any information about the uniformly sampled hidden parameter `P in {0,1}^128` (`N = 2^128`), whereas the collection oracle `Th_lambda(P, ., .)` leaks `P`-dependent evaluations at a disjoint tweak `T_0 != T_1` before `A_1` commits. Consequently, exact equality across all resource budgets is false in the ideal model, and a nonzero parameter-guessing allowance is structurally necessary (this refutes the ideal-model justification without claiming an assumption-free disproof of fixed SHA-256 or tightness of Lemma 4.1's exact constants).

### 1.1 Length-preserving `F = Th_1` (`SM-TCR` and `SM-DSPR`, `p = 1`, `q_lambda = 2`)

Let `F : P x T x {0,1}^128 -> {0,1}^128` with `|P| = |M| = |N| = N = 2^128` and `|T| = 2^176`.

- **Universal stand-alone upper bound (all `xi`, even `xi = infinity`, classical or quantum):** While sampling `F`, for each fixed `(T_1, m_1) in T x M`, the indicators `X_P(T_1, m_1) := 1[exists m* != m_1 : F(P, T_1, m*) = F(P, T_1, m_1)]` over `P in P` are `N` i.i.d. `Bernoulli(mu)` random variables with `mu = 1 - (1 - 1/N)^(N-1) = 1 - 1/e + O(1/N) ~= 0.632121`. Let `G` be the event over the sampling of `F` that every `(T_1, m_1)` satisfies `|(1/N) * sum_P X_P(T_1, m_1) - mu| <= 2^-58`. By two-sided Hoeffding's inequality and a union bound over all `|T| * N = 2^304` pairs:
  `Pr_F[not G] <= 2 * 2^304 * exp(-2 * 2^128 * 2^-116) = 2^305 * exp(-2^13) < 2^-11500`.
  Conditioned on any fixed truth table `F in G`, even with `xi = infinity`, `A_1` receives zero information about uniform `P` before outputting `(T_1, m_1)`. Therefore:
  - `SM-TCR`: `Pr_P[win | F] <= mu + 2^-58`, so averaging over `F` gives `InSec^{sm-tcr}(F; xi, 1) <= 1 - 1/e + 2^-57 ~= 0.63212`.
  - `SM-DSPR`: `triv(F) = Pr_P[X_P(T_1, m_1) = 1 | F] >= mu - 2^-58`, so `succ(F) - triv(F) <= 1 - (mu - 2^-58) = 1/e + 2^-58 + O(2^-128)`, giving `InSec^{sm-dspr}(F; xi, 1) <= 1/e + 2^-57 ~= 0.36788`.

- **Collection-oracle attack (`p = 1`, `q_lambda = 2`):** In Stage 1, `A_1` queries `z_0 = F(P, T_0, 0^128)` and `z_1 = F(P, T_0, 0^127 || 1)` at any valid `T_0 != T_1`, uniquely identifying `P` with probability `>= 1 - 2^-128`.
  - For `SM-TCR`: recover `P` and find a collision `(m_1, m_1*)` on `F(P, T_1, .)` in Stage 1, challenge `(T_1, m_1)`, and output `(1, m_1*)` in Stage 2. Classically, `2^128 + O(1)` queries recover `P`, and `Q_col` queries on `T_1` fail to collide with probability `<= exp(-Q_col(Q_col-1)/(2N))`: `Q_col = 2^67` gives failure `~= e^-32 ~= 2^-46.17` (`Succ >= 1 - 2^-45`), and `Q_col = 2^68` gives failure `~= e^-128 ~= 2^-184.7` (`Succ >= 1 - 2^-127`). Quantumly, fixed-iteration Grover recovers `P` in `~= pi * 2^64 < 2^65.7` queries and `r`-repetition BHT (`r = 100`, cost `O(r * 2^42.7)`) yields `InSec^{sm-tcr}(F in Th_lambda; xi ~= 2^65.7, 1, 2) >= 1 - 2^-99 >> 0.63212` (gap `~= 1/e ~= 0.3679`).
  - For `SM-DSPR` (separate resource accounting): classically (`xi = 2^129 + O(1)`), recover `P` in `2^128` queries, scan `F(P, T_1, .)` on all `2^128` inputs to pick a unique image (`X_P(T_1, m_1) = 0`), submit `(T_1, m_1)`, and output `(1, b = 0)` (`Adv >= 1 - 2^-127 >> 0.36788`, gap `~= 0.6321`). Quantumly (`xi = O(2^64 log N)`), recover `P` in `~= pi * 2^64` queries and test `O(1)` random candidates `m_1` via amplified Grover search (`O(2^64 log(1/delta))` per test) to certify `X_P(T_1, m_1) = 0`, achieving `Adv >= 1 - O(delta) >> 0.36788`.

### 1.2 Adaptive classical proof on compressing `H = Th_2` (instantiated by `UXMSS-1` / `BXMSS-1`)

For `H = Th_2` (`|M| = 2^256`, `|N| = N = 2^128`), `p = 1`, `q_lambda = 2`, and classical query budget `xi = alpha * N` with `alpha in [2^-30, 1]`:

- **Collection lower bound:** `A_1` tests `alpha * N - 2^67` distinct `P'` without replacement against `(z_0, z_1)` (recovering `P` with linear probability `alpha - 2^-61`), then runs a `2^67`-query birthday search on `T_1` (failure `~= e^-32 ~= 2^-46.17`), achieving `>= alpha - 2^-45` (e.g., `>= 0.5000` at `xi = 2^127`).
- **Universal adaptive stand-alone upper bound:** Fix `A_1`'s random tape without loss of generality, let `Q_1` (`|Q_1| = xi_1 <= xi`) be `A_1`'s distinct adaptive Stage-1 queries before outputting `(T_1, m_1)`, and let `S_{P'} := {m' != m_1 : (P', T_1, m') in Q_1}`. Let `C_{P'} in {0, 1}` indicate whether `Q_1|_{P'}` contains any same-tweak collision.
  - *Subcase (a), `C_P = 1`:* Let `M_{P'}` be the number of Stage-1 queries to `P'` up to and including its first collision (or all Stage-1 queries to `P'` if `C_{P'} = 0`), so `sum_{P'} M_{P'} <= xi` deterministically. Set `K := sqrt(N)`. At most `xi / K` parameters have `M_{P'} >= K`. For every fresh adaptive query `t <= xi` to a parameter `P_t` with `< K` prior queries, conditioned on the prior transcript `F_{t-1}`, `H(P_t, T_t, m_t)` is uniform on `{0,1}^128` and hits an earlier output at `(P_t, T_t)` with probability `< K / N`; summing over `t = 1..xi` yields `E_H[sum_{P': M_{P'} < K} C_{P'}] < xi * K / N`. Hence `E_H[sum_{P'} C_{P'}] <= 2 * xi / sqrt(N)`. Since `P` is uniform and independent of `(Q_1, H|_{Q_1}, (T_1, m_1))`, dividing by `N` gives `Pr[C_P = 1] <= 2 * xi / N^(3/2) = 2 * alpha / sqrt(N)`.
  - *Subcase (b), `C_P = 0`:* Let `U_P := {H(P, T_1, m') : m' in S_P}` (`|U_P| <= |S_P|`) and `q_2 := xi - xi_1`. If `(P, T_1, m_1) not in Q_1`, then `y_1 = H(P, T_1, m_1)` is fresh and uniform independent of `(Q_1, H|_{Q_1}, P)`: it hits `U_P` with probability `u_P := |U_P| / N <= |S_P| / N`, and given `y_1 not in U_P`, each of `A_2`'s at most `q_2` fresh Stage-2 queries (plus 1 final verification evaluation on `m*` if unqueried) hits `y_1` independently with probability `1/N`. Thus:
    `Pr[win and C_P = 0 | Q_1, H|_{Q_1}, P] <= u_P + (1 - u_P) * (1 - (1 - 1/N)^(q_2 + 1)) <= 1 - (1 - 1/N)^(q_2 + 1) + (|S_P| / N) * (1 - 1/N)^(q_2 + 1)`.
    If `(P, T_1, m_1) in Q_1` with `C_P = 0`, no `m' in S_P` collides with `m_1`, so the same bound holds. Taking expectation over independent uniform `P`, using `E_P[|S_P|] <= xi_1 / N` and `1 - (1 - 1/N)^xi_1 >= xi_1 / (2N) >= xi_1 / N^2` for `xi_1 <= xi <= N`, gives `Pr[win and C_P = 0] <= 1 - (1 - 1/N)^(xi + 1) <= 1 - e^(-alpha) + (alpha + 1) / N`.
  - Summing (a) and (b) gives `InSec^{sm-tcr}(H; alpha * N, 1) <= 1 - e^(-alpha) + 2 * alpha / sqrt(N) + (alpha + 1) / N < 1 - e^(-alpha) + 2^-62` (at `xi = 2^127`: `<= 0.3935` vs. collection `>= 0.5000`, gap `+0.1065`).

This directly targets SHRINCS's admissible `UXMSS-1` and `BXMSS-1` structures (`PIN-R1-sa` Section 2.5), where `L = 2` and `q_3 = I = 1` literally instantiate Conjecture 4.1 at `p = 1` in Theorems 4.1 and 4.2.

## 2. Literal refutation of Section 5.4 via SHA-256 Merkle-Damgard prefix overlap

Definition 4.12 (pp. 39-40) and Appendix D.1 (`Definition D.1`, p. 104) leave no ambiguity about permitted tweak sets:

> Each member is defined on a tweak set T_{m_i} subseteq T, by default all of T

SHRINCS security-analysis research drafts by the authors named in the repository README, https://github.com/SHRINCS/Security-Analysis/tree/1507370cb408d53e527c4411de88079adf7f2972, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (cited by hash; not copied). This project is not endorsed by the authors.

Definition 4.12 restricts only `H_grind` to `T_g` (addresses of type `SF_WOTS_C_GRIND` with zero bytes `10..21`), while `Th_10` (`T_k`, 160B), `Th_32` (`T_sf`, 512B), and `Th_35` (`T_sl`, 560B) admit every tweak in `T` (reiterated on p. 40 for `Th_{2 u l_sf}`).

Because `H_grind` drops bytes `10..21` of `ADRS` (`SHRINCS.md` L1011-1022, `impl/shrincs.py` L480-496) whereas `Th_10`/`Th_32`/`Th_35` absorb all 22 bytes (`impl/shrincs.py` L400-445):

- `H_grind(P, T_g, md, ctr)` pads to exactly 128 bytes (2 SHA-256 blocks): Block 1 is `P || 0^48`, and Block 2 is `T_g[0:10] || md || 0^4 || toByte(ctr, 2) || 0x80 || 0^7 || toByte(896, 8)` in the PDF's 112-byte layout (or `0^8`, `0^3`, `toByte(928, 8)` in R1 `impl/shrincs.py`'s 116-byte layout). Let `h2` be the untruncated 256-bit SHA-256 digest of these two blocks.
- Choosing the distinct tweak `T_other := T_g[0:10] || md[0:12] != T_g` (for any `md[0:12] != 0^12`) and message `M(md, ctr, Z) := md[12:32] || pad_ctr_mdpad || Z` makes Blocks 1-2 of `Th_10/Th_32/Th_35(P, T_other, M)` **bit-for-bit identical** to the full padded input of `H_grind(P, T_g, md, ctr)`, so `Th_m(P, T_other, M) = G_Z(h2)` for a public SHA-256 suffix `G_Z`.

**Consequence:** Section 5.4's statement that distinct tweaks produce distinct SHA-256 inputs is unconditionally false for concrete SHA-256 under Definition 4.12. Even modeling SHA-256's compression function as a perfectly ideal random compression function (no SHA-256 related-input distinguisher), querying `Th_10` via the collection oracle on `M` distinct `(md_i, 0)` (with `md_i[0:12] != 0^12`) under two suffixes `Z_0 != Z_1` plus a third suffix `Z_2` on matching pairs (`+O(1)` queries, eliminating 256-bit false positives down to `2^-128`) finds true 256-bit `h2`-collisions at **`xi = 0` own evaluations** (`q_lambda = 2M + O(1)`):

- `SM-TCR` (`p = 1, xi = 0`): strictly beats stand-alone `2^-128` at `q_lambda = 2^66 + O(1)` (win probability `~= 3 * 2^-128`) and reaches `>= 1 - e^-1` at `q_lambda = 2^129.5 + O(1)`.
- `S-TCR(Prop)` (`p = 1, xi = 0`): a true `h2`-collision satisfies the sum-240 predicate independently with exact probability `p_240 ~= 0.015226 ~= 2^-6.037`, beating stand-alone `<= 2^-128` at `q_lambda = 2^69 + O(1)` (win probability `~= 2^-127.04`) and reaching `p_240 * (1 - e^-1) ~= 0.00963 >> 2^-128` at `q_lambda = 2^129.5 + O(1)` (reaching `>= 1 - e^-1` once `p >= 66`).

This does not break SHRINCS signatures on the wire because SHRINCS invokes `Th_10/Th_32/Th_35` only on their Table 2 address types.

## 3. Conditional `Table 5` shifts when replacing Conjecture 4.1 with Lemma 4.1

Because Definitions 4.15-4.16 execute the forger's Stage 1 inside Stage 1 of every collection reduction, `xi_1` can reach `xi`. Replacing Conjecture 4.1 term-by-term with Lemma 4.1 (retaining Conjecture 3.1 and Table 6's conjectured quantum `SM-DSPR` row) adds `+76 * xi / 2^64` (quantum) and `+38 * xi / 2^128` (classical) to Theorem 4.2, and `+162 * xi / 2^64` (undoubled `e = 1` quantum), `+324 * xi / 2^64` (Eq. 10 doubled `e = 1/2` quantum), and `+81 * xi / 2^128` (classical) to Theorem 4.1:

| Conditional bound (`Table 5`) | Added linear term | Original `log2(xi*)` | With Lemma 4.1 | Shift |
| --- | ---: | ---: | ---: | ---: |
| Full scheme, quantum minimum (`e = 1`) | `+162 * xi / 2^64` | `58.02` (`58.0192`) | `56.23` (`56.2275`) | `-1.79` bits |
| Full scheme, quantum half-exponent (`e = 1/2`, doubled) | `+324 * xi / 2^64` | `57.17` (`57.1652`) | `55.25` (`55.2495`) | `-1.92` bits |
| Stateful (`Theorem 4.2`), quantum minimum | `+76 * xi / 2^64` | `59.29` (`59.2931`) | `57.41` (`57.4120`) | `-1.88` bits |
| Full scheme, classical | `+81 * xi / 2^128` | `121.47` (`121.4731`) | `120.56` (`120.5636`) | `-0.91` bits |
| Stateful, classical | `+38 * xi / 2^128` | `122.75` (`122.7521`) | `121.75` (`121.7521`) | `-1.00` bit |

These shifts concern conditional upper bounds, not reductions in attack complexity against SHRINCS signatures.

## 4. Verification and suggested repair

The zero-dependency Python 3 script `findings/FND-000745/evidence/verify_conjecture_4_1.py` verifies:
1. Exact SHA-256 equality `Th_m(P, T_other, M) == G_Z(h2)` for `m in {160, 512, 560}` (`Th_10`, `Th_32`, `Th_35`) on both the PDF 112-byte and R1 `impl/shrincs.py` 116-byte `H_grind` layouts.
2. Exact leading-term `Table 5` threshold shifts listed above.
3. Small-domain (`N = 64`, `p = 1`, `q_lambda = 2`) Monte Carlo illustration of the `SM-TCR` and `SM-DSPR` separation (`0.6090` vs `0.9970`, and `0.3910` vs `0.9940` over 4,000 trials).

**Suggested repair:**
1. Restrict each collection member's tweak set `T_{m_i}` in Definition 4.12 and Appendix D.1 strictly to its Table 2 address types (eliminating the `H_grind -> Th_10/32/35` prefix overlap).
2. Restrict Conjecture 4.1 to adversaries with `xi_1 = 0` (or retain an explicit parameter-guessing term), and investigate applying Lemma C.9 once before `GAME.0` to pay a single `+2 * xi_1 / 2^64` decoupling cost instead of 162-324 per-reduction penalties.
