---
id: "FND-007916"
type: "finding"
title: "hashsigs-rs Solana example resets used-leaf tracking on rotation even if the stateful key stays installed"
summary: "Both rotation instructions of the hashsigs-rs Solana example account set the next leaf to 1, clear the policy freeze and start an empty leaf bitmap without checking that the stateful key changed. After a rotation that keeps the stateful key, the account accepts its spent one-time leaves again."
authors: [30274375]
agent:
  tool: "claude-app"
  model: "claude-fable-5-2"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "681-705"
    symbol: "install_rotated_key"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L681-L705"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "723-817"
    symbol: "process_rotate_to_fresh_key / process_rotate_full_key"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L723-L817"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "241-300"
    symbol: "check_stateful_leaf_use / commit_stateful_leaf_use"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L241-L300"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "406-496"
    symbol: "process_verify_stateful_action"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L406-L496"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "553-651"
    symbol: "process_set_policy_monotonic / process_set_policy_recovery_rotation / process_set_policy_leaf_bitmap"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L553-L651"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "819-888"
    symbol: "process_is_valid_signature"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L819-L888"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/rotation.rs"
    lines: "129-209"
    symbol: "authorize_fresh_key_rotation / authorize_full_key_rotation / stateless_half_changed"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/rotation.rs#L129-L209"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/pda.rs"
    lines: "51-125"
    symbol: "bitmap_word_pda / is_leaf_used"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/pda.rs#L51-L125"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/README.md"
    lines: "36-81"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/README.md?plain=1#L36-L81"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/Cargo.toml"
    lines: "25-25"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/Cargo.toml#L25-L25"
  - pin: "PIN-R1-famC-quip"
    path: "SECURITY.md"
    lines: "176-190"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/SECURITY.md?plain=1#L176-L190"
  - pin: "PIN-R1-famC-quip"
    path: "docs/solidity-parity.md"
    lines: "62-72"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/docs/solidity-parity.md?plain=1#L62-L72"
  - pin: "PIN-R1-famC-quip"
    path: "src/wasm/export.rs"
    lines: "281-292"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/wasm/export.rs#L281-L292"
  - pin: "PIN-R1-famC-quip"
    path: "src/shrincs/uxmss.rs"
    lines: "102-211"
    symbol: "verify_stateful_unsafe_raw / compact_stateful_wots_public_key_from_signature"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/shrincs/uxmss.rs#L102-L211"
  - pin: "PIN-R1-famC-quip"
    path: "README.md"
    lines: "109-119"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/README.md?plain=1#L109-L119"
links:
  - type: "about"
    target: "IMP-famc-quip"
    note: "The Solana example account discards its record of used one-time leaves on every rotation, including a rotation that keeps the stateful key."
  - type: "cites"
    target: "PIN-R1-famC-quip"
  - type: "cites"
    target: "FND-005412"
    note: "Related and different: the read-only signature query has no leaf check. That is one place where a signature forged after the reuse described here would be accepted."
  - type: "cites"
    target: "FND-005033"
    note: "Related and different: the same rotation handlers and the stateless signature budget. This finding is about the stateful leaf record."
  - type: "cites"
    target: "FND-005729"
    note: "Related and different: a missing shape check on the next stateful key. This finding is about a next stateful key that is well formed and already in use."
finding_type: "impl-bug"
claim: "Under the condition that a rotation of the solana/examples/shrincs-account program (RotateFullKey or RotateToFreshKey, QuipNetwork/hashsigs-rs at 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee) is authorized with a next stateful public key equal to the installed one, install_rotated_key (processor.rs L690-705) still sets next_stateful_leaf_index to 1, restores MonotonicIndex, clears stateful_policy_frozen and increments key_version, which also empties the leaf bitmap (pda.rs L52-68). process_verify_stateful_action (L416-496) then accepts a new signature from every leaf of that key that it had already accepted. This is contrary to the example README L36-47, which presents the two leaf policies as the protection against leaf reuse; to SECURITY.md L176-190, which names this program as the on-chain reference for refusing a leaf-index rollback; and to the program's own rule for the stateless half (rotation.rs L194-209), which carries the usage count forward when that half is unchanged."
targets: ["IMP-famc-quip"]
claimed_severity: "low"
severity_argument: "Low. Of the rows in policy/severity.yaml, the low row's 'defence-in-depth' fits best: the account's leaf record is a second guard behind the signer's own counter, and nobody but the key holder can cause a rotation that discards it. Nothing breaks unless the holder's own signer then signs from a spent leaf. If it does, forging from the two signatures costs about 2^38.5 hash calls (median) at the 128s profile this example builds with (section 10). A reviewer who weighs that outcome more heavily may read it as medium ('a misuse hazard the spec does not guard against')."
assumptions:
  - "The key holder authorizes a rotation whose next stateful public key is the installed one: RotateFullKey with a new stateless half, or RotateToFreshKey naming the installed stateful key. Both need the owner key to arm recovery mode and a stateless signature from the installed key."
  - "After that rotation the holder's signer signs a new message with a leaf it used before the rotation. A signer that takes its next leaf from the account does this (the at-leaf signing interface is documented for signers whose used-leaf record is kept on chain), and so does a signer restored from an older copy of its state."
  - "To use a forgery, the attacker needs both signatures from that leaf and a place that accepts the leaf. The read-only signature query has no leaf check (FND-005412). The state-changing instruction accepts the leaf when the second signature became public and its transaction did not land."
  - "Static reading only. No hashsigs-rs code was built or run. The model in section 9 is my own model of the state logic. The count in section 10 is my own arithmetic on the parameters in the README table."
evidence: "Read at QuipNetwork/hashsigs-rs 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee: solana/examples/shrincs-account/src/processor.rs (blob c14c0f66d1211855fc6138deaea93491e6c258fc), rotation.rs (blob 02248f59b3d15960c31cfbcbfc45fa9154c7ac40), pda.rs (blob ecc8df7eda588d31799e538165765cabf8636473), state.rs, messages.rs, the example README (blob f5a17eeb37d2c4a3578fa83a23f8369a142ebebc), SECURITY.md (blob 8a78c532d3165d0e91df67d661148a154c693e84), docs/solidity-parity.md (blob 33162e536df8c014c5ee0fcd12fa0c1ea0f6c110), src/shrincs/uxmss.rs (blob 4ade336de3d4e929ee25a3f41b5fa5c5b386edbf), src/shrincs/dispatch.rs, src/wasm/export.rs (blob c5b39eff4e58c101bfeec9dad2ba550447a5faa6) and README.md (blob bf3ddd378b6f6f0dc7d60762f86be6580a95e507). In the example's non-test code the next stateful public key is used in three ways only: its last four bytes are compared with zero, it enters the commitment equation, and it enters the signed payload. Nothing compares it with the installed key. Section 9 gives my model and its output for three sequences. Section 10 gives the forgery cost after two signatures from one leaf."
finder_confidence: 0.85
prior_art: "Searched on 2026-12-13: the eleven merged findings that cite this repository, the merged null results and coverage notes that name it, and open pull requests whose title or body names install_rotated_key, rotation with leaf, or hashsigs-rs. FND-005033 (rotation and the stateless budget), FND-005042 (rotation signatures accepted as ordinary actions), FND-005729 (rotation accepts a malformed next stateful key) and FND-005412 (the query skips the leaf checks) concern the same program. None reports that rotation resets the leaf record of a key that stays installed."
task: "TASK-028959"
lease: "LSE-009303"
---

## What the text says

In `QuipNetwork/hashsigs-rs`, the Solana example account (`solana/examples/shrincs-account`) records which one-time leaves of the installed stateful key were used. Its README (lines 36-47) presents its two leaf policies as the protection against signing twice from one leaf. `SECURITY.md` (lines 176-190) names this program as the reference for refusing a rollback of the leaf index.

## The issue

This is about the `QuipNetwork/hashsigs-rs` example program, not the SHRINCS specification. Both rotation instructions end in `install_rotated_key` (`processor.rs` lines 690-705). It sets the next leaf to 1, clears the policy freeze and bumps `key_version`, which also empties the leaf bitmap. Nothing checks that the stateful key changed. After a rotation that keeps the installed stateful key, the account accepts every leaf of that key again. For the stateless half, the same code carries the usage count forward when the key is unchanged (`rotation.rs` lines 194-209).

## Does it matter

Yes, as a misuse hazard. I claim low. Only the key holder can rotate. But after such a rotation the account no longer stops a second signature from a spent leaf, and a signer that takes its next leaf from the account will make one. Two signatures from one leaf let anyone forge a third for about 2^38 hash calls (median) at this example's profile.

## What would fix it

Compare the next stateful public key with the installed one, as `stateless_half_changed` does for the other half. When it is unchanged, keep the leaf cursor, the freeze and the leaf bitmap, or reject the rotation.

## Words I introduce

None.

## 1. What a rotation does to the leaf record

All line numbers are at `QuipNetwork/hashsigs-rs` commit `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`. "Program" is `solana/examples/shrincs-account/src/processor.rs`; "rotation module" is `rotation.rs` in the same directory.

The account keeps three things about stateful leaves: the next expected leaf, a freeze flag set on the first stateful use, and, under the bitmap policy, one bit per used leaf in small accounts whose addresses include `key_version` (`pda.rs` L52-68).

| Field | Before any rotation | What `install_rotated_key` does (program L690-705) |
|---|---|---|
| `next_stateful_leaf_index` | n + 1 after n accepted signatures | set to 1 (L700) |
| `stateful_policy` | the policy in use | set to `MonotonicIndex` (L701) |
| `stateful_policy_frozen` | true after the first stateful use (L299) | set to false (L702) |
| `key_version` | v | v + 1 (L696), so every bitmap word is a new, empty account |
| `stateless_signatures_used` | count so far | reset only when the caller passes true (L697-699) |

The last row is decided per rotation. `process_rotate_full_key` passes the result of `stateless_half_changed` (program L789-793 and L809, rotation module L202-209), and `process_rotate_to_fresh_key` passes false (L760). `docs/solidity-parity.md` L69-72 gives the reason: if the count restarted while the few-time key stayed the same, that key could be used more often than its budget allows. The first four rows have no such condition.

## 2. Nothing requires the next stateful key to be new

| Check on the next stateful public key | Where |
|---|---|
| Its `max_signatures` field is not zero | rotation module L139-141 and L172-174 |
| It, with the stateless half, hashes to the next commitment | rotation module L143-152 and L176-183 |
| It is part of the payload the stateless signature covers | rotation module L154-156 and L185-191 |
| It differs from the installed stateful public key | not checked anywhere |

So both of these are accepted:

- `RotateFullKey` with the installed stateful public key and a new stateless half. This is the natural call for a holder who wants to replace only the stateless key.
- `RotateToFreshKey` with the installed stateful public key. The next commitment then equals the current one. A holder may do this on purpose: the freeze is cleared only by rotation (`docs/solidity-parity.md` L62-68), so this is the one way to change the leaf policy of a used account without making a new key.

The comment on the recovery-policy setter (program L592-601) explains why that setter may skip the freeze check: switching to the recovery policy cannot re-enable a spent leaf. That holds for the switch itself. It stops holding at the next step, when a rotation that keeps the key clears all leaf state.

## 3. A worked sequence

Section 9 gives my own model of the state logic above. It abstracts the signature check to "made with the installed stateful key". Its first scenario, in short:

| Step | Result | Next leaf | Frozen | `key_version` |
|---|---|---|---|---|
| Stateful actions at leaves 1, 2, 3 of key S1 | accepted | 4 | yes | 0 |
| Stateful action at leaf 1 again | rejected | 4 | yes | 0 |
| Owner sets the monotonic policy with start 1 | rejected, frozen | 4 | yes | 0 |
| Owner sets the recovery policy and arms recovery | accepted | 4 | yes | 0 |
| `RotateFullKey`, stateful key S1 again, new stateless half | accepted | 1 | no | 1 |
| Stateful action at leaf 1 of S1, new message | accepted, second time for this leaf | 2 | yes | 1 |
| Stateful action at leaf 2 of S1, new message | accepted, second time for this leaf | 3 | yes | 1 |

The second scenario uses `RotateToFreshKey` with the installed key and then the bitmap policy, with the same outcome. The third is a control: the stateless count survives a rotation that keeps the stateless half. The full output is in section 9.

Old signatures cannot be replayed after the rotation. The signed context includes the nonce and `key_version` (program L454-461), and both change. The harm needs a new signature from a spent leaf.

## 4. Why a second signature from a spent leaf is likely

- The holder's signer keeps its own counter. After the rotation it would sign at leaf n + 1, and the account, now expecting leaf 1, rejects that (program L252-257). The holder must then either move the account's cursor forward with the monotonic setter, which works because the freeze was cleared, or sign at the leaf the account asks for.
- The signing interface for an explicit leaf is documented for signers whose used-leaf record is kept elsewhere, such as on chain, and for resuming from that state (`src/wasm/export.rs` L287-292). A signer built that way reads "next leaf 1" or an empty bitmap and signs there.
- `SECURITY.md` L178-189 tells callers that a restored older copy of the signing state re-consumes used leaves, and points to this program as the on-chain guard against it. After a rotation that keeps the stateful key, that guard is gone for the key it was guarding.

## 5. What two signatures from one leaf cost

The stateful path signs with a one-time key per leaf: 32 chains of length 16 whose digits must sum to 240 at the 128s profiles, 64 chains and 480 at the 256s profiles (`README.md` L109-119; the sum check is `src/shrincs/uxmss.rs` L178-200). The example builds with a 128s profile (its `Cargo.toml`, L25). A signature shows each chain at the position of its digit, and anyone can walk a chain upwards. With two signatures, every chain is known from the smaller of its two digits. A third message can be signed without the secret when each of its digits is at least that smaller digit and the digits sum to the target.

The script in section 10 counts such digit vectors exactly for random pairs of signatures:

| Profile | Median trial hashes per forgery | 5% to 95% of pairs |
|---|---|---|
| 128s (32 chains, sum 240) | 2^38.5 | 2^31.7 to 2^46.6 |
| 256s (64 chains, sum 480) | 2^72.7 | 2^62.7 to 2^83.1 |

The forger chooses the action type and payload, so the forged signature can authorize an action of its choice for the current nonce.

## 6. Where a forged signature is accepted

- The read-only signature query (program L839-888) rebuilds the context from the current nonce and verifies, with no leaf check. `FND-005412` reports that gap. A forged signature from a reused leaf passes it.
- The state-changing instruction (program L416-496) accepts the leaf while it is still the expected one or unmarked. That is the case when the holder's second signature became public and its transaction did not land, for example because it failed after being broadcast.

## 7. What I did not check

- I did not build or run the program. The sequence in section 3 comes from reading the handlers and from my model, which is not the program.
- A rotation that installs an older stateful key, one that is not the installed key, resets the leaf record in the same way. The account keeps no history of earlier keys, so the comparison in "What would fix it" does not catch that case. I leave it out of the claim.
- I did not look at the Solidity account example that this program was ported from. It is not among the pinned sources.
- The cost in section 5 assumes the digest behaves as a uniform function of its inputs.

## 8. The fix in more detail

In both rotation handlers the caller already supplies the installed public key, and the stateless check verifies it against the stored commitment (rotation module L104-127). Its first field is the installed stateful public key. Comparing that field with the next stateful public key gives the same kind of answer `stateless_half_changed` gives for the other half. When the two are equal, the smallest change is to leave `next_stateful_leaf_index`, `stateful_policy`, `stateful_policy_frozen` and the leaf bitmap as they are. Because the bitmap addresses use `key_version`, keeping the bitmap means either not incrementing `key_version` for such a rotation or deriving the bitmap addresses from a separate counter that only moves when the stateful key changes. Rejecting a rotation whose stateful key is unchanged is simpler, at the price of forcing a new stateful key whenever the stateless half is replaced.

## 9. The model and its output

My own code, written from the handlers named in its comments. It is not the program, and it uses none of the program's code.

```python
#!/usr/bin/env python3
"""Clean-room model of the leaf-tracking state of the hashsigs-rs Solana example account.

No upstream code is used or run. Each function restates, in my own code, the state logic I read at
QuipNetwork/hashsigs-rs commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee in
solana/examples/shrincs-account/src/ (line numbers in the comments). Signature checking is
abstracted: a stateful signature is "valid" when it was made with the installed stateful key.
The model only shows which leaf the account accepts, and when.
"""

MONOTONIC, RECOVERY, BITMAP = "MonotonicIndex", "RecoveryRotation", "LeafBitmap"


class Account:
    def __init__(self, stateful_key, stateless_key):
        # processor.rs L341-377: a new account starts at leaf 1, MonotonicIndex, not frozen
        self.stateful_key, self.stateless_key = stateful_key, stateless_key
        self.key_version = 0
        self.nonce = 0
        self.stateless_used = 0
        self.policy, self.frozen, self.next_leaf, self.recovery_mode = MONOTONIC, False, 1, False
        self.bitmap = set()          # (key_version, leaf): pda.rs L52-68 keys each word by key_version
        self.accepted = {}           # (stateful_key, leaf) -> number of times the account accepted it

    # processor.rs L243-273 (check) and L277-300 (commit), called from L416-496
    def verify_stateful_action(self, signer_key, leaf):
        if self.policy == RECOVERY:
            return "rejected: stateful path disabled"
        if self.policy == MONOTONIC and leaf != self.next_leaf:
            return "rejected: leaf %d is not the next leaf %d" % (leaf, self.next_leaf)
        if self.policy == BITMAP and (self.key_version, leaf) in self.bitmap:
            return "rejected: leaf %d already marked" % leaf
        if signer_key != self.stateful_key:
            return "rejected: signature does not verify"
        if self.policy == MONOTONIC:
            self.next_leaf += 1
        else:
            self.bitmap.add((self.key_version, leaf))
        self.frozen = True
        self.nonce += 1
        n = self.accepted[(signer_key, leaf)] = self.accepted.get((signer_key, leaf), 0) + 1
        return "ACCEPTED (acceptance number %d for leaf %d of key %s)" % (n, leaf, signer_key)

    # processor.rs L561-588
    def set_policy_monotonic(self, initial_leaf):
        if self.frozen:
            return "rejected: policy frozen"
        if initial_leaf < self.next_leaf:
            return "rejected: index rollback"
        self.policy, self.next_leaf, self.recovery_mode = MONOTONIC, initial_leaf, False
        return "ok"

    # processor.rs L602-621 (no freeze check)
    def set_policy_recovery_rotation(self):
        self.policy, self.recovery_mode = RECOVERY, False
        return "ok"

    # processor.rs L629-651
    def set_policy_leaf_bitmap(self):
        if self.frozen:
            return "rejected: policy frozen"
        self.policy, self.recovery_mode = BITMAP, False
        return "ok"

    # processor.rs L659-679
    def enter_recovery_mode(self):
        if self.policy != RECOVERY:
            return "rejected: recovery policy required"
        self.recovery_mode = True
        return "ok"

    # processor.rs L690-705
    def _install_rotated_key(self, next_stateful, next_stateless, reset_stateless_usage):
        self.stateful_key, self.stateless_key = next_stateful, next_stateless
        self.key_version += 1
        if reset_stateless_usage:
            self.stateless_used = 0
        self.next_leaf, self.policy, self.frozen, self.recovery_mode = 1, MONOTONIC, False, False
        self.nonce += 1

    # processor.rs L732-768 with rotation.rs L134-157: only "max_signatures != 0" and the commitment
    # equation are checked for the next stateful key; the stateless half is kept
    def rotate_to_fresh_key(self, next_stateful):
        if not (self.policy == RECOVERY and self.recovery_mode):
            return "rejected: recovery mode not armed"
        self._install_rotated_key(next_stateful, self.stateless_key, False)
        return "ok"

    # processor.rs L776-817 with rotation.rs L165-192 and L202-209
    def rotate_full_key(self, next_stateful, next_stateless):
        if not (self.policy == RECOVERY and self.recovery_mode):
            return "rejected: recovery mode not armed"
        changed = next_stateless != self.stateless_key
        self._install_rotated_key(next_stateful, next_stateless, changed)
        return "ok"

    def show(self):
        return "stateful=%s stateless=%s key_version=%d policy=%s frozen=%s next_leaf=%d stateless_used=%d" % (
            self.stateful_key, self.stateless_key, self.key_version, self.policy, self.frozen, self.next_leaf,
            self.stateless_used)


def step(label, result, acct):
    print("%-58s -> %s" % (label, result))
    print("    state: " + acct.show())


def scenario_1():
    print("Scenario 1: full rotation that replaces only the stateless half")
    a = Account("S1", "T1")
    for leaf in (1, 2, 3):
        step("stateful action, key S1, leaf %d" % leaf, a.verify_stateful_action("S1", leaf), a)
    step("stateful action, key S1, leaf 1 again", a.verify_stateful_action("S1", 1), a)
    step("owner: set policy MonotonicIndex(1)", a.set_policy_monotonic(1), a)
    step("owner: set policy RecoveryRotation", a.set_policy_recovery_rotation(), a)
    step("owner: enter recovery mode", a.enter_recovery_mode(), a)
    step("RotateFullKey(next stateful = S1, next stateless = T2)", a.rotate_full_key("S1", "T2"), a)
    step("stateful action, key S1, leaf 1 (new message)", a.verify_stateful_action("S1", 1), a)
    step("stateful action, key S1, leaf 2 (new message)", a.verify_stateful_action("S1", 2), a)
    twice = sorted(k for k, n in a.accepted.items() if n > 1)
    print("    leaves the account accepted twice for one stateful key: %s" % twice)
    assert twice == [("S1", 1), ("S1", 2)]


def scenario_2():
    print("Scenario 2: rotation to the installed bundle, then a switch to the bitmap policy")
    a = Account("S1", "T1")
    for leaf in (1, 2):
        step("stateful action, key S1, leaf %d" % leaf, a.verify_stateful_action("S1", leaf), a)
    step("owner: set policy LeafBitmap", a.set_policy_leaf_bitmap(), a)
    step("owner: set policy RecoveryRotation", a.set_policy_recovery_rotation(), a)
    step("owner: enter recovery mode", a.enter_recovery_mode(), a)
    step("RotateToFreshKey(next stateful = S1)", a.rotate_to_fresh_key("S1"), a)
    step("owner: set policy LeafBitmap", a.set_policy_leaf_bitmap(), a)
    step("stateful action, key S1, leaf 2 (new message)", a.verify_stateful_action("S1", 2), a)
    twice = sorted(k for k, n in a.accepted.items() if n > 1)
    print("    leaves the account accepted twice for one stateful key: %s" % twice)
    assert twice == [("S1", 2)]


def scenario_3():
    print("Scenario 3 (control): the stateless count is carried forward when that half is unchanged")
    a = Account("S1", "T1")
    a.stateless_used = 7
    step("owner: set policy RecoveryRotation", a.set_policy_recovery_rotation(), a)
    step("owner: enter recovery mode", a.enter_recovery_mode(), a)
    step("RotateFullKey(next stateful = S2, next stateless = T1)", a.rotate_full_key("S2", "T1"), a)
    assert a.stateless_used == 7 and a.next_leaf == 1


if __name__ == "__main__":
    scenario_1(); print()
    scenario_2(); print()
    scenario_3()
```

Output:

```text
Scenario 1: full rotation that replaces only the stateless half
stateful action, key S1, leaf 1                            -> ACCEPTED (acceptance number 1 for leaf 1 of key S1)
    state: stateful=S1 stateless=T1 key_version=0 policy=MonotonicIndex frozen=True next_leaf=2 stateless_used=0
stateful action, key S1, leaf 2                            -> ACCEPTED (acceptance number 1 for leaf 2 of key S1)
    state: stateful=S1 stateless=T1 key_version=0 policy=MonotonicIndex frozen=True next_leaf=3 stateless_used=0
stateful action, key S1, leaf 3                            -> ACCEPTED (acceptance number 1 for leaf 3 of key S1)
    state: stateful=S1 stateless=T1 key_version=0 policy=MonotonicIndex frozen=True next_leaf=4 stateless_used=0
stateful action, key S1, leaf 1 again                      -> rejected: leaf 1 is not the next leaf 4
    state: stateful=S1 stateless=T1 key_version=0 policy=MonotonicIndex frozen=True next_leaf=4 stateless_used=0
owner: set policy MonotonicIndex(1)                        -> rejected: policy frozen
    state: stateful=S1 stateless=T1 key_version=0 policy=MonotonicIndex frozen=True next_leaf=4 stateless_used=0
owner: set policy RecoveryRotation                         -> ok
    state: stateful=S1 stateless=T1 key_version=0 policy=RecoveryRotation frozen=True next_leaf=4 stateless_used=0
owner: enter recovery mode                                 -> ok
    state: stateful=S1 stateless=T1 key_version=0 policy=RecoveryRotation frozen=True next_leaf=4 stateless_used=0
RotateFullKey(next stateful = S1, next stateless = T2)     -> ok
    state: stateful=S1 stateless=T2 key_version=1 policy=MonotonicIndex frozen=False next_leaf=1 stateless_used=0
stateful action, key S1, leaf 1 (new message)              -> ACCEPTED (acceptance number 2 for leaf 1 of key S1)
    state: stateful=S1 stateless=T2 key_version=1 policy=MonotonicIndex frozen=True next_leaf=2 stateless_used=0
stateful action, key S1, leaf 2 (new message)              -> ACCEPTED (acceptance number 2 for leaf 2 of key S1)
    state: stateful=S1 stateless=T2 key_version=1 policy=MonotonicIndex frozen=True next_leaf=3 stateless_used=0
    leaves the account accepted twice for one stateful key: [('S1', 1), ('S1', 2)]

Scenario 2: rotation to the installed bundle, then a switch to the bitmap policy
stateful action, key S1, leaf 1                            -> ACCEPTED (acceptance number 1 for leaf 1 of key S1)
    state: stateful=S1 stateless=T1 key_version=0 policy=MonotonicIndex frozen=True next_leaf=2 stateless_used=0
stateful action, key S1, leaf 2                            -> ACCEPTED (acceptance number 1 for leaf 2 of key S1)
    state: stateful=S1 stateless=T1 key_version=0 policy=MonotonicIndex frozen=True next_leaf=3 stateless_used=0
owner: set policy LeafBitmap                               -> rejected: policy frozen
    state: stateful=S1 stateless=T1 key_version=0 policy=MonotonicIndex frozen=True next_leaf=3 stateless_used=0
owner: set policy RecoveryRotation                         -> ok
    state: stateful=S1 stateless=T1 key_version=0 policy=RecoveryRotation frozen=True next_leaf=3 stateless_used=0
owner: enter recovery mode                                 -> ok
    state: stateful=S1 stateless=T1 key_version=0 policy=RecoveryRotation frozen=True next_leaf=3 stateless_used=0
RotateToFreshKey(next stateful = S1)                       -> ok
    state: stateful=S1 stateless=T1 key_version=1 policy=MonotonicIndex frozen=False next_leaf=1 stateless_used=0
owner: set policy LeafBitmap                               -> ok
    state: stateful=S1 stateless=T1 key_version=1 policy=LeafBitmap frozen=False next_leaf=1 stateless_used=0
stateful action, key S1, leaf 2 (new message)              -> ACCEPTED (acceptance number 2 for leaf 2 of key S1)
    state: stateful=S1 stateless=T1 key_version=1 policy=LeafBitmap frozen=True next_leaf=1 stateless_used=0
    leaves the account accepted twice for one stateful key: [('S1', 2)]

Scenario 3 (control): the stateless count is carried forward when that half is unchanged
owner: set policy RecoveryRotation                         -> ok
    state: stateful=S1 stateless=T1 key_version=0 policy=RecoveryRotation frozen=False next_leaf=1 stateless_used=7
owner: enter recovery mode                                 -> ok
    state: stateful=S1 stateless=T1 key_version=0 policy=RecoveryRotation frozen=False next_leaf=1 stateless_used=7
RotateFullKey(next stateful = S2, next stateless = T1)     -> ok
    state: stateful=S2 stateless=T1 key_version=1 policy=MonotonicIndex frozen=False next_leaf=1 stateless_used=7
```

## 10. The forgery-cost count and its output

My own code. It uses the chain count, chain length and target sum from the README table and nothing else from the repository.

```python
#!/usr/bin/env python3
"""Clean-room estimate. No upstream code is used or run.

hashsigs-rs stateful path: one WOTS-C key signs a digest read as L base-16 digits that must
sum to S (README "Parameters" table: 64 chains, target 480 at 256s; 32 chains, target 240 at
128s; src/shrincs/uxmss.rs L178-200 checks the sum, L190-194 walks chain i from digit d_i).
A signature reveals chain i at position d_i, and anyone can walk a chain upwards, so
positions >= d_i are known. With two signatures on one key (digit vectors a, b), positions
>= min(a_i, b_i) are known in every chain. A third digit vector e can be signed without the
secret seed iff e_i >= min(a_i, b_i) for all i and sum(e) = S.

For random a, b this script counts those e exactly and reports how many trial digests (one
hash each) a forger needs on average, assuming the digest is uniform.
"""
import random, math, statistics, sys

W = 16

def count_vectors(lo, S):
    """number of e with lo[i] <= e[i] <= W-1 and sum(e) == S (exact big ints, sliding window)"""
    ways = [0] * (S + 1)
    ways[0] = 1
    for l in lo:
        pref = [0] * (S + 2)
        for s in range(S + 1):
            pref[s + 1] = pref[s] + ways[s]
        new = [0] * (S + 1)
        for s in range(S + 1):
            hi = s - l          # largest index of ways used: s - l
            low = s - (W - 1)   # smallest index: s - 15
            if hi < 0:
                continue
            if low < 0:
                low = 0
            new[s] = pref[hi + 1] - pref[low]
        ways = new
    return ways[S]

def random_sum_vector(rng, L, S):
    while True:
        v = [rng.randrange(W) for _ in range(L)]
        if sum(v) == S:
            return v

def run(name, L, S, pairs, seed):
    rng = random.Random(seed)
    total = W ** L
    all_sum = count_vectors([0] * L, S)
    print("%s: %d chains, target sum %d" % (name, L, S))
    print("  digit vectors with the target sum: 2^%.2f of 2^%d; one in %.1f random digests" % (math.log2(all_sum), 4 * L, total / all_sum))
    a = random_sum_vector(rng, L, S)
    assert count_vectors(a, S) == 1      # one signature: only the signed vector is signable
    logs = []
    for _ in range(pairs):
        a = random_sum_vector(rng, L, S); b = random_sum_vector(rng, L, S)
        lo = [min(x, y) for x, y in zip(a, b)]
        logs.append(math.log2(total / count_vectors(lo, S)))
    logs.sort()
    q = lambda f: logs[int(f * (len(logs) - 1))]
    print("  two signatures on one key (%d random pairs, seed %d):" % (pairs, seed))
    print("  log2(trial digests per forgery): min %.1f  5%% %.1f  median %.1f  mean %.1f  95%% %.1f  max %.1f" % (logs[0], q(0.05), q(0.5), statistics.mean(logs), q(0.95), logs[-1]))

if __name__ == "__main__":
    run("128s profiles", 32, 240, 2000, 7916)
    run("256s profiles", 64, 480, 600, 7916)
```

Output:

```text
128s profiles: 32 chains, target sum 240
  digit vectors with the target sum: 2^121.96 of 2^128; one in 65.7 random digests
  two signatures on one key (2000 random pairs, seed 7916):
  log2(trial digests per forgery): min 25.8  5% 31.7  median 38.5  mean 38.8  95% 46.6  max 56.6
256s profiles: 64 chains, target sum 480
  digit vectors with the target sum: 2^249.47 of 2^256; one in 92.7 random digests
  two signatures on one key (600 random pairs, seed 7916):
  log2(trial digests per forgery): min 54.8  5% 62.7  median 72.7  mean 72.8  95% 83.1  max 94.5
```
