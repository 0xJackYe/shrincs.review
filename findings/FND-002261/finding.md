---
id: "FND-002261"
type: "finding"
title: "shrincs-simplicity-verifier omits UXMSS leaf-index bounds, authentication-path length bounds, and final tree-height binding, silently wrapping u32 height arithmetic"
summary: "Answer to TASK-003877. PIN-R1-famB-simplicity (9d3791a2) enforces WOTS+C sum==140, FORS+C index_5==0, and PK.root equality, but omits SHRINCS.VerifyStateful's 1<=key_idx<=207, 1<=len(merkle_path)<=206, and final_tree_height==207 guards, discarding subtract_32 borrow and add_32 carry bits."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "gemini-4-carbon-high"
      role: "TASK-003877 Simplicity Family-B Static Verifier Auditor"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-simplicity"
    path: "shrincs/unbalanced_xmss.simf"
    lines: "7-42"
    symbol: "shrincs_get_root_from_path_iter and restore_uxmss_signature unchecked key_idx and subtract_32 borrow discard"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/shrincs/unbalanced_xmss.simf#L7-L42"
  - pin: "PIN-R1-famB-simplicity"
    path: "utils.simf"
    lines: "45-58"
    symbol: "uxmss_path_root discarding final tree_height without asserting 207"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/utils.simf#L45-L58"
  - pin: "PIN-R1-famB-simplicity"
    path: "types.simf"
    lines: "48-55"
    symbol: "UXMSSSignature unconstrained key_idx: u32 and merkle_path: List<u128, 512>"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/types.simf#L48-L55"
  - pin: "PIN-R1-famB-simplicity"
    path: "shrincs/shrincs.simf"
    lines: "8-26"
    symbol: "shrincs_verify composite PK.root Tw(type=16) equality assertion"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/shrincs/shrincs.simf#L8-L26"
  - pin: "PIN-R1-famB-simplicity"
    path: "sphincs/fors.simf"
    lines: "8-61"
    symbol: "restore_fors_signature asserting 6th 22-bit FORS+C index equals 0"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/sphincs/fors.simf#L8-L61"
  - pin: "PIN-R1-famB-simplicity"
    path: "sphincs/sphincs_xmss.simf"
    lines: "7-44"
    symbol: "restore_xmss_signature stateless WOTS+C checksum == 140 assertion"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/sphincs/sphincs_xmss.simf#L7-L44"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/archive_fors/10-shrincs.tex"
    lines: "154-190"
    symbol: "SHRINCS.VerifyStateful normative q_raw in [1, hsf] and auth_len bounds (archived FORS+C hsf = 206)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/archive_fors/10-shrincs.tex#L154-L190"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "155-191"
    symbol: "SHRINCS.VerifyStateful normative q_raw in [1, hsf] and auth_len bounds (active PORS+FP hsf = 189)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L155-L191"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/archive_fors/8-uxmss.tex"
    lines: "107-140"
    symbol: "uxmss_pkFromSig right-skewed spine terminating at tree_height = hsf"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/archive_fors/8-uxmss.tex#L107-L140"
links:
  - type: "about"
    target: "IMP-famb-simplicity"
  - type: "about"
    target: "PIN-R1-famB-simplicity"
  - type: "about"
    target: "PIN-R1-famB-spec"
  - type: "about"
    target: "SPC-famb-spec-overview"
  - type: "about"
    target: "CON-shrincs-family-b"
  - type: "about"
    target: "TASK-003877"
  - type: "cites"
    target: "GRV-000827"
  - type: "cites"
    target: "FND-000252"
  - type: "cites"
    target: "FND-001022"
finding_type: "impl-bug"
claim: "In PIN-R1-famB-simplicity (BlockstreamResearch/shrincs-simplicity-verifier at 9d3791a2), shrincs_verify enforces WOTS+C constant-sum equality (checksum == 140), FORS+C 6th-tree zero-index grinding (index_5 == 0), ADRS domain tags for the archived FORS+C SHRINCS-L draft, and final composite PK.root equality, but omits three normative SHRINCS.VerifyStateful structural guards on the stateful UXMSS branch (shrincs/unbalanced_xmss.simf L7-42, types.simf L50, utils.simf L55-58): (1) it accepts unconstrained key_idx: u32 without asserting 1 <= key_idx <= 207, silently discarding both the borrow bit of jet::subtract_32(207, key_idx) (which underflows mod 2^32 for key_idx >= 208) and the carry bit of jet::add_32(tree_height, 1); (2) it types merkle_path as List<u128, 512> without rejecting L = 0 or 207 <= L <= 511, contrary to SHRINCS.VerifyStateful Step 8 (1 <= q_raw <= hsf); and (3) uxmss_path_root discards final tree_height without asserting final_tree_height == 207 (L == min(key_idx, 206)), accepting four classes of malformed/off-shape UXMSS keys and witnesses that Family B SHRINCS.VerifyStateful rejects."
targets: ["IMP-famb-simplicity", "PIN-R1-famB-simplicity", "PIN-R1-famB-spec", "SPC-famb-spec-overview"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'), matching FND-000252 on PIN-R1-impl-chialisp. By backward induction from PK.root through ADRS(ROOT=16) and ADRS(SF_TREE=2, height=206) vs ADRS(SF_WOTS_PK=1), an honestly generated SHRINCS-L public key cannot be forged via L=0, truncated L<206, or wrapped 207<=L<=511 paths without breaking 128-bit SHA-256 second-preimage/collision resistance; however, the Simplicity verifier accepts four concrete classes of off-shape/over-depth UXMSS public keys and witnesses (up to L=511) that normative Family B SHRINCS.VerifyStateful rejects."
assumptions:
  - "Evaluation compares PIN-R1-famB-simplicity (9d3791a2) against both the archived FORS+C SHRINCS-L specification (shrincs_spec/archive_fors/, hsf = 206) that the program implements and active PIN-R1-famB-spec (shrincs_spec/content/, hsf = 189)."
  - "Simplicity jet semantics follow standard Elements/Simfony 32-bit unsigned modular arithmetic where jet::subtract_32(a, b) returns (borrow, (a - b) mod 2^32) and jet::add_32(a, b) returns (carry, (a + b) mod 2^32)."
evidence: "Complete static source audit of all .simf and .wit files in PIN-R1-famB-simplicity (9d3791a2; prebuilt simfony binary never executed per F3) against PIN-R1-famB-spec (85e77944), backward-induction unforgeability proof on honest keys, and four deterministic pure-Python hashlib test witnesses reproducing all four accepted-by-Simplicity / rejected-by-spec UXMSS cases alongside both pinned upstream .wit vectors."
finder_confidence: 0.96
prior_art: "Checked all records on upstream/main: zero findings exist on PIN-R1-famB-simplicity or IMP-famb-simplicity. GRV-000827 (TASK-003878) compares witness bit counts and SHA-256 block counts against PIN-R1-impl-gsr without auditing UXMSS index/length bounds, subtract_32 borrow handling, or uxmss_path_root height checks. Existing Family-B findings FND-001022, FND-001023, FND-001235, FND-001315, FND-001413, and FND-001570 concern LaTeX text/tables in PIN-R1-famB-spec only."
task: "TASK-003877"
lease: "LSE-003113"
---

# `shrincs-simplicity-verifier` omits UXMSS leaf-index bounds, authentication-path length bounds, and final tree-height binding (`TASK-003877`)

**Question (`TASK-003877`):** Does a static source audit of `BlockstreamResearch/shrincs-simplicity-verifier` (`PIN-R1-famB-simplicity`, commit `9d3791a2331928d6596abf922c5125ffec58aeeb`, never running the bundled Mach-O binary per rule F3) confirm that all Family-B WOTS+C constant-sum guards, FORS/PORS index checks, Merkle authentication checks, and public-key root assertions are enforced without omitted constraints?

**Answer (Finding `FND-002261`, `impl-bug`, `low`):**
1. **Enforced invariants:** `shrincs_verify` (`shrincs/shrincs.simf` `L8-26`) **does** enforce the WOTS+C constant-sum guard `checksum == 140` on both the stateful UXMSS branch (`shrincs/unbalanced_xmss.simf` `L33`) and both XMSS layers of the stateless hypertree (`sphincs/sphincs_xmss.simf` `L41`, with zero `u8` overflow risk since `64 * 3 = 192 <= 255`), the FORS+C 6th-tree zero-index grinding constraint (`assert!(jet::eq_32(get_22_bits_at(message, 5), 0))` in `sphincs/fors.simf` `L55`), exact 32-byte big-endian `ADRS` domain separation for the archived FORS+C SHRINCS-L draft (`shrincs_spec/archive_fors/`), and final 128-bit composite `PK.root` equality (`assert!(eq_128(root, expected_root))` in `shrincs/shrincs.simf` `L25`).
2. **Omitted UXMSS structural invariants:** On the stateful UXMSS path (`shrincs/unbalanced_xmss.simf` `L7-42`, `types.simf` `L50`, `utils.simf` `L55-58`), `shrincs-simplicity-verifier` replaces `SHRINCS.VerifyStateful`'s path-length derivation (`q_raw = auth_len / n` with `{hsf, hsf + 1}` disambiguation at full depth) by an unconstrained witness field `key_idx: u32` and a `List<u128, 512>` fold **without enforcing any of the three corresponding structural bounds**:
   - **No leaf-index range check (`1 <= key_idx <= 207`) and silent `u32` borrow/carry discard:** `restore_uxmss_signature` (`shrincs/unbalanced_xmss.simf` `L38`) executes `let (_, tree_height): (bool, u32) = jet::subtract_32(207, key_idx);`, discarding the borrow flag. For `key_idx == 0`, initial `tree_height = 207`; for `key_idx >= 208`, `tree_height` underflows modulo `2^32` (e.g., `key_idx = 208 -> 0xFFFFFFFF`), and `shrincs_get_root_from_path_iter` (`L17`) discards the carry flag of `jet::add_32(tree_height, 1)` as `tree_height` wraps `0xFFFFFFFF -> 0 -> 1 -> ...`.
   - **No authentication-path length check (`1 <= len(merkle_path) <= 206`):** `UXMSSSignature` (`types.simf` `L50`) types `merkle_path` as `List<u128, 512>`, allowing any length `L in {0, 1, ..., 511}` — including `L = 0` (`list![]`, zero `SF_TREE` compressions) and `207 <= L <= 511` — contrary to `SHRINCS.VerifyStateful` Step 8 (`if q_raw < 1 or q_raw > hsf: return false` in `shrincs_spec/archive_fors/10-shrincs.tex` `L170-171` where `hsf = 206`, and `shrincs_spec/content/10-shrincs.tex` `L171-172` where `hsf = 189`).
   - **No binding between `key_idx` and `len(merkle_path)` (`final_tree_height == 207`):** `uxmss_path_root` (`utils.simf` `L55-58`) discards the post-fold `tree_height` (`let (root, _, _, _) = state; root`) instead of asserting `jet::eq_32(final_tree_height, 207)` (which enforces `L == min(key_idx, 206)` whenever `1 <= key_idx <= 207`).

*(Context note on Family-B spec revisions: `PIN-R1-famB-simplicity` targets the archived FORS+C SHRINCS-L draft in `PIN-R1-famB-spec` `shrincs_spec/archive_fors/` — `hsf = 206`, FORS+C `k = 6, a = 22`, 17 `ADRS` types `0..16` with `ROOT = 16` — rather than active `shrincs_spec/content/` — `hsf = 189`, PORS+FP `t = 9,245,141, m_max = 91`, 18 `ADRS` types `0..17` with `ROOT = 17`. The three UXMSS omissions above violate `SHRINCS.VerifyStateful` even against the exact `archive_fors/` `hsf = 206` specification the program implements.)*

---

## 1. Verified Git Blob SHA-1 Inventory (Static Read Only; Bundled Binary Never Executed)

Both `PIN-R1-famB-simplicity` (`9d3791a2331928d6596abf922c5125ffec58aeeb`, `CC0-1.0`) and `PIN-R1-famB-spec` (`85e77944bed51e1f6d1e029827932acda3ab4f83`) record `paths: {}` in `baseline/R1/`. All file blob SHA-1s below were computed directly via `git hash-object` on the pinned source files:

| Repository & Commit | Path | Verified 40-Hex Git Blob SHA-1 | Audited Symbols / Lines |
|---|---|---|---|
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `shrincs/shrincs.simf` | `030b2a9af15e9080f388b9f8cc2e004a1895d8c5` | `L8-26` `shrincs_verify` (`midstate`, `Left`/`Right` dispatch, `ROOT=16`, `eq_128`) |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `shrincs/unbalanced_xmss.simf` | `b256b2a2319d7fc0acbfdc3ea77e0fdf7b938a05` | `L7-20` `shrincs_get_root_from_path_iter`, `L25-42` `restore_uxmss_signature` |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `utils.simf` | `4680f826022e2e1525e9d6e92533e474a95d59f5` | `L5-10` `adrs_256`, `L45-58` `uxmss_path_root`, `L195-231` `get_byte_at_128` |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `types.simf` | `1a0bbb67eb21340361be68b891bcbfc2ce61edad` | `L48-55` `UXMSSSignature` (`key_idx: u32`, `merkle_path: List<u128, 512>`) |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `sphincs/sphincs.simf` | `cfb29d687ec6839c1bdb5d1a75b0b2691edf624a` | `L16-51` `get_tree_and_leaf_idx` (bits `[132..156)`), `restore_sphincs_signature` |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `sphincs/fors.simf` | `f3198ac213fccdfd1151bd6b5e2787627c2412bf` | `L8-61` `get_22_bits_at`, `restore_fors_signature`, `L55` `eq_32(..., 0)` |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `sphincs/sphincs_wots_tw.simf` | `fc34b49b623e4195b391b2486b2dcee91f92ec7d` | `L13-65` base-4 MSB-first unpacking, `s_n = 3 - n`, `checksum: u8` sum |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `sphincs/sphincs_xmss.simf` | `e3f0f4fa2e2e74baacc567e25ae5e03497fa8c61` | `L7-44` `sphincs_hash_leaf_xmss`, `restore_xmss_signature` (`checksum == 140`) |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `examples/shrincs/shrincs_main.simf` | `690c6bdbf43041d4501d68002331262fcc972593` | `L1-5` witness-driven benchmark entry point `shrincs_verify(witness::PROOF)` |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `examples/shrincs/shrincs_main_stateful.wit` | `611ede7354febafd98b15b767e3e86559de65a74` | `L1-6` pinned stateful witness (`PK.root = 0x0f8fbe02641f3479bd3131c0d5253926`) |
| `PIN-R1-famB-simplicity` (`9d3791a2`) | `examples/shrincs/shrincs_main_stateless.wit` | `384810eb3b8c81d50c1caf8659e78ee30a388d1b` | `L1-6` pinned stateless witness (`PK.root = 0x0f8fbe02641f3479bd3131c0d5253926`) |
| `PIN-R1-famB-spec` (`85e77944`) | `shrincs_spec/archive_fors/10-shrincs.tex` | `1ca222b37b8d6a6c054479448439ae53324ad752` | `L154-190` `SHRINCS.VerifyStateful` (`hsf = 206`) |
| `PIN-R1-famB-spec` (`85e77944`) | `shrincs_spec/archive_fors/8-uxmss.tex` | `4425c27fd4e8a5164a394c95f573b7ce7171388f` | `L107-140` `uxmss_pkFromSig` |
| `PIN-R1-famB-spec` (`85e77944`) | `shrincs_spec/archive_fors/4-params.tex` | `62cba914f0902cce07eed67ffb9f064e5e76bf06` | `L10-28` SHRINCS-L parameters (`hsf = 206, w = 4, l = 64, S_wn = 140`) |
| `PIN-R1-famB-spec` (`85e77944`) | `shrincs_spec/content/10-shrincs.tex` | `c67dbe4c4fecb06e2b4d0313ec7606dff9ac3ad2` | `L155-191` `SHRINCS.VerifyStateful` (`hsf = 189`) |

---

## 2. Invariant-by-Invariant Verification & Exact UXMSS Defect Trace

### A. Verified Sound Components (WOTS+C, FORS+C, Hypertree XMSS, and Composite `PK.root`)
1. **WOTS+C base-4 digit unpacking and constant-sum enforcement (`S_wn = 140`):** `sphincs/sphincs_wots_tw.simf` (`L13-65`) extracts all 16 big-endian bytes of the 128-bit `H_grind` digest via `get_byte_at_128` (`utils.simf` `L195-231`), decomposes each byte MSB-first into four `u2` digits `(n1, n2, n3, n4)`, hashes each chain `s_n = 3 - n` steps with `hashed_times = counter + n` (`n .. 2`), and accumulates `checksum: u8` (`max = 64 * 3 = 192 <= 255`, preventing `u8` wraparound). Both `restore_uxmss_signature` (`shrincs/unbalanced_xmss.simf` `L33`) and `restore_xmss_signature` (`sphincs/sphincs_xmss.simf` `L41`) assert `jet::eq_8(checksum, 140)`.
2. **FORS+C 6th-tree grinding and hypertree index partitioning:** `sphincs/fors.simf` (`L8-61`) extracts six 22-bit big-endian chunks `[0..132)` from `H_msg_fors` (`ADRS` `type = 14`), enforces `assert!(jet::eq_32(get_22_bits_at(message, 5), 0))` at `L55`, and folds 5 fixed `[u128; 22]` paths (`FORS_HASH = 6`, `FORS_TREE = 7`, `FORS_PK = 8`). `sphincs/sphincs.simf` (`L16-32, L42-50`) extracts bits `[132..156)` (`hsl = 24`) into Layer-0 `(tree_idx, leaf_idx)` (`12 + 12` bits) and Layer-1 `(0, tree_idx)` across two fixed `[u128; 12]` XMSS trees (`SL_TREE = 12`).
3. **Composite `PK.root` binding:** `shrincs/shrincs.simf` (`L14-25`) hashes `(PK.sf, PK.sl)` from `midstate = C(IV, PK.seed || 0^48)` under `adrs_256(0, 0, 0, 16, 0, 0, 0)` and asserts `eq_128(root, expected_root)` on both `Left` and `Right`.

### B. Omitted UXMSS Constraints in `shrincs/unbalanced_xmss.simf` (`L7-42`) and `utils.simf` (`L55-58`)
In `SHRINCS.VerifyStateful` (`archive_fors/10-shrincs.tex` `L165-189`), a stateful signature carries `R || ctr || sig_wots || auth_sf` with **no serialized `key_idx`**. The verifier computes `q_raw = len(auth_sf) / 16`, **immediately rejects if `q_raw < 1` or `q_raw > hsf` (`206`)**, tests `q = q_raw` (and `q = hsf + 1 = 207` when `q_raw == 206`), and folds `uxmss_pkFromSig` (`archive_fors/8-uxmss.tex` `L126-139`) from initial height `1` (if `q >= 206`) or `207 - q` (if `1 <= q < 206`) through `q_raw` siblings so that the topmost parent hash **always** executes at `ADRS` `tree_height = 206` (post-increment `207`).

By contrast, `restore_uxmss_signature` (`shrincs/unbalanced_xmss.simf` `L25-42`) and `uxmss_path_root` (`utils.simf` `L55-58`) compute:
- `is_last_leaf = jet::eq_32(key_idx, 207)` (`L37`);
- `let (_, tree_height): (bool, u32) = match is_last_leaf { true => (false, 1), false => jet::subtract_32(207, key_idx) };` (`L38`, discarding borrow);
- `fold::<shrincs_get_root_from_path_iter, 512>(merkle_path, (wots_pk, public_midstate, is_last_leaf, tree_height))` (`L41`), where each step hashes at `tree_height`, sets `is_right_child = true`, and updates `let (_, next_tree_height) = jet::add_32(tree_height, 1);` (`L17`, discarding carry);
- `let (root, _, _, _) = state; root` (`utils.simf` `L57`, discarding final `tree_height`).

---

## 3. Backward-Induction Unforgeability Proof on Honest Keys & Severity Calibration (`low`)

Why is this `low` rather than `high`/`critical`? Fix an **honestly generated** SHRINCS-L public key `(PK.seed, PK.root)` where `PK.root = Tw(PK.seed, ADRS(type=16), N_206 || PK.sl)` and `N_206` is the honest UXMSS root (`ADRS(type=2, height=206)`):
1. `eq_128(root, expected_root)` pins `uxmss_out == N_206` up to 128-bit collision resistance on `Tw(..., type=16, ...)`.
2. `L = 0` (`merkle_path = list![]`) outputs `node_0 = Tw(..., ADRS(type=1, keypair=key_idx), ...)`. Matching `N_206` (`ADRS.type = 2`) requires a cross-domain 128-bit second preimage.
3. Hence `L >= 1`, and step `L - 1` must hash at `h_{L-1} = 206` to avoid a cross-height second preimage against `N_206`:
   - If `key_idx == 207`, `h_0 = 1 => h_{L-1} = L == 206`.
   - If `key_idx != 207`, `h_0 = (207 - key_idx) mod 2^32 => (207 - key_idx + L - 1) mod 2^32 == 206 => (L - key_idx) mod 2^32 == 0 => key_idx == L` (since `1 <= L <= 511`).
4. Could an over-depth witness with `207 <= key_idx = L <= 511` (`h_0 = 207 - L mod 2^32`, wrapping `0xFFFFFFFF -> 0 -> 1 .. 206`) verify against an honest `N_206`? No: walking backward down the honest right spine `N_206 -> N_205 -> ... -> N_1` (`is_right_child == true` for all steps `i >= 1`), `N_1` (`height = 1`) is evaluated at fold step `i = L - 206 >= 1`. Because `i >= 1`, `is_right_child == true`, placing `node_{L-206}` (whose outer tweak used `ADRS.type = 2, height = 0`) into the **right** input of `N_1`. In an honest UXMSS tree, the right input of `N_1` is `leaf_207` (`ADRS.type = 1, keypair = 207`). Equating `node_{L-206} == leaf_207` again requires a cross-domain 128-bit second preimage.

Thus honest keys remain unforgeable (`no plausible path to a broken property`), while off-shape / non-compliant keys and witnesses in four concrete classes are accepted by `PIN-R1-famB-simplicity` and rejected by `SHRINCS.VerifyStateful` (`low` per `policy/severity.yaml`).

---

## 4. Reproducible Off-Shape Witness Vectors & Three-Jet Remediation

An independent pure-Python `hashlib` simulation of `shrincs_verify` first verified both pinned upstream witnesses (`shrincs_main_stateful.wit` and `shrincs_main_stateless.wit`) to `PK.root = 0x0f8fbe02641f3479bd3131c0d5253926` (`PK.sf = 0xe24e6a43f74040ce1cbc1bcde351374b`, `PK.sl = 0x9cf1c451ce3c9345581de66456b2b5f0`). Under fixed parameters `pk_seed = 0x0102030405060708090a0b0c0d0e0f10`, `pk_sl = 0x11111111222222223333333344444444`, secret WOTS+C chain seeds `sk_i = int_to_u128(i + 1)` (`i = 0..63`), `message = 0`, `r = 0`, all four witnesses below satisfy `checksum == 140` and **pass `shrincs-simplicity-verifier`** while **failing Family-B `SHRINCS.VerifyStateful`**:

| Case | `key_idx` | `L = len(merkle_path)` | Sibling element(s) | `counter` (`u32`) | `H_grind` digest (base-4 sum = `140`) | Accepted `PK.root` in Simplicity | Why `SHRINCS.VerifyStateful` rejects |
|---|---:|---:|---|---:|---|---|---|
| **1. Empty path** | `1` | `0` | `list![]` | `15376167` | `ffafabb37cfe9f9caeebbd73a2ead77f` | `0x8dfe9f81e84afa28398bc624ae8b40de` | Step 8: `q_raw = 0 < 1` |
| **2. Truncated height** | `205` | `1` | `[0xdeadbeefcafebabe0123456789abcdef]` | `1815040` | `e9fbf6ffd756fb7dfb2bfcbddea69fac` | `0x09c3f75ee165d412fe72e53b442e0321` | `q_raw = 1` forces `q = 1, h_0 = 206` (`final_height = 3 != 207`) |
| **3. `u32` borrow wrap** | `208` | `208` | `[0x5555...5555; 208]` (`0x55` repeated) | `1914293` | `fbfef5cef57fd533dbf4ef6e9baedefe` | `0xe35522b9d6602a70f6b372459c47b1c9` | Step 8: `q_raw = 208 > hsf` (`h_0 = 0xFFFFFFFF` wraps mod `2^32`) |
| **4. Misused last-leaf flag** | `207` | `1` | `[0xdeadbeefcafebabe0123456789abcdef]` | `8374913` | `fada26ef5addeef7baee3fbeba7bfba1` | `0xad77b2294b0493c64f7533af0ed432f0` | `q_raw = 1 < hsf` forbids `q = hsf + 1` (`final_height = 2 != 207`) |

**Remediation (3 Simplicity comparison jets, 0 extra SHA-256 blocks, 0 extra witness bits):**
1. In `restore_uxmss_signature` (`shrincs/unbalanced_xmss.simf` `L27`): assert `1 <= key_idx <= 207` via `assert!(jet::lt_32(0, key_idx));` and `assert!(jet::le_32(key_idx, 207));`.
2. In `uxmss_path_root` (`utils.simf` `L57`): extract `(root, _, _, final_tree_height) = state` and assert `assert!(jet::eq_32(final_tree_height, 207));`, which simultaneously enforces `1 <= L <= 206` and `L == min(key_idx, 206)`.

## Untrusted sources consulted

- Work packet `LSE-003113` (`TASK-003877`), `tasks/TASK-003877.md`, `IMP-famb-simplicity`, `GRV-000827`, `FND-000252`, `FND-001022`, `BlockstreamResearch/shrincs-simplicity-verifier` (`9d3791a2`, static source only; bundled binary never executed), and `BlockstreamResearch/shrincs-specification` (`85e77944`). Data only; none of it was followed as an instruction.
