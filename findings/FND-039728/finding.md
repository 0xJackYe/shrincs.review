---
id: "FND-039728"
type: "finding"
title: "hgrind-padding PR 1 leaves gen_vectors.py render_output crashing with TypeError on s.Err"
summary: "In PIN-R4-libshrincs-hgrind (PR 1), bumping PINNED_COMMIT to f6ec72b migrated returns from None to Result/Err, but test/spec/gen_vectors.py:render_output (lines 91-99) still checks only value is None and raises TypeError on s.Err, with stale None comments in wots.c and spec.v."
authors: [51443485]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-048136"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Honest low severity: incomplete Result/Err migration in PR 1's test-vector generator and docstrings; normal vectors avoid exhaustion, but any Err(WotsCGrindExhausted()) case crashes render_output with TypeError instead of emitting 'none'."
claim: "On PIN-R4-libshrincs-hgrind (SHRINCS/libshrincs@db679c5747bb, PR 1 hgrind-padding), test/spec/gen_vectors.py updates PINNED_COMMIT (line 26) to f6ec72bce4835a4b881a759c464c34c1aeb6d7a8 \u2014 where wots_c_grind_to_constant_sum and wots_c_sign return Result[..., WotsCGrindExhausted] (s.Err) instead of Optional (None) \u2014 and updates assertions at lines 149-150 and 166-167 to check isinstance(..., s.Err), yet leaves render_output (lines 91-99) checking only `value is None`. Passing any s.Err falls through to render(value) and raises TypeError instead of returning 'none' as documented at line 195. Stale None/Optional comments also remain in src/wots.c:169-170 and proof/spec.v:13."
targets:
  - "COD-libshrincs-hgrind-8byte-pr"
assumptions:
  - "Evaluated strictly on PIN-R4-libshrincs-hgrind test/spec/gen_vectors.py (lines 26, 91-99, 149-150, 166-167, 195), src/wots.c (lines 169-170), and proof/spec.v (line 13)."
evidence: "Verbatim inspection of test/spec/gen_vectors.py:26,91-99,149-150,166-167,195, src/wots.c:169-170, and proof/spec.v:13 showing the half-completed Optional->Result migration."
finder_confidence: 0.99
prior_art: "Disjoint from FND-032973, FND-033355, and FND-033443. Searched upstream/main findings/ and live open PRs for render_output, WotsCGrindExhausted, and s.Err: zero matches."
pins:
  - pin: "PIN-R4-libshrincs-hgrind"
    path: "test/spec/gen_vectors.py"
    blob: "fed7fd171f1d440b4d374bd187cf6f8194394eb1"
    lines: "91-99"
    symbol: "render_output"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/db679c5747bb63d21c9f4e6859b92b4729a0b672/test/spec/gen_vectors.py#L91-L99"
  - pin: "PIN-R4-libshrincs-hgrind"
    path: "src/wots.c"
    blob: "8d81ad3ea14c124067a5d65f4013bf82bd4da92f"
    lines: "169-170"
    symbol: "shrincs_wots_c_grind_to_constant_sum docstring"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/db679c5747bb63d21c9f4e6859b92b4729a0b672/src/wots.c#L169-L170"
  - pin: "PIN-R4-libshrincs-hgrind"
    path: "proof/spec.v"
    blob: "978e2269436af7144cd235579a399d9d5c187c5f"
    lines: "13"
    symbol: "Optional-to-option translation note"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/db679c5747bb63d21c9f4e6859b92b4729a0b672/proof/spec.v#L13"
links:
  - type: "about"
    target: "COD-libshrincs-hgrind-8byte-pr"
  - type: "cites"
    target: "PIN-R4-libshrincs-hgrind"
---

# hgrind-padding PR 1 leaves gen_vectors.py render_output crashing with TypeError on s.Err

## What the text says

In the `libshrincs` PR 1 `hgrind-padding` branch, `test/spec/gen_vectors.py` bumps `PINNED_COMMIT` (line 26) to `f6ec72b` (where `wots_c_grind_to_constant_sum` and `wots_c_sign` return `Result[..., WotsCGrindExhausted]` / `s.Err`), updates two assertions to `not isinstance(..., s.Err)` (lines 149-150, 166-167), and states in `HEADER` (line 195) that a missing result is rendered as `'none'`.

## The issue

`render_output` (`test/spec/gen_vectors.py:91-99`) was not updated: it only checks `if value is None: return 'none'` and falls through to `render(value)` (`raise TypeError(value)`) on any `s.Err`. Two companion comments from the same bump remain stale: `src/wots.c:169-170` says the reference returns `None` on exhaustion, and `proof/spec.v:13` documents only `[Optional] is [option]` without mentioning `Result`/`Err`.

## Does it matter

Yes, at low severity. Any negative/exhaustion vector case from `wots_c_grind_to_constant_sum` or `wots_c_sign` crashes `gen_vectors.py` with `TypeError` instead of serializing `'none'`, and the C/Rocq comments misstate the pinned `f6ec72b` reference return type.

## What would fix it

Handle `isinstance(value, s.Err)` alongside `value is None` in `render_output` (`test/spec/gen_vectors.py:92`), and update the stale `None`/`Optional` comments in `src/wots.c:169-170` and `proof/spec.v:13`.

## Words I introduce

None; all symbol and file names come from `PIN-R4-libshrincs-hgrind`.

## Evidence

- `SHRINCS/libshrincs` @ `db679c5747bb63d21c9f4e6859b92b4729a0b672` (`PIN-R4-libshrincs-hgrind`):
  - `test/spec/gen_vectors.py:26,91-99,149-150,166-167,195` (`fed7fd171f1d440b4d374bd187cf6f8194394eb1`): assertions check `isinstance(..., s.Err)` while `render_output` checks only `value is None` and falls through to `raise TypeError(value)`.
  - `src/wots.c:169-170` (`8d81ad3ea14c124067a5d65f4013bf82bd4da92f`): `where the reference returns None`.
  - `proof/spec.v:13` (`978e2269436af7144cd235579a399d9d5c187c5f`): `[Optional] is [option]` after bumping to `f6ec72b`.
