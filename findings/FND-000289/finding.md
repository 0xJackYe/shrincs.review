---
id: "FND-000289"
type: "finding"
title: "SHRINCS-MPC signing routines use unagreed share openings, letting one malicious party abort honest peers while extracting a valid signature"
summary: "In PIN-R1-impl-mpc, ff4::sign_sf, ff4::sign_sl and hmac_open use Party::open / open_wide instead of open_agreed. One malicious party sending a bad share copy to one peer splits honest output delivery or, in default R::Fast cached mode, aborts all three honest peers while learning the signature."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/sign.rs"
    lines: "1-211"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/sign.rs#L1-L211"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "79-135"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L79-L135"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "191-204"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L191-L204"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "345-432"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L345-L432"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/hmac.rs"
    lines: "42-65"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/hmac.rs#L42-L65"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/keygen.rs"
    lines: "14-31"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/keygen.rs#L14-L31"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/tests/abort.rs"
    lines: "1-75"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/tests/abort.rs#L1-L75"
  - pin: "PIN-R1-impl-mpc"
    path: "OVERVIEW.md"
    lines: "23-44"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/OVERVIEW.md#L23-L44"
  - pin: "PIN-R1-impl-mpc"
    path: "README.md"
    lines: "7-40"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L7-L40"
  - pin: "PIN-R1-impl-mpc"
    path: "README.md"
    lines: "86-98"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L86-L98"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/http.rs"
    lines: "81-114"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/http.rs#L81-L114"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "73-192"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L73-L192"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/net.rs"
    lines: "153-259"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/net.rs#L153-L259"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/agreement.rs"
    lines: "75-133"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/agreement.rs#L75-L133"
  - pin: "PIN-R1-impl-mpc"
    path: "shrincs/src/wots_c.rs"
    lines: "35-52"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/shrincs/src/wots_c.rs#L35-L52"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1011-1016"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1011-L1016"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1136-1140"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1136-L1140"
links:
  - type: "about"
    target: "COD-mpc-ff4-sign"
  - type: "about"
    target: "COD-mpc-ff4-shares-party"
  - type: "about"
    target: "COD-mpc-shrincs-stateful"
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "about"
    target: "PIN-R1-impl-mpc"
  - type: "cites"
    target: "SPC-prfs"
  - type: "cites"
    target: "SPC-h-grind"
  - type: "cites"
    target: "REV-000239"
  - type: "cites"
    target: "FND-000252"
finding_type: "impl-bug"
claim: "Under the four-party, one-malicious-party Fantastic Four threat model declared by PIN-R1-impl-mpc (pGerhart/SHRINCS-MPC at commit 431a01456b2376fb9bb0082ba7da2b19af1822e0, README.md L7, OVERVIEW.md L21, L27), key generation opens values through Party::open_agreed (ff4/src/keygen.rs L28; node/src/service.rs L83) so that a corrupted share copy sent to one victim party causes all four parties to abort together (ff4/tests/abort.rs L1, L46-60), whereas every opening in the signing path—coin (ff4/src/sign.rs L30), sign_sf (L87), sign_sl (L150, L152, L200), and Party::hmac_open (ff4/src/hmac.rs L62)—calls unagreed Party::open or Party::open_wide. Consequently: (1) in the final opening of sign_sf (L87) or sign_sl (L200) under any R and cache mode, a malicious party P_3 sending a corrupted share copy only to P_0 makes P_0 abort with Error::CopiesDiffer while P_1, P_2, and P_3 return Ok(sig), violating unanimous abort; and (2) in default stateful signing (R::Fast with cache = true, node/src/http.rs L89; README.md L97), P_3 can inspect the Round 1 randomizer R in coin(p) (sign.rs L28-31, L67), send a corrupted copy of c.s[0] only to P_0 and valid copies to P_1 and P_2, causing P_0 to abort in Round 1 while P_1 and P_2 advance to Round 2 (sign.rs L87) and transmit P_3's missing WOTS+C signature share s[3] via open_raw (ff4/src/party.rs L366-375) before failing on self.recv(0) (L376-379) with Error::PeerGone(0), so all three honest nodes fail and abort while P_3 unilaterally obtains a valid stateful signature on the consumed leaf."
targets: ["COD-mpc-ff4-sign", "COD-mpc-ff4-shares-party", "COD-mpc-shrincs-stateful", "IMP-impl-mpc", "PIN-R1-impl-mpc"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). No unforgeability or key-secrecy break occurs: in the networked server (node/src/agreement.rs L80-109, node/src/service.rs L135-141), all four parties have already agreed to sign (msg, ctx) in the current slot and recorded the stateful leaf counter before ff4::sign_sf runs, and honest nodes terminate on Error::Protocol (service.rs L264, node/src/lib.rs L138-145), so the adversary cannot forge a signature on an unapproved message or obtain two signatures on one WOTS+C leaf through Node. What fails is the implementation's own unanimous-abort and fair-delivery invariant ('Each deviation of one party makes all four abort', ff4/tests/abort.rs L1; OVERVIEW.md L43-44): one malicious party can either make two honest nodes return Ok(sig) while the third aborts, or make all three honest nodes report failure while extracting the agreed message's valid stateful signature itself (and selectively aborting Round 1 without revealing WOTS+C shares whenever it dislikes R). In addition, PIN-R1-impl-mpc is a Tier-2 research prototype explicitly marked not for production (README.md L13-14), and its stateful signatures target older BIP window 0329bb2 (4-byte H_grind zero padding at shrincs/src/wots_c.rs L35-40 vs R1's 8 bytes at SHRINCS.md L1012), so conservative classification at low is appropriate."
assumptions:
  - "Exactly one of the four Fantastic Four parties is malicious, matching the threat model stated in README.md L7 and OVERVIEW.md L21, L27."
  - "For the unilateral-extraction path, stateful signing runs with cached chain shares (key.nodes = Some(...), cache = true) and joint random R (R::Fast, exact = false), which is the default configuration of POST /sign (node/src/http.rs L89; README.md L97). The final-round split-delivery path applies to all four (exact, cache) combinations on both sign_sf and sign_sl."
evidence: "Static primary-source trace of PIN-R1-impl-mpc at commit 431a01456b2376fb9bb0082ba7da2b19af1822e0; no contributor code or network was executed (test_network: none). Agreed vs unagreed openings: ff4/src/party.rs L345-394 defines Party::open and Party::open_wide via open_raw, where each party first sends x[to] to every peer to != me (L366-375) and then receives from every peer (L376-379), returning Error::CopiesDiffer (L384-386) and calling hang_up_on (L198-203, clearing only self.tx) if the three received copies disagree; Party::open_agreed (L397-418) adds a second broadcast round of r.is_ok() flags so peers that saw matching copies still fail with Error::PeerAborted (L415). Key generation uses open_agreed (ff4/src/keygen.rs L28; node/src/service.rs L83), and ff4/tests/abort.rs L46-60 tests Cheat::BadCopy (party.rs L105-106, L370-373) only against open_agreed. Signing never calls open_agreed: ff4/src/sign.rs calls p.open(&c) in coin (L28-31, invoked for R::Fast at L67 and L110), p.open(&select(&nodes, &idx)) at the end of sign_sf (L87), p.open(&fors_leaf), p.open(&tips_shares), and p.open(&opened) in sign_sl (L150, L152, L200), and self.open_wide(&digest.prefix(128)) in Party::hmac_open (ff4/src/hmac.rs L62, invoked for R::Exact at sign.rs L68 and L111). Channel semantics: both in-process channels (party.rs L110-135) and TCP mesh channels (node/src/net.rs L164-258) back self.tx[to] with an unbounded std::sync::mpsc::Sender whose send() succeeds immediately even after P_0 clears P_0.tx in hang_up_on, so P_1 and P_2 transmit sel.s[3] to P_3 at party.rs L374 before self.recv(0) at L378 observes Error::PeerGone(0)."
finder_confidence: 0.94
prior_art: "Checked on main at 26c3383: all CON-prior-art-* nodes, all merged findings (FND-000004 through FND-000264), all graveyard records (GRV-000001 through GRV-000042), and open pull requests on shrincsnet/shrincs.review. No existing finding examines PIN-R1-impl-mpc (pGerhart/SHRINCS-MPC). REV-000239 reviewed IMP-impl-mpc at the README/tree level without reading the Rust sources (REV-000239 L72) and raised TASK-000779 (LEAD-auto-REV-000239-1). FND-000252 documented 4-byte vs 8-byte H_grind padding on PIN-R1-impl-chialisp (a5891ec5) and listed three implementations with 8 bytes, without checking PIN-R1-impl-mpc. Upstream OVERVIEW.md L43-44 notes that a malicious party seeing pk_seed or random R first can selectively abort and states 'An abort stops the nodes, and the key lives only in memory, so this yields no second R under the same key', but does not account for unagreed Party::open in coin / sign_sf / sign_sl allowing split honest completion or Round 2 WOTS+C share extraction while all honest peers abort."
task: "TASK-000779"
lease: "LSE-000825"
---

# `SHRINCS-MPC` signing routines use unagreed share openings, letting one malicious party abort honest peers while extracting a valid signature

## Answers to `TASK-000779` (`LEAD-auto-REV-000239-1`)

Auditing the Rust sources of `PIN-R1-impl-mpc` (`pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0`) answers all three questions of `TASK-000779` and uncovers an implementation defect in how `ff4` opens shared signing values:

1. **Default randomizer mode and byte-for-byte reproducibility:**
   - **Default mode:** `R::Fast` (`exact = false`) with cached chain shares (`cache = true`) is the default in `node/src/http.rs` line `89` (`flag("exact", false).zip(flag("cache", true))`) and `README.md` line `97`. In `R::Fast`, `ff4::sign_sf` (`ff4/src/sign.rs` lines `66-67`) and `ff4::sign_sl` (lines `109-110`) draw `R` from a fresh 16-byte joint coin (`coin(p)`, lines `28-31`) rather than `PRF_msg_sf` / `PRF_msg_sl`. As a result, default shared signing **never** reproduces `shrincs::shrincs_sign` byte-for-byte on either path, and on the stateful path departs from R1 `SHRINCS.md` lines `1136-1138` (which makes stateful signing normatively deterministic with no `opt_rand` input so that repeating a call on the same `(sk, state_ctr, msg, ctx)` cannot reveal two distinct WOTS+C chain sets).
   - **`R::Exact` (`exact = 1`) and R1 verifiability:** When `R::Exact` is selected (`ff4/src/sign.rs` lines `68` and `111`, calling `Party::hmac_open` in `ff4/src/hmac.rs` lines `43-64`), **stateless** signatures (`ff4::sign_sl`) match R1 `shrincs_sign` byte-for-byte and verify under R1 `shrincs_verify`. By contrast, **stateful** signatures (`ff4::sign_sf` and plaintext `shrincs::shrincs_sign`) match `SHRINCS-MPC`'s own `0329bb2`-window verifier (`ff4/tests/sign.rs` lines `49-59`) yet **always fail R1 verification** (in both `R::Fast` and `R::Exact` modes), because `shrincs::h_grind` (`shrincs/src/wots_c.rs` lines `35-40`) places **4** zero bytes (`[0u8; 38]`, indices `32..36`) between the 32-byte digest and 2-byte counter instead of R1's **8** zero bytes (`SHRINCS.md` line `1012`; compare `FND-000252` on `PIN-R1-impl-chialisp`). Differential cross-tests against R1 can therefore compare `SHRINCS-MPC` directly on `keygen` and `exact=1` stateless signing, while stateful cross-tests must use `0329bb2`-window vectors with `exact=1`.
2. **Stateful leaf discipline across the four parties — and the unagreed-opening defect:**
   - At the `node` layer under honest execution, `Agreement::progress` (`node/src/agreement.rs` lines `80-125`) orders proposals in lockstep slots and commits `node.state_tag()` (`SHA-256(pk || used.len())`, `node/src/service.rs` lines `232-235`) into each slot echo, and `Node::sign` (`service.rs` lines `135-141`) appends `(pk, state, tag)` to `self.journal` and `self.used` before invoking `ff4::sign_sf`. (Note that `node/src/lib.rs` line `66` opens `cfg.journal` write-only with `.create(true).append(true)` and never reads it, because key shares live only in RAM and vanish on process exit.)
   - At the `ff4` MPC layer (`COD-mpc-ff4-sign`, `COD-mpc-ff4-shares-party`), however, `ff4::sign_sf` holds no counter state of its own and **omits `Party::open_agreed` on every share opening**, breaking unanimous abort under a single malicious party as detailed below.

## Technical Mechanism of the Defect

### 1. Why Fantastic Four needs `Party::open_agreed`

In `ff4/src/shares.rs` line `7` and `OVERVIEW.md` lines `29-35`, each secret bit is XOR-split into four shares `(s[0], s[1], s[2], s[3])`, and party `P_m` holds the three shares `{s[j] : j != m}`. Opening a shared value (`Party::open_raw`, `ff4/src/party.rs` lines `364-394`) works in one communication step:

1. Every party `me` first sends `x[to]` to each peer `to != me` (`lines 366-375`).
2. Every party `me` then receives three copies of its missing share `x[me]` from the three peers `from != me` (`lines 376-379`) and checks that all three copies are equal (`lines 384-386`, returning `Err(Error::CopiesDiffer)` otherwise).

Because each recipient `P_to` checks only its own three incoming copies of `x[to]`, a malicious party `P_3` can send a flipped share `x[0] ^ 1` to `P_0` while sending the true shares `x[1]` and `x[2]` to `P_1` and `P_2` (this is the exact deviation implemented by `Cheat::BadCopy` at `ff4/src/party.rs` lines `105-106` and `370-373`). Under plain `Party::open` (`lines 346-353`) or `Party::open_wide` (`lines 356-362`), `P_0` aborts with `Error::CopiesDiffer` while `P_1` and `P_2` see three identical copies and return `Ok(...)`!

To enforce unanimous abort, `ff4/src/party.rs` lines `397-418` provides `Party::open_agreed`, which follows `open_inner` with a broadcast of `r.is_ok()` across all four parties so that `P_1`, `P_2`, and `P_3` fail with `Error::PeerAborted` whenever `P_0` failed (`ff4/tests/abort.rs` lines `1` and `46-60`). Key generation calls `p.open_agreed` (`ff4/src/keygen.rs` line `28`; `node/src/service.rs` line `83`).

### 2. Every opening in `ff4/src/sign.rs` and `ff4/src/hmac.rs` is unagreed

None of the six openings in the signing path calls `open_agreed`:

| Location | Call | Role in signing |
|---|---|---|
| `ff4/src/sign.rs` L30 (`coin`) | `p.open(&c)?` | Joint random `R` (`R::Fast`) in `sign_sf` (L67) and `sign_sl` (L110) |
| `ff4/src/hmac.rs` L62 (`hmac_open`) | `self.open_wide(&digest.prefix(128))?` | Deterministic `PRF_msg` `R` (`R::Exact`) in `sign_sf` (L68) and `sign_sl` (L111) |
| `ff4/src/sign.rs` L87 (`sign_sf`) | `p.open(&select(&nodes, &idx))?` | Final WOTS+C chain values of a stateful signature |
| `ff4/src/sign.rs` L150 (`sign_sl`) | `p.open(&fors_leaf)?` | FORS leaf hashes on the stateless path |
| `ff4/src/sign.rs` L152 (`sign_sl`) | `p.open(...)` | Lower-layer WOTS-TW chain tips on the stateless path |
| `ff4/src/sign.rs` L200 (`sign_sl`) | `p.open(&opened)?` | Final FORS preimages and WOTS-TW chain values of a stateless signature |

### 3. Failure Mode A: Unilateral stateful signature extraction while all three honest nodes abort (default `R::Fast`, `cache = true`)

Trace `ff4::sign_sf` (`ff4/src/sign.rs` lines `55-93`) in the default server mode (`exact = false`, `cache = true`, so `r = R::Fast` and `key.nodes = Some(all)`), with honest `P_0, P_1, P_2` and malicious `P_3`:

1. **Round 1 (`coin(p)` at `sign.rs` L30, L67):**
   - `P_0, P_1, P_2` draw joint secret `c` (`p.random_secret(1)`) and send their shares, including `c.s[3]` to `P_3`.
   - `P_3` already holds `c.s[0], c.s[1], c.s[2]`, so upon reading `c.s[3]` from any honest peer, `P_3` learns `r = c.s[0] ^ c.s[1] ^ c.s[2] ^ c.s[3]` before sending its own Round 1 packets.
   - If `P_3` dislikes `r`, it sends bad copies to all three honest peers; all three abort in Round 1 with `Error::CopiesDiffer` and reveal no WOTS+C chain shares.
   - If `P_3` accepts `r` (or simply executes `Cheat::BadCopy`), `P_3` sends corrupted `c.s[0] ^ 1` to `P_0` and valid `c.s[1], c.s[2]` to `P_1, P_2`.
   - `P_0` fails Round 1 with `Error::CopiesDiffer` and runs `hang_up_on` (`party.rs` lines `198-203`), clearing `P_0.tx` (`self.tx = Default::default()`).
   - Because `coin` called `p.open` instead of `p.open_agreed`, `P_1` and `P_2` both succeed in Round 1 with the exact `16`-byte `r`.
2. **Local grinding and Round 2 (`sign.rs` L70-87):**
   - With `key.nodes = Some(all)` (`cache = true`), `sign_sf` lines `72-76` slice the cached WOTS+C chain shares locally with **no `p.verify()` round** before line `87`, and immediately call `p.open(&select(&nodes, &idx))?`.
   - Inside `open_raw` (`party.rs` lines `366-375`), `P_1` and `P_2` send all outgoing share copies **before** calling `self.recv(0)` at line `378`. In both `ff4::parties` (`party.rs` line `116`, where `P_0.rx` is still alive inside `P_0`) and the networked `Mesh` (`node/src/net.rs` lines `164-168` and `234-244`, where `self.tx[0]` is an unbounded `mpsc::Sender` feeding an asynchronous writer thread), `P_1.send(0, ...)` and `P_2.send(0, ...)` return `Ok(())` without blocking, and `P_1.send(3, sel.s[3])` and `P_2.send(3, sel.s[3])` deliver `sel.s[3]` to `P_3`.
   - `P_1` and `P_2` then call `self.recv(0)` (`party.rs` line `378`), observe that `P_0` closed its outgoing link, and abort with `Error::PeerGone(0)`.
   - `P_3` combines `sel.s[3]` (received from `P_1` and `P_2`) with its own `sel.s[0], sel.s[1], sel.s[2]`, recovering all 32 WOTS+C chain values `vals`, prepending `ctr`, and assembling the complete valid stateful signature `shrincs_sf_signature(&r, &leaf, &sig, &auth_path)`, while **all three honest nodes (`P_0`, `P_1`, `P_2`) return errors and report `{"ok":false}`**.

(The exact same two-round extraction also works in `R::Exact, cache = true` mode because `Party::hmac_open` at `ff4/src/hmac.rs` line `62` runs `self.verify()?` at line `61` *before* calling unagreed `self.open_wide(&digest.prefix(128))?` at line `62`.)

### 4. Failure Mode B: Split honest output delivery on the final opening (all modes)

In any of the four `(exact, cache)` modes of `sign_sf` (line `87`) or `sign_sl` (line `200`), if `P_3` behaves honestly until the final `p.open` and sends a corrupted share copy only to `P_0` in that last round:

- `P_0` fails with `Error::CopiesDiffer` (returning `{"ok":false,"error":"differing copies of an opened share"}` if `P_0` was the HTTP entry node and terminating).
- `P_1`, `P_2`, and `P_3` receive three matching copies (since `P_0` sent its honest share at `party.rs` line `374` before reading `P_3`'s bad copy at line `378`) and return `Ok(signature)` (returning HTTP `200 OK` with `"ok":true` if `P_1` or `P_2` was the entry node).

This directly contradicts the crate's stated abort invariant (`ff4/tests/abort.rs` line `1`: `Each deviation of one party makes all four abort`).

## Suggested Fix

1. Replace `p.open(...)` with `p.open_agreed(...)` in `coin` (`ff4/src/sign.rs` line `30`), `sign_sf` (line `87`), and `sign_sl` (lines `150`, `152`, `200`), and add an `open_wide_agreed` counterpart (broadcasting `r.is_ok()` after `open_raw`, just like `open_agreed` at `ff4/src/party.rs` lines `402-418`) for `Party::hmac_open` (`ff4/src/hmac.rs` line `62`).
2. Add an abort regression test in `ff4/tests/abort.rs` injecting `Cheat::BadCopy` on each opening of `sign_sf` and `sign_sl` and asserting `rs.iter().all(Result::is_err)` with zero Round 2 signature shares emitted after a Round 1 `BadCopy`.
