---
id: "FND-031335"
type: "finding"
title: "rust-miniscript-dev Interpreter evaluate_pkh accepts uncompressed pubkeys in SegWit v0 P2WSH"
summary: "In shrincsnet/rust-miniscript-dev, Interpreter collapses SegWit v0 P2WSH and P2SH-P2WSH into SigType::Ecdsa so Stack::evaluate_pkh accepts 65-byte uncompressed witness pubkeys for pkh(), contradicting inner.rs and bitcoin-dev's SCRIPT_VERIFY_WITNESS_PUBKEYTYPE standardness check."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R2"
task: "unsolicited-finding"
lease: "LSE-037169"
finding_type: "discrepancy"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: a direct spend-validity discrepancy between shrincsnet/rust-miniscript-dev (Interpreter::iter, psbt::interpreter_check, PsbtExt::finalize, PsbtExt::extract) and shrincsnet/bitcoin-dev (CheckPubKeyEncoding under STANDARD_SCRIPT_VERIFY_FLAGS / SCRIPT_VERIFY_WITNESS_PUBKEYTYPE). Although rust-miniscript-dev's own interpreter enforces Error::UncompressedPubkey for P2WPKH and P2SH-P2WPKH (src/interpreter/inner.rs L154, L261), it accepts 65-byte uncompressed witness pubkeys in P2WSH and P2SH-P2WSH pkh() spends, causing finalized PSBTs and extracted transactions to pass local validation and then fail mempool/relay acceptance on bitcoin-dev with SCRIPT_ERR_WITNESS_PUBKEYTYPE."
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R2-net-miniscript), Interpreter enforces compressed public keys (Error::UncompressedPubkey via pk_from_stack_elem(..., true)) for P2WPKH (src/interpreter/inner.rs L154) and P2SH-P2WPKH (src/interpreter/inner.rs L261), and Segwitv0::check_pk rejects uncompressed keys embedded in witness scripts. However, when evaluating P2WSH (ScriptType::Wsh) or P2SH-P2WSH (ScriptType::ShWsh) witness scripts containing pkh(...) (parsed as Terminal::RawPkH from the 20-byte hash160 in the script, with the public key supplied on the witness stack at spend time), Interpreter::iter_custom (src/interpreter/mod.rs L156-180) only passes self.sig_type() into Iter (L178, L530), collapsing Bare, Sh, Wsh, and ShWsh into SigType::Ecdsa (L421-434) and dropping self.is_segwit_v0(). Consequently, Iter::iter_next (src/interpreter/mod.rs L592-613) calls Stack::evaluate_pkh (src/interpreter/stack.rs L142-197) with only SigType::Ecdsa, where bitcoin_key_from_slice (L153-159) parses bitcoin::PublicKey::from_slice(sl) without checking pk.compressed, and Interpreter::verify_sig (src/interpreter/mod.rs L218-248) also omits any compressed-key check for self.is_segwit_v0(). As a result, Interpreter::iter, psbt::interpreter_check (src/psbt/finalizer.rs L324-343), PsbtExt::finalize (in release builds via src/miniscript/satisfy.rs L722-731 and src/psbt/mod.rs L324-333), and PsbtExt::extract (src/psbt/mod.rs L714-735) accept P2WSH and P2SH-P2WSH pkh() spends using 65-byte uncompressed witness public keys, whereas shrincsnet/bitcoin-dev (PIN-R2-net-node, src/script/interpreter.cpp L230-239 with STANDARD_SCRIPT_VERIFY_FLAGS in src/policy/policy.h L118-131) rejects them from mempool and relay with SCRIPT_ERR_WITNESS_PUBKEYTYPE. Moreover, Interpreter::inferred_descriptor() (src/interpreter/mod.rs L346-347, L442-444) only emits expr_raw_pkh(hash) without the witness key, so calling inferred_descriptor() cannot catch the defect."
targets:
  - "IMP-net-miniscript"
assumptions:
  - "A P2WSH or P2SH-P2WSH spend evaluates a witness script containing OP_DUP OP_HASH160 <20-byte-hash160> OP_EQUALVERIFY OP_CHECKSIG (Terminal::RawPkH) whose hash160 commits to a 65-byte uncompressed secp256k1 public key, and the witness stack provides a valid ECDSA signature and that 65-byte uncompressed key."
  - "Read-only static inspection of shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (CC0-1.0) and shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (MIT); no upstream code was compiled or executed."
evidence: "Direct static inspection of pinned src/psbt/finalizer.rs (blob 09a92efde269cf0e2e97b9d30bd95602b57f3bac, L221-240, L251-267, L324-343, L430-484, L562-567), src/psbt/mod.rs (blob 9f57a3dc1693fd8447c52ba7198b9eb49b76bd27, L324-333, L714-735), and src/miniscript/satisfy.rs (blob 174d997ca366b47d6f5a84566074bb4e42537ba0, L722-731, L860-866), together with supporting src/interpreter/stack.rs (blob 4cf5450afb44e542a66165cca62acfb78ca193c1, L142-197), src/interpreter/mod.rs (blob a7b316f23aded61f775949a479a6fb67cf344980, L156-180, L218-248, L346-347, L373-386, L421-444, L522-531, L592-613), and src/interpreter/inner.rs (blob e607266e73b980f4c5bdf5f958e618fcbe7da2d4, L15-37, L148-188, L255-306) at PIN-R2-net-miniscript; cross-checked against pinned src/script/interpreter.cpp (blob 2f3989308d270872db9e1c869b9084d232eb8925, L230-239) and src/policy/policy.h (blob a852f6290f7189660cb31a3e8ad2690700d4e897, L118-131) at PIN-R2-net-node."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, and open PRs on PIN-R2-net-miniscript and PIN-R2-net-node for evaluate_pkh, WITNESS_PUBKEYTYPE, UncompressedPubkey, and bitcoin_key_from_slice. Distinct from FND-021267 (which covers check_global_consensus_validity omitting Terminal::PkH during descriptor parsing in src/miniscript/context.rs; even with FND-021267 fixed, raw P2WSH witness scripts only carry a 20-byte hash160 and parse as Terminal::RawPkH, so the uncompressed key enters via the witness stack in Stack::evaluate_pkh) and distinct from FND-026169 (65-byte 0x00 Schnorr sigs in verify_sersig)."
pins:
  - pin: "PIN-R2-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "324-343"
    symbol: "interpreter_check (delegates to Interpreter::iter and Stack::evaluate_pkh in src/interpreter/mod.rs L156-180, L421-434, L592-613 and src/interpreter/stack.rs L142-197)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L324-L343"
  - pin: "PIN-R2-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "714-735"
    symbol: "PsbtExt::extract"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L714-L735"
  - pin: "PIN-R2-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "230-239"
    symbol: "CheckPubKeyEncoding (SCRIPT_VERIFY_WITNESS_PUBKEYTYPE)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L230-L239"
  - pin: "PIN-R2-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "118-131"
    symbol: "STANDARD_SCRIPT_VERIFY_FLAGS (includes SCRIPT_VERIFY_WITNESS_PUBKEYTYPE at L127)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L118-L131"
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "PIN-R2-net-miniscript"
  - type: "cites"
    target: "PIN-R2-net-node"
  - type: "cites"
    target: "FND-021267"
---

## What the text says

In `shrincsnet/bitcoin-dev`, standard SegWit v0 script verification rejects uncompressed 65-byte public keys whenever a signature is checked (`SCRIPT_VERIFY_WITNESS_PUBKEYTYPE`). In `shrincsnet/rust-miniscript-dev`, the transaction interpreter enforces that compressed-key rule for P2WPKH and P2SH-P2WPKH spends, returning `Error::UncompressedPubkey` when a witness supplies an uncompressed key.

## The issue

When interpreting a SegWit v0 P2WSH or P2SH-P2WSH script containing a key-hash check (`pkh`), the interpreter discards whether the spend is SegWit v0 and passes only `SigType::Ecdsa` into `Stack::evaluate_pkh`. That helper parses any valid ECDSA public key from the witness stack without checking that it is compressed, and `Interpreter::verify_sig` performs no compressed-key check either.

## Does it matter

Yes. A finalized PSBT or raw transaction spending a P2WSH or P2SH-P2WSH `pkh` script with a 65-byte uncompressed witness key passes `Interpreter::iter`, `psbt::interpreter_check`, `PsbtExt::extract`, and (in release builds) `PsbtExt::finalize`, yet standard `bitcoin-dev` nodes reject it from mempool and relay with `SCRIPT_ERR_WITNESS_PUBKEYTYPE`. Calling `Interpreter::inferred_descriptor()` also cannot detect it because the inferred descriptor only shows the 20-byte hash.

## What would fix it

Propagate `is_segwit_v0` (or `require_compressed`) into `Iter` and `Stack::evaluate_pkh`, and return `Err(Error::UncompressedPubkey)` when `require_compressed && !pk.compressed` on a satisfied SegWit v0 `pkh` check (matching `inner.rs` and `CheckPubKeyEncoding`).

## Words I introduce

- **`SCRIPT_VERIFY_WITNESS_PUBKEYTYPE`**: Standard Bitcoin Core / `bitcoin-dev` SegWit v0 verification flag requiring any public key used in a non-empty signature check to be 33-byte compressed rather than 65-byte uncompressed.
- **`Terminal::RawPkH`**: Internal Miniscript AST node parsed from a raw script's `OP_DUP OP_HASH160 <20-byte-hash> OP_EQUALVERIFY OP_CHECKSIG`, where the public key is only revealed in the witness at spend time.

## Technical details

### Attribution

> `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.

> `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. Not copied into this repository.

### 1. Consistent compressed-key check in `inner.rs`, omitted in `stack.rs`

1. **`src/interpreter/inner.rs` (blob `e607266e73b980f4c5bdf5f958e618fcbe7da2d4`)**:
   - `pk_from_slice` (L15–25) and `pk_from_stack_elem` (L27–37) explicitly take `require_compressed: bool` and return `Err(Error::UncompressedPubkey)` whenever `require_compressed && !pk.compressed`.
   - `from_txdata` enforces `require_compressed = true` for native P2WPKH (L154) and P2SH-P2WPKH (L261).
   - For native P2WSH (L176) and P2SH-P2WSH (L287), `from_txdata` parses the witness script using `script_from_stack_elem::<Segwitv0>` (L41–52), which checks keys embedded in the script via `Segwitv0` (`PkK`, `Multi`), but a `pkh(...)` fragment in a raw witness script contains only a 20-byte `HASH160` and decodes to `Terminal::RawPkH(hash)`—no public key is visible during script parsing.

2. **Context loss between `Interpreter` and `Iter` (`src/interpreter/mod.rs`, blob `a7b316f23aded61f775949a479a6fb67cf344980`)**:
   - `Interpreter::is_segwit_v0()` (L373–386) accurately distinguishes `ScriptType::Wsh` and `ScriptType::ShWsh` (`true`) from `ScriptType::Bare` and `ScriptType::Sh` (`false`).
   - However, `Interpreter::sig_type()` (L421–434) collapses all four script types (`Bare`, `Sh`, `Wsh`, `ShWsh`) into `SigType::Ecdsa` (L429–432).
   - `Interpreter::iter_custom` (L156–180) constructs `Iter` (L522–531) storing only `sig_type: self.sig_type()` (L178, L530) and dropping `is_segwit_v0()`.
   - When `Iter::iter_next` evaluates `Terminal::PkH` (L592–603) or `Terminal::RawPkH` (L604–613), it invokes `self.stack.evaluate_pkh(&mut self.verify_sig, *pkh, self.sig_type)` without passing any SegWit v0 / compressed-key flag.
   - `Interpreter::verify_sig` (L218–248) computes the BIP 143 sighash when `self.is_segwit_v0()` (L225–237) and verifies the ECDSA signature against `&key.inner` (L244), likewise ignoring `key.compressed`.

3. **Unchecked pubkey parsing in `Stack::evaluate_pkh` (`src/interpreter/stack.rs`, blob `4cf5450afb44e542a66165cca62acfb78ca193c1`, L142–197)**:
   - `evaluate_pkh` pops the witness pubkey bytes `pk` (L160), verifies `hash160::Hash::hash(pk) == pkh` (L161–164), and parses `pk` via `bitcoin_key_from_slice(pk, sig_type)` (L153–159, L165).
   - For `SigType::Ecdsa`, `bitcoin_key_from_slice` calls `bitcoin::PublicKey::from_slice(sl)` (L156), which accepts both 33-byte compressed (`0x02`/`0x03`) and 65-byte uncompressed (`0x04`) SEC1 keys.
   - When the signature element on the stack is `Element::Push(sigser)` (L173–185), `verify_sersig` verifies the ECDSA signature and `evaluate_pkh` pushes `Element::Satisfied` and returns `Some(Ok(SatisfiedConstraint::PublicKeyHash { .. }))` even for a 65-byte uncompressed key in a P2WSH or P2SH-P2WSH spend.

### 2. Cross-implementation discrepancy with `shrincsnet/bitcoin-dev`

- In `shrincsnet/bitcoin-dev` (`PIN-R2-net-node`), `STANDARD_SCRIPT_VERIFY_FLAGS` (`src/policy/policy.h` L118–131) includes `SCRIPT_VERIFY_WITNESS_PUBKEYTYPE` (L127).
- During SegWit v0 (`SigVersion::WITNESS_V0`) `OP_CHECKSIG` execution with a non-empty signature, `CheckPubKeyEncoding` (`src/script/interpreter.cpp` L230–239, specifically L235–237) rejects any key where `!IsCompressedPubKey(vchPubKey)` with `SCRIPT_ERR_WITNESS_PUBKEYTYPE`.
- Thus, a P2WSH or P2SH-P2WSH `pkh` spend using a 65-byte uncompressed pubkey passes `rust-miniscript-dev`'s `Interpreter::iter`, `psbt::interpreter_check` (`src/psbt/finalizer.rs` L324–343, L475–482), and `PsbtExt::extract` (`src/psbt/mod.rs` L714–735), yet is rejected from standard mempool/relay by `bitcoin-dev`.
- In release builds (`debug_assert!` disabled), `PsbtExt::finalize` also finalizes such a PSBT end-to-end: `get_descriptor` (`src/psbt/finalizer.rs` L221–240, L251–267) parses the witness script as `Terminal::RawPkH`, `PsbtInputSatisfier::lookup_raw_pkh_ecdsa_sig` (`src/psbt/mod.rs` L324–333) matches `partial_sigs` preserving `pk.compressed == false`, `Placeholder::PubkeyHash::satisfy_self` (`src/miniscript/satisfy.rs` L722–731) emits the 65-byte uncompressed `pk.to_bytes()`, and `interpreter_inp_check` (`src/psbt/finalizer.rs` L565) accepts it.
- Even callers following the recommendation in `src/interpreter/mod.rs` L324–328 to validate `Interpreter::inferred_descriptor()` (L346–347, L442–444) cannot catch this: `inferred_descriptor_string()` emits `wsh(expr_raw_pkh(<hash>))` or `sh(wsh(expr_raw_pkh(<hash>)))`, omitting the witness public key entirely.

### 3. Distinctness from `FND-021267`

`FND-021267` reports that `check_global_consensus_validity` in `src/miniscript/context.rs` omits `Terminal::PkH` when parsing descriptors containing an explicit pubkey. Even after fixing `FND-021267`, a raw P2WSH or P2SH-P2WSH witness script (`OP_DUP OP_HASH160 <20-byte-hash> OP_EQUALVERIFY OP_CHECKSIG`) contains no pubkey and always parses into `Terminal::RawPkH`; the uncompressed 65-byte key enters exclusively from the witness stack during `Stack::evaluate_pkh`, which remains unguarded unless `evaluate_pkh` enforces `require_compressed` on SegWit v0 spends.
