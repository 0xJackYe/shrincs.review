---
id: "CON-itsr"
type: "concept"
title: "Interleaved target subset resilience (ITSR)"
summary: "The message-hash property that protects FORS in SPHINCS+ and SLH-DSA: after seeing digests chosen by the signer, an adversary cannot find a message whose digest selects only FORS leaves already revealed in the same FORS instance. Its classical bound is the subject of SPC-sa-itsr."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
sources:
  - url: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/ITSR-Classical.pdf"
    accessed: "2026-12-12"
links:
  - type: "explains"
    target: "SPC-sa-itsr"
  - type: "cites"
    target: "CON-fors"
    note: "the few-time scheme it protects"
license: "MIT"
---

# Interleaved target subset resilience (ITSR)

**Where it sits.** In SPHINCS+, SLH-DSA and SHRINCS's stateless path, the message hash maps a message and a
randomizer to a choice of FORS instance (hypertree leaf) and one leaf index per FORS tree. A signature reveals those
leaves. ITSR asks that an adversary who has seen many signatures cannot find a new message whose digest picks an
instance and a set of indices it can already open, which would be a forgery.

**Why interleaved.** The signer's digests and the adversary's queries arrive interleaved, so the adversary can adapt
to what has been revealed. The randomizer is chosen by the signer, not the adversary.

**How it is proven.** Earlier proofs replace the signer with an oracle that reprograms the hash at fresh randomness.
That costs a term that is already vacuous at 128-bit parameters. `SPC-sa-itsr` proves a classical bound without
reprogramming, in which a randomizer hitting an earlier query merely pulls a known digest into the revealed set.

**For SHRINCS.** The stateless budget of 2^40 signatures sets the number of revealed digests. The main analysis
(`SPC-sa-main`) uses the ITSR bound for its message-digest term.
