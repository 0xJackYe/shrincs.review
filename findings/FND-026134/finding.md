---
id: "FND-026134"
type: "finding"
title: "SHRINCS-MPC hmac_open, prf_keys, and compress omit dimension guards, panicking post-MPC and leaking lanes"
summary: "In SHRINCS-MPC ff4, pub Result APIs Party::hmac_open, Party::prf_keys, and Party::compress omit Wide.bits, Plan register-count, and sk_prf.words checks, panicking OOB post-MPC past hang_up_on, and hmac_open opens all 64 lanes via open_wide before returning lane 0."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Wave 35B SHRINCS-MPC Crypto Protocol Hunter"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-030652"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/hmac.rs"
    lines: "22-64"
    symbol: "Party::prf_keys; Party::hmac_open"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/hmac.rs#L22-L64"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "355-362"
    symbol: "Party::open_wide"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L355-L362"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "434-462"
    symbol: "Party::compress"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L434-L462"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/shares.rs"
    lines: "149-185"
    symbol: "Wide::xor_shared_prefix; Wide::set_prefix; Wide::prefix; Wide::lane"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/shares.rs#L149-L185"
links:
  - type: "about"
    target: "PIN-R1-impl-mpc"
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "about"
    target: "COD-mpc-ff4-shares-party"
finding_type: "impl-bug"
claim: "In pGerhart/SHRINCS-MPC at commit 431a01456b2376fb9bb0082ba7da2b19af1822e0 (PIN-R1-impl-mpc, MIT, bip_window 0329bb2; public ff4 library API bugs independent of the 0329bb2 vs R1 wire format), three pub Result-returning Party methods accepting structs with pub fields (Wide, Shares, Plan, PrfKeys) omit entry dimension checks: (1) Party::hmac_open (ff4/src/hmac.rs L43-64) omits upfront checks on key[0]/key[1] (bits == 256, words == 1), so a valid key[0] paired with a short key[1] (e.g., Wide::zero(128, 1) or Wide::zero(256, 0)) executes all inner-block self.compress calls (457 interactive AND rounds per 64 padded bytes, mutating streams and hash state across all four parties) before panicking OOB at party.rs:444 on L60 and unwinding past Party::hang_up_on; (2) Party::compress (ff4/src/party.rs L434-462) omits upfront checks on plan.input_regs.len() >= 768, plan.output_regs.len() >= 256, block.bits >= 512, and state.bits >= 256, so a Plan with output_regs.len() < 256 runs self.eval(plan, &mut t, words)? to completion across all four parties (L451) before panicking OOB at L455 past hang_up_on (while oversized block.bits/state.bits silently truncate high bits); and (3) Party::prf_keys (hmac.rs L22-40) panics OOB at shares.rs:153 on sk_prf.words == 0 (e.g., Shares::zero(0) from empty-lane dkg_party), while Party::hmac_open L62 passes digest.prefix(128) directly to open_wide without isolating lane 0 via .lane(0), opening all 64 lanes' 128-bit digests on the wire via open_raw (party.rs:357) whenever a caller supplies secret shares in lanes 1..63 of key[0] or key[1]."
targets:
  - "PIN-R1-impl-mpc"
  - "IMP-impl-mpc"
  - "COD-mpc-ff4-shares-party"
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml: concrete post-MPC OOB panics unwinding past hang_up_on (leaving peers stalled up to 600 s), immediate 0-word panic in Result-returning prf_keys, and unmasked multi-lane wire disclosure in hmac_open across exported pub ff4 APIs; the bundled node constructs well-formed 1-lane keys and standard SHA-256 Plans, matching sibling accepted low ff4 library findings."
assumptions:
  - "Static read-only inspection of pGerhart/SHRINCS-MPC@431a01456b2376fb9bb0082ba7da2b19af1822e0 (MIT; no upstream Rust code compiled or executed)."
  - "Direct caller invoking exported pub methods ff4::Party::{hmac_open, prf_keys, compress} with malformed pub-field Wide, Shares, or Plan arguments or multi-lane key Wide values."
evidence: "Static line-by-line inspection of ff4/src/hmac.rs L14-64 (blob 3d48023359cdf84939b3ed62b5df2864533daa2c), ff4/src/party.rs L168-203, L355-362, L434-462 (blob a4361941bd60af97ce21bf73be0b84c10b77396d), and ff4/src/shares.rs L149-185 (blob b5f85be2f8607528260bf549ad38156f313b44ee)."
finder_confidence: 0.97
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs on PIN-R1-impl-mpc. Strictly distinct from FND-013014 (covered only state.words != block.words, Wide::set_prefix, and Wide::public ragged lanes), FND-019767 (covered only Party::tweak_layer and Party::eval), FND-017542 (covered only open_wide words == 0 / bits % 8 != 0), and FND-025762 (covered only shares::broadcast 0-word panic and sign_sf/sign_sl Key checks). Zero prior findings cover hmac_open late key[1] panic and lanes 1..63 wire disclosure, compress post-eval output_regs panic and bits/input_regs checks, or prf_keys sk_prf.words == 0 panic."
---

## What the text says

In `ff4/src/hmac.rs` and `ff4/src/party.rs`, `prf_keys`, `hmac_open`, and `compress` are public `Result` methods accepting structs with public fields (`Shares`, `Wide`, `Plan`). `open_wide` opens every lane of its `Wide` input over the wire before returning lane 0.

## The issue

None of the three methods checks dimensions before running MPC. In `hmac_open`, a valid `key[0]` with a short `key[1]` runs all inner-block compressions (457 AND rounds per 64 bytes) before panicking out of bounds at line 60 past `hang_up_on`. In `compress`, fewer than 256 `output_regs` runs `eval` to completion before panicking at line 455 past `hang_up_on`, while `block.bits`, `state.bits`, and `input_regs` are unchecked. In `prf_keys`, a 0-word `sk_prf` panics at `shares.rs` line 153. Also `hmac_open` line 62 omits `.lane(0)`, opening lanes 1–63 on the wire.

## Does it matter

Yes. Library callers suffer post-MPC panics that skip `hang_up_on` (stalling peers up to 600 seconds) and unintended wire disclosure of secret shares in lanes 1–63.

## What would fix it

Validate `key`, `block`, `state`, `plan`, and `sk_prf` dimensions upfront returning `Err`, and mask `digest.prefix(128).lane(0)` before calling `open_wide`.

## Words I introduce

None. All identifiers (`Party::hmac_open`, `Party::prf_keys`, `Party::compress`, `Party::open_wide`, `Party::hang_up_on`, `Wide`, `Shares`, `Plan`, `PrfKeys`) come directly from `ff4/src/hmac.rs`, `ff4/src/party.rs`, and `ff4/src/shares.rs`.

## Technical details

### Context, License, and Subagent Disclosure

- **Target:** `pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0` (`PIN-R1-impl-mpc`, license `MIT`, `bip_window: 0329bb2`). These missing API dimension guards and lane-opening issues sit inside `ff4`'s generic MPC layer, independent of the `0329bb2` vs R1 wire format (ADR 0021).
- **Subagent attribution (protocol 6.5):** Research subagent `Wave 35B SHRINCS-MPC Crypto Protocol Hunter` (`gemini-4-neon-high`) surfaced the missing guards in `hmac_open`, `prf_keys`, and `compress` and the unmasked lane opening in `hmac_open`. We independently verified every line in `ff4/src/hmac.rs` L1-65, `ff4/src/party.rs` L191-203, L355-362, L433-462, and `ff4/src/shares.rs` L149-185.

### 1. Post-MPC Panic on Malformed `key[1]` in `Party::hmac_open` (`hmac.rs` L43-64)

- `hmac_open(&mut self, plan: &Plan, key: &[Wide; 2], data: &[u8]) -> Result<[u8; 16], Error>` performs zero upfront validation of `key[0]` or `key[1]`.
- Concrete trace: call `hmac_open` with valid `key[0]` (`Wide::zero(256, 1)`) and malformed `key[1]` (e.g., `Wide::zero(128, 1)` or `Wide::zero(256, 0)`):
  - L50-53 executes `self.compress(plan, &state, &Wide::public(self.id, &[block.to_vec()]))?` for **every** 64-byte padded chunk of `data` (**457 interactive AND rounds per 64 bytes**, mutating `streams`, `sent_hash`, `recv_hash`, `rounds`, and `sent_bytes` across all four parties).
  - Only at L60 (`self.compress(plan, &key[1], &block)?`) does `party.rs:444` (`&x.s[m][(8 * k + i) * words..][..words]`) panic with slice-index out of bounds, unwinding straight out of `hmac_open` without invoking `Party::hang_up_on` (`party.rs:198`), leaving peer mesh channels open (up to 600 s stall per `party.rs:168`).

### 2. Post-Eval Panic on `plan.output_regs` & Unchecked `bits`/`input_regs` in `Party::compress` (`party.rs` L434-462)

- `Party::compress` assumes `plan.input_regs.len() >= 768`, `plan.output_regs.len() >= 256`, `block.bits == 512`, and `state.bits == 256` without any upfront check.
- Concrete trace: a `Plan` with `input_regs.len() >= 768` and `output_regs.len() < 256` loads all inputs cleanly (L449-450), runs the entire interactive MPC evaluation `self.eval(plan, &mut t, words)?` to completion across all four parties (L451), and then panics OOB at L455 (`plan.output_regs[8 * (31 - k) + i]`), unwinding past `hang_up_on`.
- Short `block.bits < 512` or `state.bits < 256` panics OOB at L444 (or `plan.input_regs.len() < 768` at L442) inside a `Result`-returning method; oversized `block.bits > 512` or `state.bits > 256` silently truncates high bits.

### 3. `Party::prf_keys` 0-Word Panic & `Party::hmac_open` Unmasked Lanes `1..63` Wire Disclosure

- **`Party::prf_keys` (`hmac.rs` L22-40):** L32 calls `block.xor_shared_prefix(self.id, sk_prf)` without checking `sk_prf.words > 0`. In `ff4/src/shares.rs` L153, `x.s[m][b * x.words]` immediately panics OOB on `Shares::zero(0)` (which `dkg_party` itself returns on empty lanes) instead of returning `Err(...)`.
- **`Party::hmac_open` (`hmac.rs` L58-63):** L58 constructs `Wide::public(self.id, &[tail])` (`words = 1`, lanes `1..63` zeroed), L59 copies all 64 lanes of `state` (`256` bits × `1` word) into `block`'s first 256 bits via `set_prefix` (`shares.rs:162-166`), and L60 compresses `(key[1], block)` across all 64 lanes. L62 then calls `self.open_wide(&digest.prefix(128))?` without first masking/extracting lane 0 via `.lane(0)` (`shares.rs:177-185`). Because `Party::open_wide` (`party.rs:356-362`) calls `self.open_raw(&x.s, x.bits * x.words)` opening **all 64 lanes** in cleartext on the wire before slicing out lane 0 (L360), any direct caller supplying 1-word `key[0]`/`key[1]` `Wide` values containing secret shares in lanes `1..63` discloses all 64 lanes' 128-bit outer-HMAC digests to all peers on the wire while returning only lane 0.

### Permalinks

- `ff4/src/hmac.rs` L22-64: https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/hmac.rs#L22-L64
- `ff4/src/party.rs` L355-362: https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L355-L362
- `ff4/src/party.rs` L434-462: https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L434-L462
- `ff4/src/shares.rs` L149-185: https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/shares.rs#L149-L185
