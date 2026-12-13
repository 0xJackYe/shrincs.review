---
id: "FND-002525"
type: "finding"
title: "Node::keygen invokes Party::prf_keys without Party::verify, letting one malicious party finish keygen with corrupted PrfKeys and poisoned hash accumulators that fatally abort the cluster on the first verified signing operation"
summary: "In PIN-R1-impl-mpc, Node::keygen calls Party::prf_keys (457 AND rounds) after dkg_party without calling Party::verify. A malicious party tampering in prf_keys lets keygen succeed on all 4 nodes with corrupted PrfKeys and dirty sent_hash/recv_hash state that kills the RAM-only key on later verify."
authors: [131133531]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "73-129"
    symbol: "Node::keygen; Node::prepare"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L73-L129"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "238-267"
    symbol: "Node::run"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L238-L267"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/lib.rs"
    lines: "124-146"
    symbol: "run"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/lib.rs#L124-L146"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/hmac.rs"
    lines: "21-64"
    symbol: "Party::prf_keys; Party::hmac_open"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/hmac.rs#L21-L64"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/keygen.rs"
    lines: "15-31"
    symbol: "dkg_party"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/keygen.rs#L15-L31"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "28-93"
    symbol: "PAIRS; Party"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L28-L93"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "205-343"
    symbol: "Party::eval_inner; Party::verify; Party::verify_inner"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L205-L343"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/sign.rs"
    lines: "55-153"
    symbol: "sign_sf; sign_sl"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/sign.rs#L55-L153"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/tests/abort.rs"
    lines: "1-35"
    symbol: "tampered_joint_message_aborts_everyone"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/tests/abort.rs#L1-L35"
  - pin: "PIN-R1-impl-mpc"
    path: "OVERVIEW.md"
    lines: "23-44"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/OVERVIEW.md#L23-L44"
  - pin: "PIN-R1-impl-mpc"
    path: "README.md"
    lines: "44-74"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L44-L74"
links:
  - type: "about"
    target: "TASK-003737"
  - type: "about"
    target: "COD-mpc-ff4-shares-party"
  - type: "about"
    target: "COD-mpc-node-service"
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "about"
    target: "PIN-R1-impl-mpc"
  - type: "cites"
    target: "COD-mpc-ff4-keygen"
  - type: "cites"
    target: "COD-mpc-ff4-sign"
  - type: "cites"
    target: "FND-000289"
finding_type: "impl-bug"
claim: "Under the four-party, one-malicious-party Fantastic Four threat model of PIN-R1-impl-mpc (pGerhart/SHRINCS-MPC at commit 431a01456b2376fb9bb0082ba7da2b19af1822e0, README.md L7-8; OVERVIEW.md L21, L27-34), Node::keygen (node/src/service.rs L86-99) executes ff4::dkg_party (which calls p.verify() at ff4/src/keygen.rs L27) and then invokes p.prf_keys(&self.plan, &sk_prf) (ff4/src/hmac.rs L22-40, running 457 SHA-256 AND-gate rounds via Party::compress -> Party::eval_inner) without calling p.verify() before storing self.key = Some(Key { pk, ..., prf, ... }) and returning {\"ok\":true,\"pk\":...}. Consequently, if one malicious party sends tampered or equivocating cross-term messages during prf_keys (rounds 7,319..7,775 of keygen): (1) key generation succeeds unanimously across all four nodes and publishes a fundable 48-byte SHRINCS public key pk while honest receiver(s) store silently corrupted PrfKeys shares and retain mismatched, unfinalized Party::{sent_hash, recv_hash} SHA-256 accumulators; (2) all subsequent default stateful signatures (POST /sign with exact=false, cache=true, ff4/src/sign.rs L66-92) succeed because they never call p.verify() or read k.prf; and (3) the first subsequent operation that calls p.verify()—including stateless fallback (POST /sign_stateless, sign.rs L148), uncached stateful signing (cache=0, sign.rs L83), or deterministic PRF signing (exact=1, hmac.rs L61)—folds its cross-term hashes onto the poisoned accumulators from keygen, fails with Error::HashMismatch (party.rs L341), and terminates all honest server processes (service.rs L264; node/src/lib.rs L138-145), permanently destroying the RAM-only sk_seed and sk_prf shares (OVERVIEW.md L44; README.md L72), contrary to the implementation's abort-on-deviation invariant (ff4/tests/abort.rs L1; OVERVIEW.md L32-34)."
targets: ["COD-mpc-ff4-shares-party", "COD-mpc-node-service", "IMP-impl-mpc", "PIN-R1-impl-mpc"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'), calibrated to merged FND-000289 on the same PIN-R1-impl-mpc prototype. Neither SHRINCS unforgeability nor sk_seed/sk_prf secrecy fails: prf_keys opens no values during keygen, and when verify() eventually runs in sign_stateless, hmac_open, or uncached sign_sf, it runs before open/open_wide and halts before releasing corrupted PRF outputs. However, omitting p.verify() at the end of Node::keygen breaks ceremony-boundary isolation and unanimous abort during keygen: one malicious party can let POST /keygen succeed cleanly on all four nodes so external callers fund pk and spend default stateful leaves normally, while planting a guaranteed fatal Error::HashMismatch process exit (permanently wiping the unbacked-up in-RAM key shares) the moment stateless fallback or exact=1 signing is ever invoked. Because PIN-R1-impl-mpc is a Tier-2 research prototype explicitly marked not for production (README.md L12-15), conservative classification at low is appropriate."
assumptions:
  - "At most one of the four Fantastic Four parties is malicious, matching the repository's stated threat model (README.md L7; OVERVIEW.md L21, L27)."
  - "Operators run the networked shrincs-node server (POST /keygen followed by POST /sign and later POST /sign_stateless or exact=1 / cache=0), where key shares reside solely in RAM and any Error::Protocol exits the server loop (node/src/service.rs L264; node/src/lib.rs L138-145; OVERVIEW.md L44)."
evidence: "Static primary-source trace of PIN-R1-impl-mpc at commit 431a01456b2376fb9bb0082ba7da2b19af1822e0 plus exact round-count verification against the published WAN benchmark tables in README.md L49, L51, L64; no contributor code was built or executed (test_network: none). (1) Node::keygen (node/src/service.rs L82-99) runs p.open_agreed(&coin) (2 rounds), ff4::dkg_party (16 tweak_layer calls * 457 depth + p.verify() 2 rounds + p.open_agreed 2 rounds = 7,316 rounds, subtotal 7,318 rounds), and p.prf_keys(&self.plan, &sk_prf) (ff4/src/hmac.rs L34: one self.compress call = 457 AND rounds, zero verify() calls), totaling 2 + 7,316 + 457 = 7,775 rounds—matching README.md L49 and L64 ('key generation | 7,775') to the single round and proving no verify() executes after prf_keys. (2) Party::eval_inner (ff4/src/party.rs L257-260, L280-285) appends cross-term words to self.sent_hash and self.recv_hash on every AND round, and only Party::verify_inner (L308, L324) drains/resets those Sha256 accumulators via std::mem::take. (3) ff4/tests/abort.rs L15-34 tests Cheat::FlipJoint only against standalone dkg_party, never against Node::keygen or Party::prf_keys."
finder_confidence: 0.96
prior_art: "Checked all CON-prior-art-* nodes, all merged findings (including FND-000289 on unagreed Party::open in signing, FND-000363, FND-000621), all merged graveyard records (including GRV-000108, GRV-000130, GRV-000157, GRV-000172, GRV-000304 checking prf_keys ipad/opad constants only, GRV-000325, GRV-000886, GRV-000921), and all open pull requests on shrincsnet/shrincs.review (including open PRs 1734, 2546, 2583, 2589, 2594, 2645, 2783, 2978). None identify the missing Party::verify() after Party::prf_keys in Node::keygen or cross-ceremony poisoning of Party::{sent_hash, recv_hash} and cached PrfKeys."
task: "TASK-003737"
lease: "LSE-003376"
follow_ups:
  - title: "Should Node::sign journal consumption roll back or defer fsync until after ff4::sign_sf completes?"
    question: "In node/src/service.rs L138-163, Node::sign writes and fsyncs the stateful leaf index to self.journal and inserts it into self.used BEFORE calling self.prepare(cache, exact) and ff4::sign_sf. While burning the leaf before opening WOTS+C shares is necessary if signing partially reveals shares, an error during self.prepare(false, true) (prf_keys) or before any share opening in hmac_open / verify() crashes all honest nodes after journaling a leaf for which zero signature shares were ever opened. If journal replay or persistent encrypted key shares are ever added to SHRINCS-MPC, how should pre-opening aborts vs post-opening aborts be distinguished in the journal?"
    why: "Separating pre-opening MPC verification aborts from post-opening share-exposure aborts prevents a malicious party from exhausting an entire finite UXMSS/BXMSS stateful tree via 0-share-revealed HashMismatch aborts if persistent key storage is added."
    targets: ["COD-mpc-node-service", "IMP-impl-mpc"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# `Node::keygen` omits `Party::verify()` after `Party::prf_keys`, leaving corrupted `PrfKeys` and poisoned `Party` hash accumulators across ceremony boundaries

## 1. Summary of the Defect

In `PIN-R1-impl-mpc` (`pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0`), Fantastic Four (`ff4/src/party.rs`) defers active-security verification of AND-gate cross-term messages: during `Party::eval_inner` (`L205–296`), each `p.hasher` folds expected cross-terms into `self.sent_hash` (`L257–260`) while each receiver `p.a` folds received cross-terms into `self.recv_hash` (`L280–282`) and XORs them directly into the output wire shares (`L283–285`). Cheating is detected only when `Party::verify()` (`L299–343`) drains both accumulators with `std::mem::take` (`L308, L324`) and compares their 32-byte SHA-256 digests.

In `Node::keygen` (`node/src/service.rs` `L73–119`):
1. Line `83` opens `pk_seed` via `p.open_agreed(&coin)?` (`2` communication rounds).
2. Line `86` runs `ff4::dkg_party(p, &self.plan, &pk_seed, ...)` (`ff4/src/keygen.rs` `L15–31`), which evaluates `16` `tweak_layer` calls (`16 * 457 = 7,312` rounds), calls `p.verify()?` (`L27`, `2` rounds, resetting `sent_hash` and `recv_hash`), and opens chain tips via `p.open_agreed` (`L28`, `2` rounds).
3. **Line `87` then calls `let prf = p.prf_keys(&self.plan, &sk_prf)?;` (`ff4/src/hmac.rs` `L22–40`) — and never calls `p.verify()` afterwards!**

`Party::prf_keys` evaluates `self.compress(plan, &state, &block)?` (`hmac.rs` `L34` -> `party.rs` `L434–462`), executing `457` interactive AND-gate rounds over the secret `sk_prf` shares to precompute the four HMAC-SHA-256 inner/outer chaining states (`PrfKeys { sf, sl }`), and immediately returns `Ok(PrfKeys { ... })`. `Node::keygen` (`service.rs` `L88–118`) performs zero further `Party` calls, stores `self.key = Some(Key { pk, ..., prf, ... })`, and returns `Ok("\"pk\":...")` (`{"ok":true}`) on all four nodes.

### Arithmetic confirmation from upstream's published benchmark tables

`OVERVIEW.md` line `38` records that the SHA-256 compression circuit has AND-depth `457`, and `README.md` lines `49` and `64` record that `Node::keygen` takes **exactly `7,775` rounds** for both balanced (`depth = 11`) and unbalanced (`depth = 255`) keys:

$$2 \;\text{(`open\_agreed` on `coin`)} \;+\; 16 \times 457 \;\text{(`dkg\_party` layers)} \;+\; 2 \;\text{(`dkg\_party` `verify`)} \;+\; 2 \;\text{(`dkg\_party` `open\_agreed`)} \;+\; 457 \;\text{(`prf\_keys` `compress`)} \;=\; 7{,}775 \text{ rounds}.$$

Zero rounds remain after `prf_keys`: `Node::keygen` provably terminates with `457` rounds of unverified cross-term hashes sitting in `self.party.sent_hash` and `self.party.recv_hash`.

---

## 2. Concrete Attack Trace Under One Malicious Party ($t = 1$)

Let $P_2$ be the single malicious party (`sender` in `PAIRS[0]` `{i:0, j:1, a:0, b:1, sender:2, hasher:3}` and `PAIRS[4]` `{i:1, j:3, a:1, b:3, sender:2, hasher:0}`, `ff4/src/party.rs` `L29–36, L61–68`):

1. **Key generation (`POST /keygen`):**
   - $P_2$ behaves honestly through round `7,318` (`open_agreed(&coin)` and all of `dkg_party`), so all four nodes compute the true 48-byte SHRINCS public key `pk` and valid cached WOTS+C / top-layer WOTS-TW chain shares `k.nodes`.
   - During rounds `7,319..7,775` (`p.prf_keys(&self.plan, &sk_prf)` at `service.rs` `L87`), $P_2$ flips one or more cross-term bits sent to $P_0$ (`PAIRS[0]`) and/or $P_1$ (`PAIRS[4]`).
   - Because `p.verify()` is omitted, **all four nodes complete `Node::keygen` with `{"ok":true,"pk":"..."}`**. An operator or external wallet verifying agreement on `pk` across all four nodes (even after fixing `FND-000621`) sees four identical 48-byte public keys and funds `pk`.
   - Internally, $P_0$ and $P_1$ now hold corrupted `k.prf` (`PrfKeys`) shares in `self.key`, and `(P_3.sent_hash[0], P_0.recv_hash[0])` plus `(P_0.sent_hash[4], P_1.recv_hash[4])` hold unequal non-empty SHA-256 states.
2. **Dormant phase across default stateful signing (`POST /sign`, `exact = false, cache = true`):**
   - By default (`node/src/http.rs` `L89`; `README.md` `L50, L65, L97`), `POST /sign` runs in `2` rounds (`R::Fast` with `cache = true`): `Node::prepare(true, false)` (`service.rs` `L125`) returns `None`, and `ff4::sign_sf` (`ff4/src/sign.rs` `L67, L72–76, L87`) executes `coin(p)` (`p.open`) and `p.open(&select(&nodes, &idx))` — **neither reading `k.prf` nor calling `p.verify()`**.
   - Every default stateful signature therefore succeeds and verifies on-chain while the poisoned `sent_hash`/`recv_hash` state persists undisturbed in `self.party`.
3. **Detonation on stateless fallback or verified signing (`POST /sign_stateless`, `exact=1`, or `cache=0`):**
   - As soon as all stateful leaves are used (or an operator invokes `POST /sign_stateless` for backup/overflow spending, `POST /sign?exact=1`, or `POST /sign?cache=0`), execution reaches `p.verify()` (`ff4/src/sign.rs` `L148` or `L83`, or `ff4/src/hmac.rs` `L61`).
   - `eval_inner` hashes the new operation's honest cross-terms *on top of* the unfinalized `sent_hash` and `recv_hash` states left over from `keygen`'s `prf_keys`.
   - `verify_inner` (`party.rs` `L326–327, L341`) detects `mine != theirs` on `PAIRS[0]` / `PAIRS[4]` and returns `Err(Error::HashMismatch)`.
   - `Node::run` (`service.rs` `L264`) classifies `Error::Protocol(Error::HashMismatch)` as `Some(e)` (`fatal`), `Agreement::progress` (`node/src/agreement.rs` `L120–122`) propagates `Err(e)` out of `step`, and `node::run` (`node/src/lib.rs` `L138–145`) sleeps `500 ms` and **exits all honest server processes**. Because `sk_seed` and `sk_prf` exist solely in process RAM (`OVERVIEW.md` `L44`; `README.md` `L72`), the cluster's private key is permanently lost.

*(Why `ff4/tests/abort.rs` missed this: `keygen_with` at `ff4/tests/abort.rs` `L15–21` tests `Cheat::FlipJoint` against standalone `ff4::dkg_party` only, never exercising `Party::prf_keys` or `Node::keygen`.)*

---

## 3. Suggested Fix

Call `self.verify()?` inside `Party::prf_keys` (`ff4/src/hmac.rs` line `35`, immediately after `let out = self.compress(plan, &state, &block)?;` and before returning `Ok(PrfKeys { ... })`), or call `p.verify()?` in `Node::keygen` (`node/src/service.rs` line `87`) right after `p.prf_keys(&self.plan, &sk_prf)?`:
1. Placing `self.verify()?` inside `Party::prf_keys` makes `prf_keys` self-contained (adding `2` rounds to `keygen`: `7,775 -> 7,777` rounds, and `2` rounds to uncached `Node::prepare(false, true)`), guaranteeing that `PrfKeys` can never be returned with unverified cross-terms and that `Party::{sent_hash, recv_hash}` are always empty at ceremony boundaries.
2. Add a regression test in `ff4/tests/abort.rs` injecting `Cheat::FlipJoint` and `Cheat::BadDigest` into `Party::prf_keys` and asserting unanimous `Err(Error::HashMismatch)` across all four parties.

---

## 4. Verified Git Blobs (`PIN-R1-impl-mpc` at `431a01456b2376fb9bb0082ba7da2b19af1822e0`)

| Path | Git Blob SHA-1 |
|---|---|
| `node/src/service.rs` | `b2e822d44a03140d8659419dd5504b3f9e63d4d8` |
| `node/src/lib.rs` | `eec759de2c2d1a466844e374157ed988af2884e7` |
| `node/src/agreement.rs` | `4b1a101571a4ee793790ff27a66ff8e6e9b33d11` |
| `ff4/src/hmac.rs` | `3d48023359cdf84939b3ed62b5df2864533daa2c` |
| `ff4/src/keygen.rs` | `9254829f78333bd73b5ee8c17f1eeb4caa6c7ba2` |
| `ff4/src/party.rs` | `a4361941bd60af97ce21bf73be0b84c10b77396d` |
| `ff4/src/sign.rs` | `eceaf396b279c14f23dbfadf2436d976cb9db712` |
| `ff4/tests/abort.rs` | `6dd049855f0d41068796cc594c2726b8bf02e4ab` |
| `OVERVIEW.md` / `README.md` | `01928e517517ee51a3cb1d0c3a23188965264b64` / `bb4b3b146b18d2a9d4ca550f787aeb44433f4c31` |
