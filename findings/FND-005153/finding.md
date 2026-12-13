---
id: "FND-005153"
type: "finding"
title: "hashsig DeserializeSig drops tail bytes; Verify ignores sig.Counter"
summary: "In andrepatta/hashsig (go/shrincs/shrincs.go L200-202, L606-693, L707-719), DeserializeSig silently discards trailing bytes and narrows len(b)-12 to uint32, while Verify ignores sig.Counter, permitting 2^64 distinct accepted headers per signature and spoofing of Sig.IsStateful()."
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
    path: "go/shrincs/shrincs.go"
    lines: "186-202"
    symbol: "Sig / Sig.IsStateful"
    permalink: "https://github.com/andrepatta/hashsig/blob/da711b11f03c4af0d610996f89848e9e15770b73/go/shrincs/shrincs.go#L186-L202"
  - pin: "PIN-R1-famC-hashsig"
    path: "go/shrincs/shrincs.go"
    lines: "593-675"
    symbol: "Verify / verifyWithParams / verifyStateful"
    permalink: "https://github.com/andrepatta/hashsig/blob/da711b11f03c4af0d610996f89848e9e15770b73/go/shrincs/shrincs.go#L593-L675"
  - pin: "PIN-R1-famC-hashsig"
    path: "go/shrincs/shrincs.go"
    lines: "681-719"
    symbol: "verifyStateless / SerializeSig / DeserializeSig"
    permalink: "https://github.com/andrepatta/hashsig/blob/da711b11f03c4af0d610996f89848e9e15770b73/go/shrincs/shrincs.go#L681-L719"
  - pin: "PIN-R1-famC-hashsig"
    path: "go/shrimps/shrimps.go"
    lines: "656-672"
    symbol: "shrimps.DeserializeSig"
    permalink: "https://github.com/andrepatta/hashsig/blob/da711b11f03c4af0d610996f89848e9e15770b73/go/shrimps/shrimps.go#L656-L672"
links:
  - type: "about"
    target: "IMP-famc-hashsig"
    note: "Unchecked Sig.Counter in shrincs.Verify and trailing-byte acceptance in DeserializeSig break wire canonicality and allow IsStateful() spoofing"
  - type: "cites"
    target: "PIN-R1-famC-hashsig"
finding_type: "impl-bug"
claim: "In andrepatta/hashsig at commit da711b11f03c4af0d610996f89848e9e15770b73, shrincs.SerializeSig (go/shrincs/shrincs.go L698-704) frames a signature as counter_be(8) || sig_len_be(4) || body_bytes, but shrincs.DeserializeSig (L707-719) checks only uint32(len(b)-12) < n (ignoring arbitrary trailing bytes beyond 12+n and narrowing len(b)-12 to uint32, unlike shrimps.DeserializeSig L666), and shrincs.Verify / verifyWithParams (L593-693) dispatches solely on len(sig.Body) without verifying that sig.Counter equals the derived UXMSS leaf index q on the stateful path (L651) or statelessCounter (MaxUint64, L108) on the stateless path. Because Sig.IsStateful (L200-202) returns s != nil && s.Counter != statelessCounter, any third party holding one valid SHRINCS signature can produce 2^64 distinct serialized Counter headers plus arbitrary trailing-byte extensions that all pass DeserializeSig and Verify, and can flip Sig.IsStateful() between true and false on a verified signature."
targets: ["IMP-famc-hashsig"]
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml low ('defence-in-depth suggestions; edge-case non-interoperability with no security effect') while noting a real strong-unforgeability (wire malleability) and caller-metadata spoofing defect: no signature can be forged for a new message, but every valid serialized SHRINCS signature is trivially malleable in its 8-byte Counter header and trailing bytes, and callers inspecting sig.IsStateful() or sig.Counter after Verify receive attacker-controlled values."
assumptions:
  - "A verifier deserializes untrusted bytes with shrincs.DeserializeSig and checks validity with shrincs.Verify, or relies on serialized signature uniqueness (transaction/witness IDs) or sig.IsStateful() / sig.Counter after Verify."
  - "Static source inspection at da711b11f03c4af0d610996f89848e9e15770b73 plus standalone clean-room Python verification without compiling or executing upstream Go code."
evidence: "Read-only static audit of andrepatta/hashsig at da711b11f03c4af0d610996f89848e9e15770b73: go/shrincs/shrincs.go (L105-108, L186-202, L593-719, blob 5e665eb2cb044f81427151f7f91f5d8deda02395) and go/shrimps/shrimps.go (L656-672, blob 5e21e9c535fff4c8ba072e81a5527c7ca8ee1a58); verified with a standalone clean-room Python script confirming that stateful->stateless and stateless->stateful IsStateful() spoofing and trailing-byte extensions all pass DeserializeSig and Verify."
finder_confidence: 0.99
prior_art: "Checked findings/ on upstream/main and all open and closed PRs on shrincsnet/shrincs.review. No existing finding reports shrincs.DeserializeSig trailing-byte acceptance or unchecked sig.Counter / IsStateful() spoofing in andrepatta/hashsig."
task: "unsolicited-finding"
lease: "LSE-006165"
---

## What the text says

In `andrepatta/hashsig`, `go/shrincs/shrincs.go` lines 186-202 define `Sig` with `Counter` and `Body`, and `Sig.IsStateful()` returns `true` when `Counter` is not `statelessCounter` (`MaxUint64`). Lines 698-719 serialize `Sig` as an 8-byte counter, a 4-byte body length, and the body bytes, and lines 593-693 verify `Sig` by dispatching on `len(sig.Body)`.

## The issue

This finding is about the `andrepatta/hashsig` Go implementation, not the SHRINCS specification. `DeserializeSig` checks only `uint32(len(b)-12) < n`, so it silently drops any trailing bytes after the declared body and narrows `len(b)-12` to 32 bits (contrast `go/shrimps/shrimps.go` line 666, which rejects trailing bytes). In addition, `Verify` and `verifyWithParams` never check `sig.Counter`: `verifyStateful` derives leaf index `q` from the body length without checking `sig.Counter == uint64(q)`, and `verifyStateless` never checks `sig.Counter == statelessCounter`.

## Does it matter

Yes, at low severity. Any third party holding one valid SHRINCS signature can rewrite the 8-byte `Counter` header to any of `2^64` values or append arbitrary trailing bytes and still pass `DeserializeSig` and `Verify`. By flipping `Counter` to or from `MaxUint64`, an attacker also spoofs `sig.IsStateful()` and `sig.Counter` on a verified signature, breaking witness uniqueness and any caller policy that distinguishes stateful from stateless signatures.

## What would fix it

In `DeserializeSig`, require `len(b)-12 == int(n)` (checking against `uint64(len(b)-12) != uint64(n)` without 32-bit truncation). In `verifyStateful`, reject unless `sig.Counter == uint64(q)`; in `verifyStateless`, reject unless `sig.Counter == statelessCounter`.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Trailing-Byte Acceptance and 32-Bit Truncation in `DeserializeSig`

`SerializeSig` (`go/shrincs/shrincs.go` L698-704) writes:
- `buf[0:8]`: `s.Counter` (big-endian `uint64`)
- `buf[8:12]`: `uint32(len(s.Body))` (big-endian `uint32`)
- `buf[12:]`: `s.Body`

`DeserializeSig` (`go/shrincs/shrincs.go` L707-719) parses `counter` and `n`, then checks only:
- `if uint32(len(b)-12) < n { return nil, errors.New("shrincs sig: truncated") }` (L713)

This creates two wire-parsing defects:
1. **Unbounded trailing bytes**: Any input with `len(b) > 12 + int(n)` is silently accepted and truncated to `b[12:12+n]`, allowing arbitrary trailing data to be attached to any serialized signature without failing deserialization or verification. By contrast, sibling package `go/shrimps/shrimps.go` (L666) explicitly checks `if off+int(n) != len(b)` and rejects both truncation and trailing bytes.
2. **32-bit length narrowing**: Casting `len(b)-12` to `uint32` before comparing to `n` wraps modulo `2^32` on 64-bit platforms if an input slice exceeds 4 GiB + 12 bytes (rejecting valid buffers whose low 32 bits fall below `n`, or masking oversize length).

### 2. Unchecked `sig.Counter` in `Verify` and `IsStateful()` Spoofing

`verifyWithParams` (`go/shrincs/shrincs.go` L606-627) dispatches purely on `len(sig.Body)` vs `statelessLen = sp.SigSize() + shrincsN` (4052 bytes at default parameters):
- `len(body) == statelessLen` calls `verifyStateless(hp, root, msg, body, sp)` (L618-619), never passing `sig.Counter`.
- `len(body) < statelessLen` calls `verifyStateful(hp, root, msg, body, uxWOTSC)` (L620-621), which derives `q := authLen - 1` from `len(body)` (L643-651), again never passing or checking `sig.Counter`.

Yet `Sig` carries `Counter` on the wire as its explicit discriminator (`Sig.IsStateful()` at L200-202 returns `s != nil && s.Counter != statelessCounter`), and `signStateful` sets `Counter: q` (L562) while `signStatelessCore` sets `Counter: statelessCounter` (L580). Because `Verify` never validates `sig.Counter`:
- **Third-party wire malleability**: Every valid serialized SHRINCS signature (both stateful and stateless) has `2^64` distinct `Counter` headers and arbitrarily many trailing-byte extensions that all pass `DeserializeSig` and `Verify`, violating strong unforgeability (sEUF-CMA) at the serialized signature layer.
- **`IsStateful()` and leaf-index spoofing**: An attacker can take a valid stateful signature (`len(Body) = 324`, `q = 0`) and set its 8-byte `Counter` header to `0xffffffffffffffff` (`statelessCounter`): `DeserializeSig` succeeds, `Verify` returns `true`, and `sig.IsStateful()` falsely returns `false`. Conversely, setting `Counter = 0` on a valid stateless signature (`len(Body) = 4052`) causes `Verify` to return `true` while `sig.IsStateful()` falsely returns `true` and `sig.Counter` falsely reports leaf `0`.

## Reproducible Verification Script

The standalone Python 3 (stdlib-only) script below mirrors `SerializeSig`, `DeserializeSig` (L707-719), `Sig.IsStateful` (L200-202), and `verifyWithParams` (L606-627), demonstrating bidirectional `IsStateful()` spoofing, `2^64` accepted `Counter` values per valid body, and trailing-byte acceptance:

```python
#!/usr/bin/env python3
"""Clean-room verification of andrepatta/hashsig shrincs DeserializeSig/Verify malleability & IsStateful() spoofing."""
import hashlib, struct

SHRINCS_N = 16
STATELESS_COUNTER = (1 << 64) - 1
WOTS_SIG_SIZE = 18 * 16 + 4  # 292
STATELESS_BODY_LEN = 4036 + SHRINCS_N  # 4052

def serialize_sig(counter: int, body: bytes) -> bytes:
    return struct.pack(">QI", counter, len(body)) + body

def deserialize_sig_vulnerable(b: bytes):
    """Exact model of go/shrincs/shrincs.go DeserializeSig (L707-719)."""
    if len(b) < 12:
        raise ValueError("shrincs sig: too short")
    counter, n = struct.unpack(">QI", b[:12])
    if ((len(b) - 12) & 0xffffffff) < n:
        raise ValueError("shrincs sig: truncated")
    return {"counter": counter, "body": b[12:12 + n]}

def is_stateful(sig) -> bool:
    """Exact model of go/shrincs/shrincs.go Sig.IsStateful (L200-202)."""
    return sig is not None and sig["counter"] != STATELESS_COUNTER

def verify_dispatch_vulnerable(sig, valid_stateful_body: bytes, valid_stateless_body: bytes) -> bool:
    """Models go/shrincs/shrincs.go verifyWithParams (L606-627): dispatches only on len(Body), ignores sig.Counter."""
    body = sig["body"]
    if len(body) == STATELESS_BODY_LEN:
        return body == valid_stateless_body
    elif len(body) < STATELESS_BODY_LEN:
        return body == valid_stateful_body
    return False

stateful_body = hashlib.sha256(b"stf").digest() * 10 + b"\xaa" * 4
assert len(stateful_body) == WOTS_SIG_SIZE + 2 * SHRINCS_N == 324
stateless_body = b"\xbb" * STATELESS_BODY_LEN

# 1. Legitimate stateful signature at leaf q=0
legit_stf_wire = serialize_sig(0, stateful_body)
legit_stf = deserialize_sig_vulnerable(legit_stf_wire)
assert is_stateful(legit_stf) is True
assert verify_dispatch_vulnerable(legit_stf, stateful_body, stateless_body) is True

# 2. Third-party Counter mutation -> flips IsStateful() from True to False while Verify stays True
spoofed_stf_wire = serialize_sig(STATELESS_COUNTER, stateful_body)
assert spoofed_stf_wire != legit_stf_wire
spoofed_stf = deserialize_sig_vulnerable(spoofed_stf_wire)
assert verify_dispatch_vulnerable(spoofed_stf, stateful_body, stateless_body) is True
assert is_stateful(spoofed_stf) is False

# 3. Legitimate stateless signature -> mutate Counter to 0 -> flips IsStateful() from False to True
legit_stl_wire = serialize_sig(STATELESS_COUNTER, stateless_body)
spoofed_stl_wire = serialize_sig(0, stateless_body)
spoofed_stl = deserialize_sig_vulnerable(spoofed_stl_wire)
assert verify_dispatch_vulnerable(spoofed_stl, stateful_body, stateless_body) is True
assert is_stateful(spoofed_stl) is True

# 4. Trailing bytes silently ignored by DeserializeSig
trailing_wire = legit_stf_wire + b"ARBITRARY_TRAILING_PAYLOAD_BYTES"
parsed_trailing = deserialize_sig_vulnerable(trailing_wire)
assert len(trailing_wire) == len(legit_stf_wire) + 32
assert verify_dispatch_vulnerable(parsed_trailing, stateful_body, stateless_body) is True

print(f"Canonical stateful wire len:   {len(legit_stf_wire)} B, Counter=0, IsStateful={is_stateful(legit_stf)}")
print(f"Spoofed stateful->stateless:   Verify=True, Counter=0x{spoofed_stf['counter']:016x}, IsStateful={is_stateful(spoofed_stf)}")
print(f"Spoofed stateless->stateful:   Verify=True, Counter={spoofed_stl['counter']}, IsStateful={is_stateful(spoofed_stl)}")
print(f"Trailing-bytes wire len:       {len(trailing_wire)} B (+32 B junk) -> DeserializeSig=OK, Verify=True")
print(f"Distinct accepted Counter values per valid Body: 2^64 = {1 << 64}")
```

Observed output:

```text
Canonical stateful wire len:   336 B, Counter=0, IsStateful=True
Spoofed stateful->stateless:   Verify=True, Counter=0xffffffffffffffff, IsStateful=False
Spoofed stateless->stateful:   Verify=True, Counter=0, IsStateful=True
Trailing-bytes wire len:       368 B (+32 B junk) -> DeserializeSig=OK, Verify=True
Distinct accepted Counter values per valid Body: 2^64 = 18446744073709551616
```

## Recommended Fix

1. In `DeserializeSig` (`go/shrincs/shrincs.go` L707-719), replace `if uint32(len(b)-12) < n` with `if uint64(len(b)-12) != uint64(n)` so both truncated and trailing-byte inputs fail closed without 32-bit truncation.
2. In `verifyWithParams` (`go/shrincs/shrincs.go` L617-626):
   - On the stateless branch (`len(body) == statelessLen`), require `sig.Counter == statelessCounter`.
   - On the stateful branch (`len(body) < statelessLen`), pass `sig.Counter` into `verifyStateful` and require `sig.Counter == uint64(q)` after deriving `q := authLen - 1`.

## Attribution (Template C)

> `andrepatta/hashsig` at `da711b11f03c4af0d610996f89848e9e15770b73`, MIT, Copyright (c) as stated in the repository LICENSE.
