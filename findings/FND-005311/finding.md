---
id: "FND-005311"
type: "finding"
title: "hashsig wotsc.baseW zeroes tail digits for w in {8, 32, 64, 128}"
summary: "In andrepatta/hashsig (go/wotsc/wots.go L59-112, L142-182, L519-526), log2Exact and both WOTS constructors accept w in {8, 32, 64, 128}, but baseW only reloads input bytes when bitsLeft == 0, going negative after byte 0 and zeroing all remaining digits—enabling zero-work WOTS-TW forgery."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famC-hashsig"
    path: "go/wotsc/wots.go"
    lines: "57-112"
    symbol: "NewWOTSTWParams / NewWOTSPlusCParams"
    permalink: "https://github.com/andrepatta/hashsig/blob/da711b11f03c4af0d610996f89848e9e15770b73/go/wotsc/wots.go#L57-L112"
  - pin: "PIN-R1-famC-hashsig"
    path: "go/wotsc/wots.go"
    lines: "139-182"
    symbol: "baseW / wotsChecksum"
    permalink: "https://github.com/andrepatta/hashsig/blob/da711b11f03c4af0d610996f89848e9e15770b73/go/wotsc/wots.go#L139-L182"
  - pin: "PIN-R1-famC-hashsig"
    path: "go/wotsc/wots.go"
    lines: "218-271"
    symbol: "WOTSSign / WOTSPKFromSig"
    permalink: "https://github.com/andrepatta/hashsig/blob/da711b11f03c4af0d610996f89848e9e15770b73/go/wotsc/wots.go#L218-L271"
  - pin: "PIN-R1-famC-hashsig"
    path: "go/wotsc/wots.go"
    lines: "519-526"
    symbol: "log2Exact"
    permalink: "https://github.com/andrepatta/hashsig/blob/da711b11f03c4af0d610996f89848e9e15770b73/go/wotsc/wots.go#L519-L526"
links:
  - type: "about"
    target: "IMP-famc-hashsig"
    note: "wotsc.baseW drops below bitsLeft == 0 for w in {8, 32, 64, 128} accepted by log2Exact, zeroing all message and checksum digits after byte 0"
  - type: "cites"
    target: "PIN-R1-famC-hashsig"
finding_type: "sec"
claim: "In andrepatta/hashsig at commit da711b11f03c4af0d610996f89848e9e15770b73, go/wotsc/wots.go explicitly accepts every power-of-two Winternitz base w in [2, 256] (log2(w) in {1..8}) in log2Exact (L519-526), NewWOTSTWParams (L57-76), and NewWOTSPlusCParams (L86-112). However, baseW (L142-158) loads the next message byte only when bitsLeft == 0, then subtracts logW and shifts total right by uint(bitsLeft). For all four bases whose bit width does not divide 8 (w in {8, 32, 64, 128}, logW in {3, 5, 6, 7}), bitsLeft becomes negative after extracting 1 or 2 digits from msg[0] (5 to 7 bits total), never equals 0 again, never reads msg[1..M-1], and casts negative bitsLeft to uint (>= 2^64 - 7), forcing every remaining message digit (and trailing checksum digits via wotsChecksum L163-182) to 0. Any WOTS-TW signature at M=16 under w in {8, 32, 64, 128} verifies verbatim on all 2^121 to 2^123 distinct messages sharing the top 5-7 bits of msg[0], and WOTS+C collapses its trial digest to 5-7 bits."
targets: ["IMP-famc-hashsig"]
claimed_severity: "medium"
severity_argument: "Matches policy/severity.yaml medium ('a misuse hazard the spec does not guard against', while capping automated findings at medium without human review): andrepatta/hashsig is a Family C inventory-only implementation whose shipped SHRINCS/SHRIMPS defaults use w in {4, 16, 256}, but its public go/wotsc constructors explicitly accept w in {8, 32, 64, 128} where baseW silently reduces 128-bit WOTS-TW authentication to 5-7 bits and permits zero-work universal signature forgery."
assumptions:
  - "A caller constructs WOTS-TW or WOTS+C parameters via NewWOTSTWParams or NewWOTSPlusCParams with any of the four power-of-two bases w in {8, 32, 64, 128} explicitly accepted by log2Exact."
  - "Static source inspection at da711b11f03c4af0d610996f89848e9e15770b73 plus standalone clean-room Python verification without compiling or executing upstream Go code."
evidence: "Read-only static audit of andrepatta/hashsig at da711b11f03c4af0d610996f89848e9e15770b73: go/wotsc/wots.go (L57-112, L139-182, L218-271, L519-526, blob 3210b76a91b6e26b5856e48bff99f23701340c3e); verified by a standalone clean-room Python script reproducing Go uint64 shift semantics in baseW and wotsChecksum and demonstrating zero-work WOTS-TW forgery across all four bases w in {8, 32, 64, 128}."
finder_confidence: 0.99
prior_art: "Checked findings/ on upstream/main and open and closed PRs on shrincsnet/shrincs.review. No existing finding reports baseW negative-bitsLeft truncation for w in {8, 32, 64, 128} in andrepatta/hashsig."
task: "unsolicited-finding"
lease: "LSE-006323"
---

## What the text says

In `andrepatta/hashsig`, `go/wotsc/wots.go` lines 57-112 and 519-526 accept every power-of-two Winternitz base `w` in `[2, 256]` (`log2(w)` in `{1..8}`) in `NewWOTSTWParams`, `NewWOTSPlusCParams`, and `log2Exact`. Lines 142-158 (`baseW`) decode base-`w` digits for both message hashing and `wotsChecksum` (lines 163-182).

## The issue

This finding is about the `andrepatta/hashsig` Go implementation, not the SHRINCS specification. `baseW` loads the next byte from `msg` only when `bitsLeft == 0`, then subtracts `logW` and computes `total >> uint(bitsLeft)`. Whenever `logW` does not divide 8 (`w` in `{8, 32, 64, 128}`), `bitsLeft` goes negative after byte 0 (`msg[0]`), never equals 0 again, never reads `msg[1..M-1]`, and shifts `total` right by `uint(bitsLeft) >= 2^64 - 7`, silently zeroing every remaining message and checksum digit.

## Does it matter

Yes; claimed severity is medium. Although shipped defaults use `w` in `{4, 16, 256}`, the public constructors accept `w` in `{8, 32, 64, 128}`. Under those bases, one WOTS-TW signature verifies verbatim on all `2^121` to `2^123` distinct 16-byte messages matching the top 5-7 bits of byte 0.

## What would fix it

Either reject `8 % logW != 0` in `log2Exact` (restricting `w` to `{2, 4, 16, 256}`) or rewrite `baseW` as a proper bit-stream accumulator that refills whenever `bitsLeft < logW`.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Exact Mechanism in `go/wotsc/wots.go`

`NewWOTSTWParams` (`go/wotsc/wots.go` L57-76) documents *"Panics on invalid w (must be a power of two with log2(w) in {1..8})"* and delegates base validation to `log2Exact` (L519-526), which accepts all eight powers of two `{2, 4, 8, 16, 32, 64, 128, 256}`. `NewWOTSPlusCParams` (L86-112) uses the same `log2Exact(w)` guard.

`baseW` (L142-158) unpacks `out` base-`w` digits using a single-byte buffer `total uint16` and counter `bitsLeft := 0`:

1. At `i = 0`, `bitsLeft == 0` triggers a load of `msg[0]` (`in` becomes `1`, `bitsLeft = 8`).
2. Each iteration executes `bitsLeft -= logW` and `digits[i] = uint8((total >> uint(bitsLeft)) & uint16(w-1))`.
3. When `logW` divides 8 (`w in {2, 4, 16, 256}`), `bitsLeft` hits `0` cleanly at byte boundaries and refills `total = uint16(msg[in])`.
4. When `logW` does **not** divide 8 (`w in {8, 32, 64, 128}`):
   - For `w = 8` (`logW = 3`): `bitsLeft` steps `8 -> 5 -> 2 -> -1 -> -4 -> ...`. Only `digits[0]` and `digits[1]` (the top 6 bits of `msg[0]`) are extracted.
   - For `w = 32` (`logW = 5`): `bitsLeft` steps `8 -> 3 -> -2 -> -7 -> ...`. Only `digits[0]` (the top 5 bits of `msg[0]`) is extracted.
   - For `w = 64` (`logW = 6`): `bitsLeft` steps `8 -> 2 -> -4 -> -10 -> ...`. Only `digits[0]` (the top 6 bits of `msg[0]`) is extracted.
   - For `w = 128` (`logW = 7`): `bitsLeft` steps `8 -> 1 -> -6 -> -13 -> ...`. Only `digits[0]` (the top 7 bits of `msg[0]`) is extracted.
5. Once `bitsLeft < 0`:
   - `if bitsLeft == 0` is never true again (for any practical `out`), so `in` stays at `1` and `msg[1..M-1]` is never read.
   - In Go, converting a negative `int` to `uint` wraps modulo `2^64` (or `2^32`), giving a shift count `>= 2^32 - 7`, and right-shifting a `uint16` by `>= 16` yields `0` without panicking.
   - Therefore every subsequent digit `digits[k..out-1]` is silently `0`.

`wotsChecksum` (`go/wotsc/wots.go` L163-182) also invokes `baseW(buf, w, len2)` at L181, so multi-digit checksums for `w in {8, 32, 64, 128}` likewise have their trailing checksum digits silently zeroed.

### 2. Cryptographic Impact

- **WOTS-TW (`WOTSSign` L218-240, `WOTSPKFromSig` L244-271)**: At `M = 16` (128-bit messages), both signer and verifier evaluate `baseW(msg, w, len1)` and `wotsChecksum(digits, w, len2)`. Because both discard all bits after the top 5-7 bits of `msg[0]`, **every** message in the `2^(128 - b)` equivalence class sharing those top `b in {5, 6, 7}` bits maps to identical message and checksum digits. An attacker holding a single valid signature on `msg1` reuses that exact signature byte-for-byte to pass `WOTSPKFromSig` on any chosen `msg2` with matching top 5-7 bits (`1/32` to `1/128` of the entire message space), with zero hash work.
- **WOTS+C (`NewWOTSPlusCParams` L86-112, `wotsCProbeCounter` L297-313, `verifyDigits` L418-434)**: `baseW` collapses the entire `N`-byte trial digest to 5-7 bits (`1` or `2` non-zero digits), making any realistic sum target `S > (8/logW)*(w-1)` impossible to satisfy and collapsing any lower `S` to a 5-to-7-bit predicate.

## Reproducible Verification Script

The standalone Python 3 (stdlib-only) script below mirrors `baseW`, `wotsChecksum`, `NewWOTSTWParams`, `WOTSGenPK`, `WOTSSign`, and `WOTSPKFromSig` from `go/wotsc/wots.go` (L57-271) using exact Go `uint64` shift semantics, verifying zero-work universal WOTS-TW forgery for all four bases `w in {8, 32, 64, 128}`:

```python
#!/usr/bin/env python3
"""Clean-room verification of andrepatta/hashsig go/wotsc/wots.go baseW zero-truncation for w in {8, 32, 64, 128}."""
import hashlib, math, struct

def adrs_bytes(layer, tree, typ, f1, f2, f3):
    return struct.pack(">BQBIII", layer & 0xff, tree, typ & 0xff, f1, f2, f3)

def thash_f(pk_seed, adrs, m1, n=16):
    return hashlib.sha256(pk_seed + adrs + m1).digest()[:n]

def thash_tl(pk_seed, adrs, parts, n=16):
    h = hashlib.sha256(pk_seed + adrs)
    for p in parts:
        h.update(p)
    return h.digest()[:n]

def base_w_buggy(msg: bytes, w: int, out: int):
    """Exact translation of go/wotsc/wots.go baseW (L142-158) using Go uint64 shift semantics."""
    log_w = int(math.log2(w))
    digits = [0] * out
    total = 0
    bits_left = 0
    idx = 0
    for i in range(out):
        if bits_left == 0:
            total = msg[idx]
            idx += 1
            bits_left = 8
        bits_left -= log_w
        shift = bits_left & ((1 << 64) - 1)
        digits[i] = 0 if shift >= 16 else ((total >> shift) & (w - 1))
    return digits, idx

def wots_checksum_buggy(digits, w, len2):
    """Exact translation of go/wotsc/wots.go wotsChecksum (L163-182)."""
    log_w = int(math.log2(w))
    csum = sum((w - 1) - d for d in digits)
    pad = (len2 * log_w) % 8
    if pad != 0:
        csum <<= (8 - pad)
    cs_bytes = (len2 * log_w + 7) // 8
    buf = bytearray(cs_bytes)
    tmp = csum
    for i in range(cs_bytes - 1, -1, -1):
        buf[i] = tmp & 0xff
        tmp >>= 8
    c_digits, _ = base_w_buggy(bytes(buf), w, len2)
    return c_digits

def wots_tw_params(n, m, w):
    log_w = int(math.log2(w))
    len1 = (m * 8 + log_w - 1) // log_w
    max_csum = len1 * (w - 1)
    len2 = 1
    v = max_csum
    while v >= w:
        v //= w
        len2 += 1
    return len1, len2, len1 + len2

def chain(pk_seed, kp, c, x, start, steps, n=16):
    cur = x
    for j in range(steps):
        cur = thash_f(pk_seed, adrs_bytes(0, 0, 0, kp, c, start + j), cur, n)
    return cur

def wots_tw_gen_pk(pk_seed, sk_seed, kp, n, m, w):
    _, _, ell = wots_tw_params(n, m, w)
    ends = []
    for c in range(ell):
        sk = thash_tl(pk_seed, adrs_bytes(0, 0, 5, kp, c, 0), [sk_seed], n)
        ends.append(chain(pk_seed, kp, c, sk, 0, w - 1, n))
    return thash_tl(pk_seed, adrs_bytes(0, 0, 1, kp, 0, 0), ends, n)

def wots_tw_sign(pk_seed, sk_seed, kp, msg, n, m, w):
    len1, len2, ell = wots_tw_params(n, m, w)
    digs, bytes_read = base_w_buggy(msg, w, len1)
    digs = digs + wots_checksum_buggy(digs, w, len2)
    sig = []
    for c in range(ell):
        sk = thash_tl(pk_seed, adrs_bytes(0, 0, 5, kp, c, 0), [sk_seed], n)
        sig.append(chain(pk_seed, kp, c, sk, 0, digs[c], n))
    return sig, digs, bytes_read

def wots_tw_pk_from_sig(pk_seed, kp, msg, sig, n, m, w):
    len1, len2, ell = wots_tw_params(n, m, w)
    digs, _ = base_w_buggy(msg, w, len1)
    digs = digs + wots_checksum_buggy(digs, w, len2)
    ends = [chain(pk_seed, kp, c, sig[c], digs[c], w - 1 - digs[c], n) for c in range(ell)]
    return thash_tl(pk_seed, adrs_bytes(0, 0, 1, kp, 0, 0), ends, n)

pk_seed = b"\xaa" * 16
sk_seed = b"\xcc" * 16
for w in (8, 32, 64, 128):
    log_w = int(math.log2(w))
    len1, len2, ell = wots_tw_params(16, 16, w)
    effective_bits = (8 // log_w) * log_w
    pk = wots_tw_gen_pk(pk_seed, sk_seed, 0, 16, 16, w)
    msg1 = bytes([0xA0]) + b"\x00" * 15
    msg2 = bytes([0xA0 | ((1 << (8 - effective_bits)) - 1)]) + bytes(range(1, 16))
    assert msg1 != msg2 and msg1[1:] != msg2[1:]
    sig1, digs1, bytes_read = wots_tw_sign(pk_seed, sk_seed, 0, msg1, 16, 16, w)
    assert wots_tw_pk_from_sig(pk_seed, 0, msg1, sig1, 16, 16, w) == pk
    assert wots_tw_pk_from_sig(pk_seed, 0, msg2, sig1, 16, 16, w) == pk
    zero_tail = len1 - (8 // log_w)
    assert all(d == 0 for d in digs1[8 // log_w:len1])
    print(f"w={w:3d} (logW={log_w}): len1={len1:2d}, bytes_read={bytes_read}/16, effective_bits={effective_bits}/128, zeroed_msg_digits={zero_tail}/{len1}, universal_forgery_equiv_class=2^{128-effective_bits}: VERIFIED")
```

Observed output:

```text
w=  8 (logW=3): len1=43, bytes_read=1/16, effective_bits=6/128, zeroed_msg_digits=41/43, universal_forgery_equiv_class=2^122: VERIFIED
w= 32 (logW=5): len1=26, bytes_read=1/16, effective_bits=5/128, zeroed_msg_digits=25/26, universal_forgery_equiv_class=2^123: VERIFIED
w= 64 (logW=6): len1=22, bytes_read=1/16, effective_bits=6/128, zeroed_msg_digits=21/22, universal_forgery_equiv_class=2^122: VERIFIED
w=128 (logW=7): len1=19, bytes_read=1/16, effective_bits=7/128, zeroed_msg_digits=18/19, universal_forgery_equiv_class=2^121: VERIFIED
```

## Recommended Fix

1. If only byte-dividing bases are intended, enforce `8%logW == 0` (allowing only `w in {2, 4, 16, 256}`) inside `log2Exact` (`go/wotsc/wots.go` L521-526) and update the doc comment at L59 accordingly.
2. Otherwise, replace `baseW` (`go/wotsc/wots.go` L142-158) with a general MSB-first bit accumulator that refills whenever `bitsLeft < logW` (`total = (total << 8) | uint16(msg[in]); in++; bitsLeft += 8`), and add unit tests covering `w in {2, 4, 8, 16, 32, 64, 128, 256}` verifying that flipping any bit of `msg` changes the decoded digits and rejects reused signatures.

## Attribution (Template C)

> `andrepatta/hashsig` at `da711b11f03c4af0d610996f89848e9e15770b73`, MIT, Copyright (c) as stated in the repository LICENSE.
