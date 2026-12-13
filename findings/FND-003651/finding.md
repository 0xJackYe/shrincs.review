---
id: "FND-003651"
type: "finding"
title: "Family-B PORS Octopus breaks early on idx==0, collapsing EUF-CMA"
summary: "Across Family-B C, C++, Rust, spec, and shrincs-lock, pors_octopus and pors_pk_from_sig exit early on len(I)==1 && idx==0, certifying internal left-spine nodes on 55.88% of SHRINCS-B/L sigs and causing WOTS+C key reuse (~81-103 bits lost, independent of FND-002081)."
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
  - pin: "PIN-R1-famB-c"
    path: "src/pors_fp.c"
    lines: "161-164"
    symbol: "pors_octopus (premature left-spine break)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L161-L164"
  - pin: "PIN-R1-famB-c"
    path: "src/pors_fp.c"
    lines: "435-438"
    symbol: "pors_pk_from_sig (premature left-spine break)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L435-L438"
  - pin: "PIN-R1-famB-cpp"
    path: "src/pors_fp.cpp"
    lines: "129-132"
    symbol: "pors_octopus (premature left-spine break)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L129-L132"
  - pin: "PIN-R1-famB-cpp"
    path: "src/pors_fp.cpp"
    lines: "436-439"
    symbol: "pors_pk_from_sig (premature left-spine break)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L436-L439"
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "158-160"
    symbol: "pors_octopus (premature left-spine break)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L158-L160"
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "734-745"
    symbol: "pors_pk_from_sig (premature left-spine break and PORS_PK hash)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L734-L745"
  - pin: "PIN-R1-famB-rs"
    path: "src/shrincs.rs"
    lines: "516-607"
    symbol: "verify_stateless"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/shrincs.rs#L516-L607"
  - pin: "PIN-R1-famB-rs"
    path: "tests/SHRINCS-L_pass.rsp"
    lines: "5-14"
    symbol: "SHRINCS-L stateless PASS KAT count=0"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/tests/SHRINCS-L_pass.rsp#L5-L14"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "134-138"
    symbol: "pors_octopus (early break in spec)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L134-L138"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "339-372"
    symbol: "pors_pkFromSig (no early break in spec)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L339-L372"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/a-grinding-complexity.tex"
    lines: "175-182"
    symbol: "Appendix A expected grinding iterations (2,526,130)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/a-grinding-complexity.tex#L175-L182"
  - pin: "PIN-R1-famB-lock"
    path: "contracts/shrincs-lock/Cargo.toml"
    lines: "7-10"
    symbol: "shrincs-rs 1.1.0 dependency"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/contracts/shrincs-lock/Cargo.toml#L7-L10"
  - pin: "PIN-R1-famB-lock"
    path: "contracts/shrincs-lock/src/main.rs"
    lines: "268-275"
    symbol: "shrincs_verify::<SHRINCS_B> call"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/contracts/shrincs-lock/src/main.rs#L268-L275"
links:
  - type: "about"
    target: "PIN-R1-famB-c"
  - type: "about"
    target: "PIN-R1-famB-cpp"
  - type: "about"
    target: "PIN-R1-famB-rs"
  - type: "about"
    target: "PIN-R1-famB-spec"
  - type: "about"
    target: "PIN-R1-famB-lock"
  - type: "about"
    target: "CON-pors-fp"
  - type: "about"
    target: "CON-shrincs-family-b"
  - type: "cites"
    target: "FND-001676"
finding_type: "sec"
claim: "Across all four core Family-B repositories (`PIN-R1-famB-c` @ `345b0a64`, `PIN-R1-famB-cpp` @ `7643d953`, `PIN-R1-famB-rs` @ `f597f799`, `PIN-R1-famB-spec` @ `85e77944`) and downstream consumer `PIN-R1-famB-lock` (`d9326f52`, depending on `shrincs-rs 1.1.0`), `pors_octopus` terminates its bottom-up level loop (`current_lvl` in `0..B-1`) whenever `len(I) == 1 && I[0].idx == 0` without checking `current_lvl == B - 1`, and all three implementations repeat this exact early break in `pors_pk_from_sig`. Because every left-spine node `(h, 0)` for `h < B` has horizontal index `0`, whenever all `K` selected PORS+FP leaves lie inside any leftmost subtree `(h_stop, 0)` with `h_stop < B` (including subsets lying strictly inside its right child `(h_stop - 1, 1)`), the loop drops `B - h_stop` upper right-sibling nodes and hashes internal subtree node `Node(h_stop, 0)` instead of root `Node(B, 0)` under `PORS_PK`. Forced pruning (`|A| <= M_MAX`) amplifies this defect to `55.8806%` of valid `SHRINCS-B`/`SHRINCS-L` stateless signatures (`1.5221x` grinding inflation) and `19.2868%` of `SHRINCS-B32` signatures, causing `70.2953%` (`SHRINCS-B/L`) and `31.4520%` (`SHRINCS-B32`) of colliding bottom-layer XMSS leaves to sign distinct 16-byte `pors_pk` digests under the same one-time WOTS+C keypair — completely independently of PR #2812 (`FND-002081`, holding on leaf `J = 0` today and on every leaf after `FND-002081` is fixed). Within the spec's stated stateless signing budgets (`Q = 2^20` for SHRINCS-B/L, `Q = 2^32` for SHRINCS-B32), observing colliding leaves enables universal fresh-message EUF-CMA forgery via WOTS+C forward chain extension without any PORS secrets in `~2^31.4` trials (`SHRINCS-B`, ~96 bits lost), `~2^24.4` trials (`SHRINCS-B32`, ~103 bits lost), and `~2^46.4` hashes (`SHRINCS-L`, ~81-82 bits lost). Independently, `PIN-R1-famB-spec` (`9-pors.tex` L136-137 vs L339-369) omits the early break in `pors_pkFromSig`, creating an internal spec contradiction where a literal implementation of `pors_pkFromSig` attempts to read 16 bytes past the 1,584-byte `pors_sig` boundary (or rejects the signature) on the official passing KAT `SHRINCS-L_pass.rsp` count=0 (`h_stop = 23/24`, `|A_bug| = 91 <= 91`, `|A_true| = 92 > 91`)."
targets:
  - "PIN-R1-famB-c"
  - "PIN-R1-famB-cpp"
  - "PIN-R1-famB-rs"
  - "PIN-R1-famB-spec"
  - "PIN-R1-famB-lock"
  - "CON-pors-fp"
  - "CON-shrincs-family-b"
claimed_severity: "high"
severity_argument: "Row relied on (`policy/severity.yaml`): `high`, 'A core property fails, but only under significant conditions that the spec nevertheless permits; or a claimed security level is wrong by a large margin; or a referenced implementation fails a core property in its normal use.' Stateless EUF-CMA unforgeability collapses by ~81-103 bits below the 128-bit target within the specification's stated stateless signing budgets (`Q = 2^20` for SHRINCS-B/L, `Q = 2^32` for SHRINCS-B32) across all three core Family-B implementations (`shrincs-c`, `shrincs-cpp`, `shrincs-rs 1.1.0`), `famB-spec`, and downstream verifier `shrincs-lock`, completely independently of `FND-002081`. Calibrated at `high` (not `critical`), matching Family-B `sec` finding `FND-002081` (PR #2812), because Family B is a separate review lane from Bitcoin P2MR and the forgery requires observing a bottom-layer XMSS leaf collision across multiple stateless signatures."
assumptions:
  - "The adversary observes stateless signatures generated under one Family-B public key within the specification's stated signing budgets (`Q = 2^20` for SHRINCS-B/L with `2^24` bottom leaves; `Q = 2^32` for SHRINCS-B32 with `2^32` bottom leaves); 50% collision probability is reached at 5,752 signatures (SHRINCS-B/L) or 137,589 signatures (SHRINCS-B32)."
  - "The verifier follows any of the pinned Family-B implementations (`shrincs-c`, `shrincs-cpp`, `shrincs-rs 1.1.0`, or `shrincs-lock`), where `verify_stateless` passes the `pors_pk` recovered by `pors_pk_from_sig` straight into layer-0 `xmss_pk_from_sig` without checking against a fixed PORS root."
  - "Even after PR #2812 (`FND-002081`, `tree_addr = 0` vs `J`) is fixed so signing and verification use identical PORS tree addresses, the premature left-spine break remains intact and drives the full ~81-103 bit security collapse."
evidence: "Primary-source citations across all five pins, exact brute-force-verified combinatorial dynamic programming over all C(T, K) subsets, balanced PORS+WOTS+C forgery work analysis, and empirical replay of official PASS KAT `PIN-R1-famB-rs/tests/SHRINCS-L_pass.rsp` count=0 in standalone zero-dependency Python 3 script `findings/FND-003651/evidence/verify_famb_pors_octopus_break.py` (Python 3.12.3, exit 0). Static reading and Python analytical/KAT verification only; no upstream C/C++/Rust binary was built or executed."
finder_confidence: 0.99
prior_art: "Checked `upstream/main` @ `49e5157e` (`1,253` files under `findings/` and `graveyard/`, `525` files under `reviews/`, `1,320` task files), live PRs on `shrincsnet/shrincs.review` through PR #3949 (2026-12-13 05:19 UTC), and upstream issue/PR lists for `BlockstreamResearch/shrincs-c`, `BlockstreamResearch/shrincs-cpp`, `BlockstreamResearch/shrincs-specification`, `XuJiandong/shrincs-rs`, and `XuJiandong/shrincs-lock`: zero duplicates. Explicitly distinct from PR #2812 (`FND-002081`, which covers only `tree_addr = 0` vs `J` in `shrincs_sign_stateless` and whose own evidence script copied the premature `idx == 0` break without recognizing it as a bug; `FND-003651` fires at `J = 0` today and persists at full `high` severity after `FND-002081` is fixed). Also distinct from PR #2940 (`FND-002273`, B32 true-Octopus grinding count vs Appendix A), PR #3159 (`TASK-003876`/`GRV-001531`, `famB-rs` panic/UB check), PR #3822 & PR #3826 (`TASK-003887`, `shrincs-lock` check), PR #3247 (`FND-002703`, unsorted sampler), PR #3680 (`FND-003222`, `blk = min_blk - 1`), merged `FND-001676` (16B vs 32B digest), PR #2917 (`FND-002256`), and PR #1757/#2980 (stateless signature length)."
task: "unsolicited-finding"
lease: "LSE-004553"
---

# Family-B PORS+FP Octopus loop breaks early on left-spine nodes (`idx == 0`), collapsing stateless EUF-CMA security by 81–103 bits

## Summary of the bug

In Family-B SHRINCS (`PIN-R1-famB-c`, `PIN-R1-famB-cpp`, `PIN-R1-famB-rs`, `PIN-R1-famB-spec`, and downstream CKB lock verifier `PIN-R1-famB-lock`), the PORS+FP Octopus Merkle ascent loops `current_lvl` from `0` to `B - 1` (`B = 24` for `SHRINCS-B`/`SHRINCS-L`, `B = 17` for `SHRINCS-B32`). At the end of each level iteration, `pors_octopus` (in all three implementations and `9-pors.tex` L136-137) and `pors_pk_from_sig` (in all three implementations, though omitted in `9-pors.tex` L339-369) check whether only one active node remains **and its horizontal index is `0`**, and immediately `break` out of the loop—**without checking that `current_lvl == B - 1`**.

Because every node along the leftmost spine `(h, 0)` for `1 <= h < B` has horizontal index `0`, any PORS+FP signature whose `K` selected leaves all fall inside a leftmost subtree `(h_stop, 0)` for `h_stop < B` exits early at height `h_stop`:

1. `pors_octopus` omits the `B - h_stop` upper right-sibling nodes `(h_stop, 1), ..., (B - 1, 1)`, shrinking the authentication set by `B - h_stop` nodes (`|A_bug| = |A_true| - (B - h_stop)`).
2. Forced pruning (`|A| <= M_MAX`) heavily amplifies this premature-stop event, admitting index sets that fail `|A_true| <= M_MAX`.
3. `pors_pk_from_sig` feeds the internal left-spine node `Node(h_stop, 0)` (rather than the tree root `Node(B, 0)`) into `PORS_PK = Tw(PK.seed, ADRS_PORS_PK, Node(h_stop, 0))`.
4. `shrincs_sign_stateless` signs that height-dependent `PORS_PK` under the bottom-layer XMSS **one-time WOTS+C keypair** at leaf `J`, and `verify_stateless` (`famB-rs/src/shrincs.rs` L516-607) passes the recovered `PORS_PK` directly into layer-0 `xmss_pk_from_sig` with no fixed-root check.

Thus a single PORS+FP tree `J` produces multiple distinct 16-byte `PORS_PK` digests depending on the stopping height `h_stop`, causing one-time WOTS+C key reuse on colliding bottom-layer XMSS leaves—completely independently of PR `#2812` (`FND-002081`, which concerns `tree_address = 0` vs `J` in `shrincs_sign_stateless`).

---

## Primary-source citations (zero code copied)

* `PIN-R1-famB-c` (`BlockstreamResearch/shrincs-c` @ `345b0a64`): `src/pors_fp.c` L161-164 (`pors_octopus` early break on `I_len == 1 && I[0].b == 0`) and L435-438 (`pors_pk_from_sig` early break on `I_len == 1 && I[0].idx == 0`).
* `PIN-R1-famB-cpp` (`BlockstreamResearch/shrincs-cpp` @ `7643d953`): `src/pors_fp.cpp` L129-132 (`pors_octopus`) and L436-439 (`pors_pk_from_sig`).
* `PIN-R1-famB-rs` (`XuJiandong/shrincs-rs` `1.1.0` @ `f597f799`): `src/pors_fp.rs` L158-160 (`pors_octopus`), L734-745 (`pors_pk_from_sig` early break feeding `I[0].val` directly into `PORS_PK`), and `src/shrincs.rs` L516-607 (`verify_stateless`).
* `PIN-R1-famB-spec` (`BlockstreamResearch/shrincs-specification` @ `85e77944`): `shrincs_spec/content/9-pors.tex` L136-137 (`pors_octopus` includes the early break) vs L339-372 (`pors_pkFromSig` omits the early break); `4-params.tex` L10-34 & `1-motivation.tex` L15,29 (stated budgets `Q = 2^20` for SHRINCS-B/L and `Q = 2^32` for SHRINCS-B32); `a-grinding-complexity.tex` L179 (`E[iterations] = 2,526,130`, matching the true no-break DP `2,526,129.84` and proving the spec intended no early break).
* Downstream consumer `PIN-R1-famB-lock` (`XuJiandong/shrincs-lock` @ `d9326f52`): `contracts/shrincs-lock/Cargo.toml` L9 (`shrincs-rs = "1.1.0"`) and `contracts/shrincs-lock/src/main.rs` L271 (`shrincs_verify::<SHRINCS_B>`).

---

## Exact combinatorial probabilities and EUF-CMA forgery analysis

For each stopping height `h` in `1..B`, the subsets terminating at `(h, 0)` are precisely those with all `K` leaves inside `(h, 0)` and at least one leaf inside its right child `(h - 1, 1)`—covering **both** `j_L >= 1, j_R >= 1` (strict LCA `(h, 0)`) **and** `j_L = 0, j_R = K` (all `K` leaves in `(h - 1, 1)`, which emits `(h - 1, 0)` and promotes to `(h, 0)` at `current_lvl = h - 1`). Exact combinatorial dynamic programming (brute-force checked across 6 small left-filled trees in `evidence/verify_famb_pors_octopus_break.py`) gives:

| Parameter Set | `(T, B, K, M_MAX)` | Budget `Q` (`N = 2^hsl`) | True vs Buggy `E[trials]` | `Pr[h_stop < B \| pass]` | `Pr[h1 != h2 \| same J]` | 50% Reuse Threshold | Expected Compromised Leaves at `Q` (`>=2` / `>=3` digests) | Balanced Forgery Work |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`SHRINCS-B`** | `(9245141, 24, 6, 91)` | `2^20` (`2^24`) | `2,526,129.84` vs `1,659,626.01` (`1.5221x`) | **`55.8806%`** (`h=24: 44.12%`, `23: 26.45%`, `22: 14.61%`, `21: 9.62%`, `20: 4.15%`, `19: 0.96%`, `18: 0.08%`) | **`70.2953%`** | `5,752` sigs (`0.55%` of `Q`) | `22,220.2` (`214.7` with `>=3`) | **`~2^31.4`** trials (~96 bits lost) |
| **`SHRINCS-L`** | `(9245141, 24, 6, 91)` | `2^20` (`2^24`) | `2,526,129.84` vs `1,659,626.01` | **`55.8806%`** | **`70.2953%`** | `5,752` sigs | `22,220.2` (`214.7` with `>=3`) | **`~2^46.4`** hashes (~81-82 bits lost) |
| **`SHRINCS-B32`** | `(109571, 17, 11, 111)` | `2^32` (`2^32`) | `74,454.84` vs `68,878.09` (`1.0810x`) | **`19.2868%`** (`h=17: 80.71%`, `16: 18.42%`, `15: 0.86%`) | **`31.4520%`** | `137,589` sigs (`0.0032%` of `Q`) | `420,038,515.3` (`3.44M` with `>=3`) | **`~2^24.4`** trials (~103 bits lost) |

### Fresh-message forgery procedure (independent of `FND-002081`)

1. Collect stateless signatures within the spec's budget `Q` until one or more bottom-layer XMSS leaves `J` reveal WOTS+C signatures on `>= 2` (or `>= 3`) distinct `PORS_PK` digests from distinct stopping heights `h_1 != h_2` (already occurs at `J = 0` today and across every leaf after `FND-002081` is fixed).
2. For any arbitrary unqueried target message `m*`, grind a public randomizer `R*` offline until `H_msg_pors(R*, pk, m*)` selects a compromised leaf `J` with `|A_bug| <= M_MAX`.
3. Fill `pors_sig` with arbitrary attacker-chosen bytes (no PORS secret keys needed) and vary those bytes while testing WOTS+C counter `ctr*` until the resulting constant-sum digit vector `d*` dominates the coordinate-wise minimum of the observed vectors (`d*_i >= min_u d^(u)_i` for all `i`, `sum(d*) == SWN`).
4. Advance each WOTS+C chain forward from the revealed minimum value, attach the observed valid XMSS/hypertree authentication path for leaf `J`, and output a valid stateless signature on `m*` accepted by `shrincs_verify` across `shrincs-c`, `shrincs-cpp`, `shrincs-rs`, and `shrincs-lock`.

---

## Empirical check against official PASS KAT (`SHRINCS-L_pass.rsp` count=0)

Replaying `PIN-R1-famB-rs/tests/SHRINCS-L_pass.rsp` count=0 (`SHRINCS-L stateless mlen=33`, `result = Pass`) confirms the defect in an official passing test vector:

* Derived sorted PORS+FP indices: `[1752653, 2628973, 2642370, 3447712, 4438537, 4438538]` — all 6 lie inside left-spine subtree `(23, 0)` (leaf count `2^22 + s = 5,050,837`).
* With the premature break, `pors_octopus` stops at `h_stop = 23 / 24` with `|A_bug| = 91 <= M_MAX = 91` (`32 + (6 + 91) * 16 = 1,584` bytes = exact `PORS_SIGN_LEN`).
* Without the premature break (matching `famB-spec` `pors_pkFromSig` at `9-pors.tex` L339-369), `|A_true| = 92 > M_MAX = 91`: a literal implementation of `9-pors.tex:358` attempts to read a 92nd sibling at bytes `[1584..1600]` past the 1,584-byte `pors_sig` buffer (causing either a 16-byte buffer overrun in bounds-unchecked code or a decoding/verification failure on an official PASS KAT).

---

## Suggested remediation

Remove the premature `len(I) == 1 && I[0].idx == 0` break from `pors_octopus` and `pors_pk_from_sig` across `PIN-R1-famB-c` (`src/pors_fp.c` L161-164, L435-438), `PIN-R1-famB-cpp` (`src/pors_fp.cpp` L129-132, L436-439), `PIN-R1-famB-rs` (`src/pors_fp.rs` L158-160, L734-736), and `PIN-R1-famB-spec` (`shrincs_spec/content/9-pors.tex` L136-137), update `PIN-R1-famB-lock` to the patched `shrincs-rs`, and regenerate affected KAT vectors (`SHRINCS-L_pass.rsp` count=0).

## Evidence

Run the zero-dependency Python 3 verification script:

```sh
python3 findings/FND-003651/evidence/verify_famb_pors_octopus_break.py
```

## Attribution

- `BlockstreamResearch/shrincs-c` at `345b0a64ce8d00c16c35952375dea6d13ec48c85`, https://github.com/BlockstreamResearch/shrincs-c/tree/345b0a64ce8d00c16c35952375dea6d13ec48c85, license none. Not copied into this repository.
- `BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d`, https://github.com/BlockstreamResearch/shrincs-cpp/tree/7643d9530c568f8671b21b9502e51bd9722b2e8d, CC0-1.0. Not copied into this repository.
- `XuJiandong/shrincs-rs` at `f597f7990635e626f0d550fd2ef45decfc6fb2c6`, https://github.com/XuJiandong/shrincs-rs/tree/f597f7990635e626f0d550fd2ef45decfc6fb2c6, CC0-1.0. Not copied into this repository.
- `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83`, https://github.com/BlockstreamResearch/shrincs-specification/tree/85e77944bed51e1f6d1e029827932acda3ab4f83, CC0-1.0. Not copied into this repository.
- `XuJiandong/shrincs-lock` at `d9326f524216acf3c6972e82ea600041631efeed`, https://github.com/XuJiandong/shrincs-lock/tree/d9326f524216acf3c6972e82ea600041631efeed, license none. Not copied into this repository.
