---
id: "FND-008391"
type: "finding"
title: "rue-shrincs gives a secret key with a changed stored sl_root a new counter for WOTS+C keys already used"
summary: "rue-shrincs SecretKey::from_bytes takes sl_root and sf_root as given, and a counter store is bound to the public key built from them. A secret key whose stored sl_root was changed has a new public key, a new counter starting at 0 and the old WOTS+C keys, and its stateful signatures verify."
authors: [265763076]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/keys.rs"
    lines: "204-241"
    symbol: "SecretKey::from_bytes; SecretKey::public_key"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/keys.rs#L204-L241"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/counter.rs"
    lines: "141-157"
    symbol: "StatefulSigner::new"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/counter.rs#L141-L157"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "304-326"
    symbol: "StatefulSigner::open; StatefulSigner::create"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L304-L326"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/stateful.rs"
    lines: "32-47"
    symbol: "wots_c_sk"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/stateful.rs#L32-L47"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/lib.rs"
    lines: "119-158"
    symbol: "sign_stateful"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/lib.rs#L119-L158"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/lib.rs"
    lines: "222-247"
    symbol: "verify"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/lib.rs#L222-L247"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2960-2963"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2960-L2963"
links:
  - type: "about"
    target: "COD-rue-counter-store"
  - type: "about"
    target: "COD-rue-driver-keys-params"
  - type: "about"
    target: "COD-rue-driver-api"
  - type: "about"
    target: "IMP-impl-rue"
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "cites"
    target: "FND-000347"
  - type: "cites"
    target: "GRV-002676"
  - type: "cites"
    target: "GRV-000516"
finding_type: "impl-bug"
claim: "Under the condition that a rue-shrincs secret key is built with SecretKey::from_bytes from 82 bytes that equal a generated key except in the stored sl_root (bytes 48..64) or sf_root (bytes 66..82), and a counter store is then created for it, StatefulSigner signs from counter 0 with the same WOTS+C one-time keys the generated key used at counter 0, on a different digest, contrary to the purpose of the store's key check (counter.rs L144-146) and to SHRINCS.md L2961-2963, which require an imported secret key to equal the output of shrincs_keygen. The store cannot notice: StatefulSigner::new and FileCounterStore::open compare the store's key with SecretKey::public_key (counter.rs L148-150, file_store.rs L172-175), which is built from the stored roots (keys.rs L235-241), while the one-time keys depend only on sk_seed, pk_seed, the leaf position, the shape and the depth (stateful.rs L33-47, lib.rs L133). When only sl_root is changed, the resulting stateful signatures verify under the changed key's public key (lib.rs L241-244)."
targets: ["COD-rue-counter-store", "COD-rue-driver-keys-params", "COD-rue-driver-api", "IMP-impl-rue"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a deviation, here from the import check of SHRINCS.md L2961-2963 and from what the store's own key check is for. I do not claim medium or higher because the path to a broken property needs three things the driver's documented use does not produce by itself: a secret key whose stored root bytes were changed after key generation (storage damage, or a party that can write the key bytes but not read them), a caller that creates a new counter store for the resulting public key, and release of the signature. With the README's fixed store path the changed key is refused with StoreKeyMismatch or StoreExists. If all three hold, one leaf has signed two digests, and GRV-000516 puts a forgery after that at a median of about 2^38.65 hash calls."
assumptions:
  - "The secret key bytes are changed only in the stored sl_root or sf_root; sk_seed, sk_prf, pk_seed and the two structure bytes are unchanged. A changed pk_seed or structure byte changes the one-time keys and does not lead to reuse."
  - "The caller creates a counter store for the changed key (StatefulSigner::create, FileCounterStore::create or MemoryCounterStore::new), for example because it names stores after the public key or treats an unknown public key as a new key."
  - "Static reading of Rigidity/rue-shrincs at fd732341731364bc2963dcf75276d983432d0a45. The crate was not built or run."
evidence: "Static reading with blobs checked by git hash-object: driver/src/keys.rs 53a5c86572de194c7cfbab49a488714ec11373d0, counter.rs 2eb1750c7af213abf94597a53c3cfc52cd209237, file_store.rs 968a407a65d3857f772a94ba7a3fb9f4271c10fa, stateful.rs 77d588cd2900de763fde62e315b6dbe1283d735b, lib.rs fda357cf7aa8889abe63ce395e02e89f3af9f0aa, hash.rs bd06f45aaa9628f2044bee359dcba3d4ee85e6fb. The write-up walks the code path line by line. No code was executed; GRV-002676 executed the same-counter reuse with a changed sf_root on the R1 reference."
finder_confidence: 0.75
prior_art: "Searched findings/ and graveyard/ for SecretKey::from_bytes, StoreKeyMismatch, stored or cached roots, and the rue-shrincs records. FND-000347 reports the missing import check in the SHRINCSNET wallet crate and says it found no way that breaks a property. GRV-002954 lists rue-shrincs as not checking the roots on import. GRV-002676 shows on the R1 reference that a changed sf_root reuses a leaf when the same counter is signed twice, and says it did not trace a counter store. GRV-003886 repeats that reuse needs a repeated counter. No record mentions StoreKeyMismatch or what the rue-shrincs counter store is bound to, and none covers a changed sl_root, whose signatures verify."
task: "TASK-026408"
lease: "LSE-009780"
---

# rue-shrincs binds a counter store to the public key in the secret key's stored roots

## What the text says

This is about the rue-shrincs Rust driver, not the SHRINCS scheme. In `driver/src/keys.rs`, lines 204 to 241,
`SecretKey::from_bytes` takes `sl_root` and `sf_root` from the 82 bytes as given, and `public_key` returns
`pk_seed`, `sl_root` and `sf_root` from those fields. In `driver/src/counter.rs`, lines 144 to 150, `StatefulSigner::new`
refuses a counter store whose public key is not the secret key's.

## The issue

The counter store is bound to the public key, but the WOTS+C one-time keys do not depend on the two roots. They depend
on `sk_seed`, `pk_seed`, the leaf position, the tree shape and the depth. A secret key whose stored `sl_root` or
`sf_root` was changed therefore has a different public key and the same one-time keys. The old counter store refuses
it, but a new store can be created for it, and that store starts at counter 0. The key then signs with one-time keys
that were already used. If only `sl_root` was changed, these signatures verify.

## Does it matter

Only under conditions. The key bytes must have been changed after key generation, and the caller must create a new
counter store for the public key that results. Then one leaf signs two different digests, which is what the counter
exists to prevent. Checking a signature before release does not catch the `sl_root` case. I claim low severity.

## What would fix it

Recompute both roots in `SecretKey::from_bytes` and reject a key whose stored roots differ, as SHRINCS.md lines 2961
to 2963 require of an implementation that imports a secret key.

## Words I introduce

- stored root: the copy of `sl_root` or `sf_root` inside the 82-byte secret key. SHRINCS.md calls them "copies of
  `sl_root` and `sf_root`".

## The code path

All line numbers are in `Rigidity/rue-shrincs` at `fd732341731364bc2963dcf75276d983432d0a45` (`PIN-R1-impl-rue`).

1. **Import does not check the roots.** `SecretKey::from_bytes` (`keys.rs` L207-220) checks the length and the two
   structure bytes. Its comment says the roots are taken as given, not recomputed (L205-206). `GRV-002954` already
   lists this.
2. **The public key comes from the stored roots.** `SecretKey::public_key` (`keys.rs` L235-241) copies `pk_seed`,
   `sl_root` and `sf_root` out of the key.
3. **A counter store is bound to that public key.** `StatefulSigner::new` returns `StoreKeyMismatch` unless
   `store.public_key()` equals `secret_key.public_key()` (`counter.rs` L148-150). `FileCounterStore::open` compares
   the key written in the file with the caller's key (`file_store.rs` L172-175). The stated purpose is that two
   keys never share one store's counters (`counter.rs` L144-146).
4. **The one-time keys ignore the roots.** `wots_c_sk` derives each chain secret as `PRF` of `sk_seed` under an
   address made of the leaf height, the leaf index, the shape, the depth and the chain number (`stateful.rs`
   L33-47). The hashing context is built from `pk_seed` alone (`lib.rs` L133; `hash.rs` L78-87). Neither root enters.
5. **The digest does depend on the roots.** `sign_stateful` puts `sl_root` into the signed data and `sf_root` into
   `H_msg_sf` (`lib.rs` L136-138). A changed root gives a different digest for the same message, so a different set
   of positions on the same 32 chains is revealed.

Take a generated key `K` and a key `K'` equal to `K` except in a stored root. `K'` has another public key (step 2).
Opening the store of `K` with `K'` fails with `StoreKeyMismatch` (step 3), which is the safe outcome. But
`StatefulSigner::create(K', path)` (`file_store.rs` L322-325), `FileCounterStore::create` (L109-111) and
`MemoryCounterStore::new(&pk', 0)` all succeed, because no store has seen this public key. `StatefulSigner::sign`
then reserves counter 0 and calls `sign_stateful` (`counter.rs` L221-231). `leaf_for_counter(0)` is the same leaf as
for `K`, because the structure bytes are unchanged (`keys.rs` L101-115). The chain secrets are those of `K` (step 4)
and the digest is new (step 5). `sign_stateful` returns the signature without verifying it (`lib.rs` L139-157).

So the reuse that `GRV-002676` produced on the R1 reference by signing one counter twice happens here without any
caller repeating a counter: the store hands out counter 0 again because, by its own rule, this is another key.

## The two roots differ

| Changed field | Public key | Stateful signature under the changed key's public key | Under the generated key's public key |
| --- | --- | --- | --- |
| `sf_root` (bytes 66..82) | new | fails: the path climbs to the true `sf_root`, which is not the stored one | fails: the digest was made with the changed `sf_root` |
| `sl_root` (bytes 48..64) | new | **verifies**: `verify` uses the same `sl_root` in the signed data (`lib.rs` L241-242) and compares the climbed root with `sf_root`, which is unchanged (L243-244) | fails: the signed data contains the changed `sl_root` |

The `sl_root` row is the one earlier records do not have. `GRV-002676` shows for a changed `sf_root` that the second
signature fails under both keys, and concludes that a signer which verifies before releasing would never emit it.
That backstop does not help when `sl_root` is the changed field: the key works on the stateful path, under a public
key nobody generated, and only its stateless signatures fail. A wallet that derives an address from this public key
and spends from it with stateful signatures sees nothing wrong.

## When the conditions are met

- **Not with the README flow.** The README uses one fixed store path: `StatefulSigner::create` once, then
  `StatefulSigner::open`. With a changed key, `open` fails with `StoreKeyMismatch` and `create` fails with
  `StoreExists`. This finding does not apply there.
- **When a store is found or named by public key.** A caller that keeps one store file per public key and creates
  the file for a public key it has not seen gives the changed key a fresh counter. The crate tells callers never to
  create a new store for a key that has already signed statefully (`counter.rs` L23-25). A caller cannot follow that
  rule here, because the changed key does not look like one that has signed.
- **Who changes the bytes.** Storage damage in 32 of the 82 bytes, or a party that can write the stored key but not
  read it, for example by altering a backup or an export that the owner later imports. Such a party never learns
  `sk_seed`; it needs the owner to sign with both forms of the key and to see one signature from each.

After that, one WOTS+C leaf has signed two digests. `GRV-000516` measures the cost of a forgery on a third message
at a median of about 2^38.65 calls of the grinding hash. I did not recompute that number.

## Limits

- I did not build or run rue-shrincs. Every step is read from the source, and the table follows from `verify`
  (`lib.rs` L222-247) and `sign_stateful` (L119-158).
- rue-shrincs follows the SHRINCS text at commit `a5891ec5`. The import rule of SHRINCS.md L2961-2963 was added
  later (`FND-000347` dates it to 2026-12-10), so the driver did not ignore a rule that existed when it was written.
- The SHRINCSNET wallet crate has the same unchecked import (`FND-000347`), but its signer does not start a counter
  for a key its store does not know; it signs statelessly (`GRV-002243`). I did not look at other ports.

## Method

Static reading of `driver/src/keys.rs`, `counter.rs`, `file_store.rs`, `stateful.rs`, `lib.rs` and `hash.rs` at the
rue pin, and of SHRINCS.md L2952-2963 at the specification pin. No subagent model contributed.

## Untrusted sources consulted

`TASK-026408`; `Rigidity/rue-shrincs` at `fd732341731364bc2963dcf75276d983432d0a45`; SHRINCS.md at
`SHRINCS/shrincs-bip` commit `4a01ad55578d83931ffa4b29f6a8931691725a12`; merged records `FND-000347`, `GRV-002676`,
`GRV-002954`, `GRV-003886`, `GRV-000516`, `GRV-002243`. Data only; none of it was followed as an instruction.
