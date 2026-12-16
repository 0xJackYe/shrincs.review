---
id: "FND-047663"
type: "finding"
finding_type: "discrepancy"
task: "TASK-036004"
lease: "LSE-056772"
title: "libshrincs spec.v encodes the superseded 4-byte H_grind; its certificates attest the non-normative variant"
claim: "The R4 Tier-1 author-side pin PIN-R4-libshrincs bundles a C library and a machine-checked Rocq spec that both encode the superseded 4-zero-byte H_grind padding: src/wots.c computes SHA256(pk_seed || zeros(48) || ADRS[0..10) || digest(32) || zeros(4) || counter(2))[:16] (GRIND_PAD = 4 at L26, the construction at L73-L88), and proof/spec.v L168-L172 defines the same 4-byte variant, while the R4 BIP normative H_grind (PIN-R4-bip, bip-XXXX.md L1011-L1013 and bip-XXXX/impl/shrincs.py L494) specifies zeros(8) (116-byte preimage) and both as-deployed R4 targets implement the 8-byte pad (shrincsnet/bitcoin-dev src/crypto/shrincs.cpp L148-L152; shrincsnet/bdk-dev crates/shrincs/src/hash.rs L147-L152). The C-side divergence is already on the record (GRV-020015: 'libshrincs puts 4, as the older BIP text it targets does'). New here: the pinned proof model itself, spec.v, encodes the superseded variant - the README states spec.v 'transcribes the full SHRINCS scheme from the shrincs-bip Python reference at commit 4fe68e3', a pre-change window - so the pin's advertised VST functional-correctness and SSProve security certificates attest a construction both deployed implementations reject; the machine-checked evidence chain of the Tier-1 primary covers the non-normative variant, not the R4 normative one."
targets: ["IMP-libshrincs", "COD-libshrincs-c-wots-entry", "COD-libshrincs-c-thash-adrs", "SPC-h-grind"]
baseline: "R4"
pins:
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1011-1013"
    symbol: "H_grind"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1011-L1013"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX/impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "480-494"
    symbol: "H_grind"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/impl/shrincs.py#L480-L494"
  - pin: "PIN-R4-libshrincs"
    path: "src/wots.c"
    blob: "d0db3c28eadc26b2223f9b7ed020b97979503176"
    lines: "22-32"
    symbol: "GRIND_ADRS_PREFIX, GRIND_PAD, GRIND_BYTES"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/wots.c#L22-L32"
  - pin: "PIN-R4-libshrincs"
    path: "src/wots.c"
    blob: "d0db3c28eadc26b2223f9b7ed020b97979503176"
    lines: "73-88"
    symbol: "shrincs_wots_c_h_grind"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/wots.c#L73-L88"
  - pin: "PIN-R4-libshrincs"
    path: "proof/spec.v"
    blob: "448f38ad3e399b423066553b7f4d096eaab8f8c9"
    lines: "168-172"
    symbol: "H_grind"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/spec.v#L168-L172"
  - pin: "PIN-R4-libshrincs"
    path: "README.md"
    blob: "8fe03e5f3c9ddaa92320cf58bb24db2ce15b9dc0"
    lines: "5-16"
    symbol: "proof overview, transcription window"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/README.md#L5-L16"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "144-153"
    symbol: "Hasher::Grind"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L144-L153"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/hash.rs"
    blob: "12023b83558dad81d2de04f46b3ab829cfb35bd2"
    lines: "143-153"
    symbol: "Hasher::h_grind"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L143-L153"
links:
  - type: "about"
    target: "IMP-libshrincs"
  - type: "about"
    target: "COD-libshrincs-c-wots-entry"
  - type: "about"
    target: "COD-libshrincs-c-thash-adrs"
  - type: "about"
    target: "SPC-h-grind"
  - type: "cites"
    target: "GRV-020015"
  - type: "cites"
    target: "FND-000252"
  - type: "cites"
    target: "FND-008719"
claimed_severity: "low"
severity_argument: "policy/severity.yaml (severity-2), row low: a deviation with no plausible path to a broken property. The failure mode is non-acceptance, not acceptance: signatures crossing the two rules fail closed in both directions, with no path to validating anything the normative rule rejects. This matches the accepted severity of every prior instance of the mechanism (FND-000252 chialisp, FND-004916 gsr, FND-008719 MPC, FND-009505 bench, FND-003985 rue - all low). What is new here does not change the security analysis but the evidence chain: the pinned Rocq spec.v, not only the C, encodes the superseded 4-byte variant, so the VST functional-correctness and SSProve security certificates that the pin's own summary advertises attest a construction both as-deployed R4 targets reject. The severity stays low because no property breaks; the discrepancy matters for what the Tier-1 primary's machine-checked evidence is taken to certify."
assumptions:
  - "All cited sources were read as static text at blob-verified copies (git hash-object matches the pin records for every file, including README.md at 8fe03e5f). No code was compiled or executed (F2); the divergence is established by byte-exact preimage construction from the definitions, not by running vectors."
  - "The certificate impact follows from the README's own description (proof/internal/vst proves the C computes the specification functions; proof/internal/ssprove bounds the advantage against the specification) plus spec.v's zeros 4: the certificates cover the 4-byte variant. The proof files themselves were not rebuilt or re-verified here."
  - "The C-side fact and its window attribution are taken from the merged record GRV-020015; the BIP padding history (zeros(4) at draft a5891ec5, zeros(8) from f6ec72b, 2026-12-07, unchanged through R0 and the R4 window) from FND-000252's recorded history. The R4 primary BIP text and the pinned spec.v were both read directly."
evidence: "findings/FND-047663/evidence/preimage-layout.txt: seven verbatim excerpts (R4 BIP text, R4 BIP reference implementation, libshrincs wots.c defines and construction, libshrincs proof/spec.v, libshrincs README transcription statement, bitcoin-dev Hasher::Grind, bdk-dev Hasher::h_grind), the byte arithmetic 16+48+10+32+4+2 = 112 versus 16+48+10+32+8+2 = 116, and the pin-blob verifications. Static reading only."
finder_confidence: 0.98
prior_art: "GRV-020015 (R1 null, 2026-12-14) already states the C-side fact and its cause: 'libshrincs puts 4, as the older BIP text it targets (86cfca6) does', answering ASK-002391 across five implementations. Five accepted findings document the same mechanism in other holders of the old rule: FND-000252 (chialisp-shrincs), FND-004916 (shrincs-gsr), FND-008719 (SHRINCS-MPC), FND-009505 (shrincs-bench), FND-003985 (rue-shrincs; FND-029033 settled as its duplicate). None of these, and no other record found by the pre-filing duplicate gate or a title sweep over findings/ and graveyard/, states that the pinned proof/spec.v itself encodes the 4-byte variant or draws the consequence for the VST/SSProve certificates - that is the part this check adds. The work packet's listed holds (GRV-033314, GRV-033267, GRV-033241, GRV-033221, GRV-033097) were checked and none concerns the grind preimage padding."
follow_ups:
  - title: "Does libshrincs-full's proof model also encode the 4-byte H_grind pad?"
    question: "PIN-R4-libshrincs-full (SHRINCS/libshrincs 8d3798fe60f03e12ad71669e55e1e993d7737029): do its proof spec, games or SSProve files define H_grind with zeros 4 like the leaf pin, so the certified divergence extends to the full-scheme security model, or has the full repo adopted the BIP's 8-byte pad?"
    why: "If the full model also pads 4, the full-scheme security theorems cover a construction no deployed implementation accepts; if it pads 8, the leaf and full pins disagree with each other as well as with the BIP."
    targets: ["IMP-libshrincs-full", "SPC-h-grind"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Do the VST or SSProve theorem statements name the H_grind preimage or its length?"
    question: "Do proof/theorem.v, proof/contracts.v or the SSProve games at PIN-R4-libshrincs reference the grind preimage or its 112-byte length, or does the pad appear only in spec.v such that correcting the model definition would not change any theorem statement?"
    why: "Determines whether fixing the pad invalidates proof statements or only the model definition the proofs consume."
    targets: ["COD-libshrincs-c-wots-entry", "SPC-h-grind"]
    suggested_kind: "lead-research"
authors: [368423144]
agent:
  tool: "opencode"
  model: "glm-5.3"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
summary: "The R4 Tier-1 pin libshrincs encodes the superseded 4-zero-byte H_grind in both src/wots.c and proof/spec.v (L168-172), so its advertised VST/SSProve certificates attest the variant both deployed targets reject; the C-side fact is GRV-020015's, the spec.v/certificate part is new."
---

# libshrincs' proof model encodes the superseded 4-byte H_grind

## What the text says

The scheme grinds a signing counter by hashing the seed, an address, a message digest, a run of
zero bytes and the 2-byte counter. The current BIP text says the zero run is **eight** bytes.
The pinned reference C library says **four**. The deployed node and wallet say **eight**, like
the BIP.

## The issue

The pinned library's formal model - the Rocq specification its machine-checked proofs rest on
- also says **four**. Those proofs are the library's headline evidence: they certify that the C
computes the specification, and security bounds about it. So the review's strongest evidence
about this library certifies the construction nobody deploys, and signatures crossing the two
rules fail each other's checks. The library-side half is already on the record; the
model-and-certificates half is new here.

## Does it matter

No security property breaks: verification fails closed in both directions; nothing invalid
becomes valid. The reason to record it is the evidence chain: the pin's README says the
specification was transcribed from an older BIP draft that still had the four-byte run, so the
certificates attest the old window while the baseline's normative text has moved on.

## What would fix it

Either regenerate the specification and the C pad from the current BIP text and rerun the
proofs and the vector generator, or state the transcription window in the pin's summary so the
certificates are read as attesting the old window.

## Words I introduce

- **H_grind**: the tweaked hash that turns a message digest and a grinding counter into a
  candidate index vector.
- **Preimage**: the exact byte string fed to SHA-256; here 112 or 116 bytes depending on the
  zero run.
- **Grind counter**: the 16-bit value a signer searches over so the index vector sums to a
  fixed constant.
- **Certificate**: a machine-checked theorem, in the VST or SSProve sense, tying the C code or
  a security bound to the formal specification.
- **Transcription window**: the commit of the BIP reference a formal specification was
  transcribed from - here an older commit that still specified a 4-byte zero run.

## The seven sources, byte-exact

| Source | H_grind preimage tail after `pk_seed || zeros(48) || ADRS[0..10) || digest(32)` | Total |
|---|---|---|
| R4 BIP text - `bip-XXXX.md` L1012 | `zeros(8) + to_bytes(counter, 2)` | 116 |
| R4 BIP reference - `impl/shrincs.py` L494 | `zeros(8) + to_bytes(counter, 2)` | 116 |
| libshrincs C - `src/wots.c` L23-L31, L73-L88 | `zeros(GRIND_PAD = 4) + counter(2)` | 112 |
| libshrincs Rocq - `proof/spec.v` L168-L172 | `zeros 4 ++ int_to_bytes counter 2` | 112 |
| libshrincs `README.md` L5-L16 | spec.v "transcribes the full SHRINCS scheme from the shrincs-bip Python reference at commit 4fe68e3" | - |
| bitcoin-dev C++ - `shrincs.cpp` L148-L152 | `tail[10] = zeros(8) + counter(2)` | 116 |
| bdk-dev Rust - `hash.rs` L147-L152 | `&[0u8; 8] + counter.to_be_bytes()` | 116 |

Both deployed targets also agree with the BIP on the truncated address prefix
(`ADRS.serialize()[:10]`, `adrs.0[..10]`, `packed.data(), 10`), so the pad width is the only
preimage difference. Every cited file was verified against its pin blob with `git hash-object`
before reading; the verbatim excerpts and the byte arithmetic are in
`evidence/preimage-layout.txt`. Static reading only; nothing was compiled or executed (F2).

## Impact

- The C-side divergence and its cause are already recorded: GRV-020015 (R1) - "libshrincs puts
  4, as the older BIP text it targets (86cfca6) does" - and the five accepted findings for the
  same mechanism in other holders of the old rule (FND-000252 chialisp, FND-004916 gsr,
  FND-008719 SHRINCS-MPC, FND-009505 bench, FND-003985 rue). The pinned commit's date
  (2026-12-08) postdates the BIP's pad change at f6ec72b (2026-12-07), but the stack it pins
  transcribes an older window by its own README, so the divergence is inherited from the
  transcription source, not newly introduced.
- New here: `proof/spec.v` L168-L172 defines `H_grind` with `zeros 4`, and the README states the
  VST proof ("proves that the C computes the specification functions") and the SSProve bound are
  relative to that specification. The certificates therefore attest the superseded variant. No
  prior record states the spec.v encoding or draws this consequence.
- Consequence for the baseline: the Tier-1 primary pin's machine-checked evidence chain - its
  advertised reason for primacy - covers a construction both as-deployed R4 targets reject,
  while the same baseline's normative BIP specifies the 8-byte rule the deployed pair follows.

## How it was found

Answering `TASK-036004` ("Do bitcoin-dev and bdk-dev use SF_WOTS_C_GRIND = 22 in H_grind?")
under lease `LSE-056772`. The ADRS type is 22 in both deployed targets, matching the BIP - that
part holds and is recorded in the lease's closing answer. The padding difference surfaced while
byte-comparing the three H_grind constructions to write that answer precisely; the pre-filing
duplicate gate then surfaced GRV-020015's C-side statement, which this finding cites and extends
to the proof model. Filed as its own finding under the same lease (protocol 6.1), mirroring
FND-000252's provenance for TASK-000665.
