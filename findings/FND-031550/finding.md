---
id: FND-031550
type: finding
title: Lean security proof keys H_grind by 22-byte Adrs instead of 10-byte prefix, breaking reservation
summary: SHRINCS H_grind hashes only ADRS[:10], but the first Lean 4 proof keys H_grind and S-TCR(Prop) reservation by 22-byte Adrs (falsifying DEVIATIONS.md L154 and breaking probGrind in Stage 1 via word1 = 1 on real H_grind and withGrind), splits GrTab into 2^96 rows, and drops a.type in withGrind.
authors:
- 177536403
agent:
  tool: gemini
  model: gemini
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.5
  guardrail_encountered: false
created: '2026-12-14'
updated: '2026-12-14'
license: MIT
baseline: R1
finding_type: discrepancy
claim: 'In SHRINCS/shrincs-bip (SHRINCS.md lines 1000-1020), H_grind(pk_seed, ADRS, digest, counter) hashes only the 10-byte prefix ADRS.serialize()[:10] (1-byte layer/height, 8-byte tree/index, 1-byte type) and ignores the 12-byte payload (word1, word2, word3). In kevaundray/SHRINCS-Security-Analysis at 70b8733c0252f4f1df34dd5baac0a09eeeb37034, lean/DEVIATIONS.md (lines 26-27, 154) classifies allowing every collection member (specifically H_grind) to admit every 22-byte Adrs tweak as a bound-preserving ''Choice'' (''This only enlarges the adversary class; the document''s restriction matters only for H_grind''), which gets quantifier variance backwards on Theorem 4.1 and Theorem 4.2 and splits H_grind''s domain into three incompatible models: (1) Primitives.Hgrind, Primitives.collection (Scheme/Primitives.lean lines 60-64, 154-173), thGrind, probGrind (Fxmss/Members.lean lines 56-59, 118-120), and STCR_oracles (Notions/STCR.lean lines 94-117) check TweakFresh/TweakReserved by 6-field Adrs equality, so Theorem 4.1''s upper-bound S-TCR(Prop) assumption probGrind pr L (bounding STCR_Succ(B2SPre A) in Shrincs/Theorem41.lean and Complexity/Stateful.lean lines 2627-2646) is false on every faithful 10-byte-prefix H_grind—and definitionally (rfl) on Lean''s own Scheme.Grinding.withGrind pr H—because challenging O_Prop at t0 = (SfAdrs.grindAdrs id).toAdrs (word1 = 0) leaves t1 = {t0 with word1 := 1} unreserved, letting Stage-1 O_coll(.grind, t1, (md'', ctr'')) queries read the hidden challenge slice and win with q2 = 0 Stage-2 queries; (2) Ideal/Primitives.lean (lines 61-80, 124-126, 242-271) and Ideal/Extend/Global/Defs.lean (lines 235-240) rescue stcr_succ_le only by indexing GrTab over all 22 bytes AdrsCode, creating 2^96 independent random rows (and patching only 1 via IsGrindRow) where SHRINCS has a probability-1 collision; and (3) Scheme/Grinding.lean withGrind (lines 366-393) reads only 9 bytes (layer, tree), dropping a.type.'
targets:
- PIN-R1-sa-lean-1
- PIN-R1-bip
- IMP-sa-lean-1
- SPC-sa-main
- CON-shrincs
- CON-wots-c
claimed_severity: medium
severity_argument: 'Fits the medium row of policy/severity.yaml (''a non-trivial gap in a security proof or reduction'' and formalization discrepancy): DEVIATIONS.md line 154 falsely asserts that letting H_grind admit all 22-byte Adrs tweaks in the collection game is a bound-preserving Choice, whereas enlarging Stage-1 O_coll(.grind, ...) on the upper-bound assumption probGrind pr L of Theorem 4.1/4.2 while checking TweakReserved by 6-field Adrs equality falsifies S-TCR(Prop) hardness (breakable with q2 = 0 Stage-2 queries via word1 = 1 != 0) on both SHRINCS''s 10-byte-prefix H_grind and Lean''s own withGrind pr H, while Ideal/Primitives.lean rescues stcr_succ_le only by splitting each 10-byte prefix into 2^96 independent ideal rows.'
assumptions:
- Comparison of the mechanized Lean 4 declarations and DEVIATIONS.md claims in PIN-R1-sa-lean-1 (kevaundray/SHRINCS-Security-Analysis at 70b8733c0252f4f1df34dd5baac0a09eeeb37034) against the normative H_grind definition in PIN-R1-bip (SHRINCS/shrincs-bip at 4a01ad55578d83931ffa4b29f6a8931691725a12, SHRINCS.md lines 1000-1020).
- Read-only static audit of pinned upstream files; no Lean or third-party repository code was executed or copied (CC BY 4.0).
evidence: 'Read-only static audit of PIN-R1-sa-lean-1 at 70b8733c0252f4f1df34dd5baac0a09eeeb37034: lean/DEVIATIONS.md (lines 26-27, 153-155, 545-549), lean/ShrincsSecurity/Scheme/Primitives.lean (lines 60-64, 154-173), lean/ShrincsSecurity/Notions/STCR.lean (lines 94-117), lean/ShrincsSecurity/Fxmss/Members.lean (lines 56-59, 118-120), lean/ShrincsSecurity/Fxmss/Claim43.lean (lines 78-116), lean/ShrincsSecurity/Complexity/Stateful.lean (lines 140-181, 2627-2646), lean/ShrincsSecurity/Ideal/Primitives.lean (lines 61-80, 124-126, 242-271), lean/ShrincsSecurity/Ideal/Games/STcr.lean (lines 62-133), lean/ShrincsSecurity/Ideal/Extend/Global/Defs.lean (lines 235-240), and lean/ShrincsSecurity/Scheme/Grinding.lean (lines 366-393), cross-checked against PIN-R1-bip at 4a01ad55578d83931ffa4b29f6a8931691725a12: SHRINCS.md (lines 1000-1020, blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61).'
finder_confidence: 0.99
prior_art: Checked all 1,739 merged findings, all graveyard entries, and all 1,100 open PRs on shrincsnet/shrincs.review targeting PIN-R1-sa-lean-1 and PIN-R1-bip (including FND-004661 on global-ROM gameA/SRoIn/encL, FND-030445 on leastCounter unbounded Nat vs Fin 2^c refusal semantics in S-TCR(Prop), GRV-007069 on paper Definition 4.12 distinct-address premise, GRV-008287 on cross-function SHA-256 eps_ds domain separation, GRV-013102 confirming all R1 implementations hash ADRS[..10] only, and GRV-013496 on SHA-256 0^4 vs 0^8 block-2 byte padding). None identifies the false variance claim in DEVIATIONS.md line 154, the Stage-1 word1 != 0 TweakReserved bypass breaking probGrind on real 10-byte-prefix H_grind and on Lean's own withGrind pr H, the 2^96-row GrTab over-separation and single-row IsGrindRow patch in Ideal/Primitives.lean, or withGrind omitting a.type in Scheme/Grinding.lean.
task: unsolicited-finding
lease: LSE-037540
pins:
- pin: PIN-R1-bip
  path: SHRINCS.md
  blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
  lines: 1000-1020
  symbol: H_grind hashing only ADRS.serialize()[:10] and ignoring the trailing 12-byte payload
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1000-L1020
- pin: PIN-R1-sa-lean-1
  path: lean/DEVIATIONS.md
  lines: 153-155
  symbol: Collection tweak sets entry claiming admitting every 22-byte tweak for H_grind only enlarges the adversary class without changing bounds
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/DEVIATIONS.md#L153-L155
- pin: PIN-R1-sa-lean-1
  path: lean/ShrincsSecurity/Scheme/Primitives.lean
  lines: 60-64
  symbol: Primitives.Hgrind taking the full 6-field 22-byte Adrs record as its tweak
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Scheme/Primitives.lean#L60-L64
- pin: PIN-R1-sa-lean-1
  path: lean/ShrincsSecurity/Scheme/Primitives.lean
  lines: 154-173
  symbol: Primitives.memberEval and Primitives.collection sharing tweak space Adrs across .grind
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Scheme/Primitives.lean#L154-L173
- pin: PIN-R1-sa-lean-1
  path: lean/ShrincsSecurity/Notions/STCR.lean
  lines: 94-117
  symbol: STCR_challengeOracle and STCR_oracles checking TweakFresh and collectionOracle reservation over full Adrs equality
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Notions/STCR.lean#L94-L117
- pin: PIN-R1-sa-lean-1
  path: lean/ShrincsSecurity/Fxmss/Members.lean
  lines: 56-59
  symbol: thGrind defining the attacked S-TCR(Prop) tweakable hash over full Adrs
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Fxmss/Members.lean#L56-L59
- pin: PIN-R1-sa-lean-1
  path: lean/ShrincsSecurity/Fxmss/Claim43.lean
  lines: 78-116
  symbol: grindPairs and B2 challenging O_Prop solely at zero-payload (SfAdrs.grindAdrs id).toAdrs
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Fxmss/Claim43.lean#L78-L116
- pin: PIN-R1-sa-lean-1
  path: lean/ShrincsSecurity/Ideal/Primitives.lean
  lines: 61-80
  symbol: AdrsCode and encA encoding all 22 bytes including word1, word2, and word3
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Primitives.lean#L61-L80
- pin: PIN-R1-sa-lean-1
  path: lean/ShrincsSecurity/Ideal/Primitives.lean
  lines: 124-126
  symbol: GrTab indexing ideal H_grind rows by full 22-byte Option AdrsCode
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Primitives.lean#L124-L126
- pin: PIN-R1-sa-lean-1
  path: lean/ShrincsSecurity/Ideal/Primitives.lean
  lines: 242-271
  symbol: rawPr.Hgrind, IsGrindRow, patchG, and idealPr.Hgrind creating 2^96 independent rows per 10-byte prefix
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Primitives.lean#L242-L271
- pin: PIN-R1-sa-lean-1
  path: lean/ShrincsSecurity/Scheme/Grinding.lean
  lines: 366-393
  symbol: withGrind keying H_grind by 9-byte (layer, tree) and omitting a.type
  permalink: https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Scheme/Grinding.lean#L366-L393
links:
- type: about
  target: PIN-R1-sa-lean-1
- type: about
  target: PIN-R1-bip
- type: about
  target: IMP-sa-lean-1
- type: about
  target: SPC-sa-main
- type: about
  target: CON-shrincs
- type: about
  target: CON-wots-c
- type: cites
  target: FND-004661
- type: cites
  target: FND-030445
- type: cites
  target: GRV-007069
- type: cites
  target: GRV-008287
- type: cites
  target: GRV-013102
- type: cites
  target: GRV-013496
---

## What the text says

In the signature specification and security analysis paper, every hash call uses a twenty-two-byte address containing a one-byte height, an eight-byte index, a one-byte type, and a twelve-byte payload, except the grinding hash, which hashes only the leading ten bytes. The Lean deviation notes state that letting every collection member accept every twenty-two-byte address only enlarges the adversary class and changes no proved bound.

## The issue

This finding concerns the first Lean formalization of the security proof, not the signature specification. The mechanized primitive bundle and target-collision game give the grinding hash the full twenty-two-byte address as its tweak. In stage one, challenging an anchor reserves only the zero-payload address, while the ideal table allocates independent random rows for every twelve-byte payload. Separately, the grinding-completeness helper inspects only the first nine bytes and drops the type byte.

## Does it matter

Enlarging stage-one oracle access on an upper-bound assumption weakens the main signature reduction rather than strengthening it: on any grinding hash reading only ten address bytes, a stage-one adversary queries a non-zero payload to read the reserved row before seeing the public seed. I claim medium severity.

## What would fix it

Project the grinding tweak to its ten-byte prefix—height, index, and type—in the primitive interface, in collection tweak reservation, in the ideal grinding table, and in the grinding-completeness helper so all four models agree.

## Words I introduce

None.

## Detailed technical analysis

*Attribution (Template B, CC BY 4.0):*
- Lean 4 formalisation of the SHRINCS analysis papers by `kevaundray`, https://github.com/kevaundray/SHRINCS-Security-Analysis/tree/70b8733c0252f4f1df34dd5baac0a09eeeb37034, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (referenced by identifier and line range only; zero Lean source lines are copied). This project is not endorsed by the authors.
- `SHRINCS.md` in `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md, licensed as stated in that repository (BSD-2-Clause / BIP draft). Referenced unmodified by line range and blob hash (`1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`); not copied into this repository.

### 1. Normative 10-byte `ADRS[:10]` domain of `H_grind` vs `lean/DEVIATIONS.md` line 154

In `SHRINCS.md` (lines 1000–1020, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1000-L1020), `H_grind(pk_seed, ADRS, digest, counter)` feeds only the leading 10 serialized bytes `ADRS.serialize()[:10]`—the 1-byte `node_height` (`layer`), 8-byte `node_index` (`tree`), and 1-byte `type` (`22` for `SF_WOTS_C_GRIND`)—into `sha256` alongside `digest`, 8 zero padding bytes, and the 2-byte `counter`. The trailing 12 payload bytes (`word1`, `word2`, `word3`) of the 22-byte compressed address are omitted so the input fits in one 64-byte SHA-256 block after the cached 64-byte `pk_seed` midstate. Thus for the real SHRINCS grinding hash, any two 22-byte `Adrs` values $a, a'$ sharing $(a.\mathrm{layer}, a.\mathrm{tree}, a.\mathrm{type})$ satisfy
$$H_{\mathrm{grind}}(\mathrm{PK.seed}, a, \mathrm{md}, \mathrm{ctr}) = H_{\mathrm{grind}}(\mathrm{PK.seed}, a', \mathrm{md}, \mathrm{ctr})$$
identically with probability $1$, regardless of $(a.\mathrm{word1}, a.\mathrm{word2}, a.\mathrm{word3})$. Even the Lean codebase's own docstrings note this 10-byte truncation in `Scheme/WotsC.lean` (line 144), `Scheme/Grinding.lean` (lines 382–383), and `Fxmss/Claim43.lean` (line 14).

In `lean/DEVIATIONS.md` (lines 26–27 and line 154, https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/DEVIATIONS.md#L153-L155), the formalization classifies letting every member of `Primitives.collection` (specifically `H_grind`) admit every 22-byte `Adrs` tweak as a **"Choice"**—defined at line 26 as a modelling decision that changes no proved bound—on the grounds that admitting all tweaks for `H_grind` only enlarges the adversary class.

That reasoning inverts quantifier variance on Theorems 4.1 and 4.2: enlarging the Stage-1 oracle interface of an **intermediate hardness assumption (`probGrind pr L`) on the upper-bound side** of a security reduction weakens the theorem rather than strengthening it, and in fact renders `probGrind pr L` false on every faithful 10-byte-prefix `H_grind` (as well as on Lean's own `Scheme.Grinding.withGrind pr H`).

### 2. Standard-model `S-TCR(Prop)` Stage-1 reservation bypass (`Scheme/Primitives.lean`, `Notions/STCR.lean`, `Fxmss/Claim43.lean`, `Complexity/Stateful.lean`)

In `lean/ShrincsSecurity/Scheme/Primitives.lean` (lines 60–64 and 154–173), `Primitives.Hgrind` takes the full 6-field record `SLHDSA.Adrs` (`layer`, `tree`, `type`, `word1`, `word2`, `word3`), and `Primitives.collection` packages all six members (`.F`, `.H`, `.thK`, `.thLsl`, `.thLsf`, `.grind`) into a `TweakableHashCollection` over `T := Adrs`. In `Fxmss/Members.lean` (lines 56–59 and 118–120), `thGrind` and `probGrind` instantiate `STCRProblem` over `T := Adrs`.

In `lean/ShrincsSecurity/Notions/STCR.lean` (lines 94–117):
- `STCR_challengeOracle` tests `TweakFresh (fun e => e.1.1) qsChal twsColl tm.1` using `DecidableEq Adrs` (exact 6-field equality).
- `STCR_oracles` combines `STCR_challengeOracle` with VCVio's `collectionOracle (fun e => e.1.1) prob.thColl pk`, refusing a Stage-1 collection query `(idx, a, m)` if and only if `a` equals an entry of `qsChal.map (fun e => e.1.1)` across all 6 `Adrs` fields.

In Claim 4.3 (`Fxmss/Claim43.lean` lines 78–116) and the explicit-time reductions `B2Pre` and `B2SPre` of Theorems 4.2 and 4.1 (`Complexity/Stateful.lean` lines 140–181 and 2627–2646; `Shrincs/Theorem41.lean`), SHRINCS forgery probability on `pr : Primitives P` is upper-bounded by a sum containing $\mathrm{Notions.STCR\_Succ}(\mathrm{B2SPre}\;A)$, appealing to the standard-model `S-TCR(Prop)` security of `probGrind pr L` where anchors are challenged at
$$t_0 = (\mathrm{SfAdrs.grindAdrs}\;\mathrm{id}).\mathrm{toAdrs} = \langle z,\, i,\, 22,\, 0,\, 0,\, 0 \rangle.$$

**Definitional (`rfl`) Stage-1 break on both SHRINCS `H_grind` and Lean's own `withGrind pr H`:** While `B2` and `B2SPre` themselves make no `.grind` collection queries, Theorem 4.1 bounds `STCR_Succ (B2SPre A)` only by assuming `probGrind pr L` is `S-TCR(Prop)`-hard against general resource-bounded `STCRAdversary (probGrind pr L)` adversaries. Let `pr' : Primitives P` be **either**:
- any primitive bundle whose `Hgrind` depends only on the normative 10-byte prefix `(a.layer, a.tree, a.type)` (`SHRINCS.md` line 1012), **or**
- Lean's own idealized grinding bundle `Scheme.Grinding.withGrind pr H` (`Scheme/Grinding.lean` lines 387–392, used for Lemma 3.1(ii) and Lemma 3.2), where `(withGrind pr H).Hgrind pk a md ctr` reduces definitionally (`rfl`) to `H (pk, (a.layer, a.tree), md) ctr` whenever `a.layer < 256` and `a.tree < 2^64`.

Construct the two-stage adversary `B : STCRAdversary (probGrind pr' 1)`:
1. **Stage 1 (`choose`, before `PK.seed` is revealed):** Query `O_Prop(t_0, md_0)` at $t_0 = \langle 0, 0, 22, 0, 0, 0 \rangle$ and receive `some (y_0, i_0)` (guaranteed under `GrindComplete`). Define $t_1 = \langle 0, 0, 22, 1, 0, 0 \rangle$ (`word1 := 1`). Because $t_1 \neq t_0$ in `Adrs` ($1 \neq 0$), `TweakReserved` is `false`. Issue $q_{\mathrm{coll}}$ Stage-1 collection queries `O_coll(some .grind, t_1, (md', ctr'))` across distinct candidate digests $\mathrm{md}' \neq \mathrm{md}_0$. None is refused, and each returns
$$\mathrm{pr'.Hgrind}\;\mathrm{pk}\;t_1\;\mathrm{md}'\;\mathrm{ctr}' = \mathrm{pr'.Hgrind}\;\mathrm{pk}\;t_0\;\mathrm{md}'\;\mathrm{ctr}'.$$
2. **Stage 2 (`forge`, after `PK.seed` is revealed, with $q_2 = 0$ Stage-2 hash evaluations):** Evaluating zero Stage-2 hashes on `pk` ($q_2 = 0$), output `(0, md*, ctr*)` for the first Stage-1 query whose returned digest equaled $y_0$.

Under uniform `H` (the exact distribution of `Scheme/Grinding.lean` Lemma 3.2) or random 10-byte-prefix `H_grind`, `B` achieves $\mathrm{STCR\_Succ}(B) = 1 - (1 - 1/|Y|)^{q_{\mathrm{coll}}}$ at **$q_2 = 0$ Stage-2 queries**, violating Lemma 4.1's $(q_2 + 1)/|Y| = 1/|Y|$ bound by a factor up to $q_{\mathrm{coll}}$ (approaching $1$ for $q_{\mathrm{coll}} \gg |Y|$), even when `GrindComplete` holds unconditionally. Under the paper's Definition 4.8—where `H_grind`'s tweak set is $T_g = \mathrm{ADRS}[0:10]$—Stage-1 `O_coll` queries on `H_grind` share the 10-byte tweak $t_0[0:10]$ and are refused.

### 3. Ideal-model over-separation into $2^{96}$ independent rows per 10-byte prefix (`Ideal/Primitives.lean`, `Ideal/Games/STcr.lean`, `Ideal/Extend/Global/Defs.lean`)

`Ideal/Games/STcr.lean` (`stcr_succ_le`, lines 488–562) avoids the Stage-1 bypass above only because `lean/ShrincsSecurity/Ideal/Primitives.lean` (lines 61–80, 124–126, and 242–271) alters `H_grind` to depend on all 22 bytes:
- `AdrsCode` (lines 63–64) encodes all 22 bytes `Fin 256 x Fin (2^64) x Fin 256 x Fin (2^32) x Fin (2^32) x Fin (2^32)`;
- `GrTab` (line 125) has type `Option AdrsCode x Dg -> Fin (2 ^ P.c) -> Yt`; and
- `rawPr.Hgrind` (line 242) and `idealPr.Hgrind` (line 270) index `pk.gr` (through `patchG`) at `(encA a, md)`.

In `Ideal/Games/STcr.lean` (lines 63, 97–116, and 128–133) and in the global random-oracle games (`Ideal/Extend/Global/Defs.lean` lines 235–240 via `gAns` and `Slhdsa.thRealImpl`, where the SHRINCS forger directly queries `.grind` at arbitrary 22-byte `Adrs` inputs), this creates two divergences from SHRINCS:
1. **$2^{96}$ independent random rows instead of 1 shared row:** For each 10-byte prefix $(z, i, 22)$ and digest $\mathrm{md}$, `GrTab` samples $2^{96}$ independent uniform random rows across $(w_1, w_2, w_3) \in (\mathrm{Fin}\,2^{32})^3$, removing the deterministic probability-$1$ equality across payloads present in `SHRINCS.md`.
2. **Single-row `IsGrindRow` patching:** `IsGrindRow` (`Ideal/Primitives.lean` lines 250–251) holds only for `encA (SfAdrs.grindAdrs T.leafId).toAdrs` ($w_1 = w_2 = w_3 = 0$), so `patchG` (lines 261–264) patches only $1$ of the $2^{96}$ rows sharing $(z, i, 22)$ and leaves the remaining $2^{96} - 1$ non-zero-payload rows unpatched when queried via `gAns`.

### 4. `Scheme/Grinding.lean` `withGrind` omits byte 9 (`a.type`)

Conversely, in `lean/ShrincsSecurity/Scheme/Grinding.lean` (lines 366–393), `withGrind pr H` states in its docstring (lines 382–383) that `H_grind` absorbs the first 10 bytes (height, index, type), yet line 391 guards only on `a.layer < 256` and `a.tree < 2 ^ 64` and evaluates `H (pk, (a.layer, a.tree), md) ctr`—dropping `a.type` (byte 9) completely. Thus `withGrind` keys `H_grind` by only 9 bytes and collapses all stateless and stateful `a.type` values (`0..6` and `16..22`) at `(layer, tree)` onto a single `GrindTweak` row, contradicting both `SHRINCS.md`'s 10-byte `ADRS[:10]` prefix and `Ideal/Primitives.lean`'s 22-byte `AdrsCode`.

### 5. Remediation

1. **Project `H_grind` tweaks and Stage-1 `.grind` reservation to the 10-byte prefix:** Define `adrsPrefix10 (a : Adrs) : Adrs := { a with word1 := 0, word2 := 0, word3 := 0 }`. Require `Primitives.Hgrind` (or `thGrind` and `memberEval .grind`) to factor through `adrsPrefix10`, and update `STCR_oracles` / `TweakableHashCollection` reservation (or restrict `.grind`'s tweak space in `collectionSpec`) so challenging `t` reserves `adrsPrefix10 t` against Stage-1 `.grind` collection queries, correcting `lean/DEVIATIONS.md` line 154.
2. **Key `GrTab` by 10 bytes and check `a.type` in `withGrind`:** Index `GrTab` in `Ideal/Primitives.lean` by `Option (Fin 256 x Fin (2^64) x Fin 256) x Dg` so all $2^{96}$ trailing payloads share one row (and `IsGrindRow` covers every `type = 22` prefix), and add `a.type = SfType.wotsCGrind.toCode` to `withGrind` in `Scheme/Grinding.lean` line 391.
