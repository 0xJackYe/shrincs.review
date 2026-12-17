---
id: "FND-088855"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "medium"
title: "wolfSSL sp_ecc_check_key_521 omits d < n and mp_isneg checks, accepting invalid P-521 private keys"
summary: "Unlike bitcoin-dev p521.py/p521.cpp, wolfSSL sp_ecc_check_key_521 omits both priv < p521_order and mp_isneg(privm) across all 5 SP backends, accepting ~2^259 out-of-range 521-bit keys d_bad = n + d and all negative mp_int keys -d with MP_OKAY."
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
task: "TASK-061279"
lease: "LSE-095602"
targets:
  - "COD-ext-wolfssl-p521-sp-p521"
  - "IMP-ext-wolfssl-p521"
  - "COD-net-node-p521-schnorr"
claim: "While shrincsnet/bitcoin-dev test/functional/test_framework/crypto/p521.py (059df675, L79-80) enforces strict 0 < d < ORDER on P-521 private keys, wolfSSL/wolfssl at pinned commit f1bb58b3c66576dd626e5f1537071ca8dddcefec (PIN-EXT-ext-wolfssl-p521) dispatches wc_ecc_check_key (wolfcrypt/src/ecc.c L12143-12174) directly to sp_ecc_check_key_521 and immediately returns 0 (MP_OKAY) before running the software range validation checks. Across all five 64-bit and 32-bit SP P-521 backends (sp_x86_64.c L92680-92773, sp_arm64.c L129879-129955, sp_cortexm.c L73135-73211, sp_c64.c L47578-47654, sp_c32.c L48763-48839), sp_ecc_check_key_521 validates only (mp_count_bits(privm) > 521) and mp_isneg(pX) || mp_isneg(pY) (e.g. sp_c64.c L47590-47595), omitting BOTH the upper bound comparison priv < p521_order and the sign check mp_isneg(privm). Because 2^521 - 1 - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf6 (~2^259 values), any out-of-range 521-bit private scalar d_bad = n + d (such as d_bad = n + 1, bit length 521) passes mp_count_bits(privm) <= 521 and satisfies (n + d) * G = d * G == pub in sp_521_ecc_mulmod_base (sp_c64.c L47640-47647), causing wc_ecc_check_key to return MP_OKAY. Furthermore, because sp_521_from_mp (sp_c64.c L41071-41083) copies only unsigned magnitude limbs a->dp[] and ignores a->sign, any negative mp_int private key privm = -d matching pub = d * G also passes wc_ecc_check_key with MP_OKAY, violating FIPS 186-5 and NIST SP 800-56A Section 5.6.2.1.2."
severity_argument: "Matches the medium row of policy/severity.yaml (severity-3): 'a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity; a misuse hazard the spec does not guard against.' wc_ecc_check_key is wolfCrypt's dedicated FIPS/SP 800-56A key-pair validation API; accepting ~2^259 out-of-range private keys d >= n and negative mp_int keys violates FIPS 186-5 / SP 800-56A Section 5.6.2.1.2 and creates cross-implementation key-validity divergence between wolfSSL SP builds, wolfSSL non-SP software builds, and bitcoin-dev p521."
assumptions:
  - "Inspected wolfSSL/wolfssl at pinned commit f1bb58b3c66576dd626e5f1537071ca8dddcefec (PIN-EXT-ext-wolfssl-p521) and shrincsnet/bitcoin-dev at pinned commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node)."
  - "Verified exact bit lengths and 2^521 - 1 - n gap in Python 3 and inspected all five SP backend implementations."
evidence: "Static inspection of wolfcrypt/src/ecc.c (blob ae953ca896b37bd901d143aa7ea89dac7ff0478a) L12143-12174 (early return 0 after sp_ecc_check_key_521) and all five SP backends: sp_x86_64.c (L92680-92773, guard L92695-92698), sp_arm64.c (L129879-129955, guard L129891-129894), sp_cortexm.c (L73135-73211, guard L73147-73150), sp_c64.c (L47578-47654, guard L47590-47595; sp_521_from_mp L41071-41083 ignores a->sign), and sp_c32.c (L48763-48839, guard L48775-48778). In all five files, p521_order is used only for the public-key order check Point * order == infinity (e.g. sp_c64.c L47629) and never compared against priv. Python 3 verified d_bad = n + 1 has exact bit length 521 (<= 521), with 2^521 - 1 - n = 657877501894328237357444332315020117536923257219387276263472201219398408051702 (~2^259) invalid 521-bit scalars n + d satisfying (n + d)*G == d*G."
evidence_receipts:
  - claim: "wc_ecc_check_key delegates P-521 key validation to sp_ecc_check_key_521 and returns 0 immediately without executing the fallback order/sign checks."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static inspection of wolfcrypt/src/ecc.c L12143-12174 at pinned commit f1bb58b3c665."
  - claim: "sp_ecc_check_key_521 omits both priv < p521_order and mp_isneg(privm) across all five SP backends (sp_c64.c, sp_c32.c, sp_x86_64.c, sp_arm64.c, sp_cortexm.c), and sp_521_from_mp ignores mp_int.sign."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static inspection of all five pinned SP backend files at commit f1bb58b3c665."
  - claim: "d_bad = n + 1 has 521 bits (<= 521), and 2^521 - 1 - n (~2^259) distinct out-of-range scalars d_bad = n + d satisfy d_bad * G == d * G."
    pin_index: 3
    method: "runner"
    result: "supports"
    limitations: "Exact Python 3 integer arithmetic on NIST P-521 order n."
finder_confidence: 0.99
prior_art: "Checked FND-087955 (sign-extension shift in sp_521_map_{9,21}), FND-075178 (mont_reduce carry), FND-088854 (sp_ecc_uncompress_521 missing x < p), and MCP duplicate_check (duplicate: false, 0 matches). This finding reports an independent private-key range and sign validation omission in sp_ecc_check_key_521 across all 5 SP backends."
pins:
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "12140-12174"
    symbol: "wc_ecc_check_key"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L12140-L12174"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c64.c"
    blob: "012c105c992fe6ddce15b29aa905d74139546f68"
    lines: "47578-47654"
    symbol: "sp_ecc_check_key_521 (and sp_521_from_mp L41071-41083)"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c64.c#L47578-L47654"
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/sp_c32.c"
    blob: "e2ef5b14387c8f0be84d1a46594bcc872e0b7170"
    lines: "48763-48839"
    symbol: "sp_ecc_check_key_521 (same omission in sp_x86_64.c L92680, sp_arm64.c L129879, sp_cortexm.c L73135)"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/sp_c32.c#L48763-L48839"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/crypto/p521.py"
    blob: "059df675256ef1f5632f3dcf8e0f214987d81d37"
    lines: "79-80"
    symbol: "compute_xonly_pubkey 0 < d < ORDER baseline"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/p521.py#L79-L80"
links:
  - type: "about"
    target: "COD-ext-wolfssl-p521-sp-p521"
  - type: "about"
    target: "IMP-ext-wolfssl-p521"
  - type: "about"
    target: "COD-net-node-p521-schnorr"
  - type: "cites"
    target: "FND-087955"
    note: "Prior wolfSSL sp_c64.c/sp_c32.c finding on wrong sign-extension shift in sp_521_map_{9,21}; this finding reports a separate missing priv < p521_order and mp_isneg(privm) check in sp_ecc_check_key_521 across all 5 SP backends."
---

## What the text says

In `wolfcrypt/src/ecc.c` (`wc_ecc_check_key`, lines 12143-12174), wolfSSL delegates P-521 key validation to `sp_ecc_check_key_521` and returns `0` immediately on success. Across all five SP backends, the entry guard checks only `(mp_count_bits(privm) > 521)` and `mp_isneg(pX) || mp_isneg(pY)`, then verifies `priv * G == pub`.

## The issue

This finding is about wolfSSL's SP P-521 key-validation routine (contrasted with `p521.py` and `p521.cpp`), not the SHRINCS scheme itself. `sp_ecc_check_key_521` omits both `priv < p521_order` (`d < n`) and `mp_isneg(privm)`, even though `sp_521_from_mp` ignores `a->sign`. Because `2^521 - 1 - n ~= 2^259`, every out-of-range 521-bit key `d_bad = n + d` (such as `n + 1`) and every negative `mp_int` `-d` matching `pub = d*G` passes `wc_ecc_check_key` with `MP_OKAY`.

## Does it matter

`wc_ecc_check_key` is wolfCrypt's FIPS 186-5 / SP 800-56A Section 5.6.2.1.2 validation gate. Accepting `d >= n` and negative keys causes key-validity divergence between wolfSSL SP builds, non-SP builds, and `p521.py`, and breaks downstream assumptions in signing and deterministic nonce derivation.

## What would fix it

Add `((privm != NULL) && mp_isneg(privm))` to the entry guard, reject zero `priv`, and require `sp_521_cmp(priv, p521_order) < 0` (`ECC_OUT_OF_RANGE_E`) across all five SP backends.

## Words I introduce

None beyond standard wolfCrypt API and elliptic-curve key-validation terms (`d`, `n`, `mp_int`, `mp_isneg`, and `MP_OKAY`).

## Technical verification

Verified across all five SP backend files in `wolfSSL/wolfssl` (`f1bb58b3c665`):
- `sp_x86_64.c:92680-92773`, `sp_arm64.c:129879-129955`, `sp_cortexm.c:73135-73211`, `sp_c64.c:47578-47654`, `sp_c32.c:48763-48839`.
- `d_bad = n + 1` has `bit_length == 521` (`<= 521`) and `2^521 - 1 - n = 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf6` (`~2^259`) invalid 521-bit scalars satisfy `(n + d)*G == d*G`.
- `sp_521_from_mp` (`sp_c64.c:41071-41083`) ignores `a->sign`, so `-d` maps to `+d` and passes `priv * G == pub`.
