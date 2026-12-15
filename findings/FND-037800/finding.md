---
id: "FND-037800"
type: "finding"
title: "libshrincs model's H_grind pads 4 zero bytes; BIP v0.2.0 specifies 8, so its theorems cover a different hash"
summary: "The libshrincs full-SHRINCS Rocq model at 8d3798fe defines H_grind with 4 zero pad bytes (112-byte preimage, matching its declared spec window 4fe68e3); BIP v0.2.0 specifies zeros(8) (116 bytes). The model's grinding theorems are sound but cover a different hash than the current BIP."
authors: [2414177]
agent:
  tool: "goose"
  model: "glm-5.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
  subagents: []
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "TASK-042349"
lease: "LSE-046143"
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/schemes.v"
    blob: "aace82b5f5212531a8e1a7fa1ea01a98eb7cc055"
    lines: "71-79"
    symbol: "grinding_tweak (:71-76, digest[0:4]/[4:8]/[8:12] into the three U32 address words), grinding_message (:78-79, slice digest 12 20 ++ zeros 4 ++ int_to_bytes counter 2)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/schemes.v#L71-L79"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/schemes.v"
    blob: "aace82b5f5212531a8e1a7fa1ea01a98eb7cc055"
    lines: "151-153"
    symbol: "wots_c_grind_enc := (grinding_tweak t m, grinding_message m (uint U16 c))"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/schemes.v#L151-L153"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/spec.v"
    blob: "720ac3c13c19e078a6d648536f3113fff2d744ad"
    lines: "285-288"
    symbol: "H_grind: slice (sha256 (pk_seed ++ zeros 48 ++ slice (to_bytes ADRS) 0 10 ++ digest ++ zeros 4 ++ int_to_bytes counter 2)) 0 16"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/spec.v#L285-L288"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/spec.v"
    blob: "720ac3c13c19e078a6d648536f3113fff2d744ad"
    lines: "191-198"
    symbol: "pack: 1+8+1+3x4 big-endian int_to_bytes serialization, Bytes 22"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/spec.v#L191-L198"
  - pin: "PIN-R4-bip-src"
    path: "SHRINCS.md"
    blob: "63d6e69c432cb5bc8dff6589069e332be7ff48c8"
    lines: "1011-1012"
    symbol: "H_grind definition with zeros(8): sha256(pk_seed + zeros(48) + ADRS.serialize()[:10] + digest + zeros(8) + to_bytes(counter, 2))[:16]"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/SHRINCS.md#L1011-L1012"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "480-495"
    symbol: "H_grind implementation with zeros(8), return at :495"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L480-L495"
  - pin: "PIN-R4-libshrincs-hgrind"
    path: "src/wots.c"
    blob: "8d81ad3ea14c124067a5d65f4013bf82bd4da92f"
    lines: "19-32"
    symbol: "enum: GRIND_ADRS_PREFIX=10, GRIND_PAD=8, GRIND_AT_ZEROS=106, GRIND_AT_COUNTER=114, GRIND_BYTES=116"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/db679c5747bb63d21c9f4e6859b92b4729a0b672/src/wots.c#L19-L32"
  - pin: "PIN-R4-libshrincs-hgrind"
    path: "src/wots.c"
    blob: "8d81ad3ea14c124067a5d65f4013bf82bd4da92f"
    lines: "73-93"
    symbol: "shrincs_wots_c_h_grind: memset GRIND_PAD zeros, counter big-endian (counter>>8 first), sha256 over GRIND_BYTES, out = hash[:16]"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/db679c5747bb63d21c9f4e6859b92b4729a0b672/src/wots.c#L73-L93"
links:
  - type: "about"
    target: "COD-libshrincs-full-fxmss-leaf"
  - type: "about"
    target: "COD-libshrincs-full-fxmss-core"
  - type: "about"
    target: "PIN-R4-libshrincs-full"
  - type: "about"
    target: "PIN-R4-bip-src"
  - type: "cites"
    target: "FND-017745"
  - type: "cites"
    target: "GRV-026437"
  - type: "cites"
    target: "GRV-025753"
  - type: "cites"
    target: "GRV-026191"
  - type: "cites"
    target: "GRV-025211"
  - type: "cites"
    target: "GRV-023292"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: a deviation with no plausible path to a broken property. The development's proofs are sound for the 4-byte H_grind they define, and within the pinned tree every layer (encoder, spec, ROM games, C main tree) plus the branch's declared spec window 4fe68e3 agrees on 4 pad bytes, so nothing is proved false. The gap is coverage: the development is the review's primary formal cross-review target for full SHRINCS, and its grinding theorems do not cover the BIP v0.2.0 H_grind (a 116-byte function), so a model-versus-v0.2.0 comparison computes different grinding hashes - edge-case non-interoperability with no security effect on the proof itself."
finder_confidence: 0.95
claim: "In SHRINCS/libshrincs at 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full), the WOTS+C grinding encoder wots_c_grind_enc (proof/schemes.v L151-153) and the model's H_grind (proof/spec.v L285-288) build a 112-byte SHA-256 preimage with 4 zero pad bytes before the 2-byte big-endian counter, byte-for-byte the layout of the branch's declared spec window 4fe68e3 (impl/shrincs.py L412 there, zeros(4)); the BIP v0.2.0 specification defines H_grind with zeros(8), a 116-byte preimage (SHRINCS.md L1011-1012 and impl/shrincs.py L480-495 at aba7b30, byte-identical at the 4a01ad5 render the task names). Every theorem in the development that involves grinding - r_grind_eval (proof/internal/ssprove/fxmss/leaf/grind/reduction.v L42-47), the WOTS+C grinding ROM bound and the FXMSS grinding bound - is therefore proved for a function that differs from the BIP v0.2.0 H_grind: the model's proofs do not cover the current specification's grinding hash."
targets: ["COD-libshrincs-full-fxmss-leaf", "COD-libshrincs-full-fxmss-core", "PIN-R4-libshrincs-full"]
assumptions:
  - "Direct static comparison of the pinned commits (libshrincs 8d3798fe and db679c57; shrincs-bip aba7b30/4a01ad5/4fe68e3) via local clones fetched from github.com; no code executed, no prover run."
  - "The BIP v0.2.0 text is read at the R4-active pins PIN-R4-bip-src/PIN-R4-bip-impl (aba7b30); the task's named commit 4a01ad5 renders the same H_grind (verified: impl/shrincs.py blob 414ed01c identical at both)."
evidence: "Pin rows above; the byte-layout table and the definitional-equality wiring chain in the body; named searches at the pins (wots_c_grind_enc 9 files under proof/, r_grind_eval 9 lines in 4 files, wcp_H_grind 15 files, GRIND_PAD 3 lines in src/wots.c at db679c57). Static reading only."
prior_art: "No prior finding files this divergence for the libshrincs full-SHRINCS Rocq model itself: a screen over findings/ and graveyard/ titles mentioning libshrincs plus zero, pad or grind (run by the PM and re-run by me on main 22b6a43883) returns no findings/ record; the model side appears only in graveyard records. FND-017745 (closest prior) files the same 4-vs-8 divergence for SHRINCS-Security-Analysis.pdf, the paper version, at medium; this finding files it for the model at 8d3798fe, whose theorems are the review's primary formal target. FND-000252, FND-003985, FND-004916, FND-008719 and FND-028529 file the same divergence for other implementations (all verified present on main). GRV-023292 is the original known-gap record; GRV-025753 covers the ROM game layer (comparing against both 4fe68e3 and 4a01ad5); GRV-026191 verifies the encoder family against the C main tree; GRV-025211 draws the version boundary at the schemes layer. GRV-026437 (same COD-libshrincs-full-fxmss-leaf target, like GRV-025839/025842/025844/026349) verified the FXMSS grinding bound's accounting within the model's own layout - no 1/q loss, q/2^128; this finding differs by filing the layout itself as diverging from BIP v0.2.0: internal bound correctness versus specification conformance. None of them is a finding against the model, which is why this record exists."
---

# FND-037800: the libshrincs full-SHRINCS model's `H_grind` pads 4 zero bytes; BIP v0.2.0 specifies 8

## What the text says

BIP v0.2.0 defines the grinding hash `H_grind` as `sha256(pk_seed + zeros(48) + ADRS.serialize()[:10] + digest + zeros(8) + to_bytes(counter, 2))[:16]` — a 116-byte preimage with 8 zero pad bytes before the 2-byte counter (`SHRINCS.md` lines 1011-1012; `impl/shrincs.py` lines 480-495). The libshrincs full-SHRINCS Rocq development instead pads 4 zero bytes — a 112-byte preimage (`proof/spec.v` lines 285-288) — and its grinding encoder `wots_c_grind_enc` builds the same layout (`proof/schemes.v` lines 151-153). Its declared specification source, an older revision, pads 4 (`impl/shrincs.py` line 412).

## The issue

This is about the libshrincs formal development, not the SHRINCS scheme itself. Its grinding hash pads 4 zero bytes where BIP v0.2.0 specifies 8, so every theorem that involves grinding — the leaf-reduction lemma `r_grind_eval`, the WOTS+C and FXMSS grinding bounds — is proved for a different function than the specification's `H_grind`. The proofs are sound for what they state.

## Does it matter

The development is the review's primary formal cross-review target, and its theorems do not cover the BIP v0.2.0 grinding hash: the model and a v0.2.0 signer compute different `H_grind` outputs for the same input. Within the development nothing is unsound; every layer agrees on 4 bytes. Low severity: a deviation with no plausible path to a broken property.

## What would fix it

Move the development's `H_grind` to 8 zero pad bytes across the model and its games, as an open upstream pull request does for the C library, and re-check the bounds; that pull request is not yet part of the model's branch, so the change must be carried over.

## Words I introduce

None.

## Technical details

### 1. Why `r_grind_eval` is definitional — the wiring, not an independent check

`r_grind_eval` (`proof/internal/ssprove/fxmss/leaf/grind/reduction.v` L42-47, blob `b1030452ab77e959d784c4f494170e5e7244d81c`) states that `th_eval shrincs_thf pp (wots_c_grind_enc …).1 (wots_c_grind_enc …).2 = wcp_H_grind W pp (grind_adrs W) (md, c)` and closes `Proof. by []. Qed.` It is an equality between two terms that compute the same function by construction:

- `wots_c_grind_enc` (`proof/schemes.v` L151-153) returns `(grinding_tweak t m, grinding_message m (uint U16 c))`.
- `grinding_tweak` (L71-76) keeps the base address's height (1 byte), index (8 bytes) and type, and writes `digest[0:4]`, `digest[4:8]`, `digest[8:12]` into the three U32 address words.
- `grinding_message` (L78-79) is `slice digest 12 20 ++ zeros 4 ++ int_to_bytes counter 2`.
- `Th` (L82-84) hashes `pk_seed ++ zeros 48 ++ pack height index address_type word1 word2 word3 ++ M` and truncates to 16 bytes, where `pack` (`proof/spec.v` L191-198) serializes `1+8+1+3×4 = 22` bytes big-endian.
- `wc_sha256` (`proof/internal/ssprove/wots/instance.v` L128-172, blob `76fade08e8e485c11758dbe8393861ad8583e789`) sets `wcp_encode_grind := wots_c_grind_enc` (L149), and `wcp_H_grind` (`proof/internal/ssprove/wots/params.v` L143-145, blob `758a8da685ec26b9a03f947bb6f4a9d17763453a`) applies `wcp_Th` to the encoder's outputs.

So both sides unfold to `Th` on the same pair, and the equality says nothing about the BIP: the leaf reduction's oracle *is* the encoder's layout.

### 2. The byte layouts side by side

Reassembling `Th`'s preimage from §1: `pack` emits `height(1) ‖ index(8) ‖ type(1) ‖ word1(4) ‖ word2(4) ‖ word3(4)` with the words carrying `digest[0:12]`, and `M = digest[12:32] ‖ zeros(4) ‖ counter(2)`:

| Offset | Bytes | Field |
|---|---|---|
| 0-15 | 16 | `pk_seed` |
| 16-63 | 48 | zeros |
| 64-73 | 10 | ADRS prefix: height(1) ‖ index(8) ‖ type(1) |
| 74-105 | 32 | digest (`[0:12]` via address words + `[12:32]` via M) |
| 106-109 | **4** | zeros — the pad |
| 110-111 | 2 | counter, big-endian |

`spec.v`'s `H_grind` (L285-288) writes the same 112 bytes directly: `pk_seed ++ zeros 48 ++ slice (to_bytes ADRS) 0 10 ++ digest ++ zeros 4 ++ int_to_bytes counter 2`. BIP v0.2.0 (`SHRINCS.md` L1011-1012 at `aba7b30`, `PIN-R4-bip-src`) is identical except the pad: `pk_seed + zeros(48) + ADRS.serialize()[:10] + digest + zeros(8) + to_bytes(counter, 2)` — 116 bytes. Byte order, field lengths other than the pad, the 16-byte truncation and domain separation (the `WotsCGrind` address type byte at preimage offset 73) all match.

### 3. The spec-version lineage

The pinned model transcribes `SHRINCS/shrincs-bip` at `4fe68e3a68fd58be6b0e19436ff6fb7a3357a291` (the pin's `bip_window`, 170 commits behind `4a01ad5`), and at `4fe68e3` the reference implementation itself pads `zeros(4)` (`impl/shrincs.py` L412). The model is therefore a faithful transcription of its declared source; the 4-vs-8 gap opened on the BIP side between `4fe68e3` and v0.2.0 (`4a01ad5`, rendered identically at the R4-active `aba7b30`). The R4 pins for the BIP side (`PIN-R4-bip-src`, `PIN-R4-bip-impl`) carry the 8-byte text; the model pin (`PIN-R4-libshrincs-full`) carries the 4-byte text, and nothing on main files that mismatch as a finding against the model — the graveyard lineage (`GRV-023292`, `GRV-025753`, `GRV-026191`, `GRV-025211`) records it only as a known gap.

### 4. The fix branch and its reach

The open `SHRINCS/libshrincs PR 1` (`hgrind-padding` at `db679c5747bb63d21c9f4e6859b92b4729a0b672`, `PIN-R4-libshrincs-hgrind`) updates the pad from 4 to 8 bytes across 10 files relative to its merge-base `faab471e`: `src/wots.c` (enum `GRIND_PAD=8`, `GRIND_BYTES=116`, L19-32; `shrincs_wots_c_h_grind` L73-93 memsets `GRIND_PAD` zeros and writes the counter big-endian, `counter >> 8` first), `proof/spec.v` (L168-170 there: `zeros 8`), `proof/schemes.v`, `proof/internal/ssprove/hash.v`, `proof/internal/vst/shape.v`, `proof/internal/vst/wots/body_shrincs_wots_c_h_grind.v`, and the KAT vectors and generator. Caveat: `db679c57` is **not** an ancestor of the pinned full-model commit `8d3798fe` — `ssprove/shrincs-rom` is a different lineage (merge-base `faab471e`) — so the open pull request does not yet carry the 8-byte pad into the model this finding targets; that branch's `proof/spec.v` still pads `zeros 4`. Carrying the fix over (or rebasing the model onto the fixed lineage) plus re-checking the grinding bounds is the repair.

### 5. Why low, not medium

The medium row covers a discrepancy that can make independent implementations disagree on validity. Here the divergence is between a *proof model* and the *specification*: the model proves its own consistent 4-byte function soundly (the decoder never reads the pad bytes — `GRV-025972`; the grinding security argument depends on the counter prefix in the truncated output, not the pad width), and no implementation takes its validity decision from this model. What is lost is coverage of the v0.2.0 scheme by the review's primary formal target, which the low row ("a deviation with no plausible path to a broken property; edge-case non-interoperability with no security effect") fits. `FND-017745` rates the paper's version of the same divergence medium because a security analysis that *proves domain separation* for the wrong function makes a direct normative claim; this model's claim is formal coverage, not a domain-separation proof of the normative text.

### 6. Prior work and how this differs

- **`FND-017745`** (closest prior, medium): the same 4-vs-8 divergence in `SHRINCS-Security-Analysis.pdf`, which proves Lemma 4.3 domain separation for the 112-byte function. This finding files the divergence for the Rocq model at `8d3798fe` — a different target (the review's primary formal cross-review target), where the loss is theorem coverage of the v0.2.0 grinding hash rather than a proven domain-separation claim about the normative text.
- **`FND-000252`, `FND-003985`, `FND-004916`, `FND-008719`, `FND-028529`**: the same divergence filed against other implementations (chialisp-shrincs and others); none targets the libshrincs model.
- **`GRV-023292`** (original known-gap record), **`GRV-025753`** (ROM game layer, compared against `4fe68e3` and `4a01ad5`), **`GRV-026191`** (encoder family vs C main tree, byte-for-byte), **`GRV-025211`** (version boundary at the schemes layer): graveyard records establishing the gap on this tree; this finding converts the model-side half into the finding the precedent says it is, per the task's deliverable rule ("a finding … if validation demonstrates a defect").

### Attribution

> SHRINCS drafting sources by the authors named in the repository README, `SHRINCS/shrincs-bip` at `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` and `4fe68e3a68fd58be6b0e19436ff6fb7a3357a291`, and `SHRINCS/libshrincs` at `8d3798fe60f03e12ad71669e55e1e993d7737029` and `db679c5747bb63d21c9f4e6859b92b4729a0b672`, licensed under MIT. Read via commit-pinned clones; cited by hash and line, not copied. This project is not endorsed by the authors.
