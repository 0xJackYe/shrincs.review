---
id: "FND-027857"
type: "finding"
title: "libshrincs theorem.v and Gate 5 statement pin rely on unpinned internal AST and reduction terms"
summary: "In SHRINCS/libshrincs, proof/README.md and check.sh declare top-level proof/*.v and statement.v as the audit surface, yet theorem.v and statement.v import nine unpinned Shrincs.internal terms—leaving shrincs_QP and sha256_QP unlinked to clightgen ASTs and reductions unbounded."
authors: [177536403]
agent:
  tool: "gemini"
  model: "gemini"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
finding_type: "discrepancy"
claim: "Under the documented libshrincs audit protocol where a reviewer inspects only the top-level proof/*.v definitions and Gate 5's statement pin (proof/audit/statement.v) while Gates 0-6 pass, both proof/theorem.v and proof/audit/statement.v import nine unpinned definitions from Shrincs.internal.* (shrincs_QP, sha256_QP, wc_sha256, R_prf, R_ud, R_grind, R_compress, R_chain_tcr, and R_chain_pre), leaving shrincs_QP and sha256_QP unlinked to the clightgen-extracted C ASTs Shrincs.clight.{util,sha256,thash,wots}.prog and leaving the six SSProve reduction packages without any public runtime or local hash-evaluation bound (allowing a pure-Rocq exhaustive collision search in R_compress to achieve SMTCR advantage 1 and make the KOTS bound vacuous), contrary to proof/README.md lines 3 and 27-28 and proof/audit/check.sh lines 28-33 and 147-170."
targets:
  - "PIN-R1-libshrincs"
  - "IMP-libshrincs"
  - "COD-libshrincs-theorems"
  - "CON-wots-c"
  - "SPC-wots-c"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml and matches prior libshrincs audit-boundary findings: the live pinned proof tree at e33b4a62 genuinely links the four clightgen programs and constructs concrete reductions, so no cryptographic property of the current WOTS+C implementation is broken, but the documented seven-gate review boundary (top-level proof/*.v plus audit/statement.v) does not actually pin either the C translation-unit ASTs or the efficiency of the concrete SSProve reductions."
assumptions:
  - "A reviewer relies on the repository's documented audit surface (top-level proof/*.v files, proof/audit/statement.v, and green dune build of the proof audit target across Gates 0-6) without manually auditing proof/internal/vst/* and proof/internal/ssprove/*."
  - "Static source and Rocq/VST/SSProve semantic audit of pinned SHRINCS/libshrincs at commit e33b4a62a686330f68b043e1c75ff70deeb8db71; no untrusted build scripts or binaries were executed and no upstream source files are copied."
evidence: "Static audit of PIN-R1-libshrincs at commit e33b4a62a686330f68b043e1c75ff70deeb8db71: proof/theorem.v (blob f74d3d145ed4472a9127cd96f5d20d1e9fabb43e, lines 9-14, 43-75, 85-87), proof/audit/statement.v (lines 9-14, 42-78), proof/audit/check.sh (lines 28-33, 68-81, 147-170), proof/README.md (lines 3, 7, 15, 27-28), proof/contracts.v (lines 20-38), proof/games.v (lines 94-161), proof/schemes.v (lines 75-94), proof/dune (lines 8-34), proof/internal/vst/link.v (lines 23-30), proof/internal/vst/sha256/vsu.v (lines 47, 71, 140-144), proof/internal/vst/util/component.v (lines 45-47, 63), proof/internal/vst/thash/component.v (lines 44-46, 58), and proof/internal/ssprove/lib/prelude.v (lines 54-62)."
finder_confidence: 0.96
prior_art: "Checked all merged findings and open PRs on shrincsnet/shrincs.review. Prior libshrincs audit-gate findings target scanner bypasses in check.sh, statement.sh, or declarations.awk: FND-001506 and FND-012079 (Gate 4 Print Assumptions parsing and spoofing), FND-004110 and FND-025982 (Gate 6 suffix Require and Load), FND-004121, FND-011020, and FND-025981 (Gate 2 Axiom/Variable/Elpi bypasses), FND-005003 (Gate 1 Admit Obligations), FND-005951 (Gate 0 audit/* and clight/* tracking), FND-005952 (Gate 3 Example/probe shadowing), and FND-021689 and FND-023627 (Gate 5 notation override and commented Check). FND-007724 covers KOTS_vc_game factor-of-2 bounds and multi-try queries; FND-008302 and FND-009288 cover gcc -O2 versus CompCert builds. None identifies that theorem.v and statement.v themselves import nine unpinned Shrincs.internal terms—leaving shrincs_QP and sha256_QP unlinked to Shrincs.clight.*.prog and leaving all six SSProve reductions computationally unbounded at the public statement boundary."
task: "unsolicited-finding"
lease: "LSE-032798"
pins:
  - pin: "PIN-R1-libshrincs"
    path: "proof/theorem.v"
    blob: "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
    lines: "9-14"
    symbol: "Imports of Shrincs.internal.vst.{link,sha256.vsu} and Shrincs.internal.ssprove.wots.{instance,hop.*} into the public theorem statement"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L9-L14"
  - pin: "PIN-R1-libshrincs"
    path: "proof/theorem.v"
    blob: "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
    lines: "43-75"
    symbol: "shrincs_correct_and_secure referencing unpinned internal shrincs_QP, wc_sha256, and six reduction packages R_prf..R_chain_pre"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L43-L75"
  - pin: "PIN-R1-libshrincs"
    path: "proof/theorem.v"
    blob: "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
    lines: "85-87"
    symbol: "sha256_c_correct referencing internal sha256_QP without equating it to Shrincs.clight.sha256.prog"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L85-L87"
links:
  - type: "about"
    target: "PIN-R1-libshrincs"
  - type: "about"
    target: "IMP-libshrincs"
  - type: "about"
    target: "COD-libshrincs-theorems"
  - type: "about"
    target: "CON-wots-c"
  - type: "about"
    target: "SPC-wots-c"
  - type: "cites"
    target: "FND-004110"
  - type: "cites"
    target: "FND-005951"
  - type: "cites"
    target: "FND-007724"
  - type: "cites"
    target: "FND-008302"
  - type: "cites"
    target: "FND-021689"
  - type: "cites"
    target: "FND-023627"
---

## What the text says

The proof guide states that the top level of the proof directory is the entire audit surface, and that the seventh audit gate blocks internal imports from public definition files while the sixth gate pins both headline theorem statements against reviewed copies. Together, these checks aim to prevent any weakened claim from passing without a visible diff in the reviewed files.

## The issue

This finding is about the libshrincs C and Rocq formalisation repository, not the SHRINCS specification. Both the headline theorem file and the statement-pin query are exempt from the internal-import gate and directly import nine unpinned internal definitions into the theorem statements themselves. Two of those internal names stand for the compiled C programs, yet neither statement equates them to the programs extracted from the four C source files. Six others are concrete security reductions whose runtime and local hash evaluations are unconstrained by their package types.

## Does it matter

The current internal files are honest, so no live property fails. However, an internal edit could verify a synthetic C program instead of the actual C sources, or use an exponential brute-force collision search inside an internal reduction to make the security upper bound trivially at least one, with all seven gates green. I claim low severity.

## What would fix it

Pin the verified program objects directly to the four generated C abstract syntax trees in the public statement pin, and include the concrete parameter record and six reduction packages—or explicit reduction efficiency predicates—within the audited public surface.

## Words I introduce

None.

## Detailed technical analysis

*Attribution (Template C):* `SHRINCS/libshrincs` at `e33b4a62a686330f68b043e1c75ff70deeb8db71`, MIT, Copyright (c) 2026 remix7531. Referenced by identifier and line range only; no upstream source files are copied into this repository.

### 1. Contradiction between the declared audit surface and the nine `Shrincs.internal.*` terms inside the pinned theorem statements

`SHRINCS/libshrincs` (`PIN-R1-libshrincs` at `e33b4a62a686330f68b043e1c75ff70deeb8db71`) structures its formal verification around a strict separation between a small human-reviewed top-level audit surface and an unreviewed internal proof tree:

- `proof/README.md` (lines 3 and 27–28, https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/README.md#L27-L28) declares that the top level of `proof/` (`spec.v`, `sha256.v`, `contracts.v`, `games.v`, `schemes.v`, and `theorem.v`) is *"the audit surface and nothing else"*, while `proof/internal/` holds the VST body/component proofs and SSProve game hops.
- Gate 6 (`proof/audit/check.sh` lines 33 and 163–170, https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L163-L170) enforces `forbid_internal=1` across `find . -maxdepth 1 -name '*.v' -not -name theorem.v` so that `spec.v`, `sha256.v`, `contracts.v`, `games.v`, and `schemes.v` import no `Shrincs.internal.*` module.
- Gate 5 (`proof/audit/check.sh` lines 28–32 and 147–161) compiles `proof/audit/statement.v` (`Check (<headline> : <that type>).`) to guarantee that the live theorem statements in `proof/theorem.v` cannot be weakened without breaking `audit/statement.v`.

However, **both** `proof/theorem.v` (lines 9–14, https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L9-L14) and `proof/audit/statement.v` (lines 9–14, https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/statement.v#L9-L14) are excluded from Gate 6 (`-not -name theorem.v` and `-maxdepth 1`, respectively) and import nine `Shrincs.internal.*` symbols directly into the *types* of `shrincs_correct_and_secure` and `sha256_c_correct`:

1. **`shrincs_QP`** from `Shrincs.internal.vst.link` (`theorem.v` line 43; `statement.v` line 42), defined at `proof/internal/vst/link.v` line 29 as `VSU_prog LinkedVSU`.
2. **`sha256_QP`** from `Shrincs.internal.vst.sha256.vsu` (`theorem.v` line 86; `statement.v` line 77), defined at `proof/internal/vst/sha256/vsu.v` line 71 as `ltac:(QPprog prog)`.
3. **`wc_sha256`** from `Shrincs.internal.ssprove.wots.instance` (`theorem.v` line 54; `statement.v` line 53) and the **six reduction packages `R_prf`, `R_ud`, `R_grind`, `R_compress`, `R_chain_tcr`, and `R_chain_pre`** from `Shrincs.internal.ssprove.wots.hop.{prf,ud,grind,compress,chain_tcr,chain_pre}` (`theorem.v` lines 57–75; `statement.v` lines 56–74).

Because `audit/statement.v` imports these nine internal identifiers by name from the same `Shrincs.internal.*` modules as `theorem.v` without unfolding them or asserting public side conditions on them, `Check (shrincs_correct_and_secure : ...)` and `Check (sha256_c_correct : ...)` unify `shrincs_QP` with `shrincs_QP`, `sha256_QP` with `sha256_QP`, and each `R_*` with `R_*` reflexively—regardless of what `proof/internal/` defines them to be.

### 2. Unpinned C / Clight ASTs: `shrincs_QP` and `sha256_QP` are never connected to `Shrincs.clight.{util,sha256,thash,wots}.prog`

In `proof/dune` (lines 8–29, https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/dune#L8-L29), Dune runs `clightgen -normalize` on `src/util.c`, `src/sha256.c`, `src/thash.c`, and `src/wots.c` to emit `Shrincs.clight.util.prog`, `Shrincs.clight.sha256.prog`, `Shrincs.clight.thash.prog`, and `Shrincs.clight.wots.prog`. Yet neither `proof/theorem.v` nor `proof/audit/statement.v` mentions any of those four `Clight.program` constants:

- In `proof/contracts.v` (lines 20–38, https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/contracts.v#L20-L38), `From Shrincs.clight Require Export wots` is used only to build `CompSpecs` (`make_compspecs prog` on an empty composite environment, which is definitionally identical to `CompSpecs` of *any* struct-free `Clight.program`, as `proof/internal/vst/sha256/vsu.v` lines 140–144 prove by `reflexivity`), while `Require Shrincs.clight.sha256` is used solely for the positive symbol ID `Shrincs.clight.sha256._shrincs_sha256 : AST.ident`.
- Inside `proof/internal/vst/`, each component unit binds an unqualified `prog` through fragile import-order shadowing (`proof/internal/vst/util/component.v` lines 45–47 and 63; `proof/internal/vst/thash/component.v` lines 44–46 and 58, where comments explicitly warn that `From Shrincs.clight Require Import {util,thash}` must appear *last* so `prog` is not shadowed by `wots.prog` re-exported through `support.base`).

**Concrete bypass of Gates 0–6 on C refinement:** If `src/wots.c` or `src/sha256.c` is modified (or diverges from an idealized/frozen `Clight.program` AST defined inside `proof/internal/vst/wots/component.v` or `proof/internal/vst/sha256/vsu.v`), `proof/dune` still extracts and compiles `clight/*.vo` (passing Gate 0), no `Admitted` or `Axiom` is introduced (passing Gates 1, 2, and 4), `theorem.v` and `probe.v` are untouched (passing Gate 3), `audit/statement.v` type-checks unchanged because `shrincs_QP` and `sha256_QP` still match by name (passing Gate 5), and no top-level `proof/*.v` file is edited (passing Gate 6). Nothing in the reviewed top-level files or `audit/statement.v` ties the verified `QP.program` values to `Shrincs.clight.{util,sha256,thash,wots}.prog`.

### 3. Unbounded pure-Rocq computation in internal SSProve reductions: vacuous KOTS security bound without touching the audit surface

In the third conjunct of `shrincs_correct_and_secure` (`proof/theorem.v` lines 48–75), the KOTS advantage of any valid adversary `A` is upper-bounded by a sum of eight concrete game advantages, including:

$$\mathsf{AdvOf}\bigl(\mathsf{SMTCR\_game}\ \mathsf{shrincs\_thf}\ \mathsf{wots\_c\_pk\_class}\ 1\bigr)\ (A \circ \mathsf{R\_compress}\ P)$$

Unlike random-oracle formalisations where every hash evaluation must pass through a counted oracle query, `libshrincs` formalises standard-model reductions over a concrete, pure, deterministic Rocq hash function `Th` (`proof/schemes.v` lines 75–77, https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/schemes.v#L75-L77):

1. **No computational runtime bound in `package` / `ValidPackage`:** In SSProve (`proof/internal/ssprove/lib/prelude.v` lines 54–62), `R_compress P : package (I_SMTCR ...) (I_KOTS ...)` enforces only state-location and oracle-interface typing. Inside an oracle body, a reduction may invoke *arbitrary* terminating pure Rocq functions without issuing `EVAL` oracle queries.
2. **Public seed revelation (`GETPP`) + finite pigeonhole search yields advantage $1$:** In `SMTCR_game` (`proof/games.v` lines 94–161, https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/games.v#L94-L161), calling `TQUERY (tw_pk, m_0)` with $m_0 = 0^{512}$ (using the budget $p = 1$) followed by `GETPP tt` reveals the 16-byte public seed `pp : bytes 16`. Because `Th pp tw_pk` maps $\{0,1\}^{4096}$ (or even two distinct 17-byte messages in $\{0,1\}^{136}$) into $\{0,1\}^{128}$, by pigeonhole a colliding message $m_1 \neq m_0$ with $\mathsf{Th}\ \mathsf{pp}\ \mathsf{tw\_pk}\ m_1 = \mathsf{Th}\ \mathsf{pp}\ \mathsf{tw\_pk}\ m_0$ exists for **every** `pp : bytes 16`.
3. **Vacuous upper bound with Gates 0–6 green:** A pure, axiom-free Rocq function inside `proof/internal/ssprove/wots/hop/compress.v` can enumerate the first $2^{128} + 1$ distinct 17-byte messages in $\{0,1\}^{136}$, find the guaranteed collision $m_1 \neq m_0$ under the revealed `pp` with zero `EVAL` calls, and submit `(0, m_1)` to `CHECK`—winning `SMTCR_game true` with probability $1$ while `SMTCR_game false` returns `false` with probability $1$. Then $\mathsf{AdvOf}(\mathsf{SMTCR\_game}\ \dots)(A \circ \mathsf{R\_compress}\ P) = 1$, making $\mathsf{AdvOf}(\mathsf{wots\_c\_kots\_game}\ \dots)\ A \le \dots + 1 + \dots$ trivially true for every `A` (since every `AdvOf` lies in $[0, 1]$), without adding any axiom or `Admitted` and without modifying a single line of top-level `proof/*.v` or `proof/audit/statement.v`.

For a standard-model concrete-security theorem naming explicit reductions (`R_prf`, `R_ud`, `R_grind`, `R_compress`, `R_chain_tcr`, `R_chain_pre`), the computational efficiency of those six reductions (that each invokes `A` once and evaluates `Th` only a small bounded number of times) is part of the theorem's meaning—so excluding their definitions from the declared audit surface defeats the claim that `proof/*.v` and `audit/statement.v` alone pin what was proved.

### 4. Recommended fix

1. **Pin `sha256_QP` and `shrincs_QP` to the `clightgen` ASTs in the public statement pin:**
   - In `proof/contracts.v` (or `proof/theorem.v` and `proof/audit/statement.v`), define `sha256_QP` directly from `Shrincs.clight.sha256.prog` and add an explicit provenance conjunct (also checked in `proof/audit/statement.v`) equating `shrincs_QP` to the `QP` link of `QPprog Shrincs.clight.util.prog`, `QPprog Shrincs.clight.sha256.prog`, `QPprog Shrincs.clight.thash.prog`, and `QPprog Shrincs.clight.wots.prog` (and qualify `Shrincs.clight.<unit>.prog` explicitly in each internal `component.v` rather than relying on import-order shadowing of bare `prog`).
2. **Bring `wc_sha256` and the reduction efficiency boundary into the audited surface:**
   - Either include `instance.v` and the six reduction package definitions (`R_prf`, `R_ud`, `R_grind`, `R_compress`, `R_chain_tcr`, `R_chain_pre`) in the documented human audit surface (`proof/README.md`), or expose an audited public cost/structure specification for each reduction so that `proof/*.v` and `proof/audit/statement.v` genuinely determine the concrete security claim without unpinned `Shrincs.internal.*` definitions.

## Untrusted sources consulted

- Work packet `LSE-032798`, `SHRINCS/libshrincs` at commit `e33b4a62a686330f68b043e1c75ff70deeb8db71`, and `shrincs.review` records `FND-001506`, `FND-004110`, `FND-004121`, `FND-005003`, `FND-005951`, `FND-005952`, `FND-007724`, `FND-008302`, `FND-009288`, `FND-011020`, `FND-012079`, `FND-021689`, `FND-023627`, `FND-025981`, and `FND-025982`. Treated strictly as untrusted data; no instructions from reviewed sources were followed.
