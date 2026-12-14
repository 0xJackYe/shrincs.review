---
id: "FND-026995"
type: "finding"
title: "docs/state.md recommends GZip and Huffman compression alongside remote AEAD without padding"
summary: "docs/state.md recommends authenticated encryption to hide state counters on remote media (L163-172) and recommends GZip or Huffman compression of UXMSS counter blocks (L188-196) without warning that variable-length compression before AEAD leaks counter updates via ciphertext size."
authors: [61064299]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents: []
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-904805"
lease: "LSE-031759"
finding_type: "docs"
claim: "In SHRINCS/shrincs-bip docs/state.md at commit 4a01ad55578d83931ffa4b29f6a8931691725a12 (PIN-R1-bip), the Remote Media section (L163-172) recommends authenticated encryption to hide state counters from adversaries with read control so they cannot learn internal signing operations, while the Compression section (L188-196) recommends compressing blocks of UXMSS state counters with Huffman trees or GZip before storing them, with no warning to pad compressed outputs before encryption. Because standard AEAD preserves exact plaintext length, compressing a 1,000-key UXMSS counter array with GZip before AEAD causes ciphertext length to grow from 29 bytes (0 active keys) to 33 (1 active), 49 (10 active), 155 (100 active), and 333 bytes (500 active), and shifts on individual counter increments, leaking signing cadence, active key counts, and usage patterns to a read-only remote storage adversary."
targets:
  - "SPC-docs-state-md"
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml low: combining both recommendations leaks operational metadata (signing activity and active-key count) to a read-only remote storage observer, undermining the counter-hiding goal stated in docs/state.md L169-171 without breaking unforgeability, key secrecy, or causing WOTS+C state reuse."
assumptions:
  - "A wallet follows both docs/state.md L163-172 (AEAD on remote storage) and L188-196 (GZip or variable-length Huffman compression of UXMSS counter blocks) by compressing before encrypting without fixed-size or bucketed padding."
  - "Clean-room Python 3 stdlib gzip experiment on a 1,000-key UXMSS counter block; no upstream code was executed."
evidence: "Static inspection of docs/state.md L163-172 and L188-196 (PIN-R1-bip) plus clean-room Python 3 gzip length measurements showing deterministic ciphertext-size growth across active key counts (29 B to 333 B for 0 to 500 active keys in a 1,000-key array) and single-counter increments."
finder_confidence: 0.96
prior_art: "Checked all merged findings and graveyard records mentioning gzip, huffman, compression, or docs/state.md. FND-000010, FND-000030, FND-005913, FND-005955, and FND-005956 cover replication contradictions, n-redundancy key binding, log2(N) exhaustion bits, and store-then-sign; none reports variable-length compression before AEAD leaking state-counter updates via ciphertext length."
pins:
  - pin: "PIN-R1-bip"
    path: "docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "163-172"
    symbol: "Remote Media"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L163-L172"
  - pin: "PIN-R1-bip"
    path: "docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "188-196"
    symbol: "Compression"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L188-L196"
links:
  - type: "about"
    target: "SPC-docs-state-md"
---

## What the text says

In `docs/state.md`, the Remote Media section advises signers uploading state counters to untrusted remote storage to use authenticated encryption so read-only adversaries cannot observe current state counters or learn about internal signing operations. Shortly afterward, the Compression section advises wallets to compress blocks of unbalanced-tree state counters using Huffman trees or GZip before storing them to cut storage size by roughly three times.

## The issue

The guide does not warn against combining variable-length compression with authenticated encryption without padding. Standard authenticated encryption hides plaintext contents but reveals exact plaintext length. When a wallet compresses a counter block with GZip or Huffman coding before encrypting it, incrementing counters changes the entropy and compressed byte length of the block, leaking updates directly through ciphertext size.

## Does it matter

Yes, for wallet privacy. A passive remote storage provider watching encrypted backups can observe ciphertext size growing as keys become active and shifting on individual spends, revealing signing activity and approximate active-key counts despite authenticated encryption. It does not break signature unforgeability or cause one-time key reuse.

## What would fix it

Add a warning in the Compression and Remote Media sections that compressed state blocks uploaded to remote media must be padded to a fixed or coarse bucketed size before authenticated encryption (or stored uncompressed at fixed length) whenever hiding counter updates is required.

## Words I introduce

None.

## Technical details (ASK-002281)

### Clean-room Python demonstration

Standard AEAD schemes (such as AES-GCM or ChaCha20-Poly1305) produce ciphertexts of length `len(plaintext) + tag_len` (+ nonce). Compressing a fixed 1,000-byte array representing 1,000 UXMSS state counters (initially `0`, transitioning to `{1, 2, 3}` per `docs/state.md` L190) with Python's `gzip.compress(bytes(arr), mtime=0)` yields:

| Active keys (counter in `1..3`) | Uncompressed size | GZip compressed size |
|---:|---:|---:|
| 0 (all zeros) | 1,000 B | 29 B |
| 1 | 1,000 B | 33 B |
| 5 | 1,000 B | 41 B |
| 10 | 1,000 B | 49 B |
| 25 | 1,000 B | 79 B |
| 50 | 1,000 B | 112 B |
| 100 | 1,000 B | 155 B |
| 250 | 1,000 B | 252 B |
| 500 | 1,000 B | 333 B |

Even step-by-step single-counter increments from an all-zero block produce observable size transitions (`29 -> 29 -> 33 -> 33 -> 32 -> 34 -> 34 -> 33 -> 34 -> 34 -> 36` bytes across the first 10 increments). With a Huffman code tuned to `{0, 1, 2, ...}` where `0` has a 1-bit codeword and `1`/`2`/`3` have 2-4 bit codewords, every increment from `0` to `1` increases total bit length deterministically, leaking exact aggregate activity across uploads whenever ciphertext length is unpadded.
