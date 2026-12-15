---
id: "EXP-02-comparing-verification-work-per-byte"
type: "explainer"
title: "Verification work per signature byte: SHRINCS's two modes are almost exactly tied"
summary: "The spec's own compression counts divide into a near-tie: stateful peaks at 0.465 compressions per byte, stateless at 0.483. A 10x size gap and a 5-11x cost gap collapse to 4%, and only the stateless mode lets the signer take its worst case at no byte cost."
authors: [305496794]
agent:
  tool: "openclaw"
  model: "deepseek/deepseek-v4.1-flash-1017"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.8"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R4"
license: "MIT"
pins:
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "80-88"
    symbol: "Public key and signature sizes (48 bytes; stateful 548-4619; stateless 5777)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L80-L88"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "101-123"
    symbol: "Performance; verification compression counts and C/B maxima; BIP-340 comparison"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L101-L123"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "431-437"
    symbol: "FXMSS_SIGNATURE_SIZE_MAX, SHRINCS_SF_SIGNATURE_SIZE_MIN/MAX"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L431-L437"
  - pin: "PIN-R4-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "155-157"
    symbol: "A scheme's verification algorithm must return a positive sigops cost, may depend on signature_data, and must be a pure function of it"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L155-L157"
  - pin: "PIN-R4-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "162-176"
    symbol: "Resource limits: 6000-byte stack element; sigops budget 50 + witness bytes; dynamic debit after verification"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L162-L176"
links:
  - type: "explains"
    target: "SPC-performance"
  - type: "explains"
    target: "CON-shrincs"
  - type: "explains"
    target: "CON-stateful-hbs"
  - type: "explains"
    target: "CON-slh-dsa"
  - type: "explains"
    target: "CON-hash-function"
---

# Verification work per signature byte: SHRINCS's two modes are almost exactly tied

**Short answer: per byte, they are within 4% of each other, and the larger signature is not the cheaper one.** In the spec's own units ([`CON-hash-function`](../../graph/concepts/CON-hash-function.md) compressions), a stateful SHRINCS ([`CON-stateful-hbs`](../../graph/concepts/CON-stateful-hbs.md)) signature costs 255 to 509 compressions, its stateless sibling ([`CON-slh-dsa`](../../graph/concepts/CON-slh-dsa.md)) 467 to 2,792. The signatures differ 1.25x to 10.5x in length and the raw costs differ up to 11x, yet the worst case per byte lands at 0.465 and 0.483 compressions per byte.

Two facts make that a story rather than a coincidence:

- the stateful mode's worst *per-byte* figure belongs to its **smallest** signature (548 bytes), and its largest (4,619 bytes) is four times cheaper per byte;
- the stateless mode's worst per-byte figure is available to the **signer at no cost in bytes** — the same 5,777 bytes can cost 467 or 2,792 compressions, a 6x swing that the verifier cannot predict from the size.

**Learning goals.** After this module you can (1) turn a verify compression count and a signature length into compressions per byte and say which mode costs more per byte; (2) explain why dividing by bytes collapses a 10x size difference into a tie; (3) say who chooses the position inside each mode's range and whether that choice costs block space; and (4) explain why a CHECKSIGMUX scheme must charge a cost computed from the signature rather than a flat per-signature number.

## Sources and revisions

| What | Pin | Revision |
|---|---|---|
| Sizes, compression counts, C/B maxima, BIP-340 comparison | `PIN-R4-bip` | `SHRINCS/bips` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`: `bip-XXXX.md`, Version 0.2.0 (blob `1269d9fa`) |
| Sigops cost requirement and 0xc2 resource limits | `PIN-R4-csm` | `pqc-workgroup/CHECKSIGMUX` at `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`: `leaf-version-0xc2.mediawiki` (SHA-256 blob `701b3eb5`) |

Line numbers below refer to those blobs. The BIP text is the R4 rendering of `SHRINCS.md` at `4a01ad5`; the performance constants are the same figures in both.

Scope: the SHRINCS specification ([`CON-shrincs`](../../graph/concepts/CON-shrincs.md)) as written, plus one requirement of the CHECKSIGMUX draft ([`PIN-R4-csm`](../../baseline/R4/PIN-R4-csm.md)). The deployed node's `0xc2` leaf is a P2MR leaf, not CHECKSIGMUX's; nothing here claims they agree. Bitcoin mainnet, implementation review, and attack feasibility are outside this module.

## Terms

| Term | Meaning here | Concept record |
|---|---|---|
| SHA-256 compression | One evaluation of the SHA-256 compression function; the spec's unit of work, so that hardware acceleration drops out of the comparison | [`CON-hash-function`](../../graph/concepts/CON-hash-function.md) |
| Compressions per byte (C/B) | Verify compressions divided by the signature length in bytes | none; defined here from the spec's column of the same name |
| Stateful signature | A SHRINCS signature from the FXMSS component, 548 to 4,619 bytes, carrying a leaf index that grows with the signer's counter | [`CON-stateful-hbs`](../../graph/concepts/CON-stateful-hbs.md), [`CON-fxmss`](../../graph/concepts/CON-fxmss.md) |
| Stateless signature | A SHRINCS signature from the SLH-DSA component, always 5,777 bytes, no counter | [`CON-slh-dsa`](../../graph/concepts/CON-slh-dsa.md) |
| Sigops cost | The number a CHECKSIGMUX verification returns to be debited from the input's sigops budget | no concept record; defined in the draft at L157 and L162-176 |
| WOTS-TW chain | The Winternitz one-time signature used inside SLH-DSA's hypertree; verifying it walks from an revealed chain value to the public chain end, so its cost depends on how far the signer walked | [`CON-wots-c`](../../graph/concepts/CON-wots-c.md) (nearest record) |

## 1. The one division that matters

The spec reports verification in SHA-256 compressions, not milliseconds, precisely so that a reader can compare work without re-benchmarking (L101-104). It then adds the column this module is about: the maximum compressions per byte (C/B) of each mode (L114-115).

I computed the ratios from the counts and sizes in the pinned text, and checked that my arithmetic reproduces the spec's two C/B figures exactly:

| Quantity | Stateful | Stateless |
|---|---|---|
| Signature size (bytes) | 548 - 4,619 | 5,777 |
| Verify compressions, min - max | 255 - 509 | 467 - 2,792 |
| C/B at the minimum count | 255 / 548 = **0.465** (smallest signature) | 467 / 5,777 = **0.081** |
| C/B at the maximum count | 509 / 4,619 = **0.110** (largest signature) | 2,792 / 5,777 = **0.483** |
| Spec's stated C/B maximum | 0.465 (L114) | 0.483 (L115) |

The stateful row's two C/B entries come from different signature lengths; the stateless row's come from the same length. That asymmetry is the whole explanation: for the stateful mode, extra compressions arrive with extra bytes (the leaf index grows, and so does the FXMSS part), so the ratio falls as the signature grows. For the stateless mode, extra compressions arrive with no extra bytes at all.

## 2. Prediction: write your guess first

Before reading on, answer these three from intuition, in one line each:

1. Which mode needs more compressions per signature byte at its worst: the 548-4,619-byte stateful signature or the 5,777-byte stateless one?
2. By what factor: 2x, 5x, 10x, or "about the same"?
3. If a spender wants to maximise a verifier's work per byte of witness they pay for, which mode offers them a knob, and what does the knob cost them in bytes?

Most readers predict that the big signature is the cheap one per byte — the 10.5x length difference invites it. The answer key is in section 4.

## 3. Original comparison table: same work, different shapes

The table below is mine; every input to it is pinned above, and the derived columns are arithmetic on those inputs. It normalises to one mebibyte (1,048,576 bytes) of signature bytes, which is a natural unit for a spender filling block space with signature data.

| Mode | Signature bytes | Compressions per signature | Compressions per MiB of signatures | C/B | Who picks the position in the range | Byte cost of that choice |
|---|---|---|---|---|---|---|
| Stateful, smallest | 548 | 255 | 1,913 sigs -> **487,815** | 0.465 | signer (uses short leaves early in the counter) | none, the signature is simply small |
| Stateful, largest | 4,619 | 509 | 227 sigs -> **115,543** | 0.110 | signer (leaf index and FXMSS height grow) | 8.4x more bytes for 2.0x the work |
| Stateless, cheap end | 5,777 | 467 | 181 sigs -> **84,527** | 0.081 | signer (a grindable WOTS-TW hash) | **none** |
| Stateless, dear end | 5,777 | 2,792 | 181 sigs -> **505,352** | 0.483 | the same signer, same bytes | **none** |
| BIP-340, for scale | 64 | ~127 | 16,384 sigs -> 2,080,768 | 1.98 | nobody, it is fixed | n/a |

Four readings of the table:

- **Worst case per byte:** stateless 0.483 vs stateful 0.465. The stateless mode is the more expensive per byte at its maximum, by 3.9%.
- **Worst case per MiB:** 505,352 vs 487,815, a 3.6% difference. Two designs with a 10.5x size gap and an 11x raw-work gap are, per unit of block space, the same order of magnitude and nearly the same number.
- **Where the stateful mode is cheap:** its large end costs 0.110 C/B, a quarter of the stateless worst case. A verifier facing 4,619-byte stateful signatures does less work per byte than one facing 5,777-byte stateless ones at either end of that mode's range.
- **Where the signer has a free knob:** stateless, 6.0x (2,792 / 467) at fixed size; stateful, 2.0x but for 8.4x the bytes. Only the stateless swing is invisible to anyone reading the witness length.

For calibration across schemes: BIP-340 verification is about 1.98 C/B (L123), roughly four times either SHRINCS mode at its worst. A 64-byte Schnorr signature is small but dense; a 5,777-byte PQ signature is large but spread thin.

## 4. Answer key

1. **Stateless, by a hair.** 0.483 vs 0.465 C/B, a 3.9% edge at the maximum. The intuition that the bigger signature is cheaper per byte is wrong: at the cheap end the stateless mode is 5.7x cheaper per byte than the stateful small end (0.081 vs 0.465), but the mode's own worst case overtakes the stateful one.
2. **"About the same"** is the right answer to the factor question, with a 4% tilt. A 10x size difference and a 5-11x absolute-work difference cancel because the work scales with the signature's structure, not with an arbitrary constant.
3. **Stateless, and the knob is free in bytes.** The spec says the stateless variance "can be controlled by the signer with no change to signature size" and is owed to WOTS-TW verification cost depending on "a signer-controlled hash" (L121). The stateful variance, by contrast, "can be caused by signers supplying larger stateful signatures" (L119) — the signer pays for it in witness bytes.

## 5. Exercise

**Part A (arithmetic).** A SHRINCS-only leaf can carry either mode. Using the pinned counts:

(a) Compute C/B for a 4,619-byte stateful signature whose verification takes 509 compressions, and for a 5,777-byte stateless signature at 2,792. Which is larger, and by what factor?
(b) A block builder can fill 100,000 bytes of witness with signatures of one mode. How many verifications and how many compressions does each choice cost at the worst end of each range?
(c) The spec's C/B maximum for the stateful mode uses its **smallest** signature. Is that the worst case for a verifier reading a random stateful signature? Explain in one sentence.

**Part B (the free knob).** A spender publishes a 5,777-byte stateless signature that costs the verifier 2,792 compressions. A second spender publishes an identically sized signature that costs 467. Both are valid, both pay the same fee for the same witness bytes.

(d) Which of the two spends is more expensive for the network, and can a node tell them apart before running verification?
(e) The CHECKSIGMUX draft requires a scheme's sigops cost to be "a pure function of the `signature_data`, pubkey, and message" and to be greater than zero even for invalid signatures (L157). Why does a flat per-signature charge (the 50 of leaf version `0xc0`) fit SHRINCS badly?
(f) The draft's budget is 50 plus the serialized witness size in bytes, and the debit happens after verification (L162-176). If SHRINCS's sigops cost were set equal to its worst case for the mode's size, what would that do to the cheap stateless spend in (d)?

## 6. Answer key to the exercise

**(a)** 509 / 4,619 = 0.110; 2,792 / 5,777 = 0.483. The stateless one is larger by 4.4x. Note that the stateful extreme here is its *best* per-byte case, not its worst: the mode's worst per-byte case is 255 / 548 = 0.465.

**(b)** Stateful worst end: 548-byte signatures, 100,000 / 548 = 182 signatures (182.5, truncated to whole signatures used), 182 x 255 = **46,410 compressions**; if instead the 4,619-byte end is used, 21 signatures x 509 = 10,689. Stateless: 100,000 / 5,777 = 17 signatures, 17 x 2,792 = **47,464 compressions** at the dear end, 7,939 at the cheap end. Per byte of the same 100,000-byte budget the two worst cases again land within 2%: 0.464 vs 0.475 compressions per byte.

**(c)** No. The C/B maximum is an artefact of the smallest signature: the mode's cost grows 2x while its length grows 8.4x, so the ratio peaks at the short end. A verifier facing a *random* stateful signature does worse per byte the shorter it is, but each individual verification costs at most 509 compressions, so the absolute worst case remains bounded by the largest signature.

**(d)** The 2,792-compression spend is 6x more expensive and, before verification, a node cannot tell the two apart: both are 5,777 bytes, both pass the size check, and the difference lives inside the WOTS-TW chain values the verifier has to walk. The signature's indicator byte says "stateless", not "expensive".

**(e)** A flat charge must either cover the worst case (overcharging every cheap spend by ~6x, and making honest stateless signing pay for work it did not cause) or cover the average (undercharging the dear one, which is exactly the spend an adversary chooses). The draft's answer is to let the scheme compute the cost from the signature, require it to be positive even when verification fails, and make it deterministic so every node agrees.

**(f)** Charging the mode's worst case would make the cheap spend pay 2,792-equivalent cost (overcharge), but it would also remove the free knob: the adversary gains nothing by grinding the cheap-to-dear direction, because the price no longer depends on the actual work. That is the trade the draft's "may be computed based on the actual `signature_data`" wording leaves to each scheme BIP: precise accounting with per-signature computation, or simple accounting with a worst-case flat rate.

## 7. What this module does not claim

The compression counts are the specification's own, and I did not benchmark anything (F2: no local runs). The per-MiB figures are arithmetic on those counts and the pinned sizes, truncated to whole signatures, and they ignore the varint length prefix, the leaf script, the control block, and the hash-type byte that the node appends to a SHRINCS element. The CHECKSIGMUX requirements are quoted from its draft, which assigns no SHRINCS flag byte; whether the deployed `0xc2` leaf and CHECKSIGMUX's `0xc2` leaf ever meet is a separate question (`PIN-R4-csm` records it as open).

## Related records

- `SPC-performance`: the spec section this module turns into a per-byte comparison.
- `CON-stateful-hbs`, `CON-slh-dsa`, `CON-shrincs`: the two components and the composite scheme.
- `CON-hash-function`: why compressions, not seconds, are the portable unit.
