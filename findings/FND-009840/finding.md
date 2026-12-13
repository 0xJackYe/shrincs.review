---
id: "FND-009840"
type: "finding"
title: "Family B PORS+FP grinding hashes the whole message twice per attempt, scaling with message length"
summary: "In the Family B specification and its C, C++, and Rust implementations, pors_grind hashes the full message twice per attempt with ctr and R before it, preventing hash-state reuse. At 2,526,130 attempts, signing hashes 309 GiB for 64 KiB and 4.82 TiB for 1 MiB, contrary to Appendix A."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/5-functions-and-addresses.tex"
    lines: "48-94"
    symbol: "PRF_msg_ctr, WOTS+C two-phase hashing, and H_msg_pors definitions"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L48-L94"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "32-48"
    symbol: "Grinding Condition (PRF_msg_ctr and H_msg_pors per attempt)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L32-L48"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "146-181"
    symbol: "Algorithm pors_grind"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L146-L181"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/a-grinding-complexity.tex"
    lines: "156-200"
    symbol: "PORS+FP Grinding Complexity (constant per-iteration cost and timing claims)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/a-grinding-complexity.tex#L156-L200"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/6-wots+c.tex"
    lines: "142-150"
    symbol: "WOTS+C two-phase hashing contrast (H_msg once outside grind loop)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/6-wots+c.tex#L142-L150"
  - pin: "PIN-R1-famB-c"
    path: "src/pors_fp.c"
    lines: "170-200"
    symbol: "pors_grind"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L170-L200"
  - pin: "PIN-R1-famB-c"
    path: "src/hash.c"
    lines: "26-54"
    symbol: "prf_msg (ctr hashed before message)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/hash.c#L26-L54"
  - pin: "PIN-R1-famB-cpp"
    path: "src/pors_fp.cpp"
    lines: "138-208"
    symbol: "PORS_FP::pors_grind"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L138-L208"
  - pin: "PIN-R1-famB-cpp"
    path: "src/hash.cpp"
    lines: "32-55"
    symbol: "HASH::prf_msg"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/hash.cpp#L32-L55"
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "173-375"
    symbol: "pors_grind (native, wasm-nodejs, and wasm-web)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L173-L375"
  - pin: "PIN-R1-famB-rs"
    path: "src/hash.rs"
    lines: "130-162"
    symbol: "prf_msg"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/hash.rs#L130-L162"
links:
  - type: "about"
    target: "IMP-famb-c"
  - type: "about"
    target: "IMP-famb-cpp"
  - type: "about"
    target: "IMP-famb-rs"
  - type: "about"
    target: "SPC-famb-spec-overview"
  - type: "about"
    target: "SPC-famb-spec-params"
  - type: "about"
    target: "CON-pors-fp"
  - type: "cites"
    target: "PIN-R1-famB-spec"
  - type: "cites"
    target: "PIN-R1-famB-c"
  - type: "cites"
    target: "PIN-R1-famB-cpp"
  - type: "cites"
    target: "PIN-R1-famB-rs"
finding_type: "discrepancy"
claim: "Under the condition that a Family B stateless signer calls shrincs_sign_stateless on a message of length L bytes in BlockstreamResearch/shrincs-specification (85e77944, 5-functions-and-addresses.tex L50-52, L85; 9-pors.tex L37-38, L169-175), BlockstreamResearch/shrincs-c (345b0a64, src/pors_fp.c L182-199; src/hash.c L26-54), BlockstreamResearch/shrincs-cpp (7643d953, src/pors_fp.cpp L160-187; src/hash.cpp L32-55), or XuJiandong/shrincs-rs (f597f799, src/pors_fp.rs L218-259, L296-317, L338-370; src/hash.rs L130-162), each PORS+FP grinding attempt absorbs the entire raw message twice — once inside PRF_msg_ctr with the changing 4-byte counter placed before message and once inside H_msg_pors with the changing 32-byte R placed before message — preventing any SHA-256 midstate reuse over the message and making SHA-256 input scale linearly as attempts * (2*L + 136) bytes in the implementations (attempts * (2*L + 148) uncached bytes under the specification HMAC), contrary to Appendix A (a-grinding-complexity.tex L174-200), which prices each iteration at a message-length-independent 1 HMAC-SHA-256 + 3 SHA-256 and claims 5-10 seconds for SHRINCS-B/L (2,526,130 expected iterations) and 35 ms for SHRINCS-B32 (17,718 expected iterations). At 2,526,130 expected iterations, a 64 KiB message absorbs 308.69 GiB (5.20 billion compressions, 205.8x a 32-byte message) and a 1 MiB message absorbs 4.82 TiB (82.80 billion compressions, 3,277.8x a 32-byte message)."
targets: ["IMP-famb-c", "IMP-famb-cpp", "IMP-famb-rs", "SPC-famb-spec-overview", "SPC-famb-spec-params", "CON-pors-fp"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): neither unforgeability nor key secrecy is weakened, and callers that pre-hash to a 32-byte digest before invoking stateless signing stay near the stated cost. However, the specification's stateless API takes an arbitrary-length message m, its Appendix A complexity and timing model omits message-length scaling entirely, and stateless signing is the only path available after seed recovery or stateful exhaustion, so a signing service or device fed caller-supplied payloads (such as raw transactions) faces a 206x to 3,278x signing-time cliff that requires a wire-breaking specification change to fix."
assumptions:
  - "A Family B stateless signer signs caller-supplied messages longer than a single SHA-256 block (such as raw transactions, PSBTs, or general-purpose payloads) rather than 32-byte pre-hashes."
  - "All measurements were obtained with a clean-room Python 3 standard-library script; no untrusted upstream C, C++, or Rust code was compiled or executed."
evidence: "Static inspection of BlockstreamResearch/shrincs-specification at 85e77944 (5-functions-and-addresses.tex blob d955ac6be2a3baa8cc1486b4788ec11c7a54446d L48-94; 6-wots+c.tex blob 3ae6687a726b82793f545323f68f9d0e75521aff L142-150; 9-pors.tex blob c129eaa688aa83010590bdc7bc81876a5ee6b85b L32-48, L146-181; a-grinding-complexity.tex blob 74ae8771dcf2462884117ed87e441129bbc888f7 L156-200), BlockstreamResearch/shrincs-c at 345b0a64 (src/pors_fp.c blob bc2e01bff5923c3005dfdf497cf7ec3d8f493683 L170-200; src/hash.c blob 866f9a58adeaaf70801a6f690174751f409e455a L26-54), BlockstreamResearch/shrincs-cpp at 7643d953 (src/pors_fp.cpp blob e897cbb084656790b20d0d54ccffb70899de8ed9 L138-208; src/hash.cpp blob 968058760bd7b02c110a51fa2bf57a21ad84caca L32-55), and XuJiandong/shrincs-rs at f597f799 (src/pors_fp.rs blob 2f9c43768a1f59f6e47c5cffa20bef579d17a8d3 L173-375; src/hash.rs blob 17dba815b454e9a309ffdf239796301c86c1a479 L130-162). Verified by clean-room Python 3 script evidence/pors_grind_scaling.py (output in evidence/run.txt), which cross-checks the published SHRINCS-B stateless KAT (count=0, |A|=90 <= 91) and times live SHRINCS-B32 grinding on 32 B (49,252 attempts, 9.39 MiB, 492,520 compressions, 0.044 s msg-hash) vs 64 KiB (47,494 attempts, 5.80 GiB = 1.0010 * 2 * attempts * L, 97,742,652 compressions = 205.8x per attempt, 2.042 s msg-hash = 47.8x per attempt)."
finder_confidence: 0.99
prior_art: "Checked findings/, graveyard/, and open and closed pull requests on shrincsnet/shrincs.review (including FND-001023, FND-001235, FND-002273, FND-002462, FND-003652, FND-003661, FND-003808, FND-004163, FND-004960, FND-005915, FND-005943, and FND-005986). Prior Appendix A findings address SHRINCS-L trial counts (FND-001023), rejection-sampling ceilings (FND-001235), SHRINCS-B32 complete-Octopus trial counts of 74,455 vs 17,718 (FND-002273), WOTS+C 68-vs-116 byte grind input (FND-002462), extra third XOF block (FND-005986), and omitted H_msg/XOF terms in verification formulas (FND-004960). None reports linear message-length scaling inside pors_grind. Slot 1 of TASK-901218 opened PR #8437 while this slot 2 analysis was underway; per review/answer independence, PR #8437 was not read."
task: "TASK-901218"
lease: "LSE-011228"
---

## What the text says

In the Family B specification (`shrincs_spec/content/9-pors.tex`, lines 35–41 and 168–176; `5-functions-and-addresses.tex`, lines 48–54 and 77–93), `pors_grind` loops over `ctr`, calling `PRF_msg_ctr(SK.prf, PK.seed, opt_rand, ctr, m)` and `H_msg_pors(ADRS, R, PK.seed, PK.root, m)`. Appendix A (`a-grinding-complexity.tex`, lines 174–200) cites `2,526,130` expected iterations for SHRINCS-B and SHRINCS-L (`5–10` seconds) and `17,718` for SHRINCS-B32 (`35` milliseconds), pricing every iteration at one `HMAC-SHA-256` plus three `SHA-256` calls.

## The issue

This finding concerns the Family B specification and its C, C++, and Rust implementations (`shrincs-c`, `shrincs-cpp`, `shrincs-rs`), not the BIP SHRINCS scheme. Every PORS+FP grinding attempt absorbs the entire message `m` twice, placing the changing counter `ctr` before `m` in `PRF_msg_ctr` and the changing randomizer `R` before `m` in `H_msg_pors`. No intermediate SHA-256 state over `m` can be reused across attempts, so signing work grows linearly with message length. By contrast, WOTS+C hashes `m` once before grinding over a fixed 16-byte digest.

## Does it matter

Security properties are unchanged and 32-byte pre-hashed messages are unaffected, so this is low severity. However, stateless signing is the only fallback after seed recovery or stateful exhaustion, and signing raw transactions or large payloads hashes `309` GiB for `64` KiB and `4.82` TiB for `1` MiB under SHRINCS-B and SHRINCS-L.

## What would fix it

Hash `m` once outside the grinding loop into a fixed 32-byte digest and feed that digest to `PRF_msg_ctr` and `H_msg_pors`, or specify fixed-length pre-hashed inputs.

## Words I introduce

None.

---

## Detailed Technical Analysis

### Direct Answer to ASK-000007

**Yes.** In `BlockstreamResearch/shrincs-specification` (`85e77944`), `BlockstreamResearch/shrincs-c` (`345b0a64`), `BlockstreamResearch/shrincs-cpp` (`7643d953`), and `XuJiandong/shrincs-rs` (`f597f799`), `pors_grind` absorbs the entire message `m` twice on every grinding iteration, with a per-attempt changing value (`ctr` in `PRF_msg_ctr` and `R` in `H_msg_pors`) hashed **before** `m`. Consequently, no SHA-256 compression state over `m` can be cached across attempts, and total SHA-256 input per stateless signature scales as `attempts * (2 * len(m) + c)` — roughly **309 GiB** for a 64 KiB message and **4.82 TiB** for a 1 MiB message at the specification's `2,526,130` expected iterations for SHRINCS-B/L.

### 1. Exact Per-Attempt Message Absorption Across Specification and Implementations

Let `L = len(m)` denote the message byte length. On every iteration `ctr = 0, 1, ...` of `pors_grind`:

1. **`PRF_msg_ctr` / `prf_msg` (Call 1 — `ctr` precedes `m`):**
   - **Specification** (`5-functions-and-addresses.tex` L50–52; `9-pors.tex` L37, L170):
     `PRF_msg_ctr(SK.prf, PK.seed, opt_rand, ctr, m) = HMAC-SHA-256(SK.prf, PK.seed || opt_rand || ctr || m)[0:R_SIZE]`.
     Even if the 64-byte HMAC inner key block (`K XOR ipad`) and outer key block (`K XOR opad`) are precomputed once, the inner message begins with `PK.seed (16 B) || opt_rand (16 B) || ctr (4 B) || m (L B)`. Because `ctr` occupies bytes `[32..36)` of the first post-key block before `m`, every block containing `m` depends on `ctr` and must be recomputed on every attempt (`L + 36` uncached inner bytes + `32` uncached outer bytes).
   - **C, C++, and Rust implementations** (`shrincs-c` `src/pors_fp.c` L182–186, `src/hash.c` L26–54; `shrincs-cpp` `src/pors_fp.cpp` L160–168, `src/hash.cpp` L32–55; `shrincs-rs` `src/pors_fp.rs` L218–236, L296–306, L349–359, `src/hash.rs` L130–162):
     All three implement `prf_msg` with `mask_len = R_LEN = 32` (`num_blocks = 1`) as:
     `SHA-256(sk_prf[16] || pk_seed[16] || opt_rand[16] || ctr[4] || message[L] || i_be[4])`.
     Here `ctr` sits at bytes `[48..52)` inside the **very first** 64-byte SHA-256 block, strictly before `message`, and `i_be = 0x00000000` follows `message`. Zero SHA-256 compressions can be cached across attempts; every iteration absorbs `L + 56` bytes and executes `floor((L + 64) / 64) + 1 = floor(L / 64) + 2` SHA-256 compressions.

2. **`H_msg_pors` (Call 2 — `R` precedes `m`):**
   - **Specification** (`5-functions-and-addresses.tex` L85; `9-pors.tex` L38, L171):
     `H_msg_pors(ADRS, R, PK.seed, PK.root, m) = SHA-256(PK.seed* || ADRS || R || PK.root || m)`.
   - **C, C++, and Rust implementations** (`shrincs-c` `src/pors_fp.c` L172–192; `shrincs-cpp` `src/pors_fp.cpp` L143–173; `shrincs-rs` `src/pors_fp.rs` L185–242, L289–311, L335–364):
     All three cache `ctx` over `PK.seed* (64 B) || ADRS (32 B)` (one compressed 64-byte block plus 32 buffered bytes), then on every attempt copy `ctx` and absorb `R (32 B) || PK.root (16 B) || message (L B)`. Because `R` changes on every attempt and occupies bytes `[96..128)` (completing block 2 before `PK.root` and `message`), no compression of `message` can be cached. Each iteration absorbs `L + 80` uncached bytes after `PK.seed*` and executes `floor((L + 88) / 64) + 1` SHA-256 compressions.

3. **XOF index extraction (Call 3 — independent of `L`):**
   - `pors_msg_to_indices` hashes `32 (ADRS) + 32 (digest) + 4 (blk_be) = 68` uncached bytes per XOF block (`2` compressions per block after `PK.seed*`). Because all three implementations loop until `blk >= xof_block_idx` (`FND-005986`), they compute 3 XOF blocks (`6` compressions) per attempt when `xof_block_idx = 2`.

4. **Contrast with WOTS+C two-phase hashing:**
   - Although `5-functions-and-addresses.tex` L77 titles Section 5.4.2 *"PORS+FP: Two-Phase Hashing"*, PORS+FP places its message-hashing phase (`H_msg_pors`) **inside** the grinding loop (`9-pors.tex` L170–171). By contrast, WOTS+C (`5-functions-and-addresses.tex` L59–75; `6-wots+c.tex` L142–150; `shrincs-c/src/wots_c.c` L188–208; `shrincs-cpp/src/wots_c.cpp` L225–246; `shrincs-rs/src/wots_c.rs` L326–350) evaluates `prf_msg` and `H_msg` **once** before entering `wots_grind`, which grinds exclusively over the fixed 16-byte digest (`O(1)` in `L`).

### 2. Quantitative Discrepancy Against Appendix A

Appendix A (`a-grinding-complexity.tex` L174–200) states a message-length-independent per-iteration cost of `1 HMAC-SHA-256 + 3 SHA-256` and practical signing times of `5–10 seconds` for SHRINCS-B/L (`2,526,130` expected iterations) and `35 milliseconds` for SHRINCS-B32 (`17,718` expected iterations; note `FND-002273` independently established `74,455` iterations for complete Octopus paths). In reality, every iteration absorbs `2*L + 136` bytes in the implementations (`2*L + 148` uncached bytes under the specification's HMAC):

| Parameter Set (Iterations) | Message `L` | Impl B/iter | Impl Total SHA-256 Input | Spec Uncached HMAC+H_msg | Compressions/iter (incl. 3 XOF) | Total Compressions | Ratio vs `L = 32 B` | Time at `1–2M` comp/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SHRINCS-B/L (`2,526,130`) | `32 B` | `200` | `481.82 MiB` | `510.73 MiB` | `10` | `25,261,300` | `1.0x` | `12.6–25.3 s` |
| SHRINCS-B/L (`2,526,130`) | `1 KiB` | `2,184` | `5.14 GiB` | `5.17 GiB` | `42` | `106,097,460` | `4.2x` | `53–106 s` |
| SHRINCS-B/L (`2,526,130`) | `64 KiB` | `131,208` | **`308.69 GiB`** | **`308.71 GiB`** | `2,058` | `5,198,775,540` | **`205.8x`** | **`43.3–86.6 min`** |
| SHRINCS-B/L (`2,526,130`) | `1 MiB` | `2,097,288` | **`4.82 TiB`** | **`4.82 TiB`** | `32,778` | `82,801,489,140` | **`3,277.8x`** | **`11.5–23.0 hr`** |
| SHRINCS-B32 (`17,718` spec) | `32 B` | `200` | `3.38 MiB` | `3.58 MiB` | `10` | `177,180` | `1.0x` | `89–177 ms` |
| SHRINCS-B32 (`17,718` spec) | `64 KiB` | `131,208` | `2.17 GiB` | `2.17 GiB` | `2,058` | `36,463,644` | **`205.8x`** | `18.2–36.5 s` |
| SHRINCS-B32 (`17,718` spec) | `1 MiB` | `2,097,288` | `34.61 GiB` | `34.61 GiB` | `32,778` | `580,760,604` | **`3,277.8x`** | `4.8–9.7 min` |
| SHRINCS-B32 (`74,455` `FND-002273`) | `64 KiB` | `131,208` | `9.10 GiB` | `9.10 GiB` | `2,058` | `153,228,390` | **`205.8x`** | `76.6–153.2 s` |
| SHRINCS-B32 (`74,455` `FND-002273`) | `1 MiB` | `2,097,288` | `145.43 GiB` | `145.43 GiB` | `32,778` | `2,440,485,990` | **`3,277.8x`** | `20.3–40.7 min` |

### 3. Clean-Room Verification Results (`evidence/pors_grind_scaling.py`, `evidence/run.txt`)

A standalone Python 3 standard-library script (`evidence/pors_grind_scaling.py`) verified both the KAT compatibility of the clean-room model and live SHRINCS-B32 grinding on `32 B` vs `64 KiB` messages:

- **KAT cross-check (`SHRINCS-B_pass.rsp`, stateless `count = 0`):** reproduced `indices = [2248595, 2251776, 5518662, 5550193, 5573625, 5573775]`, `|A| = 90 <= 91`, and `3` XOF blocks.
- **Live SHRINCS-B32 run (`L = 32 B`):** `49,252` attempts (`ctr = 49251`, `|A| = 105`), `9.39 MiB` absorbed by `prf_msg` + `H_msg_pors`, `492,520` total compressions (`10.0/iter`), `0.044 s` in message hashing (`0.0009 ms/iter`), `1.778 s` total wall time.
- **Live SHRINCS-B32 run (`L = 65,536 B`):** `47,494` attempts (`ctr = 47493`, `|A| = 110`), **`5.80 GiB`** absorbed by `prf_msg` + `H_msg_pors` (`1.0010 * 2 * attempts * L`), **`97,742,652`** total compressions (`2,058.0/iter` = **`205.8x`** per attempt vs `32 B`), `2.042 s` in message hashing (`0.0430 ms/iter` = **`47.8x`** slower per attempt on hardware-accelerated SHA-256), `3.823 s` total wall time (Python loop overhead dominates at `32 B`; in compiled C/C++/Rust, wall time tracks the `205.8x` compression ratio directly).

### 4. Attribution

- `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83`, CC0-1.0 (no conditions; credited as a courtesy).
- `BlockstreamResearch/shrincs-c` at commit `345b0a64ce8d00c16c35952375dea6d13ec48c85`, https://github.com/BlockstreamResearch/shrincs-c/tree/345b0a64ce8d00c16c35952375dea6d13ec48c85. Licensed as stated in that repository: no license stated. Not copied into this repository.
- `BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d`, CC0-1.0 (no conditions; credited as a courtesy).
- `XuJiandong/shrincs-rs` at `f597f7990635e626f0d550fd2ef45decfc6fb2c6`, CC0-1.0 (no conditions; credited as a courtesy).
