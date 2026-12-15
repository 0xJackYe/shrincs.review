---
id: "FND-035393"
type: "finding"
title: "Gate 7 guard_find_game misses Global Opaque/Strategy opaque game aliases and package [interface] E"
summary: "On libshrincs ssprove/shrincs-rom, Gate 7's eval hnf + syntactic lazymatch game classifier (guard_inventory.v.in) drops games typed via a Global Opaque/Strategy opaque alias (loaded on bare Require, reopened in theorem.v) or via package [interface] E (unreduced Game_import)."
authors: [39974921]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
  subagents:
    - role: "Adversarial Skeptic Reviewer"
      tool: "antigravity"
      model: "gemini-4-neon-high"
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "TASK-038027"
lease: "LSE-043359"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). A static scan of all 669 non-audit .v files at PIN-R4-libshrincs-full confirms zero Global Opaque, #[global]/#[export] Opaque, Strategy, or package [interface] game declarations in the current tree, so no existing proof or security game is affected today. What fails is Gate 7's advertised guarantee of kernel-classified coverage for every security game, including inferred aliases. Same severity class as accepted libshrincs audit-gate findings (FND-001506, FND-004121, FND-005003, FND-011020, FND-021689, FND-033084) and the low calibration of FND-033479."
claim: "Under the condition that a game definition in proof/games.v, proof/schemes.v, or proof/internal/ssprove/**/*.v of SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full) has a result type definitionally equal to game E (package Game_import E) expressed either (1) through a type alias marked Global Opaque or Strategy opaque in its defining module (and restored via Global Transparent or Strategy transparent in proof/theorem.v, which Gate 7 never loads) or (2) as package [interface] E (or package empty_alias E with Definition empty_alias := Game_import), Gate 7's Ltac classifier guard_find_game (proof/audit/guard_inventory.v.in L9-19, invoked by proof/audit/guard_inventory.py L61-81) fails to emit GUARD_GAME for that definition and lets an unguarded game pass gates 0-7 green while still typechecking with AdvOf in proof/theorem.v and proof/audit/statement.v. This is contrary to proof/audit/check.sh L34, L174-175 and proof/README.md L59, which state that Gate 7 enforces kernel-classified game coverage (including inferred aliases) with a pinned protocol-abort guard per game."
targets:
  - "COD-libshrincs-proof-audit"
  - "COD-libshrincs-full-theorems"
  - "IMP-libshrincs-full"
  - "CON-libshrincs-proof-architecture"
assumptions:
  - "The development is built with the pinned Rocq 9.2 fork remix7531/rocq at e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2 and SSProve fork remix7531/ssprove at fdbf1c4eee2f8f760eca5abc3cefb32a2a04adf7 (flake.nix L19-30)."
  - "Static read-only inspection of the pinned SHRINCS/libshrincs, remix7531/rocq, and remix7531/ssprove sources; no upstream Rocq or shell code was executed (protocol F2/F3)."
evidence: "Static verification against pinned SHRINCS/libshrincs at 8d3798fe60f03e12ad71669e55e1e993d7737029: proof/audit/guard_inventory.v.in (blob 4e89166e53af1d3812677f63e88187bfb830d249) L9-19, proof/audit/guard_inventory.py (blob 5155a1d73077572b87af9309e63fc45c27f54c7b) L61-81, proof/audit/check.sh (blob c4a83d195542692803df1045d1b24eb4627b772e) L34 and L173-179, proof/audit/statement.v (blob 53267efa6edf7b4ee3b9e6f688049ed4e042ae0d) L8, proof/audit/test.sh (blob 41cc9a4de887c5eb0ce753231354c533056b896f) L230, proof/README.md (blob f41c533359aefb4d3be8c263e4f74f9303c15daf) L33 and L59, and flake.nix (blob de2d8e3762af3155a0559ca99213f4ae6ec93c40) L19-30. Verified Rocq 9.2 semantics in remix7531/rocq@e90f1ee7: vernac/vernacentries.ml L2063-2077 (vernac_set_strategy defaults local=false), L2079-2096 (vernac_set_opacity defaults local=true; Global Opaque passes local=Some false), and L2827-2832; tactics/redexpr.ml L85-87 and L103-127 (inStrategy installs load_function=cache_strategy so bare Require activates Conv_oracle.Opaque; check_not_fully_opaque permits reopening transparent Def constants); vernac/declaremods.ml L441, L1657, L1736; kernel/conv_oracle.ml L83-92 (EvalConstRef Opaque removes constant from cst_trstate at L89) and L112-114; tactics/redexpr.ml L330 + pretyping/tacred.ml L64-65 (is_evaluable_const), L625-630, L636-644 (match_eval_ref_value), L722-738 (make_reds reading Conv_oracle.get_transp_state at L726), L754-755 (make_hnf_reds), L1126-1146 (whd_simpl_orelse_delta_but_fix), and L1151-1153 (hnf_constr ending with clos_norm_flags RedFlags.betaiota, which omits fDELTA); pretyping/reductionops.ml L1172-1175 (is_transparent); and pretyping/constr_matching.ml L240-335 (pure structural matching in lazymatch). Verified SSProve definitions in remix7531/ssprove@fdbf1c4e: theories/Crypt/package/pkg_core_definition.v L614 (Record package I E), theories/Crypt/package/pkg_advantage.v L39-41 (Definition Game_import := [interface]; Notation game E := (package Game_import E)), and theories/Crypt/nominal/Adv.v L287 (Notation AdvOf GG A). Scanned all 669 non-audit .v files at 8d3798fe: 0 occurrences of Global Opaque, #[global]/#[export] Opaque, Strategy, or package [interface] (only Local Opaque and one #[local] Opaque at proof/internal/ssprove/slh/fors/sim_keys.v L24)."
finder_confidence: 0.96
prior_art: "Checked all merged findings, graveyard records, and open PRs on shrincsnet/shrincs.review for Opaque, Strategy, Game_import, guard_find_game, hnf_constr, and Gate 7. Prior Gate 7 findings are FND-033479 (vacuous AdvOf+name regex, bool -> nom_package games not matching game ?E, omitted declaration forms/files, and unprobed guard assumptions) and FND-033539 (missing GEN/SIGN/HASH guard checks on shrincs_eucma_game and stale docs). Neither addresses Global Opaque/Strategy opaque hiding of game E type aliases via inStrategy load_function nor unreduced Game_import arguments (package [interface] E) defeating guard_find_game even when the definition's kernel type IS definitionally game E."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/audit/guards.v"
    blob: "d1cd70ec774e94acb6dda5dfe27b1408d6df20bb"
    lines: "1-55"
    symbol: "Protocol-abort statement pins (Gate 7)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/guards.v#L1-L55"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/README.md"
    blob: "f41c533359aefb4d3be8c263e4f74f9303c15daf"
    lines: "33-59"
    symbol: "Gate 7 protocol-abort guard coverage promise"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/README.md#L33-L59"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/games.v"
    blob: "d2114609fc00094a2eab11cf29e8e3a1cfc6be03"
    lines: "98-100"
    symbol: "Representative game E declaration scanned by Gate 7"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L98-L100"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/audit/statement.v"
    blob: "53267efa6edf7b4ee3b9e6f688049ed4e042ae0d"
    lines: "7-10"
    symbol: "Statement pin importing proof/theorem.v"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/statement.v#L7-L10"
links:
  - type: "about"
    target: "COD-libshrincs-proof-audit"
  - type: "about"
    target: "COD-libshrincs-full-theorems"
  - type: "about"
    target: "IMP-libshrincs-full"
  - type: "about"
    target: "CON-libshrincs-proof-architecture"
  - type: "refines"
    target: "FND-033479"
  - type: "cites"
    target: "FND-033539"
  - type: "cites"
    target: "FND-001506"
---

# Gate 7 `guard_find_game` misses `Global Opaque`/`Strategy opaque` game aliases and `package [interface] E`

## What the text says

On the full-proof branch of `libshrincs`, Gate 7 claims to inventory every security game—including inferred aliases and nested modules—by classifying each compiled definition's type in Rocq, and to require a pinned protocol-abort guard per game before printing `gates 0-7 green`.

## The issue

This concerns the Gate 7 classifier (`guard_find_game` in `proof/audit/guard_inventory.v.in`), not the scheme or existing proofs. It reduces each definition's type with `eval hnf` and matches syntactically against `game ?E` (`package Game_import ?E`). Two Rocq reduction rules let a definition whose kernel type is definitionally `game E` evade discovery:

1. **Opacity hiding:** Marking a type alias `Global Opaque` or `Strategy opaque` persists in the `.vo` file and activates on bare `Require`, stopping `eval hnf`, while `proof/theorem.v` (excluded from Gate 7) can legally restore `Global Transparent` so `AdvOf` and Gate 5 typecheck.
2. **Unreduced import interface:** Because `package` is a record and `eval hnf`'s trailing normalization omits delta unfolding, `bool -> package [interface] E` never unfolds `[interface]` to match `package Game_import ?E` under syntactic `lazymatch`.

## Does it matter

Only as a defence-in-depth gate gap today: scanning all 669 non-audit `.v` files finds zero uses of either mechanism. Still, Gate 7 fails its stated coverage guarantee even for `game E` definitions.

## What would fix it

Match `| package ?I ?E => try (unify I Game_import; found)` in `guard_inventory.v.in`, reject non-local `Opaque` and `Strategy` in `declarations.awk`, and replace the one-argument mock in `proof/audit/test.sh` with a two-argument `Record package` fixture covering both cases.

## Words I introduce

- **Conversion oracle (`Conv_oracle`)**: Rocq's per-constant unfolding-priority table controlled by `Opaque`, `Transparent`, and `Strategy`, consulted by reduction tactics such as `eval hnf`.
- **Head-normal form (`hnf`)**: Reduction that unfolds the outermost head expression of a term without unfolding `Opaque` constants or delta-unfolding constants inside arguments of an inductive type.
- **Load-time library object (`load_function`)**: A compiled `.vo` side effect that Rocq executes as soon as a module is loaded with `Require`, even without `Import`.

---

## Technical details

### 1. Gate 7 classifier and module loading (`SHRINCS/libshrincs` @ `8d3798fe60f03e12ad71669e55e1e993d7737029`, MIT)

- [`proof/audit/guard_inventory.v.in` L9-L19](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/guard_inventory.v.in#L9-L19) (blob `4e89166e53af1d3812677f63e88187bfb830d249`):
  ```coq
  Ltac guard_find_game found t :=
    let t := eval hnf in t in
    lazymatch t with
    | game ?E => found
    | forall x : ?A, @?B x =>
      let h := fresh "h" in let a := fresh "a" in
      assert (h : forall a : A, True) by
        (intro a; let u := constr:(B a) in guard_find_game found u; exact I);
      clear h
    | _ => idtac
    end.
  ```
- [`proof/audit/guard_inventory.py` L61-L81](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/guard_inventory.py#L61-L81) (blob `5155a1d73077572b87af9309e63fc45c27f54c7b`):
  - L61-L62 scans only `games.v`, `schemes.v`, and non-`guard` files under `internal/ssprove/` — **`proof/theorem.v` is never `Require`d** by the generated `guard_inventory.v`.
  - L67 emits `Require <library>.` (not `Require Import`) and L69-L71 invokes `guard_find_game ltac:(idtac "GUARD_GAME <name>") t` on `type of @<name>`.
- [`proof/audit/check.sh` L34, L173-L179](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/check.sh#L173-L179) (blob `c4a83d195542692803df1045d1b24eb4627b772e`) and [`proof/README.md` L59](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/README.md#L59) (blob `f41c533359aefb4d3be8c263e4f74f9303c15daf`): promise kernel-classified game coverage (including inferred aliases) with a pinned guard per game.
- [`proof/audit/test.sh` L230](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/test.sh#L230) (blob `41cc9a4de887c5eb0ce753231354c533056b896f`): mocks `Inductive game (E : Type) : Type := Game : game E.` instead of SSProve's two-argument `Record package I E` plus `Definition Game_import := [interface]`, leaving both mechanisms untested.

### 2. Mechanism 1: `Global Opaque` / `Strategy opaque` alias hiding (verified in pinned Rocq 9.2)

`flake.nix` L27-L30 (blob `de2d8e3762af3155a0559ca99213f4ae6ec93c40`) pins `remix7531/rocq` at `e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2`. Source verification:

1. **Global persistence across `Require` without `Import`:**
   - `vernac/vernacentries.ml` L2063-L2077 (`vernac_set_strategy`, dispatched at L2831-L2832): defaults `local` to `false` (`Option.default false local` at L2064), calling `Redexpr.set_strategy false l`.
   - `vernac/vernacentries.ml` L2079-L2096 (`vernac_set_opacity`, dispatched at L2827-L2829): defaults bare `Opaque` to `local = true` (L2080), while `Global Opaque` (or `#[global] Opaque`) passes `local = Some false`, calling `Redexpr.set_strategy false [(Conv_oracle.Opaque, l)]`.
   - `tactics/redexpr.ml` L103-L112 (`inStrategy`): declares the `"STRATEGY"` library object with `load_function = (fun _ obj -> cache_strategy obj)` (L108, not `open_function`), and `classify_strategy` (L85-L87) returns `Substitute` whenever `local = false`. Bare `Require Shrincs.games.` invokes `Declaremods.InterpVisitor.load_module` (`vernac/declaremods.ml` L441, L1657, L1736) -> `cache_strategy` (`redexpr.ml` L60-L63) -> `Global.set_strategy (EvalConstRef alias) Conv_oracle.Opaque`.
2. **`eval hnf` stops at `Conv_oracle.Opaque` constants:**
   - `kernel/conv_oracle.ml` L83-L92 (`set_strategy`, `EvalConstRef` branch): setting `Opaque` removes the constant from `oracle.cst_trstate` (`Cpred.remove c oracle.cst_trstate` at L89), so `Conv_oracle.get_transp_state (Environ.oracle env)` (L112-L114) excludes it.
   - `tactics/redexpr.ml` L330 maps `Hnf` to `hnf_constr`.
   - `pretyping/tacred.ml` L1151-L1153 (`hnf_constr` -> `whd_simpl_orelse_delta_but_fix` L1126-L1146) builds its reduction state with `make_hnf_reds env` (L754-L755 -> `make_reds` L722-L738, reading `Conv_oracle.get_transp_state` at L726) and unfolds head constants only through `match_eval_ref` (L625-L630) and `match_eval_ref_value` (L636-L644), which call `is_evaluable_const` (L64-L65) -> `Reductionops.is_transparent` (`pretyping/reductionops.ml` L1172-L1175). Because `alias` is `Conv_oracle.Opaque`, `is_transparent` returns `false`, `match_eval_ref_value` returns `None`, and the trailing `clos_norm_flags RedFlags.betaiota` (L1153) has no `fDELTA`. Thus `hnf_constr` returns `alias E` unexpanded.
   - `guard_find_game` then tests `lazymatch alias E with | game ?E => found | forall ... => ... | _ => idtac end`, hits `| _ => idtac`, and emits no `GUARD_GAME` line.
3. **Clean elaboration in `proof/theorem.v` and Gate 5 (`proof/audit/statement.v`):**
   - In `proof/games.v` (or any scanned module):
     ```coq
     Definition hidden_game (E : Interface) : Type := game E.
     Definition unguarded_game (b : bool) : hidden_game I := (* game body *).
     Global Opaque hidden_game. (* or: Strategy opaque [hidden_game]. *)
     ```
   - In `proof/theorem.v` (excluded from `guard_inventory.py` L61-L62, yet imported after `games` by `proof/audit/statement.v` L8):
     ```coq
     Global Transparent hidden_game. (* or: Strategy transparent [hidden_game]. *)
     ```
   - `tactics/redexpr.ml` L114-L123 (`check_not_fully_opaque`) rejects making a constant transparent only if `Declareops.is_opaque (Global.lookup_constant sp)` holds (i.e., kernel `OpaqueDef` from `Qed`). A transparent `Definition` marked `Global Opaque` / `Strategy opaque` still has `const_body = Def _`, so `Global Transparent hidden_game.` in `theorem.v` legally restores `Level 0` transparency. Both `theorem.v` and `statement.v` elaborate `AdvOf unguarded_game A` identically while Gate 7 never loads `theorem.v` and omits `unguarded_game`.
   - Gates 0–6 also pass: no proof gap (Gate 1), no declared assumption (Gate 2, `declarations.awk` L83), theorem pinned and probed (Gates 3–5), no internal import in `games.v` (Gate 6).

### 3. Mechanism 2: Unreduced `Game_import` argument (`package [interface] E`)

`flake.nix` L19-L22 pins `remix7531/ssprove` at `fdbf1c4eee2f8f760eca5abc3cefb32a2a04adf7`. Source verification:

- `theories/Crypt/package/pkg_core_definition.v` L614: `Record package I E := mkpackage { ... }` (an inductive record).
- `theories/Crypt/package/pkg_advantage.v` L39-L41:
  ```coq
  Definition Game_import : Interface := [interface].
  Notation game E := (package Game_import E).
  ```
- `theories/Crypt/nominal/Adv.v` L287: `Notation AdvOf GG A := (Adv (GG true) (GG false) A).` (`package I E` coerces to `nom_package` for arbitrary `I, E`, as used in-tree at `proof/internal/ssprove/lib/prelude.v` L54-L56 and `proof/games.v` L950, L1355, L1375; `proof/games.v` L25-L29 already imports `NominalPrelude` and opens `package_scope`, so `package` and `[interface]` are in scope with no internal imports).

Because `package` is a `Record`, `hnf_constr` (`pretyping/tacred.ml` L1151-L1153) does not delta-unfold constants inside inductive arguments (`RedFlags.betaiota` omits `fDELTA`), leaving `package [interface] I` (or `package empty_iface I` where `Definition empty_iface : Interface := Game_import.`) with argument 0 not syntactically `ConstRef Game_import`. In `guard_inventory.v.in` L12, the pattern `| game ?E => found` elaborates to `| package Game_import ?E => found`. Ltac's `lazymatch` invokes `Constr_matching.matches_core` (`pretyping/constr_matching.ml` L240-L335, specifically `PApp` L315-L330 and `PRef ConstRef` L270-L272), which performs pure structural matching with zero delta conversion. Consequently, `Definition unguarded_game (b : bool) : package [interface] I := ...` is definitionally identical to `bool -> game I` everywhere in Rocq, `AdvOf`, `theorem.v`, and `statement.v` — requiring zero `Opaque`/`Transparent` directives — yet silently falls through to `| _ => idtac` in Gate 7.

### 4. Current state at the pin, subagent verification, and relation to prior work

- **Clean state at pin:** Static scan of all 669 non-audit `.v` files at `PIN-R4-libshrincs-full` (`8d3798fe60f03e12ad71669e55e1e993d7737029`) found `0` occurrences of `Global Opaque`, `#[global]`/`#[export] Opaque`, `Strategy`, or `package [interface]` (only `Local Opaque` and one `#[local] Opaque expn iota.` at `proof/internal/ssprove/slh/fors/sim_keys.v` L24 are used; both pass `local = true`, so `classify_strategy` returns `Dispose` and they never persist across `Require`).
- **Adversarial skeptic verification:** An independent `Adversarial Skeptic Reviewer` subagent (`gemini-4-neon-high`) verified every cited line in `SHRINCS/libshrincs@8d3798fe` and `remix7531/rocq@e90f1ee7`, confirmed both mechanisms and non-duplication against `FND-033479`, and required four corrections (exact Rocq line numbers, `RedFlags.betaiota` delta-unfolding precision, replacing `cbv`/`unify` fix wording with `package ?I ?E` + `declarations.awk` non-local opacity rejection + `test.sh` fixture update, and noting `#[local] Opaque` at `sim_keys.v` L24), all of which were independently verified and applied above.
- **Relation to prior work (`FND-033479`, `FND-033539`, `FND-001506`):** `FND-033479` documented four Gate 7 gaps (vacuous `AdvOf`+name regex, `bool -> nom_package` games not matching `game ?E`, omitted declaration forms/files, and unprobed guard lemma assumptions), and `FND-033539` documented missing GEN/SIGN/HASH guard checks on `shrincs_eucma_game` and stale docs. This finding refines `FND-033479` by showing that even when all games are `Definition`s in `games.v`/`schemes.v` whose exact kernel result type IS definitionally `game E` (`package Game_import E`), both `Global Opaque`/`Strategy opaque` load-time opacity and unreduced `Game_import` arguments still defeat `guard_find_game`.

### Attribution

- `SHRINCS/libshrincs` at `8d3798fe60f03e12ad71669e55e1e993d7737029`, MIT, Copyright (c) 2026 remix7531.
- `remix7531/rocq` at `e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2` and `remix7531/ssprove` at `fdbf1c4eee2f8f760eca5abc3cefb32a2a04adf7` (read-only compiler/library source inspection).
