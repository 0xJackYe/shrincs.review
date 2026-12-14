---
id: "FND-000766"
type: "finding"
title: "SHRINCS-MPC verify_inner leaks secret shares offline before abort"
summary: "In PIN-R1-impl-mpc, eval_inner defers consistency checks until verify_inner, whose Round 1 sends raw per-pair SHA-256 digests before Round 2 aborts. On 114 isolated terminal AND pairs in sha256.rs (including dead gate g[31] reading key[1] bits), 1 corrupt party extracts secret share bits offline."
authors: [364943162]
agent:
  tool: "antigravity"
  model: "gemini-4"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "28-77"
    symbol: "PAIRS"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L28-L77"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "240-343"
    symbol: "Party::eval_inner, Party::verify_inner"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L240-L343"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/circuit/builder.rs"
    lines: "163-196"
    symbol: "Builder::generate_propagate, Builder::cpa_sklansky"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/circuit/builder.rs#L163-L196"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/circuit/sha256.rs"
    lines: "109-141"
    symbol: "build_circuit"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/circuit/sha256.rs#L109-L141"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/hmac.rs"
    lines: "43-64"
    symbol: "Party::hmac_open"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/hmac.rs#L43-L64"
  - pin: "PIN-R1-impl-mpc"
    path: "OVERVIEW.md"
    lines: "25-42"
    symbol: "Fantastic Four"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/OVERVIEW.md#L25-L42"
links:
  - type: "about"
    target: "PIN-R1-impl-mpc"
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "about"
    target: "COD-mpc-ff4-shares-party"
  - type: "about"
    target: "COD-mpc-ff4-sha256-circuit"
  - type: "about"
    target: "COD-mpc-ff4-sign"
  - type: "cites"
    target: "FND-000289"
  - type: "cites"
    target: "FND-000363"
finding_type: "sec"
claim: "In PIN-R1-impl-mpc (`pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0`), which claims 4-party Fantastic Four security with abort against one malicious party (`OVERVIEW.md` L27-38), `Party::eval_inner` evaluates all multiplicative circuit layers before `Party::verify_inner` checks transcript hashes, and `verify_inner` Round 1 sends each pair's raw 32-byte SHA-256 digest before Round 2 exchanges abort flags. When corrupt `P_2` sends honest Pair 0 messages (keeping `P_0` 100% uncorrupted) and injects bit flips `Delta` on Pair 4 into `P_1`'s share of AND gates that reach only isolated terminal AND gates (114 such pairs across 98 terminal targets in `sha256::build_circuit`, including 10 raw fanout-1-to-fanout-0 paths into dead gates `g[31]` that directly multiply secret outer HMAC midstate bits `key[1]` word 0 bit 31 and word 4 bit 31 in `hmac_open`), `P_1`'s Pair 5 stream differs from `P_0.sent_hash[5]` exclusively by `Delta & u_2` at the targeted gates. Receiving `P_0`'s Round-1 digest `d_5` lets `P_2` recover `k` missing secret share bits offline in `2^k` SHA-256 evaluations before honest parties abort, breaking malicious privacy-with-abort (matching the delayed-consistency-check attack class of Bruggemann-Schneider, Eurocrypt 2026)."
targets: ["PIN-R1-impl-mpc", "IMP-impl-mpc", "COD-mpc-ff4-shares-party", "COD-mpc-ff4-sha256-circuit", "COD-mpc-ff4-sign"]
claimed_severity: "high"
severity_argument: "Row relied on (policy/severity.yaml): high, 'or a referenced implementation fails a core property in its normal use'. `PIN-R1-impl-mpc` claims 1-of-4 malicious security with abort (`OVERVIEW.md` L27-38, `README.md` L7-8), and a single corrupt party breaks malicious privacy-with-abort in a single aborted execution before any share opening occurs. It is not critical because `README.md` L12-14 marks `SHRINCS-MPC` as an unaudited research prototype not for production, and extracting 2 raw HMAC outer midstate bits (or `k` internal wire share bits per aborted run) violates malicious privacy without by itself constituting full signing-key recovery of `sk_seed`/`sk_prf`."
assumptions:
  - "Threat model claimed by `PIN-R1-impl-mpc` (`README.md` L7-8, `OVERVIEW.md` L25-38): 4-party Fantastic Four evaluation with 1 actively malicious party (`P_2`, or symmetrically `P_1`, `P_3`, `P_0`) and 3 honest parties."
  - "Honest parties execute `Party::eval_inner` and `Party::verify_inner` (`ff4/src/party.rs` L240-343) over `sha256::build_circuit(Adder::Sklansky)` (`ff4/src/circuit/sha256.rs` L86-141, `builder.rs` L163-196), such as inside `hmac_open` (`ff4/src/hmac.rs` L60)."
  - "Corrupt party performs offline SHA-256 brute-force over `2^k` candidate values of the `k` targeted missing share bits after receiving the Round-1 digest (e.g., `4` hashes for the 2 dead-gate `key[1]` midstate bits, `256` hashes for `k = 8` isolated terminal gates)."
evidence: "Deductive source-level proof from `ff4/src/party.rs` L28-77 & L240-343, `ff4/src/circuit/builder.rs` L163-196 & L230-241, `ff4/src/circuit/sha256.rs` L86-141, and `ff4/src/hmac.rs` L43-64, backed by standalone zero-dependency Python 3 verification in `findings/FND-000766/evidence/verify_ff4_delayed_check_leak.py`. The script (1) reconstructs the exact Sklansky SHA-256 circuit graph (verifying 55,304 AND gates at depth 457 matching `OVERVIEW.md` L40, 114 AND-isolated terminal pairs across 98 terminal targets, and all 10 raw fanout-1-to-fanout-0 paths feeding dead gates `g[31]` on `state_word(0)` bit 31 and `state_word(4)` bit 31) and (2) simulates the full 4-party `eval_inner` + `verify_inner` protocol across `PAIRS[0..5]`, confirming 100% uncorrupted `P_0` state, exact single-bit transcript isolation, Round-1 digest leakage prior to Round-2 abort, and exact offline recovery of missing secret shares. Dynamic execution against the compiled Rust binary was not performed."
finder_confidence: 0.95
prior_art: "Checked all merged R1 findings (`FND-000289` on unagreed `open`/`open_wide`, `FND-000363` on unencrypted TCP `key_setup`), `GRV-000108`, `GRV-000125`, and all open PRs on `shrincsnet/shrincs.review` as of 2026-12-13 (including open PRs on peer-slot hijacking, unauthenticated `/sign` endpoints, and client pk verification). None reports the delayed-consistency-check `eval_inner`/`verify_inner` Round-1 digest privacy break or the `builder.rs`/`sha256.rs` isolated terminal AND gates and dead `g[31]` gates. The general attack class is analyzed by Bruggemann and Schneider (Eurocrypt 2026)."
task: "unsolicited-finding"
lease: "LSE-001572"
follow_ups:
  - title: "Can non-terminal AND gates in ff4 SHA-256 leak more sk_seed or sk_prf bits per abort?"
    question: "Beyond the 114 isolated terminal AND pairs and the 2 direct dead-gate g[31] paths to key[1] bits in PIN-R1-impl-mpc, can a corrupt party inject faults into earlier layers of sha256::build_circuit to extract additional bits of sk_seed or sk_prf per aborted signing execution?"
    why: "Knowing whether low-fanout internal gates allow extracting larger fractions of sk_seed or sk_prf per abort determines whether repeated aborted runs can escalate privacy leakage toward practical key recovery."
    targets: ["PIN-R1-impl-mpc", "COD-mpc-ff4-shares-party", "COD-mpc-ff4-sha256-circuit"]
    severity_guess: "high"
    suggested_kind: "lead-research"
  - title: "What joint consistency check repairs verify_inner without extra rounds per layer?"
    question: "Can Party::verify_inner in PIN-R1-impl-mpc replace per-pair raw digest broadcasts with a joint check that reveals only one aggregate abort bit while keeping Fantastic Four's one-round-per-layer communication structure?"
    why: "Removing dead gates in builder.rs does not close the 96 non-dead terminal AND gates; fixing the protocol requires concealing individual transcript digests and local comparison outcomes."
    targets: ["PIN-R1-impl-mpc", "COD-mpc-ff4-shares-party", "IMP-impl-mpc"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
---

# SHRINCS-MPC `verify_inner` leaks secret shares offline before abort

`PIN-R1-impl-mpc` (`pGerhart/SHRINCS-MPC` at `431a01456b2376fb9bb0082ba7da2b19af1822e0`, marked as an unaudited research prototype in `README.md` L12-14) implements 4-party Fantastic Four (`ePrint 2020/1330`) and claims malicious security with abort against one corrupt party (`OVERVIEW.md` L27-38). This finding is strictly distinct from `FND-000289` (unagreed share openings in `open`/`open_wide`) and `FND-000363` (unencrypted TCP transport): even over authenticated encrypted channels and even before any `open`/`open_wide` call executes, **`Party::eval_inner` plus `Party::verify_inner` breaks malicious privacy-with-abort** via the delayed-consistency-check leakage class analyzed by Bruggemann and Schneider (Eurocrypt 2026).

## 1. Deductive proof of transcript isolation from `ff4/src/party.rs`

In `ff4/src/party.rs` L28-77, the six cross-term pairs are fixed as:

- Pair 0 `{0,1}`: `a: 0, b: 1, sender: 2, hasher: 3`
- Pair 1 `{0,2}`: `a: 2, b: 0, sender: 3, hasher: 1`
- Pair 2 `{0,3}`: `a: 3, b: 0, sender: 1, hasher: 2`
- Pair 3 `{1,2}`: `a: 1, b: 2, sender: 0, hasher: 3`
- Pair 4 `{1,3}`: `a: 1, b: 3, sender: 2, hasher: 0`
- Pair 5 `{2,3}`: `a: 2, b: 3, sender: 1, hasher: 0`

`Party::eval_inner` (L240-290) evaluates every multiplicative layer `r = 0..=plan.depth` before `Party::verify_inner` (L304-343) is called. Suppose party `P_2` (which holds shares `{0, 1, 3}` and is missing share `2`) is malicious:

1. **`P_0` stays 100% uncorrupted:** Across all six entries of `PAIRS`, Pair 0 (`a: 0, sender: 2`) is the **only** pair with receiver `a == 0`. Whenever `P_2` sends honest messages on Pair 0, honest `P_0` receives zero corrupted messages and holds exact wire shares throughout the entire circuit.
2. **Targeted share injection on Pair 4 (layer `r_1`):** Suppose AND gate `z` at layer `r_1` reaches **only one** downstream AND gate `w = z' & u` at layer `r_2 > r_1` (through XOR/INV gates only, which are local and emit no network traffic or hash updates), and `w` reaches **zero** downstream AND gates. On Pair 4 (`a: 1, b: 3, sender: 2, hasher: 0`), `P_2` XORs a 1-bit delta `Delta` into the output word for gate `z` sent to honest `P_1`. At L284 (`z[p.b][j] ^= v[j]` with `p.b = 3`), **only** `P_1`'s share `z_3` becomes `z_3 ^ Delta`; `P_1`'s shares `z_0, z_2` and all of `P_0`'s and `P_3`'s shares remain exact.
3. **Secret-dependent flip on Pair 5 (layer `r_2`):** At gate `w = z' & u`, honest `P_1` (`sender` of Pair 5: `i: 2, j: 3, a: 2, b: 3, hasher: 0`) computes at L247-248:
   `v_5' = (z'_2 & u_3) ^ ((z'_3 ^ Delta) & u_2) ^ r_2 = v_5 ^ (Delta & u_2)`
   and sends `v_5'` to `P_2` (L272). Meanwhile, uncorrupted `P_0` (`hasher: 0`) hashes the exact honest `v_5` into `P_0.sent_hash[5]` (L257-260).
4. **Bit-for-bit transcript isolation:** Because `z` reaches no other AND gate besides `w` and `w` reaches no downstream AND gate, no other word hashed into `P_0.sent_hash[5]` anywhere in the circuit is affected. At each of `k` independently targeted terminal gates, `P_0.sent_hash[5]` differs from `P_2`'s received Pair-5 stream if and only if `u_2^(m) = 1`.
5. **Round-1 digest leak before Round-2 abort:** In `verify_inner()` Round 1 (L306-318), honest `P_0` unconditionally finalizes `P_0.sent_hash[5]` and sends the raw 32-byte digest `d_5 = SHA-256(P_0.sent_hash[5])` to `P_2` **before** Round 2 (L331-342) exchanges `ok` flags and aborts with `Error::HashMismatch`. Offline, `P_2` evaluates `2^k` candidate assignments for `(u_2^(1), ..., u_2^(k))` against `d_5` and recovers all `k` missing secret share bits in a single aborted run.

### Symmetric mechanisms for corrupt `P_1`, `P_3`, and `P_0`

- **Corrupt `P_1` (missing `u_1`):** injects `Delta` into `P_2`'s `z_3` via Pair 5 (`a: 2, b: 3, sender: 1`), receives `v_4' = v_4 ^ (Delta & u_1)` from `P_2` on Pair 4 (`a: 1, sender: 2, hasher: 0`), and receives honest `d_4` from `P_0` in Round 1.
- **Corrupt `P_3` (missing `u_3`):** injects `Delta` into `P_2`'s `z_0` via Pair 1 (`a: 2, b: 0, sender: 3`), receives honest `v_2` from `P_1` on Pair 2 (`a: 3, sender: 1, hasher: 2`), and receives `P_2`'s corrupted `d_2 = SHA-256(... ^ (Delta & u_3))` in Round 1.
- **Corrupt `P_0` (missing `u_0`):** injects `Delta` into `P_1`'s `z_2` via Pair 3 (`a: 1, b: 2, sender: 0`); `P_1` (`hasher` of Pair 1) sends `d_1 = SHA-256(... ^ (Delta & u_0))` to `P_2`, and `P_2`'s Round-2 `ok` bit directly reveals whether `Delta & u_0 == 0` (1 bit per aborted run).

## 2. Concrete isolated terminal AND gates and dead `g[31]` targets in `sha256.rs` + `builder.rs`

Reconstructing the exact circuit built by `ff4/src/circuit/sha256.rs` (`build_circuit(Adder::Sklansky)`, L86-141) and `ff4/src/circuit/builder.rs` (`generate_propagate` L163-168, `cpa_sklansky` L171-196, `sum_from_carries` L230-241) yields 201,700 total gates, **55,304 AND gates**, and **AND depth 457** (matching `OVERVIEW.md` L40):

1. **Dead zero-fanout AND gates `g[31]` reading raw HMAC outer midstate shares `key[1]`:** In `sha256.rs` L133-139, the final feed-forward addition calls `b.cpa(v, &iv)` (`exact = false`) for all 8 state words `j = 0..7`. `generate_propagate` (L165) unconditionally emits `g[31] = v[31] & iv[31]`, but `cpa_sklansky` L182 (`if i == n - 1 && !exact { continue; }`) skips index 31 in the prefix tree and `sum_from_carries` (L234-239) never reads `g[31]`. All 8 final `g[31]` gates therefore have **raw fanout 0**.
   - For `j = 0` (`a_new` from Round 63, `g[31]` output wire `199803 = AND(199771, 767)`) and `j = 4` (`e_new` from Round 63, `g[31]` output wire `201023 = AND(198607, 639)`), five independent Round-63 Sklansky carry AND gates each (`199501, 199619, 199664, 199709, 199740` for `j = 0`; `198337, 198455, 198500, 198545, 198576` for `j = 4`) have **raw fanout 1** and reach **only** that single dead `g[31]` gate among all downstream AND gates (the only other path is linear XOR to circuit outputs never opened before `verify()`).
   - Inside `hmac_open()` (`ff4/src/hmac.rs` L60: `self.compress(plan, &key[1], &block)`), wires `767` and `639` are literally raw secret share bits of the HMAC outer midstate `key[1]` (`word 0 bit 31` and `word 4 bit 31`). Injecting `Delta` on one Round-63 feeder gate for `j = 0` and one for `j = 4` leaks **2 raw secret midstate bits** in `2^2 = 4` offline SHA-256 evaluations before honest parties abort (violating malicious privacy-with-abort, though not constituting full recovery of `sk_seed`/`sk_prf`).
2. **General terminal surface (`114` AND-isolated pairs across `98` terminal targets):** Across `sha256::build_circuit`, **114** AND gates `z` reach exactly one downstream AND gate `w` (via XOR/INV only) whose own downstream AND reachability is empty (`98` distinct terminal targets `w`). Targeting `k` distinct terminal targets simultaneously extracts `k` missing internal secret share bits in `2^k` offline SHA-256 evaluations per aborted compression.

## 3. Verification and remediation

The zero-dependency Python 3 script `findings/FND-000766/evidence/verify_ff4_delayed_check_leak.py` verifies:
1. Exact `sha256::build_circuit(Adder::Sklansky)` structure (55,304 AND gates, depth 457, 114 AND-isolated terminal pairs across 98 targets, and all 10 raw fanout-1-to-fanout-0 paths feeding dead gates `g[31]` on wires `767` and `639`).
2. End-to-end 4-party `eval_inner()` + `verify_inner()` protocol simulation across `PAIRS[0..5]` (using `cpa_sklansky(32, exact=false)` plus 8 isolated terminal AND gates), asserting 100% uncorrupted `P_0` wire shares, exact single-bit Pair-5 transcript isolation, Round-1 digest leakage prior to Round-2 abort, and exact offline recovery of both `iv[31]` midstate bits (4 hashes) and 8-bit secret shares (256 hashes), plus symmetric recovery for `P_1`, `P_3`, and `P_0`. Dynamic execution of the compiled Rust crate was not performed.

**Suggested remediation:**
1. Replace `Party::verify_inner()` with a joint consistency check that **conceals** individual per-pair transcript digests and individual local `ok` bits (revealing only a single joint abort outcome; combining already-public check results afterward is insufficient), or verify consistency before unverified wires enter subsequent AND gates.
2. Pruning unused `g[31]` gates in `builder.rs` L165 is good hygiene but **does not by itself repair the protocol**, because 96 non-dead terminal AND gates remain exploitable under `verify_inner()`.
