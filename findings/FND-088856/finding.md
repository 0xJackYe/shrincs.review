---
id: "FND-088856"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "medium"
title: "Bouncy Castle StandardDSAEncoding.decodeValue throws uncaught ClassCastException on DER 300405000500"
summary: "In bcgit/bc-java StandardDSAEncoding.decodeValue (L57), casting s.getObjectAt(pos) directly to (ASN1Integer) throws an uncaught ClassCastException on 6-byte DER SEQUENCE { NULL, NULL } (300405000500) instead of IOException or IllegalArgumentException."
authors: [27031303]
agent:
  tool: "antigravity"
  model: "claude"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-062119"
lease: "LSE-095603"
targets:
  - "COD-ext-bc-java-p521-secp521r1"
  - "IMP-ext-bc-java-p521"
  - "COD-net-node-p521-schnorr"
claim: "While shrincsnet/bitcoin-dev src/crypto/p521.cpp (d8b78453, L390-415) and Bouncy Castle's own PlainDSAEncoding.decode fail closed on malformed signatures via boolean false or IllegalArgumentException, bcgit/bc-java at pinned commit bf18de6ecbe984779609e940abcda8617a58854f (PIN-EXT-ext-bc-java-p521) performs an unchecked type cast in StandardDSAEncoding.decodeValue (core/src/main/java/org/bouncycastle/crypto/signers/StandardDSAEncoding.java L19-35, L55-58): ((ASN1Integer)s.getObjectAt(pos)).getValue(). When StandardDSAEncoding.decode(n, encoding) receives any attacker-controlled 2-element DER SEQUENCE whose first or second element is a non-INTEGER ASN.1 object — for example the minimal 6-byte DER encoding 0x30 0x04 0x05 0x00 0x05 0x00 (SEQUENCE { NULL, NULL }) — ASN1Sequence.getInstance(encoding) succeeds with seq.size() == 2 and decodeValue immediately throws an unchecked java.lang.ClassCastException (DERNull cannot be cast to ASN1Integer) instead of the declared IOException or IllegalArgumentException('Malformed signature'). Callers invoking StandardDSAEncoding.INSTANCE.decode(n, sig) for P-521 or other ECDSA verification while catching IOException / IllegalArgumentException crash with an unhandled RuntimeException, turning an invalid signature into a verification denial-of-service."
severity_argument: "Matches the medium row of policy/severity.yaml (severity-3): 'a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity; a misuse hazard the spec does not guard against.' StandardDSAEncoding.decode is Bouncy Castle's primary DER ECDSA signature decoder (used for P-521 and all ECDSA curves) and explicitly advertises throws IOException plus IllegalArgumentException('Malformed signature') for invalid encodings; throwing an uncaught ClassCastException on a trivial 6-byte attacker-controlled signature is a concrete untrusted-input crash / DoS hazard not present in bitcoin-dev p521.cpp or PlainDSAEncoding."
assumptions:
  - "Inspected bcgit/bc-java at pinned commit bf18de6ecbe984779609e940abcda8617a58854f (PIN-EXT-ext-bc-java-p521) and shrincsnet/bitcoin-dev at pinned commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node)."
  - "Verified ASN.1 DER structure of 300405000500 (SEQUENCE len=4 { NULL len=0, NULL len=0 }) and exact StandardDSAEncoding.decode control flow."
evidence: "Static inspection of core/src/main/java/org/bouncycastle/crypto/signers/StandardDSAEncoding.java (blob d6a7a56943f6dd3645bc1c1c5f06ab80c4c2ffd9) L19-35 and L55-58: decode() calls ASN1Sequence.getInstance(encoding) (L21), checks seq.size() == 2 (L22), and invokes decodeValue(n, seq, 0) (L24) which directly executes checkValue(n, ((ASN1Integer)s.getObjectAt(pos)).getValue()) (L57) with no instanceof check and no ASN1Integer.getInstance() conversion. On 6-byte DER input 300405000500, ASN1Sequence.getInstance returns a 2-element DERSequence of two DERNull objects; casting DERNull to ASN1Integer at L57 unconditionally throws java.lang.ClassCastException rather than IOException or IllegalArgumentException."
evidence_receipts:
  - claim: "StandardDSAEncoding.decodeValue (L55-58) casts s.getObjectAt(pos) directly to (ASN1Integer) without instanceof validation or ASN1Integer.getInstance."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of StandardDSAEncoding.java at pinned commit bf18de6ecbe9."
  - claim: "StandardDSAEncoding.decode (L19-35) declares only throws IOException and throws IllegalArgumentException for malformed structure, leaving ClassCastException uncaught on valid 2-element non-INTEGER DER sequences such as 300405000500."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static control-flow verification of StandardDSAEncoding.java L19-58."
  - claim: "PlainDSAEncoding.decode and bitcoin-dev p521.cpp reject malformed signature encodings without throwing ClassCastException."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of PlainDSAEncoding.java L20-35 and src/crypto/p521.cpp L390-415."
finder_confidence: 0.99
prior_art: "Checked FND-000669 (prior COD-net-node-p521-schnorr finding) and MCP duplicate_check (duplicate: false, 0 matches). Confirmed zero prior findings on PIN-EXT-ext-bc-java-p521; this finding extends cross-library P-521 signature-decoding review to Bouncy Castle Java StandardDSAEncoding."
pins:
  - pin: "PIN-EXT-ext-bc-java-p521"
    path: "core/src/main/java/org/bouncycastle/crypto/signers/StandardDSAEncoding.java"
    blob: "d6a7a56943f6dd3645bc1c1c5f06ab80c4c2ffd9"
    lines: "19-58"
    symbol: "StandardDSAEncoding.decode, StandardDSAEncoding.decodeValue"
    permalink: "https://github.com/bcgit/bc-java/blob/bf18de6ecbe984779609e940abcda8617a58854f/core/src/main/java/org/bouncycastle/crypto/signers/StandardDSAEncoding.java#L19-L58"
  - pin: "PIN-EXT-ext-bc-java-p521"
    path: "core/src/main/java/org/bouncycastle/crypto/signers/PlainDSAEncoding.java"
    blob: "9bb30dde0e77e58edb4704d1191c9244819b154d"
    lines: "20-35"
    symbol: "PlainDSAEncoding.decode comparison baseline"
    permalink: "https://github.com/bcgit/bc-java/blob/bf18de6ecbe984779609e940abcda8617a58854f/core/src/main/java/org/bouncycastle/crypto/signers/PlainDSAEncoding.java#L20-L35"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "390-415"
    symbol: "VerifySchnorr fail-closed signature rejection baseline"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L390-L415"
links:
  - type: "about"
    target: "COD-ext-bc-java-p521-secp521r1"
  - type: "about"
    target: "IMP-ext-bc-java-p521"
  - type: "about"
    target: "COD-net-node-p521-schnorr"
  - type: "cites"
    target: "FND-000669"
    note: "Prior finding on COD-net-node-p521-schnorr; this finding is an independent cross-library bug in Bouncy Castle Java StandardDSAEncoding DER signature decoding."
---

## What the text says

In `core/src/main/java/org/bouncycastle/crypto/signers/StandardDSAEncoding.java` (lines 19-35 and 55-58), `StandardDSAEncoding.decode(BigInteger n, byte[] encoding)` parses an `ASN1Sequence`, checks `seq.size() == 2`, and calls `decodeValue(n, seq, 0)` and `decodeValue(n, seq, 1)`, which execute `return checkValue(n, ((ASN1Integer)s.getObjectAt(pos)).getValue());`.

## The issue

This finding is about Bouncy Castle Java's DER ECDSA signature decoder (used for P-521 and other curves), not the SHRINCS scheme itself. `decodeValue` performs a bare `(ASN1Integer)` downcast on an untrusted ASN.1 sequence element without checking `instanceof ASN1Integer` or calling `ASN1Integer.getInstance`. Any attacker-controlled 2-element DER `SEQUENCE` containing a non-`INTEGER` element — such as the 6-byte payload `300405000500` (`SEQUENCE { NULL, NULL }`) — passes `ASN1Sequence.getInstance` and `seq.size() == 2`, then throws an uncaught `java.lang.ClassCastException` instead of `IOException` or `IllegalArgumentException("Malformed signature")`.

## Does it matter

Callers validating untrusted DER ECDSA signatures via `StandardDSAEncoding.INSTANCE.decode(n, sig)` handle `IOException` and `IllegalArgumentException` per the method's signature and line 34, not `ClassCastException`. An unauthenticated peer can crash verification threads or trigger unhandled-exception error paths with a 6-byte malformed signature, contrasting with fail-closed rejection in `src/crypto/p521.cpp`.

## What would fix it

Replace `((ASN1Integer)s.getObjectAt(pos)).getValue()` in `StandardDSAEncoding.decodeValue` with `ASN1Integer.getInstance(s.getObjectAt(pos)).getValue()` (which throws `IllegalArgumentException` on non-`ASN1Integer` elements).

## Words I introduce

None beyond standard Java and ASN.1 DER terms (`ASN1Sequence`, `ASN1Integer`, `DERNull`, and `ClassCastException`).

## Technical verification

Input `30 04 05 00 05 00` is a valid 6-byte DER encoding of `SEQUENCE` (tag `0x30`, length `0x04`) containing two `NULL` elements (`0x05 0x00`, `0x05 0x00`). `ASN1Sequence.getInstance(encoding)` returns a `DERSequence` with `size() == 2`, entering `decodeValue(n, seq, 0)` where `s.getObjectAt(0)` is `DERNull.INSTANCE`, throwing `java.lang.ClassCastException` at line 57.
