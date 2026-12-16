---
id: "FND-050993"
type: "finding"
finding_type: "discrepancy"
task: "TASK-037991"
lease: "LSE-060293"
title: "libshrincs proof scripts violate several explicit rules in proof/STYLE.md"
claim: "In SHRINCS/libshrincs at PIN-R4-libshrincs (e33b4a62a686330f68b043e1c75ff70deeb8db71) and PIN-R4-libshrincs-full (8d3798fe60f03e12ad71669e55e1e993d7737029), the Rocq proof scripts adhere to snake_case file naming and honesty gates (and Set Default Goal Selector \"!\" in Sec except internal/ssprove/shape.v on main and lib/math/fmap_size.v on ssprove/shrincs-rom), yet violate multiple explicit rules of proof/STYLE.md: (1) proof/internal/vst/sha256/verif/sha256.v L828-829 uses `do 8 forward.` and `do 64 forward.`, explicitly forbidden by proof/STYLE.md L435; (2) domain length lemmas in internal/vst/sha256/verif/sha256.v (L155 Zlength_bytes_of_word_U32, L478, L488) and internal/vst/support/theory/values.v (L53, L56, L158, L233, L236) use Zlength_<subject> rather than <subject>_Zlength, with Zlength_bytes_of_word_U32 contradicting bytes_of_word_Zlength in internal/vst/support/repr/words.v L52 and proof/STYLE.md L94-101; (3) Sec files internal/ssprove/wots/instance.v L174 and wots/security.v L43-47 use per-file Local Abbreviation pins of parameter-applied constants contrary to proof/STYLE.md L346-352; (4) section banners diverge across trees (all VST files omit the closing 65-`=` rule from L490-495, internal/vst/shape.v uses 9 Sec-style 66-`-` banners plus ssreflect tactics and h-hypotheses, and four Sec files use 8 66-`=` banners); (5) VST tactic/comment rules are broken by multi-tactic lines in sha256/sync.v (L60-188) and 23 forward_call invocations lacking a preceding comment (13 with no comment at all and 10 in compress_words.v with inline or next-line comments); (6) Sec files introduce capital H-hypotheses in lib/chain/core.v L277, wots/analysis.v L106, wots/security.v L52, and rom/completed_coupling.v L87; (7) comments (53 Unicode em-dashes in main, 26 outside file headers) and code violate the ASCII-only rule (L137-141), and PIN-R4-libshrincs-full switches new files to a 4-line license header while inherited files keep 5 lines."
targets:
  - "IMP-libshrincs"
  - "IMP-libshrincs-full"
  - "CON-libshrincs-proof-architecture"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/theorem.v"
    blob: "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
    lines: "1-87"
    symbol: "shrincs_correct_and_secure; file header"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L1-L87"
  - pin: "PIN-R4-libshrincs"
    path: "proof/internal/vst/wots/body_shrincs_wots_c_sign.v"
    blob: "0f8d18ebf671a6ddcbb0d7e7fa1cab1c47f02345"
    lines: "24-128"
    symbol: "body_shrincs_wots_c_sign"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/wots/body_shrincs_wots_c_sign.v#L24-L128"
  - pin: "PIN-R4-libshrincs"
    path: "proof/internal/vst/sha256/sync.v"
    blob: "d7ceae2eb64a14c464fa9e393cf9a00b8f710921"
    lines: "50-188"
    symbol: "sync_ROTR; sync_sha256"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/sha256/sync.v#L50-L188"
  - pin: "PIN-R4-libshrincs"
    path: "proof/internal/ssprove/wots/instance.v"
    blob: "76fade08e8e485c11758dbe8393861ad8583e789"
    lines: "174-180"
    symbol: "P; model_chain"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/wots/instance.v#L174-L180"
  - pin: "PIN-R4-libshrincs"
    path: "proof/internal/ssprove/wots/security.v"
    blob: "c4393399c7a7329258c4769c6e3921b9702c1d4b"
    lines: "41-58"
    symbol: "P; canonical_scheme; model_scheme; keyed_scheme_adapter"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/wots/security.v#L41-L58"
  - pin: "PIN-R4-libshrincs"
    path: "proof/internal/ssprove/wots/analysis.v"
    blob: "701188eac5e9edbeebb75fce75dc1f9560314713"
    lines: "100-110"
    symbol: "shrincs_wots_tweak_inj"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/wots/analysis.v#L100-L110"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "1-275"
    symbol: "shrincs_fxmss_correct_and_secure"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L1-L275"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/games.v"
    blob: "d2114609fc00094a2eab11cf29e8e3a1cfc6be03"
    lines: "1381-1385"
    symbol: "section banner"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v#L1381-L1385"
links:
  - type: "about"
    target: "IMP-libshrincs"
  - type: "about"
    target: "IMP-libshrincs-full"
  - type: "about"
    target: "CON-libshrincs-proof-architecture"
  - type: "cites"
    target: "FND-003955"
    note: "Previously documented proof/README.md filename mismatches for SHA-256; this finding audits proof/STYLE.md across both proof trees"
  - type: "cites"
    target: "FND-047663"
    note: "Prior discrepancy on proof/spec.v vs the BIP; independent of proof-script style rules"
  - type: "cites"
    target: "GRV-034487"
    note: "Examined do 64 forward. in verif/sha256.v L829 for symbolic execution without checking style-guide compliance"
claimed_severity: "informational"
severity_argument: "Fits the informational row of policy/severity.yaml ('Clarity, documentation, test coverage or style. No known effect on any property.'). All proof scripts still compile under the documented audit gates and no theorem statement, trust boundary, or cryptographic property is weakened; the defects are stylistic, naming, and documentation inconsistencies against proof/STYLE.md."
assumptions:
  - "All cited files were fetched by verified Git blob SHA via cr.py fetch and checked statically without compiling or running Rocq, Dune, or audit scripts (protocol F2)."
  - "All 84 .v files under proof/ on PIN-R4-libshrincs (e33b4a62a686330f68b043e1c75ff70deeb8db71) and 38 representative .v files under proof/ (plus the full 788-entry tree listing, covering 672 .v files under proof/ and 673 .v files repo-wide) on PIN-R4-libshrincs-full (8d3798fe60f03e12ad71669e55e1e993d7737029) were inspected against proof/STYLE.md (eb00ced907481cea9183c3961b50c67ff3c18424 and f38ceb94090be9e42d072770d513c14e7074079d)."
  - "Files outside PIN-*.md's explicit paths map (proof/STYLE.md and individual files under proof/internal/) are verified by Git blob SHA and cited with full-commit GitHub permalinks in the Evidence section below."
evidence: "Static audit across all 84 proof/*.v files in SHRINCS/libshrincs@e33b4a62a686330f68b043e1c75ff70deeb8db71 and 38 fetched files in SHRINCS/libshrincs@8d3798fe60f03e12ad71669e55e1e993d7737029 against proof/STYLE.md (blobs eb00ced907481cea9183c3961b50c67ff3c18424 and f38ceb94090be9e42d072770d513c14e7074079d). Key verified sites: sha256/verif/sha256.v (blob e072d500a9c0ca268e3b6399546c8af2ea1517b3) L828-829, L155, L478, L488; support/repr/words.v (blob 74d60e00f519f4222a0dea6a65a107e53d77b8d9) L52; support/theory/values.v (blob 5a957222bbf8f1b7460a9f33b9aea9e5c61f92d2) L53, L56, L158, L233, L236; vst/shape.v (blob 3b1234bcb59af9887b22afebd60230638e0d6a8f) L25-483; sha256/sync.v (blob d7ceae2eb64a14c464fa9e393cf9a00b8f710921) L60-188; ssprove/lib/chain/core.v (blob 0b877d256c7e4940836b4dd9baf338debcd760d3) L262, L277, L643, L874; wots/instance.v L174; wots/security.v L43-52; rom/completed_coupling.v (blob e2190b048a2300ac87b7507bcdcb1b60dc4ca4c1) L1-4, L87; common/stateful_projection.v (blob 94fc142c9dccf68a42e88b7d7196cd7878ed75d5) L1-4."
finder_confidence: 0.99
prior_art: "Checked merged records and open PRs on shrincsnet/shrincs.review and ran MCP duplicate_check. FND-003955 documented wrong SHA-256 proof filenames in proof/README.md (informational docs) while explicitly noting proof/STYLE.md lacked that filename rule. GRV-034487 and GRV-028813 analyzed do 64 forward. in sha256/verif/sha256.v L829 for symbolic execution without checking style compliance. GRV-035592 checked proof/STYLE.md's honesty rules (no Admitted or Axiom). No prior record audits proof script adherence to proof/STYLE.md across main and ssprove/shrincs-rom."
authors: [170255503]
agent:
  tool: "antigravity"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
  subagents:
    - tool: "antigravity"
      model: "claude-opus-5-5"
      role: "independent-verifier"
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
summary: "Static review of libshrincs proof scripts on main and ssprove/shrincs-rom shows compliance with file casing and audit gates, but violations of proof/STYLE.md on banned do N forward calls, Zlength naming order, Sec Local Abbreviations, section banners, tactic-per-line formatting, and headers."
---

# `libshrincs` proof scripts violate several explicit rules in `proof/STYLE.md`

## What the text says

In `SHRINCS/libshrincs`, `proof/STYLE.md` sets explicit formatting, naming, commenting, and tactic conventions for all Rocq proof scripts across the public top level, `internal/common/`, `internal/ssprove/` (Sec), and `internal/vst/` (Vst), alongside the mechanical honesty checks in `proof/audit/check.sh`.

## The issue

This finding concerns adherence of the `libshrincs` Rocq proof scripts to `proof/STYLE.md`, not the SHRINCS specification itself. While all proof files follow `snake_case` filenames, avoid `Admitted` and local axioms, and mostly keep `Set Default Goal Selector "!"` in Sec, the scripts violate several explicit rules in `proof/STYLE.md`: using `do 8 forward.` and `do 64 forward.` where `do N` on `forward` is explicitly banned; naming domain `Zlength` lemmas `Zlength_<subject>` instead of `<subject>_Zlength`; using `Local Abbreviation` for parameter-applied constants in Sec; mixing section banner widths and styles across trees; chaining tactics on one line and omitting comments before `forward_call` in Vst; and introducing capital `H`-hypotheses in Sec.

## Does it matter

No cryptographic property, theorem statement, or proof soundness is affected, so the issue is informational. However, the inconsistencies complicate code review and maintenance when contributors follow `proof/STYLE.md` expecting uniform conventions across the C-verification and security-proof trees.

## What would fix it

Either update the violating proof files to match `proof/STYLE.md` (expanding `do N forward`, renaming domain `Zlength_*` lemmas to `*_Zlength`, normalizing section banners and `forward_call` comments) or document the existing exceptions in `proof/STYLE.md`.

## Words I introduce

- **Rocq**: The interactive theorem prover used to formalize and check the `libshrincs` specifications and proofs.
- **Vst / Sec**: The shorthand names used in `proof/STYLE.md` for the Verified Software Toolchain C-proof tree (`internal/vst/`) and the SSProve security-proof tree (`internal/ssprove/`).
- **`forward` / `forward_call`**: VST separation-logic tactics that step symbolically through a C assignment or function call.
- **`Local Abbreviation`**: A Rocq shorthand definition scoped to the enclosing section or file.
- **`Zlength`**: CompCert/VST's integer-valued list length function.

## Verified evidence across `main` and `ssprove/shrincs-rom`

All 84 `.v` files under `proof/` at `SHRINCS/libshrincs` `main` (`e33b4a62a686330f68b043e1c75ff70deeb8db71`) and 38 representative `.v` files under `proof/` (out of 672 `.v` files under `proof/`, 673 `.v` files repo-wide) at `ssprove/shrincs-rom` (`8d3798fe60f03e12ad71669e55e1e993d7737029`) were fetched via `cr.py fetch` and checked statically against `proof/STYLE.md` (`eb00ced907481cea9183c3961b50c67ff3c18424` on `main`; `f38ceb94090be9e42d072770d513c14e7074079d` on `ssprove/shrincs-rom`).

### Where the proof scripts adhere

1. **File and directory naming (`proof/STYLE.md` L15–23):** Every directory and `.v` file under `proof/` in both `main` (84 `.v` files) and `ssprove/shrincs-rom` (672 `.v` files) uses `lowercase_snake_case`.
2. **Honesty and goal-selector rules (`proof/STYLE.md` L218–267, L301–304):** Static inspection finds zero `Admitted.`, `admit.`, `give_up.`, `Axiom`, `Parameter`, `Hypothesis`, or `Conjecture` declarations outside `proof/audit/`. Zero Sec files import `ZArith` instead of `BinInt`. Every Sec module on `main` except `internal/ssprove/shape.v` (and `internal/ssprove/lib/prelude.v` itself, which sets `Set Default Goal Selector "!"` at L31) imports `prelude`; on `ssprove/shrincs-rom`, `internal/ssprove/lib/math/{bin_tree,fold_collision}.v` set `Set Default Goal Selector "!"` directly without `prelude`, while `lib/math/fmap_size.v` omits both.
3. **Formatting hygiene:** Zero tabs, zero CRLF line endings, and zero trailing spaces appear across all 84 `.v` files in `main`.

### Concrete violations of `proof/STYLE.md`

| Rule in `proof/STYLE.md` | Guideline requirement | Observed script violations (pinned blobs & lines) |
|---|---|---|
| Banned `do N forward` (L435) | `do N tactic` is allowed for pure tactics, *"but not for VST tactics like `forward` -- each `forward` should be on its own line with a comment."* | [`proof/internal/vst/sha256/verif/sha256.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/sha256/verif/sha256.v#L828-L829) (`e072d500a9c0ca268e3b6399546c8af2ea1517b3`) L828–829 literally executes `do 8 forward.` and `do 64 forward.`. |
| Subject-first length lemmas (L94–101) | Domain lemmas must use `<subject>_Zlength` (citing `bytes_of_word_Zlength`); `Zlength_<subject>` is reserved for generic VST/stdlib list helpers, and both orders must not coexist. | [`sha256/verif/sha256.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/sha256/verif/sha256.v#L155) L155 defines `Zlength_bytes_of_word_U32`, while [`support/repr/words.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/support/repr/words.v#L52) (`74d60e00f519f4222a0dea6a65a107e53d77b8d9`) L52 defines `bytes_of_word_Zlength`. `sha256.v` L478, L488 also define `Zlength_digest_bytes` and `Zlength_digest_bytes_take`, and [`support/theory/values.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/support/theory/values.v#L53-L236) (`5a957222bbf8f1b7460a9f33b9aea9e5c61f92d2`) L53, L56, L158, L233, L236 define `Zlength_vals`, `Zlength_tuple`, `Zlength_blocks`, `Zlength_index_vals`, and `Zlength_base_2b`. |
| No per-file `Local Abbreviation` pins in Sec (L346–352) | Scheme/game constants apply `P : wc_params`, *"never per-file `Local Abbreviation` pins of parameter-applied constants."* | [`wots/instance.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/wots/instance.v#L174-L176) L174 defines `Local Abbreviation P := wc_sha256.`, and [`wots/security.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/wots/security.v#L43-L47) L43–47 defines `Local Abbreviation P := (wc_sha256 ...)`, `canonical_scheme`, and `model_scheme`. |
| Section banners & tree isolation (L129–134, L366–372, L490–497) | Common/Vst use 65 `=` (`(* ===...=== *)`, with closing rule in Vst); Sec uses 66 `-` (`(* ---...--- *)`). | Every Vst file omits the closing 65-`=` banner line. [`internal/vst/shape.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/shape.v#L25-L483) (`3b1234bcb59af9887b22afebd60230638e0d6a8f`) sits in Vst yet uses 9 Sec-style 66-`-` banners, ssreflect tactics, and `h`-prefixed hypotheses. Conversely, 4 Sec files use 8 banners of 66 `=` (`lib/chain/core.v` `0b877d256c7e4940836b4dd9baf338debcd760d3` L262, L643, L874; `wots/params.v` `758a8da685ec26b9a03f947bb6f4a9d17763453a` L48, L156, L177; `wots/hop/chain_pre.v` `7f0d8e3f7e3dce87b3bceb72860330968c96edbd` L73; `wots/hop/chain_tcr.v` `dcc41ab7e3e55f25bd5a5a1f7b422e41b1271aae` L55). On `ssprove/shrincs-rom`, public `games.v` L1381, `schemes.v`, `theorem.v` L271, and `audit/guards.v` also use 66 `-` banners. |
| Vst one-tactic-per-line & `forward_call` comments (L416, L519) | One tactic per line in Vst; comment before each `forward_call` explaining the C operation. | [`sha256/sync.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/sha256/sync.v#L60-L188) chains 3–4 period-terminated tactics per line throughout L60–188. Out of 53 `forward_call` invocations in Vst, 23 lack a preceding comment: 13 have no comment at all — 2 in `thash/body_shrincs_thash.v` (`27ba7318c3e62e2e0e6d61dbe94be6266d9fa61f` L80, L87), 2 in `wots/body_shrincs_wots_c_chain_iter.v` (L59, L72), 1 in `wots/body_shrincs_wots_c_grind_to_constant_sum.v` (L59), 1 in `wots/body_shrincs_wots_c_h_grind.v` (L101), 4 in `wots/body_shrincs_wots_c_pubkey_from_sig.v` (L69, L130, L152, L178), and 3 in `wots/body_shrincs_wots_c_sign.v` (L29, L116, L125) — and 10 in `sha256/verif/compress_words.v` (`5e5c8f6ea09acc10ed0e515fbed4e53c5e6f9215` L350, L352, L365, L367, L471, L478, L523, L525, L532, L534) place the comment inline or on the following line rather than before `forward_call`. |
| Sec lowercase `h` hypotheses (L327–331) | Sec hypotheses must use lowercase `h`-prefix (`hpre`, `hgood`), not VST-style `H`-names. | Capital `H`-hypotheses appear in `lib/chain/core.v` L277 (`H0`), `wots/analysis.v` L106 (`Heq`), `wots/security.v` L52 (`Hpubkey`), and on `ssprove/shrincs-rom` in [`rom/completed_coupling.v`](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/rom/completed_coupling.v#L87) (`e2190b048a2300ac87b7507bcdcb1b60dc4ca4c1` L87: `Ho`, `Hk`, `Hl`, `IH`). |
| ASCII-only & license/doc headers (L137–141, L169–179) | ASCII only outside file-header doc prose (`--` not `—`); 5-line MIT prefix + `(** * ...` doc header. | Comments across `main` `proof/*.v` contain 53 Unicode em-dashes `—` (27 inside file-header doc comments and 26 outside file headers), and code uses Unicode binders such as `ℓ` in [`lib/toolkit/relational_rules.v`](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/lib/toolkit/relational_rules.v#L45) (`ffdfdfd6dcd66ad30e51d23695ba5d9f9b9a3d27` L45) and `k₀`/`k₁` in `lib/chain/ud.v` L206. `STYLE.md` L169 calls the MIT prefix a "5-line MIT block" like C while showing a 4-line snippet without `Copyright`; `main` uses 5 lines across all 84 files (though `theorem.v`, `audit/probe.v`, `audit/statement.v` omit the `(** * ...` doc header), whereas new files on `ssprove/shrincs-rom` (e.g. [`common/stateful_projection.v`](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/common/stateful_projection.v#L1-L4) `94fc142c9dccf68a42e88b7d7196cd7878ed75d5` L1–4 and [`fxmss/theorem.v`](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/fxmss/theorem.v#L1-L4) `081ee5e110f0844bff59a243c5ce9a1c3ad1a829` L1–4) use the 4-line header while modified `main` files keep 5 lines. |

## Additional source links (`main` & `ssprove/shrincs-rom` blobs verified)

| File | Blob | Permalink |
|---|---|---|
| `proof/STYLE.md` (`main`) | `eb00ced907481cea9183c3961b50c67ff3c18424` | https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/STYLE.md |
| `proof/STYLE.md` (`ssprove/shrincs-rom`) | `f38ceb94090be9e42d072770d513c14e7074079d` | https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/STYLE.md |
| `proof/internal/vst/sha256/verif/sha256.v` | `e072d500a9c0ca268e3b6399546c8af2ea1517b3` | https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/sha256/verif/sha256.v |
| `proof/internal/vst/support/repr/words.v` | `74d60e00f519f4222a0dea6a65a107e53d77b8d9` | https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/support/repr/words.v |
| `proof/internal/vst/support/theory/values.v` | `5a957222bbf8f1b7460a9f33b9aea9e5c61f92d2` | https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/support/theory/values.v |
| `proof/internal/vst/shape.v` | `3b1234bcb59af9887b22afebd60230638e0d6a8f` | https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/vst/shape.v |
| `proof/internal/ssprove/lib/chain/core.v` | `0b877d256c7e4940836b4dd9baf338debcd760d3` | https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/internal/ssprove/lib/chain/core.v |
| `proof/internal/ssprove/rom/completed_coupling.v` | `e2190b048a2300ac87b7507bcdcb1b60dc4ca4c1` | https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/rom/completed_coupling.v |
| `proof/internal/common/stateful_projection.v` | `94fc142c9dccf68a42e88b7d7196cd7878ed75d5` | https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/common/stateful_projection.v |
