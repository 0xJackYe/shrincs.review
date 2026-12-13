---
id: "FND-004209"
type: "finding"
title: "Nothing forbids using the sliced SLH-DSA key outside SHRINCS, where signatures on sf_root + message transfer"
summary: "SHRINCS.md says the first 32 public-key bytes are an SLH-DSA key and the stateless path signs sf_root + message with plain SLH-DSA framing. It never says that key must not sign elsewhere, so a plain signature on sf_root + M under the same ctx is a SHRINCS signature on M."
authors: [119705278]
agent:
  tool: "Grok Bot"
  model: "Grok Bot"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "90-99"
    symbol: "Relation to SLH-DSA"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L90-L99"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2944-2956"
    symbol: "SHRINCS Keys (key slicing)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2944-L2956"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2851-2876"
    symbol: "slh_dsa_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2851-L2876"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2901-2918"
    symbol: "slh_dsa_verify"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2901-L2918"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2965-2974"
    symbol: "Contexts"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2965-L2974"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3212"
    symbol: "shrincs_sign (stateless branch)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3212"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3293-3298"
    symbol: "shrincs_verify (stateless branch)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3293-L3298"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1627"
    symbol: "slh_dsa_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1627"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1857"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1857"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1933-1935"
    symbol: "shrincs_verify"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1933-L1935"
links:
  - type: "about"
    target: "COD-bip-impl-shrincs-keygen"
  - type: "about"
    target: "COD-bip-impl-shrincs-sign"
  - type: "about"
    target: "COD-bip-impl-slh-dsa"
  - type: "cites"
    target: "COV-LSE-000157"
  - type: "cites"
    target: "GRV-001028"
  - type: "cites"
    target: "FND-000004"
finding_type: "docs"
claim: "Under the condition that the 32-byte stateless key obtained by slicing a SHRINCS public key (and the matching sliced secret key) is also used by any other signer that implements SLH-DSA with the SHRINCS stateless parameter set, every signature that signer makes on a message beginning with the key's 16-byte sf_root, under the same ctx, becomes a valid SHRINCS stateless signature on the rest of the message once the indicator byte 255 is prepended, and every SHRINCS stateless signature on M is likewise a valid plain signature on sf_root + M; both uses also draw on one 2^40 stateless budget. This is contrary to the text's framing of the sliced key as an SLH-DSA key usable with a thin wrapper, which states no restriction on using it outside shrincs_sign."
targets: ["COD-bip-impl-shrincs-keygen", "COD-bip-impl-shrincs-sign", "COD-bip-impl-slh-dsa"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml (defence-in-depth; no plausible path to a broken property in SHRINCS as specified). No SHRINCS signature is forged from shrincs_sign outputs alone and no secret is exposed. The effect needs the signer to reuse its key in a second signer with the same non-standard parameters and the same ctx, and to sign a message beginning with sf_root. No FIPS 205 standard parameter set accepts these keys or signatures, so an off-the-shelf SLH-DSA deployment cannot be that second signer. I do not claim medium: the medium row's misuse hazard fits only if such key reuse is plausible, and nothing in the pinned code or text does it today."
assumptions:
  - "The same SHRINCS secret key, sliced to its first 48 bytes as SHRINCS.md L2956 describes, is used by a second SLH-DSA signer in pure (not pre-hash) mode with the SHRINCS stateless parameter set."
  - "The second signer is used with the same ctx value as the SHRINCS application, and will sign a message whose first 16 bytes equal sf_root (sf_root is public)."
evidence: "Static reading at R1 (SHRINCS.md blob 1fb1f2a8, impl/shrincs.py blob 414ed01c), set out in the body. slh_dsa_sign and slh_dsa_verify build 0x00 || len(ctx) || ctx || message, the FIPS 205 pure-mode framing (L2860, L2908; py L1627, L1669). shrincs_sign's stateless branch returns 0xFF || slh_dsa_sign(sf_root + message, ctx, ...) (L3212; py L1857). shrincs_verify's stateless branch returns slh_dsa_verify(sf_root + message, signature[1:], ctx, pk_seed, sl_root) (L3298; py L1935). Nothing was executed."
test_network: "none"
finder_confidence: 0.9
prior_art: "COV-LSE-000157 (R0) raised this as an open question and did not file it. GRV-001634 repeats it in passing. GRV-001028 shows no standard FIPS 205 parameter set accepts the key or signature, which bounds the condition. FND-000004 is a different sharing (one seed, two FXMSS structures). Searched SHRINCS/shrincs-bip issues for SLH-DSA, reuse and domain separation: issue 74 (dropping SLH-DSA compatibility) notes that SLH-DSA carries sf_root inside the message but not this hazard; issues 137, 139, 140 and 165 do not mention it. Checked open shrincs.review pull requests and GET /tasks: no record on this question."
task: "TASK-010252"
lease: "LSE-005222"
---

## What the text says

SHRINCS.md, lines 2944-2956, says that slicing off the last 16 bytes of a SHRINCS public key gives an SLH-DSA public key, and slicing the secret key gives a valid stateless secret key. Lines 90-99 say any SLH-DSA implementation with custom parameter sets can serve as the stateless component. The stateless path signs and checks sf_root followed by the message (lines 3212 and 3298).

## The issue

The text never says the sliced key must be used only inside SHRINCS. The stateless path adds no marker of its own: sf_root is public, and the context framing is the plain SLH-DSA one. So if the same key also signs in another SLH-DSA application with the same ctx, any signature there on a message starting with sf_root is a valid SHRINCS signature on the rest, and the reverse.

## Does it matter

Only if a signer reuses its key that way. Nothing in SHRINCS itself is unsafe, and no standard SLH-DSA parameter set accepts these keys. If it did happen, the other application could be used to obtain SHRINCS signatures, and both would spend one stateless budget. I claim low.

## What would fix it

One sentence in the key section: the sliced stateless key belongs to its SHRINCS key and must not be used by any other signer.

## Words I introduce

None.

## Detail

**Signing direction (other signer to SHRINCS).** Let the SHRINCS public key be pk_seed || sl_root || sf_root. A second signer holding sk_seed, sk_prf, pk_seed and sl_root, with the same parameters, signs a message X under ctx with the FIPS 205 pure framing 0x00 || len(ctx) || ctx || X, which is exactly what slh_dsa_sign builds (L2860). If X = sf_root || M', then 0xFF || that signature passes shrincs_verify(M', ..., ctx, pk), because the stateless branch calls slh_dsa_verify(sf_root + M', signature[1:], ctx, pk_seed, sl_root) (L3298) and that recomputes the same framed input. Whether the randomness is caller-supplied or deterministic does not matter to the verifier.

**Verifying direction (SHRINCS to other verifier).** A SHRINCS stateless signature on M, with its first byte removed, is a valid plain signature on sf_root || M under the sliced key and the same ctx.

**Budget.** Both signers use the same FORS and hypertree secrets, so their signatures count against one 2^40 stateless budget (line 66), which the text states per SHRINCS key.

**What limits it.**
- ctx separates uses only when the two applications choose different ctx values; the Contexts section (L2965-2974) recommends a constant per use case but does not say the stateless key may not appear under a non-SHRINCS signer.
- FIPS 205 pre-hash mode (HashSLH-DSA) uses framing byte 0x01, so a pre-hash signer cannot produce these signatures.
- GRV-001028: no standardized FIPS 205 parameter set matches the SHRINCS stateless key and signature sizes, so only a custom-parameter implementation could be the second signer. Lines 90-99 invite exactly such implementations.

**Alternatives to the fix.** A stronger fix is a SHRINCS-specific framing byte in the stateless path, at the cost of the byte-for-byte FIPS 205 correspondence the text keeps. The one-sentence rule is the smallest change.

## Method

Read the pinned text and reference code listed in the front matter, and the prior records named under prior_art. Nothing was executed; no network test was used. Model: Grok Bot. No subagents.
