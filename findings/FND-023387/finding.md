---
id: "FND-023387"
type: "finding"
title: "Claim 4.11 repeats 17,920 top-tree PRF addresses per stateless signature and omits signing-time caching"
summary: "In SHRINCS-Security-Analysis.pdf (Section 4.8, p. 62), Claim 4.11 defines reduction B_1 as querying its PRF oracle wherever key generation calls PRF and claims queries are pairwise distinct; stateless signing re-derives all 17,920 top-tree secrets per signature."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Wave 24A Deep Mathematical Auditor SA-PDF"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-027281"
pins:
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Algorithms 1-2 (pp. 26-27), Theorem 4.1 (p. 47), Section 4.8 Claim 4.11 and Remark 4.9 (p. 62)"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: "about"
    target: "PIN-R1-sa"
  - type: "about"
    target: "SPC-sa-main"
finding_type: "math"
claim: "In SHRINCS-Security-Analysis.pdf (PIN-R1-sa) Section 4.8 (p. 62), the proof of Claim 4.11 (GAME.0 -> GAME.1) and Remark 4.9 exhibit two proof gaps in reduction B_1: (1) B_1 is specified as querying its PRF oracle only wherever key generation would invoke PRF(SK.seed, ADRS), omitting signing-time PRF derivations for lower hypertree layers and FORS leaves (Algorithms 1-2, pp. 26-27), even though KeyGen computes only the top XMSS tree (layer d-1 = 4, tree 0) and the FXMSS tree; and (2) when B_1 forwards signing-time PRF evaluations to its oracle without caching, the proof's claim that B_1's oracle queries are pairwise distinct (and Remark 4.9's once-per-derived-element count q_1) is false because every stateless signature re-computes the top XMSS tree, repeating all 2^9 * 35 = 17,920 SL_WOTS_TW_PRF addresses on every stateless signature (out of 5 * 17,920 + 10 * 2^13 = 171,520 PRF calls per stateless signature), plus repeated lower-layer XMSS subtrees and FORS leaves on colliding signatures."
targets: ["PIN-R1-sa", "SPC-sa-main"]
claimed_severity: "medium"
severity_argument: "Matches medium severity in policy/severity.yaml: a concrete proof gap in the first game hop (GAME.0 -> GAME.1, Claim 4.11) of Theorem 4.1 (the main SHRINCS EU-CMA proof). Without an explicit address-keyed cache inside B_1, either signing-time stateless secret derivations are omitted or B_1 issues repeated PRF oracle queries that violate both its pairwise-distinctness assertion and its distinct-element query count q_1 (the Lean formalization had to add an explicit CachedPRF wrapper to close this gap)."
assumptions:
  - "Evaluated statically against SHRINCS-Security-Analysis.pdf (SHA-256 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138) at PIN-R1-sa (commit 1507370cb408d53e527c4411de88079adf7f2972)."
  - "No upstream code or Lean proofs were executed; all arithmetic was verified with clean-room Python."
  - "PIN-R1-sa is licensed CC-BY-4.0, so all descriptions paraphrase the text without verbatim upstream quotations."
evidence: "Direct inspection of SHRINCS-Security-Analysis.pdf Algorithms 1-2 (pp. 26-27), Theorem 4.1 (p. 47), Section 4.8 Claim 4.11 and Remark 4.9 (p. 62), plus exact PRF-call arithmetic for SHRINCS stateless parameters (d = 5, h' = 9, l_sl = 35, k = 10, a = 13) and cross-check against PIN-R1-sa-lean-1 CachedPRF documentation."
finder_confidence: 0.98
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs for Claim 4.11, Remark 4.9, CachedPRF, and repeated PRF queries. FND-017742 covers omitted ~2^61 simulation time in Claims 4.11-4.12, Remark 4.9's tweakable-hash-only misstatement, and Theorem 4.2's t_sim bound; FND-012355 covers a comment symbol typo in CachedPRF.lean. Neither reports Claim 4.11's omitted signing-time derivations or 17,920 repeated top-tree PRF oracle queries per stateless signature."
---

## What the text says

In Section 4.8 of the security analysis (page 62), Claim 4.11 replaces every secret-key element derived via `PRF(SK.seed, ADRS)` with a uniform value. Reduction `B_1` queries its PRF oracle wherever key generation invokes `PRF`, claims those queries are pairwise distinct under unique addressing, and Remark 4.9 counts one oracle query per derived secret element (`q_1`).

## The issue

Key generation (Algorithm 1, page 26) derives only the FXMSS tree and the top XMSS layer (`512 * 35 = 17,920` secrets). Every stateless signature (Algorithm 2) re-derives all `17,920` top-layer secrets plus lower XMSS layers and FORS leaves (`171,520` `PRF` calls per signature). Restricting `B_1` to key generation misses signing-time derivations, whereas forwarding signing calls without a cache repeats at least `17,920` addresses on every stateless signature.

## Does it matter

Yes. An uncached reduction violates Claim 4.11's pairwise-distinctness assertion and Remark 4.9's once-per-element query count on the very first stateless signature, leaving a gap in Theorem 4.1's first hop.

## What would fix it

Specify in Claim 4.11 that `B_1` routes all key-generation and signing `PRF(SK.seed, ADRS)` calls through an address-keyed cache, querying its oracle at most once per distinct `ADRS` (matching footnote 11's lazy cache for `PRF_msg` in Claim 4.12).

## Words I introduce

None. All terms (`PRF`, `ADRS`, `XMSS`, `FORS`, `WOTS-TW`, `GAME.0`, `GAME.1`, `B_1`) come directly from the paper.

## Technical details

### 1. Exact Location in `SHRINCS-Security-Analysis.pdf` (`PIN-R1-sa`)

- **Algorithm 1 (`SHRINCS.KeyGen`, p. 26):** Computes `PK.sl` as the root of the top hypertree layer (`layer = d - 1`, `tree = 0`) and `PK.sf` as the FXMSS root. It does not derive lower-layer XMSS trees (`layer = 0 .. d - 2`) or FORS leaves.
- **Algorithm 2 (`SHRINCS.Sign`, p. 26) & Section 2.7 (pp. 23–24):** On each stateless signature, `slh.sign` derives the selected FORS leaves and regenerates all `d` XMSS subtrees along the selected hypertree path, including the full top-layer XMSS tree (`layer = d - 1`, `tree = 0`).
- **Section 4.8 (`GAME.0 -> GAME.1`, Claim 4.11 and Remark 4.9, p. 62):** Describes `B_1` as querying its PRF oracle wherever key generation invokes `PRF(SK.seed, ADRS)`, asserts that all oracle queries are pairwise distinct because of unique addressing, and states that `B_1` makes one query per derived secret element (`q_1`).

### 2. Concrete Counterexample and Exact Query Counts

For the pinned SHRINCS stateless parameters (`d = 5`, `h' = 9`, `l_sl = 35`, `k = 10`, `a = 13`):

1. **Key generation (`KeyGen`):** Derives `2^9 * 35 = 17,920` distinct `SL_WOTS_TW_PRF` addresses for the top XMSS tree (plus the `L * l_sf` FXMSS leaf chains).
2. **Each stateless signature (`q_s^sl >= 1`):** Evaluates:
   - `d * 2^{h'} * l_sl = 5 * 512 * 35 = 89,600` WOTS-TW secret derivations, including the exact same `17,920` top-layer addresses already queried in `KeyGen`.
   - `k * 2^a = 10 * 8,192 = 81,920` FORS secret derivations.
   - Total: `171,520` `PRF(SK.seed, ADRS)` calls per stateless signature.
3. **Failure at `q_s^sl = 1`:**
   - Under the literal text (replacing `PRF` calls only during key generation), `B_1` never replaces the `153,600` lower-layer XMSS and FORS `PRF` calls executed during signing.
   - Under the intended reading (forwarding all `PRF` calls in `KeyGen` and `Sign` to the oracle without a cache), `B_1` repeats all `17,920` top-layer addresses on the very first stateless signature (`q_s^sl = 1`), directly violating pairwise distinctness; across repeated stateless signatures, colliding lower-layer XMSS subtrees and FORS leaves repeat additional addresses as well.

### 3. Independent Corroboration and Clean Fix

- The author-side Lean formalization (`PIN-R1-sa-lean-1`) independently identified this gap in `lean/DEVIATIONS.md` (§4.6 and §7.1 item 2) and repaired it by adding an explicit caching wrapper (`Shrincs/CachedPRF.lean`) proving that caching repeated oracle inputs preserves PRF advantage at zero cost.
- Footnote 11 on the exact same page (p. 62) already specifies lazy caching for `PRF_msg` in Claim 4.12 (`GAME.1 -> GAME.2`). Adding the symmetric one-sentence caching specification to `B_1` in Claim 4.11 closes the gap completely without changing any numerical security bound.

### 4. Reproducible Clean-Room Verification Script

```python
d, h_prime, l_sl, k, a = 5, 9, 35, 10, 13
top_tree_prf = (2 ** h_prime) * l_sl
fors_prf = k * (2 ** a)
per_stateless_sig_prf = d * top_tree_prf + fors_prf
assert top_tree_prf == 17_920
assert fors_prf == 81_920
assert per_stateless_sig_prf == 171_520
print(f"top_tree={top_tree_prf}, fors={fors_prf}, per_sig={per_stateless_sig_prf}")
```

### 5. Provenance

Static PDF inspection of `SHRINCS-Security-Analysis.pdf` (pp. 26–27, 47, 62), clean-room Python verification, and deduplication against `upstream/main` (`findings/`, `graveyard/`, and open PRs) were performed with `antigravity` (`gemini-4-neon-high`).
