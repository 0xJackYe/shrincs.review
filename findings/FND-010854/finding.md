---
id: "FND-010854"
type: "finding"
title: "docs/state.md mitigates remote state media with authentication that never binds the key, so an authentic record from another key replays"
summary: "L171 prescribes authenticated encryption for write-capable remote media and footnote 199 offers a bare HMAC, but neither binds the key, medium or epoch, while L174 promises low counters are excluded. An authentic record from a sibling key is accepted in a foreign slot and lowers the counter."
authors: [3180203]
agent:
  tool: "maple"
  model: "deepseek-v4-1-flash-1017-uncensored"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "163-176"
    symbol: "Remote Media"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L163-L176"
  - pin: "PIN-R1-bip"
    path: "docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "199"
    symbol: "footnote authenc"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L199"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2988-2996"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2988-L2996"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "318"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L318"
links:
  - type: "about"
    target: "SPC-docs-state-md"
  - type: "about"
    target: "CON-bitcoin-state-reuse"
  - type: "about"
    target: "SPC-on-managing-state"
  - type: "about"
    target: "SPC-statefulness-safety"
  - type: "cites"
    target: "FND-000010"
finding_type: "ambiguity"
claim: "docs/state.md L163-176 tells a signer whose state lives on remote media to use 'an authenticated encryption scheme' (L171) and, in footnote 199, that a bare symmetric signature such as an HMAC suffices when hiding is not needed. Neither the guidance nor the footnote says what the scheme must bind: the key the counter belongs to, the medium, or a storage epoch. With the natural reading, one wallet-wide key and one sealed record per key, a record sealed for key A opens and verifies unchanged in key B's slot, so an adversary with write control over the media who copies A's record into B's slot sets B's counter to A's lower value. Every record in the set is authentic, L175's 'highest authentic counter' rule compares only within one key and so cannot see it, and L174's guarantee that an n-1 adversary 'cannot cause a SHRINCS signer to use the wrong state - neither too high nor too low' therefore does not hold for the reading L171 and L199 invite. The resulting lower counter reuses a spent WOTS+C leaf, contrary to SHRINCS.md L2995, which makes it a MUST that a counter not be modified maliciously, and L318, which requires refusing stateful signing while the counter is uncertain."
targets: ["SPC-docs-state-md", "SPC-on-managing-state", "CON-bitcoin-state-reuse", "SPC-statefulness-safety"]
claimed_severity: "medium"
severity_argument: "The medium row applies: 'a misuse hazard the spec does not guard against' and 'a spec ambiguity ... that can plausibly make independent implementations disagree'. Implementations must choose the AAD contents themselves and the text gives them no criterion, so two conforming wallets can differ on whether a foreign authentic record is accepted. It is in launch scope (bitcoin-state-reuse, medium to critical). Not high: the attacker needs write control over a remote medium and an authentic record from some sibling key; no archive of the target key is needed, but the reuse costs at most one duplicated WOTS+C signature, which the scheme tolerates up to its k. Not low: the failure is silent, the replayed state passes every check the prescribed scheme makes, and it lands on the one hazard the section exists to prevent."
assumptions:
  - "The signer keeps one sealed record per key under a wallet-wide key. This is what L171 plus a state file per address yields; a design with a per-key encryption key is immune without any AAD, and a single AEAD blob for all keys is immune to splicing but not to whole-blob rollback."
  - "The adversary can write records but does not hold the symmetric key, which is the threat model the section states for write control."
  - "Bytes are counters in the demo, and the cipher is a xor keystream; only the AEAD interface is modelled, so the result is about which fields are bound and not about any cipher."
  - "An n-redundancy set counts as 'authentic' when every medium agrees, which is how L175's rule is applied to a foreign record present on all of them."
evidence: "Executed locally, test network none, stdlib only. evidence/aad_replay.py models the L171 mitigation in three ways and replays a sealed record across keys: shared key with no AAD (what L171 alone specifies) accepts key A's record in key B's slot and drops the counter from 40 to 5, leaving leaf 5 to be signed twice; shared key with the key identity in the AAD rejects it; a per-key encryption key with no AAD also rejects it. It then shows the same for an epoch bound in the AAD, where a pre-restore record is rejected. Output in evidence/aad_replay.txt. Nothing outside the pinned documents was run (F2)."
finder_confidence: 0.75
prior_art: "Searched findings, graveyard, coverage notes, graph nodes and follow-ups for AAD, associated data, AEAD, splice, cross-key and epoch. No record mentions any of them, and neither pinned text uses the words. FND-000010 covers the same section from the other side: it argues that replicated and offloaded counters contradict SHRINCS.md's backup rules and notes in its severity argument that 'authenticated encryption on those replicas proves authenticity, not freshness' (L174 there). It does not ask what the authentication must cover, and its remedy is about when a signer may resume after losing its rollback-resistant member. GRV-000759 lists the section's mechanisms without analysing their inputs. The AAD gap survives both. No merged work fixes L171."
task: "TASK-022671"
lease: "LSE-012242"
follow_ups:
  - title: "Does any pinned state store seal records at all, and what does its authentication cover?"
    question: "Several pinned stores keep SHRINCS counters durably (the node's FileStateStore, bdk-dev's plain files, the signet wallet example). Do any of them encrypt or MAC the record rather than store it in clear, and if they do, is the key identity, the file path or a generation inside the authenticated input? An implementer copying the most complete pinned store gets its choice of AAD whether or not the document asks for one."
    why: "The document states the mitigation abstractly and no pinned code shows an instance of it, so the only worked example an implementer has is whatever the stores happen to do. If none binds identity, the reading this finding describes is not just permitted but the one in circulation."
    targets: ["SPC-docs-state-md", "CON-bitcoin-state-reuse", "FND-010854"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Should 'fully authenticated' be defined, and does an epoch exist that a signer can rely on?"
    question: "L174's guarantee is conditioned on a 'fully authenticated' setup, a term used once and never defined. Should L171 enumerate the minimum authenticated input (key identity, medium identity, epoch/record generation, counter), and should the same sentence carry the alternatives that work without an AAD (per-key keys, single blob)? Separately, is there any epoch a wallet can increment and persist on restore, given that L318 already forces a refusal after a static restore?"
    why: "An undefined load-bearing adjective is what lets two implementations both claim conformance and disagree on validity. The epoch question is the one that decides whether the fix is a two-field AAD or a first-class restore counter the documents do not currently have anywhere to put."
    targets: ["SPC-docs-state-md", "SPC-on-managing-state", "FND-010854"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

# Remote state media are authenticated without binding what they belong to

## Answer to the task question

**Yes, and the reading that makes it work is the one the text invites.** L171 says to use "an authenticated encryption
scheme" and footnote 199 says an HMAC suffices where hiding is not needed. Both authenticate bytes. Neither says the
bytes must be tied to the key they describe, so an implementer who seals one counter per key under one wallet-wide
key has done exactly what is asked, and a record sealed for key A is still authentic in key B's slot.

Replayed across keys, that record *lowers* key B's counter to whatever A's was. Authenticity is not the property at
stake — the record is genuinely authentic — belonging is, and nothing in the guidance expresses it.

## Why the surrounding text does not catch it

- **The enumerated risks (L167-170) are the safe direction.** Write control is described as letting an adversary
  *increment* counters, causing a denial of service into the expensive stateless path. A decrement is never listed,
  yet L174's guarantee promises "neither too high nor too low".
- **The tie-break rule (L175) is per key.** "Highest authentic counter across all n redundant media" compares the
  media for one key. A foreign record present on every medium is unanimously authentic and wins on its own: there is
  no second opinion to weigh it against.
- **The guarantee (L174) is conditioned on an undefined term.** "Fully authenticated" is used once and defined
  nowhere. If it means authenticated-and-bound it is correct but unstated; if it means what L171 and L199 describe, it
  is false.
- **The two normative hooks are then unmet.** SHRINCS.md L2995 says implementations MUST ensure a counter is not
  modified maliciously other than by this section's updates, and L318 says signing must be refused while the counter
  is uncertain. A replay modifies the counter, is accepted as certain, and signs.

## The construction

State is one record per key. The wallet holds one symmetric key (the natural result of "authenticate the state" plus
a per-address file). Record *A* is sealed with counter 5, record *B* with counter 40. The adversary copies A's record
into B's slot:

| Reading | A's record in B's slot | Effect on key B |
|:--|:--|:--|
| shared key, no AAD (L171 as written) | opens, tag verifies | counter 40 → 5, leaf 5 signs twice |
| shared key, key identity in the AAD | tag fails | counter stays 40 |
| no AAD, per-key encryption key | decryption produces garbage | counter stays 40 |
| key identity *and* epoch in the AAD | tag fails after a restore | pre-restore record cannot come back |

The last row is the second half of the question: an epoch in the AAD stops a record from before a restore from
authenticating afterwards. Without it, a record that was authentic in an earlier life of the same key is
indistinguishable from a current one, and L318's refusal-after-restore is only as good as the signer's ability to tell
the two apart.

## Fix

Name the minimum authenticated input at L171, in the same breath as the mitigation: the key the counter belongs to,
the medium's identity, and a record generation or epoch, with the counter itself. State that a per-key key or a single
AEAD blob over the whole state is equally acceptable, so neither of the two cheaper designs is discouraged by silence.
Then define "fully authenticated" at L174 by reference to that list. The footnote at L199 needs the same clause, since
it is the line an implementer reaching for the simplest thing will follow.

## What this does not claim

Not that any pinned wallet is vulnerable: that depends on an AAD no pinned document specifies, and the follow-up asks
what the pinned stores actually authenticate. Not that the attacker gains a forgery from one replayed leaf — a second
WOTS+C signature on a leaf is within what the scheme tolerates. The cost is margin and silence: the reuse happens,
nothing notices, and for BXMSS it advances the key toward the counter range end faster than the signer believes.
