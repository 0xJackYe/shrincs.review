---
id: "FND-030775"
type: "finding"
title: "Family B omits HD seed derivation and PK.seed uniqueness rules"
summary: "Family B advises per-address keys with BIP-39 backup, yet KeyGen draws unlinked random seeds, Restore slices one unindexed 48B seed (TODO.tex L2), and caching P risks shared-PK.seed multi-target loss or colliding ad-hoc child paths."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-036286"
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/1-motivation.tex"
    lines: "7-28"
    symbol: "BIP-39 static seed-phrase backup motivation"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/1-motivation.tex#L7-L28"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/1-motivation.tex"
    lines: "50-55"
    symbol: "State Growth with Multiple Addresses"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/1-motivation.tex#L50-L55"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/5-functions-and-addresses.tex"
    lines: "10-40"
    symbol: "SHA-256 Block Precomputation P / Tw / PRF"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L10-L40"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "28-66"
    symbol: "UXMSS fixed layer = 0, tree_address = 0"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L28-L66"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "4-60"
    symbol: "SHRINCS.KeyGen / SHRINCS.Restore"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L4-L60"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/11-data-structures.tex"
    lines: "5-16"
    symbol: "Secret Key Format and 3n master seed backup"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/11-data-structures.tex#L5-L16"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/TODO.tex"
    lines: "1-3"
    symbol: "BIP-39 usage and HD wallets left unwritten"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/TODO.tex#L1-L3"
  - pin: "PIN-R1-famB-c"
    path: "include/shrincs.h"
    lines: "33-35"
    symbol: "shrincs_key_gen / shrincs_restore declarations"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/include/shrincs.h#L33-L35"
  - pin: "PIN-R1-famB-c"
    path: "src/shrincs.c"
    lines: "19-80"
    symbol: "shrincs_key_gen / shrincs_restore"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L19-L80"
links:
  - type: "about"
    target: "PIN-R1-famB-spec"
  - type: "about"
    target: "PIN-R1-famB-c"
  - type: "about"
    target: "SPC-famb-spec-overview"
  - type: "about"
    target: "CON-bitcoin-state-reuse"
finding_type: "sec"
claim: "Under the condition that a Bitcoin wallet follows BlockstreamResearch/shrincs-specification Section 1.2 'State Growth with Multiple Addresses' (shrincs_spec/content/1-motivation.tex L50-51 at commit 85e77944bed51e1f6d1e029827932acda3ab4f83) by generating fresh SHRINCS addresses for privacy while relying on a single static BIP-39 seed-phrase backup as promised in Section 1 (1-motivation.tex L7, L28), Section 10.2 (10-shrincs.tex L34), and Section 11.1 (11-data-structures.tex L15), neither the specification nor the reference C implementation (BlockstreamResearch/shrincs-c include/shrincs.h L33-35 and src/shrincs.c L19-80 at commit 345b0a64ce8d00c16c35952375dea6d13ec48c85) provides a deterministic multi-key derivation rule or states any normative uniqueness requirement on per-key seeds or PK.seed (TODO.tex L2 explicitly leaves BIP-39 and HD wallet notes unwritten). SHRINCS.KeyGen() / shrincs_key_gen takes zero inputs and draws an unlinked 48-byte CSPRNG seed per call (making addresses 2..M permanently unrecoverable from any seed backup), while SHRINCS.Restore(seed) / shrincs_restore slices one unindexed 48-byte buffer into (SK.seed, SK.prf, PK.seed) with zero child-index parameters (recovering at most 1 keypair). Furthermore, Section 5.1 (5-functions-and-addresses.tex L10-20) promotes precomputing the 64-byte SHA-256 midstate P = C(IV, PK.seed || 0^48) across all PK.seed hashes without requiring PK.seed to differ across keys: if an improvised HD wallet shares PK.seed across M = 2^k derived addresses (deriving only SK.seed_i and SK.prf_i per address to reuse P), fixed UXMSS coordinates (layer = 0, tree_address = 0 in 8-uxmss.tex L28, L63-64) and top-layer XMSS coordinates (layer = d - 1, tree_address = 0 in 10-shrincs.tex L20-21) align all M keys onto identical 96-byte (PK.seed* || ADRS) SHA-256 prefixes and 128-bit truncated outputs, losing k bits of classical multi-target security (128 - k bits) and k/2 bits of quantum multi-target Grover security (64 - k/2 bits, dropping below the 64-bit NIST Category 1 target for every M >= 2), while any unframed ad-hoc child derivation that collides two paths onto one 48-byte seed with per-address state counters (q = 0) reuses leaf q = 1 and collapses SHRINCS-B/B32 forgery resistance to 2^28.59 median H_grind hashes (1/E[p] = 2^25.63)."
targets:
  - "PIN-R1-famB-spec"
  - "PIN-R1-famB-c"
  - "SPC-famb-spec-overview"
  - "CON-bitcoin-state-reuse"
claimed_severity: "medium"
severity_argument: "Directly named in policy/severity.yaml under in_launch_scope item bitcoin-state-reuse ('Bitcoin operational state-reuse and backup hazards (RBF bumps, PSBT multi-round retries, hardware-wallet/watchtower split-brain, missing HD derivation or pk_seed reuse)', range [medium, critical]), and matches the medium definition ('A measurable loss of security margin that keeps the property intact ... a misuse hazard the spec does not guard against') as well as the exact accepted medium precedent FND-000018 on Family A (PIN-R0-bip). Not high because a wallet that independently defines an injective PRF-grade KDF deriving all 48 bytes (SK.seed_i || SK.prf_i || PK.seed_i) per child index and tracks state by public key avoids both hazards."
assumptions:
  - "A multi-address Bitcoin wallet follows 1-motivation.tex L7, L28, L50-51 and 10-shrincs.tex L34 by generating fresh per-address SHRINCS keys and expecting all addresses to be recoverable from one BIP-39 seed-phrase backup."
  - "In the absence of a specified Family B HD KDF or PK.seed uniqueness rule (TODO.tex L2), an implementer either calls KeyGen()/Restore(seed) directly or improvises child derivation (either sharing one precomputed PK.seed midstate P across M = 2^k addresses per 5-functions-and-addresses.tex L10-20, or deriving child seeds without injective path framing while tracking state per address path starting at q = 0)."
evidence: "Static read-only inspection of BlockstreamResearch/shrincs-specification@85e77944bed51e1f6d1e029827932acda3ab4f83 (1-motivation.tex blob e782e96832d215f856e0fa2dfc7b5fa13660f426 L7-28, L50-55; 3-overview.tex blob 3be3b549b1d1ef27f63c61cbbbddaa12bbe92c75 L15-30; 5-functions-and-addresses.tex blob d955ac6be2a3baa8cc1486b4788ec11c7a54446d L10-40, L174-195; 8-uxmss.tex blob ad0c261e7a37a920d58c604a329604cb7c8728a5 L28-66; 10-shrincs.tex blob c67dbe4c4fecb06e2b4d0313ec7606dff9ac3ad2 L4-60; 11-data-structures.tex blob 63512e47807741436b186710ba24be6954f88677 L5-16; TODO.tex blob 97331f486f2b3e026a6b54eb355dcc7d9e853bcf L1-3) and BlockstreamResearch/shrincs-c@345b0a64ce8d00c16c35952375dea6d13ec48c85 (include/shrincs.h blob 2bb6831f1efc85009f30821e58380307275a27f2 L33-35; src/shrincs.c blob 7fe6e54d2959c00c056eb4707d1497f5bc178836 L19-80), plus clean-room stdlib Python 3 verification findings/FND-030775/evidence/verify_famb_hd_derivation_pkseed.py (output in findings/FND-030775/evidence/verify_output.txt)."
finder_confidence: 0.96
prior_art: "Checked CON-prior-art-* nodes, corpus_index.py, all merged findings/graveyards, and open PRs on shrincsnet/shrincs.review. FND-000018 (accepted medium) reported the analogous missing multi-key HD derivation and pk_seed uniqueness gap strictly on Family A (PIN-R0-bip SHRINCS.md / docs/state.md) and never inspected Family B. On Family B (PIN-R1-famB-spec / PIN-R1-famB-c), FND-027764 covers the state-backup contradiction in 1-motivation.tex L53; FND-029806 covers missing q_max on disjoint device leaf ranges in 1-motivation.tex L37; FND-009643 and FND-009823 cover cross-parameter-set (SHRINCS-L vs SHRINCS-B/B32) reuse of one 48-byte seed in Restore; FND-005983 covers the 96-byte SecretKey field-order mismatch; GRV-006949 notes passing a 32-byte buffer to 48-byte shrincs_restore is caller misuse; and GRV-000766 line 117 briefly noted in a Q&A table that Restore takes no child index without analyzing multi-address backup unrecoverability or shared-PK.seed multi-target security loss. No prior finding on Family B reports the missing multi-address HD derivation contract or per-key PK.seed uniqueness requirement."
---

# Family B omits multi-address HD seed derivation and per-key PK.seed uniqueness rules

## What the text says

Family B motivates SHRINCS around static `BIP-39` seed-phrase backups and recommends fresh addresses for privacy (`1-motivation.tex` L7, L28, L50–51; `10-shrincs.tex` L34). However, `SHRINCS.KeyGen()` draws independent random 48-byte seeds, `SHRINCS.Restore(seed)` slices one unindexed buffer (`src/shrincs.c` L19–80), `TODO.tex` L2 leaves HD notes unwritten, and `5-functions-and-addresses.tex` L10–20 encourages caching midstate `P` from `PK.seed`.

## The issue

Multi-address wallets have no specified way to derive or recover keys from one mnemonic, nor normative invariants on child derivation. Independent `KeyGen()` calls leave addresses `2..M` unrecoverable, while unindexed `Restore(seed)` recovers only one keypair. Worse, caching `P` incentivizes sharing one `PK.seed` across $M = 2^k$ addresses (aligning fixed `layer`/`tree_address` hashes), and unframed ad-hoc child KDFs with path-keyed state can collide two paths onto `q = 1`.

## Does it matter

Yes. Wallets either permanently lose non-first addresses on recovery or reuse one address and exhaust compact stateful signing. Sharing `PK.seed` across $M = 2^k$ keys cuts classical security to $128 - k$ bits and quantum Grover security to $64 - k/2$ bits (below 64-bit NIST Category 1 for all $M \ge 2$). Colliding child paths cause two-time WOTS+C reuse and forgery in $2^{28.59}$ median hashes.

## What would fix it

Specify a canonical, domain-separated, injective HD derivation (`SHRINCS.DeriveKey(master_secret, param_id, path)`) producing all 48 bytes (`SK.seed_i || SK.prf_i || PK.seed_i`) with indexed `Restore`, normatively forbid sharing `PK.seed` across distinct keypairs, and require keying `state.q` by full 32-byte `PK`.

## Words I introduce

- **Shared-midstate HD derivation:** An improvised multi-key derivation that fixes one `PK.seed` (and its cached SHA-256 first-block state `P`) across $M$ addresses while varying only `(SK.seed_i, SK.prf_i)`.
- **Unframed child KDF:** An ad-hoc child-seed hash that concatenates variable-width account/index fields without fixed widths or length delimiters, allowing distinct derivation paths to produce the same 48-byte seed.

## Detailed Verification & Evidence

### 1. Exact Code and Specification Trace

1. **Multi-address recommendation vs. unindexed `KeyGen` / `Restore`:**
   - [`1-motivation.tex` L7, L28, L50–51](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/1-motivation.tex#L7-L55) states that Bitcoin users expect to restore wallets from `BIP-39` static seed phrases and recommends generating new SHRINCS addresses for privacy, each with its own signing state.
   - [`10-shrincs.tex` L8–60](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L8-L60) and [`src/shrincs.c` L19–80](https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L19-L80) define `SHRINCS.KeyGen()` / `shrincs_key_gen` with zero seed or index inputs (`generate_random_bytes(seed, 3*N)`) and `SHRINCS.Restore(seed)` / `shrincs_restore(const uint8_t* seed, ...)` by raw byte slicing (`memcpy(sk_seed, seed, N)`, `memcpy(sk_prf, seed + N, N)`, `memcpy(pk_seed, seed + 2*N, N)`).
   - [`TODO.tex` L2](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/TODO.tex#L1-L3) explicitly records `- to add notes about BIP-39 usage and hd wallets if needed, maybe in appendix`.
2. **Exact 96-byte `(PK.seed* || ADRS)` collision across shared-`PK.seed` keys:**
   - [`5-functions-and-addresses.tex` L10–20](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L10-L20) defines `P = C(IV, PK.seed || 0^48)` (`PK.seed*`) and states that every SHA-256 evaluation involving `PK.seed` reuses `P` to accelerate grinding.
   - [`8-uxmss.tex` L28, L63–64](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L28-L66) fixes every key's stateful UXMSS tree at `layer = 0, tree_address = 0`, and [`10-shrincs.tex` L20–21](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L20-L21) fixes every key's top stateless XMSS tree at `layer = d - 1, tree_address = 0`.
   - Consequently, for any $M = 2^k$ keys sharing `PK.seed`, the 112-byte SHA-256 input to `PRF(PK.seed, ADRS, SK.seed_i)` at `ADRS = (layer=0, tree=0, type=SF_WOTS_PRF=0x05, keypair=1, chain=0, hash=0)` has an **identical 96-byte prefix** (`PK.seed || 0^48 || ADRS`), differing only in the final 16-byte `SK.seed_i` secret.

### 2. Clean-Room Quantitative Verification (`findings/FND-030775/evidence/verify_famb_hd_derivation_pkseed.py`)

Running `python3 -I findings/FND-030775/evidence/verify_famb_hd_derivation_pkseed.py` (stdlib-only; zero target code imported or executed) confirms:

| Multi-Key Scenario ($n = 128$-bit Family B hashes) | Key Count $M$ | Classical Security (bits) | Generic Quantum Security (bits) | Multi-Target Grover Queries ($\frac{\pi}{4}\sqrt{2^{128}/M}$) |
| :--- | :---: | :---: | :---: | :---: |
| Distinct per-key `PK.seed` (baseline) | $1$ ($2^0$) | $128.0$ | $64.0$ | $2^{63.65}$ |
| Shared `PK.seed` (2 addresses) | $2$ ($2^1$) | $127.0$ | $63.5$ | $2^{63.15}$ |
| Shared `PK.seed` (active HD wallet) | $1{,}024$ ($2^{10}$) | $118.0$ | $59.0$ | $2^{58.65}$ |
| Shared `PK.seed` (merchant wallet) | $65{,}536$ ($2^{16}$) | $112.0$ | $56.0$ | $2^{55.65}$ |
| Shared `PK.seed` (exchange / custodian) | $1{,}048{,}576$ ($2^{20}$) | $108.0$ | $54.0$ | $2^{53.65}$ |
| Shared `PK.seed` (large service) | $16{,}777{,}216$ ($2^{24}$) | $104.0$ | $52.0$ | $2^{51.65}$ |

- **Empirical reduced-width PRF check (15-bit truncated SHA-256 over the exact 96-byte `PK.seed* || ADRS` prefix, 100,000 queries):** A single distinct-`PK.seed` key yields $6$ hits ($\mathbb{E} = 3.05$), whereas $M = 64$ shared-`PK.seed` keys yield $183$ hits ($60.0\times$ speedup over $\mathbb{E}[\text{1-key}]$, matching the theoretical $M$-fold multi-target factor).
- **End-to-end colliding child-path WOTS+C forgery:** Two unframed derivation paths `(account="1", index="01")` and `(account="10", index="1")` under the official `BIP-39` 64-byte test seed (`5eb00bbddcf06908...`) derive the same 48-byte seed, initialize separate per-address counters `{ q: 0, valid: true }`, and sign two distinct spends at `q = 1`. Using only the two public `q = 1` signatures and `PK`, the script forges a valid third stateful signature (`SHRINCS.VerifyStateful == True`) on `"ATTACKER-FORGED HD COLLISION DRAIN TX"` in $55{,}298$ `H_grind` evaluations (general distribution across uniform `SHRINCS-B`/`B32` pairs: **$2^{28.59}$ median `H_grind` hashes**, $1/\mathbb{E}[p] = 2^{25.63}$).

## Not claimed

- No break of a single correctly generated keypair produced by `SHRINCS.KeyGen()` when its seed is backed up directly and never shared across addresses.
- No claim that `SHRINCS.Restore(seed)` fails to disable stateful signing on the single keypair it restores (`state.valid = false` holds in both `10-shrincs.tex` L58 and `src/shrincs.c` L81).
