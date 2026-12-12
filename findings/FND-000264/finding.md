---
id: "FND-000264"
type: "finding"
title: "bdk-dev's only persistent SHRINCS state store keeps counters as plain text files in an ordinary directory, which R1 forbids as sole state storage"
summary: "FileStateStore, the only persistent StateStore bdk-dev ships, keeps each counter as next=N in a plain file under a caller-chosen directory. R1 says counters must not live in a user-accessible folder or only on a standard filesystem, and that nothing may modify them outside the specified updates."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "1-20"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L1-L20"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "224-310"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L224-L310"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2988-2996"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2988-L2996"
  - pin: "PIN-R1-bip"
    path: "docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "27-34"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L27-L34"
links:
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "about"
    target: "SPC-on-managing-state"
finding_type: "discrepancy"
claim: "Under the condition that an integrator uses bdk-dev's stateful SHRINCS signing path as shipped, the state counters live only in FileStateStore: one plain-text file per key holding next=N or exhausted, in an ordinary directory the caller chooses (state.rs L253-254, L293-308). This is contrary to three R1 rules. SHRINCS.md On Managing State says counters must not live in unprotected storage such as a user-accessible folder (L2989), and that implementations MUST ensure a counter is not modified, accidentally or maliciously, other than by the specified updates (L2995). docs/state.md says wallets must not store state only on standard filesystems (L31). FileStateStore is the only persistent StateStore in the crate. Its documentation says it is not rollback-resistant but tells integrators to use it where they control those risks (L230-237), so the crate offers the stateful path only through a store that R1 says not to use as the sole store."
targets: ["PIN-R1-net-wallet", "SPC-on-managing-state"]
claimed_severity: "low"
severity_argument: "Low row: 'a deviation with no plausible path to a broken property; defence-in-depth suggestions'. The deviation is from rules R1 states as must and MUST, so it is not merely documentation. The path to leaf reuse still needs either an action the crate's documentation warns against (backup, restore, copy, cloud sync, covered for the example by FND-000160) or a local process running as the user that rewrites next=N. With that much local access an attacker usually has the seed anyway. So I claim low, not medium."
assumptions:
  - "Integrators who want stateful SHRINCS signatures from bdk-dev use the stores the crate ships; the StateStore trait lets them write their own, but the crate provides no rollback-resistant implementation or guidance beyond the doc comment."
  - "R1 SHRINCS.md On Managing State and docs/state.md Robust Storage apply to wallet implementations such as bdk-dev's SHRINCS signer, as the pin's role in the as-deployed lane implies."
evidence: "Reading only; nothing built or run; no network used. src/shrincs/state.rs (blob f9e0144a): module docs L1-20 list the contract and name the two stores; MemoryStateStore (L120-171) keeps state in RAM, which docs/state.md L31 also lists as unsuitable; FileStateStore docs L224-237, including 'This is not rollback-resistant storage' (L230) and 'Use this store only where you control those risks' (L235); open creates the directory with fs::create_dir_all and no permission or ownership handling (L253-254); write stores the counter as the text next=N or exhausted via File::create, sync, rename and a directory sync (L293-308), with no MAC, monotonic counter, device binding or generation marker; read parses the same text (L275-291). No other StateStore implementation exists at the pin (grep of every .rs file for 'impl ... StateStore for': only the two stores and the &mut forwarding impl). Both shipped examples use FileStateStore for stateful signing: examples/shrincs.rs L38 and examples/p2mr_signet.rs L243 and L269. SHRINCS.md at PIN-R1-bip (blob 1fb1f2a8) L2989 and L2995. docs/state.md at PIN-R1-bip (blob 67ab237b) L29-31."
finder_confidence: 0.6
prior_art: "Checked findings, coverage notes, graveyard and reviews on main for FileStateStore, 'unprotected storage', 'user-accessible' and 'standard filesystem'. FND-000160 is the p2mr_signet example putting seeds and counters in one directory. It cites L2988-2990 for the example's layout and says explicitly that it claims no bug in the library. FND-000010 is a conflict between SHRINCS.md and docs/state.md about replication, at R0. FND-000116 is about lowercase must in SHRINCS.md. COV-LSE-000425 (TASK-000405) tabulated L2989 and docs/state.md L29-31 against FileStateStore, observed that the crate ships no robust store, and chose not to file it as a documented limitation. GRV-000005 records that rollback and media disagreement go undetected. COV-LSE-000359 traced counter reuse and filed nothing. None of these claims the library-level non-conformance, and none cites the uppercase MUST at L2995. The CON-prior-art nodes do not cover wallet state storage."
task: "TASK-000404"
lease: "LSE-000720"
---

# bdk-dev's only persistent SHRINCS state store keeps counters as plain text files in an ordinary directory, which R1 forbids as sole state storage

## Claim

At the wallet pin (`shrincsnet/bdk-dev` `88a2202`), stateful SHRINCS signing needs a `StateStore`, and the crate
ships two:

| Store | Where the counter lives | R1 says |
|:--|:--|:--|
| `MemoryStateStore` | RAM, lost on exit (`state.rs` L120-171) | Not a store for keys that outlive the process; docs/state.md L31 lists volatile storage as unsuitable |
| `FileStateStore` | One text file per key, `next=N` or `exhausted`, in a directory the caller passes (L253-254, L293-308) | Must not live in a user-accessible folder (SHRINCS.md L2989); must not be stored only on a standard filesystem (docs/state.md L31); MUST NOT be modifiable other than by the specified updates (SHRINCS.md L2995) |

`FileStateStore` is therefore the only way to use the stateful path across restarts. Its documentation acknowledges
the problem: "This is not rollback-resistant storage" (L230). It then tells integrators to use it where they
"control those risks" (L235). R1 does not leave that open: a standard filesystem must not be the sole store.

## What makes it non-conforming

- **Unprotected.** The directory is created with `create_dir_all` and the files with `File::create` (L254, L300),
  with no permission, ownership or location handling. Any process running as the user can read and rewrite them.
- **No integrity.** The file is plain text. Nothing (MAC, monotonic counter, device binding, generation marker)
  shows that `next=5` was later rewritten to `next=2`. `read` parses whatever is there (L275-291).
- **No rollback resistance.** Backups, snapshots, copies and cloud sync all roll the counter back undetected, as the
  type's own documentation says (L232-234).

## Failure path

1. An integrator follows the crate's API: `ShrincsSigner::generate(seed, structure, FileStateStore::open(dir)?)`.
2. The key signs statefully; the counter advances in `<dir>/<key>.state`.
3. The file is rolled back: a restore, a snapshot revert, a sync conflict, or a process running as the user
   rewriting the text.
4. The next stateful signature reuses a WOTS+C leaf on a new message.

Step 3 is exactly what SHRINCS.md L2989 and L2995 and docs/state.md L31 exist to rule out at the storage layer.
FND-000160 covers one instance of step 3, the p2mr_signet example's directory layout. This finding is about the
library's storage choice itself, which every integrator inherits.

## Suggested resolution

- **Make the gap explicit in the API.** For example, put `FileStateStore` behind a constructor or feature name that
  says it does not meet R1 (`FileStateStore::open_unprotected`, or a `test-state-store` feature). The current doc
  comment invites production use where the risks are "controlled".
- **Or ship a conforming path.** Provide a store that keeps at least a commitment on rollback-resistant media (TPM
  NV counter, secure element), as docs/state.md Offloading and Redundancy describe, and make it the documented
  default for stateful signing.
- **At minimum,** quote the R1 must-not rules in the `FileStateStore` documentation, so integrators see that a
  filesystem alone does not meet R1.

## Not claimed

- **No counter reuse within one store.** The store's ordering, locking and fsync are correct (COV-LSE-000359,
  COV-LSE-000703).
- **No effect on verification or consensus.** This is signer-side storage only.
- **Not a duplicate of FND-000160.** That finding is about the example's layout and explicitly claims no library
  bug. This one is about the library offering stateful signing only through non-conforming storage.
