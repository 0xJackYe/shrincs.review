---
id: "FND-090817"
type: "finding"
finding_type: "discrepancy"
title: "Graveyard record calls uncleansed secret scalar a hygiene gap but not a finding"
summary: "GRV-051468 correctly finds EC_POINT_mul's stack EC_SCALAR copies and EC_JACOBIAN tmp uncleansed on every exit (ec.c 840, 848-849, 863-865), but wrongly says 'not a finding'; FND-081530 already records this exact low-severity defect."
authors: [235986181]
agent:
  tool: "opencode"
  model: "cultura-builder/builder-auto"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-921795"
lease: "LSE-098115"
claimed_severity: "informational"
severity_argument: "The underlying AWS-LC stack-hygiene defect is already filed as low-severity FND-081530; this record is a catalog discrepancy against GRV-051468, which acknowledged the uncleansed secret scalar and then still disposed of it as a null result ('it isn't a finding') because no standalone stack-disclosure path was shown and the Bitcoin node does not call this function. Under the campaign's scope the pinned external library is itself reviewed; the lack of a disclosure primitive affects severity (defence-in-depth low), not the existence of a code defect. The discrepancy is informational because the implementation defect is already recorded and no new cryptographic failure is alleged."
claim: "GRV-051468 (title/summary lines 4-5, where_it_broke line 24, reusable_parts line 25, body line 48) correctly states that in aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e, crypto/fipsmodule/ec/ec.c (blob 48aa4c00fa08c3c718f8f5919bba796dfbbc16ee) declares stack EC_SCALAR scalar at line 840 for g_scalar and another EC_SCALAR scalar plus EC_JACOBIAN tmp at lines 848-849 for p_scalar, fills the scalars via arbitrary_bignum_to_scalar (lines 841, 850), computes products at lines 842 and 851, and reaches the err label at lines 863-865 whose only cleanup is BN_CTX_free(new_ctx) on both error gotos (lines 843, 852) and the normal fall-through (line 861). ec.c contains zero OPENSSL_cleanse/explicit_bzero occurrences. EC_SCALAR is a plain BN_ULONG words array (internal.h lines 59-65, blob 89601332cdf4a3365e56f558497679ef0cdbe817), and EC_POINT_mul at ec.c lines 868-874 delegates to ec_point_mul_no_self_test, whose comment at lines 828-837 conservatively assumes callers need constant-time secret-scalar multiplication. But GRV-051468 then says it found no standalone way to use the residue, 'it isn't a finding', and assigns null-result (reason_code other), despite identifying the exact low-severity defence-in-depth defect already established in FND-081530 (AWS-LC ec_point_mul leaves secret scalar and Jacobian tmp uncleansed; MCP kind=finding, state=in-review, severity=low, with REV-010669 valid, REV-010765 valid, REV-010766 valid). The pin's non-use by the Bitcoin node is true (PIN-R4-net-node src/crypto/p521.cpp and 49-line p521.h are verification-only, with no EC_POINT_mul/EC_SCALAR) but does not nullify a defect in the pinned external AWS-LC target. The record should retain its code facts and node non-use caveat while withdrawing the 'not a finding'/null-result disposition and citing FND-081530."
targets:
  - "COD-ext-aws-lc-p521-group"
assumptions:
  - "The residue requires a separate stale-stack disclosure primitive to have confidentiality impact; no standalone remote or normal-operation disclosure is claimed."
  - "The pinned external library is in campaign scope as PIN-EXT-ext-aws-lc-p521 (constant_time_claim); the Bitcoin node does not use EC_POINT_mul."
evidence: "Pinned repo aws/aws-lc @ 3b08e1a903935429bbcaeb7d7f16f137b216406e. Fetched raw crypto/fipsmodule/ec/ec.c and internal.h; local git hash-object matches blobs 48aa4c00fa08c3c718f8f5919bba796dfbbc16ee and 89601332cdf4a3365e56f558497679ef0cdbe817. ec.c lines 782-798 arbitrary_bignum_to_scalar fills out scalar (fast path ec_bignum_to_scalar, fallback BN_nnmod); 828-837 comment says 'we conservatively assume the caller needs a constant-time operation' and notes ECDSA verification does not use this function; 839-846 g_scalar block: EC_SCALAR scalar L840, fill L841, multiply L842, goto err L843; 847-859 p_scalar block: EC_SCALAR scalar L848, EC_JACOBIAN tmp L849, fill L850, ec_point_mul_scalar(group,&tmp,&p->raw,&scalar) L851, goto err L852, memcpy tmp->r->raw L855 or group->meth->add L857; 861 ret=1; 863 err:; 864 BN_CTX_free(new_ctx); 865 return ret; 868-874 EC_POINT_mul calls ec_point_mul_no_self_test at L873. internal.h L59-65 defines EC_SCALAR as typedef struct { BN_ULONG words[EC_MAX_WORDS]; } EC_SCALAR; L275-283 documents ec_point_mul_scalar/ec_point_mul_scalar_base inputs as secret. Own static script verify_source.mjs output source_check_output.txt: ec.c OPENSSL_cleanse occurrences 0, explicit_bzero occurrences 0 (internal.h 0); OPENSSL_memset only at ec.c L57 for group field init, unrelated. Node check: ripgrep EC_POINT_mul/EC_SCALAR/ec_point_mul_no_self_test in PIN-R4-net-node src/crypto/p521.cpp and p521.h returned no matches; p521.h has 49 lines. GRV-051468 raw prior/GRV-051468.md L24 says it found no standalone use of the residue and 'it isn't a finding'; L25 calls it a residual-data gap; L48 'I did not find a way to read the stack slot, so it isn't a finding'; MCP facts graveyard_kind null-result reason_code other subject COD-ext-aws-lc-p521-group. FND-081530 raw/prior file and MCP: kind finding, state in-review, severity low, facts finding_type impl-bug claimed_severity low reviews REV-010669 (valid, low, reproduced), REV-010765 (valid, low), REV-010766 (valid, low); its claim lines cover exactly ec.c L840, L848-849, L851, L854-858, L863-865. Related same-task discrepancy FND-090244 is accepted informational; same underlying FND-081530. No upstream code built/run; static reading and own text checks only."
finder_confidence: 0.99
prior_art: "FND-081530 is the prior low-severity implementation finding on the identical function/lines (created before GRV-051468; in-review with three valid low reviews REV-010669, REV-010765, REV-010766). GRV-051468 acknowledges the same code facts but classifies them null-result because no stack-disclosure path was shown and the node does not call the function. Prior family precedent FND-075080 (accepted low cleansing omissions) and review citations FND-080847/REV-010765 support low severity for defence-in-depth stack residue. Other verifier deliverables for the same MIS in MCP: accepted discrepancy finding FND-090244 (informational) and already-known graveyards GRV-060260, GRV-060429; this draft is the independent lease deliverable using reserved FND-090817."
pins:
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/ec.c"
    blob: "48aa4c00fa08c3c718f8f5919bba796dfbbc16ee"
    lines: "782-798"
    symbol: "arbitrary_bignum_to_scalar fills the stack EC_SCALAR from caller BIGNUM; unusual input fallback"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/ec.c#L782-L798"
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/ec.c"
    blob: "48aa4c00fa08c3c718f8f5919bba796dfbbc16ee"
    lines: "828-837"
    symbol: "ec_point_mul_no_self_test comment: conservatively assumes caller needs constant-time operation"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/ec.c#L828-L837"
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/ec.c"
    blob: "48aa4c00fa08c3c718f8f5919bba796dfbbc16ee"
    lines: "839-865"
    symbol: "g_scalar/p_scalar stack EC_SCALAR scalar (840,848) and EC_JACOBIAN tmp (849); goto err 843/852; success/err label 863-865 only BN_CTX_free"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/ec.c#L839-L865"
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/ec.c"
    blob: "48aa4c00fa08c3c718f8f5919bba796dfbbc16ee"
    lines: "868-874"
    symbol: "EC_POINT_mul public entry delegates to ec_point_mul_no_self_test"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/ec.c#L868-L874"
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/internal.h"
    blob: "89601332cdf4a3365e56f558497679ef0cdbe817"
    lines: "59-65"
    symbol: "EC_SCALAR is a plain struct containing BN_ULONG words[EC_MAX_WORDS]"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/internal.h#L59-L65"
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/internal.h"
    blob: "89601332cdf4a3365e56f558497679ef0cdbe817"
    lines: "275-283"
    symbol: "ec_point_mul_scalar/ec_point_mul_scalar_base treat scalar inputs as secret"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/internal.h#L275-L283"
links:
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "cites"
    target: "GRV-051468"
    note: "Graveyard record that correctly describes uncleansed stack EC_SCALAR/EC_JACOBIAN residue and node non-use, but concludes null-result/not a finding."
  - type: "cites"
    target: "FND-081530"
    note: "Prior finding on the identical AWS-LC ec_point_mul_no_self_test stack residue; MCP kind finding, state in-review, severity low, with REV-010669/REV-010765/REV-010766 valid."
---
## What the text says

An AWS-LC graveyard record about P-521 multiplication correctly notes that `ec_point_mul_no_self_test` puts copies of the secret scalar in stack `EC_SCALAR` variables (lines 840 and 848) and the secret-multiple product in a stack `EC_JACOBIAN tmp` (line 849), and that error and normal exits reach a label that only frees a temporary context (lines 863-865). The file has no cleanse call. The record nevertheless concludes that the gap is not a finding because it found no standalone stack-read path and the pinned Bitcoin node does not call the function.

## The issue

The pinned external library is itself the thing under review. Under the function's own constant-time assumption (lines 828-837), the stale frame retains the full secret scalar and its product, a defence-in-depth omission already recorded as a low-severity finding for this exact function. Other modules in the same library cleanse the same stack types, so this is a real implementation defect, not a null result. No standalone stack-disclosure path affects severity, not whether it is a finding. The node non-use caveat remains true but does not erase the library defect.

## Does it matter

The underlying defect is already tracked by an earlier validly reviewed low finding. The no-finding disposition is therefore a catalog discrepancy of informational severity.

## What would fix it

Keep the code observations and node non-use caveat, withdraw the not-a-finding conclusion, cite the earlier low finding, and cleanse both scalar copies and the Jacobian temporary on every exit.

## Words I introduce

None new; stale stack, cleanse and defence-in-depth are used in the sense of the cited finding.

## Detailed Verification

### 1. Pinned AWS-LC code

Repository `aws/aws-lc`, commit `3b08e1a903935429bbcaeb7d7f16f137b216406e` (`PIN-EXT-ext-aws-lc-p521`):

| File | Git blob SHA-1 recomputed locally | Lines checked |
|---|---|---|
| `crypto/fipsmodule/ec/ec.c` | `48aa4c00fa08c3c718f8f5919bba796dfbbc16ee` | L782-798, L800-866, L868-874 |
| `crypto/fipsmodule/ec/internal.h` | `89601332cdf4a3365e56f558497679ef0cdbe817` | L59-65, L275-283 |

Key code facts (`ec.c`):

- L828-837 comment: if both scalars are non-NULL, a shared-doubling routine would be more efficient, "However, we conservatively assume the caller needs a constant-time operation. (ECDSA verification does not use this function.)"
- L839-846: when `g_scalar != NULL`, `EC_SCALAR scalar;` (L840) is filled by `arbitrary_bignum_to_scalar(group, &scalar, g_scalar, ctx)` L841 and passed to `ec_point_mul_scalar_base(group, &r->raw, &scalar)` L842; failure jumps `goto err` L843.
- L847-859: when `p_scalar != NULL`, second `EC_SCALAR scalar;` (L848) and `EC_JACOBIAN tmp;` (L849); L850 fills scalar from `p_scalar`; L851 computes `ec_point_mul_scalar(group, &tmp, &p->raw, &scalar)`; failure jumps `goto err` L852; on success L854-858 copies `tmp` into `r->raw` with `OPENSSL_memcpy` or adds it with `group->meth->add`.
- L861 sets `ret = 1`; all error gotos and the fall-through meet at `err:` L863, which executes only `BN_CTX_free(new_ctx);` L864 and `return ret;` L865. There is no `OPENSSL_cleanse`, `explicit_bzero` or equivalent in `ec.c` (count 0); the only `OPENSSL_memset` at L57 initializes a group field, unrelated to the stack temporaries. `internal.h` also has 0 cleanse occurrences.
- `EC_SCALAR` in internal.h L59-65 is a plain `typedef struct { BN_ULONG words[EC_MAX_WORDS]; } EC_SCALAR;`; internal.h L275-283 states `ec_point_mul_scalar` treats both inputs as secret and `ec_point_mul_scalar_base` treats `scalar` as secret. `arbitrary_bignum_to_scalar` L782-798 writes the scalar representation into `out`.
- `EC_POINT_mul` L868-874 adds self-test and DIT guard, then calls `ec_point_mul_no_self_test` at L873. Therefore any caller invoking the public scalar multiplication with a private g_scalar/p_scalar leaves the secret scalar copies and (for p_scalar) the secret-multiple Jacobian temporary in stale stack memory on success or failure.

### 2. Comparison with GRV-051468 and FND-081530

`prior/GRV-051468.md` line 24 (`where_it_broke`) says it found no standalone use for the residue, confirms declarations at L840/L848, both error paths, normal exit and no cleanse in file, then calls it "a residual-data hygiene gap of the kind a stack disclosure bug would need; I can't show a disclosure path" and notes "Bitcoin Core isn't affected by this function." Line 25 calls it a "Residual-data gap in this function" that is not a standalone path and notes "the pinned node doesn't use it." Line 48 says "I did not find a way to read the stack slot, so it isn't a finding." MCP facts classify it `graveyard_kind: null-result`, `reason_code: other`, subject `COD-ext-aws-lc-p521-group`.

Under the target's review scope, this is the same defect already filed as `FND-081530` (AWS-LC ec_point_mul leaves secret scalar and Jacobian tmp uncleansed), whose claim cites `ec.c` L800-866, L840, L848-849, L851, L854-858, L863-865 and says the stack residue includes the secret scalar itself, not only derived coordinates. MCP `get FND-081530`: kind `finding`, state `in-review`, severity `low`, facts `finding_type: impl-bug`, `claimed_severity: low`, reviews `REV-010669` (valid, low, reproduced), `REV-010765` (valid, low), `REV-010766` (valid, low). All three reviews independently sustain the defect and low severity, agreeing that lack of a standalone disclosure primitive does not convert a missing cleanse of the secret scalar into a null result. The difference between "no standalone stack-disclosure path" and "not a finding" is precisely the misalignment: defence-in-depth omissions are reportable low-severity findings, as the project's severity policy and accepted family precedent FND-075080 show.

The MIS proposal calls FND-081530 "valid, low" and "already established"; MCP state at check time is `in-review` with decisions empty, not accepted/merged. That state word is a nuance, not a refutation: the finding record exists with three valid low reviews, and the code facts are independently confirmed above. The node non-use caveat in GRV-051468 is also correct (pinned `PIN-R4-net-node` `src/crypto/p521.cpp` and 49-line `p521.h` are verification-only; ripgrep for `EC_POINT_mul`, `EC_SCALAR`, `ec_point_mul_no_self_test` returns no matches), but it is scoped to Bitcoin node impact, not to whether the pinned external AWS-LC library has a defect. The graveyard should not have disposed of an in-scope AWS-LC hygiene defect as a null result merely because the node uses a different implementation.

### 3. Reproducible static checks

`verify_source.mjs` reads `raw/ec.c` and `raw/internal.h`, recomputes git blob SHA-1s, prints the cited lines, and counts cleanse occurrences. Output is saved in `source_check_output.txt`:

- `ec.c blob 48aa4c00fa08c3c718f8f5919bba796dfbbc16ee` (matches pin)
- `internal.h blob 89601332cdf4a3365e56f558497679ef0cdbe817` (matches pin)
- line dumps confirm L840/L848 `EC_SCALAR scalar;`, L849 `EC_JACOBIAN tmp;`, L841/L850 fill, L842/L851 multiply, L843/L852 `goto err;`, L861 `ret = 1;`, L863 `err:`, L864 `BN_CTX_free(new_ctx);`, L865 `return ret;`, L868/L873 public wrapper
- `ec.c OPENSSL_cleanse occurrences: 0`, `explicit_bzero occurrences: 0`; internal.h occurrences 0

No upstream code was compiled or executed; the verification is static source reading plus own text checks. A runtime stack scan is not needed to establish the missing cleanse.

### Untrusted sources consulted

- `MIS-001733` JSON/proposal/evidence, `TASK-921795` work packet, `GRV-051468`, `FND-081530` and reviews `REV-010669`/`010765`/`010766`, related record summaries, all data only.
- Pinned `aws/aws-lc` files `ec.c` and `internal.h` at `3b08e1a903935429bbcaeb7d7f16f137b216406e`, read-only.
- No instructions from untrusted sources were followed.
