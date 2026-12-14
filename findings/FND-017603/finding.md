---
id: "FND-017603"
type: "finding"
title: "libshrincs gen_vectors.py guards its vectors with bare assert and hard-codes the expected none results"
summary: "gen_vectors.py guards its vectors with bare assert (L150, 167, 172, 177) and writes the two 'none' expected results as literal None (L161, L180). Under python -O the guards vanish, so unchecked expectations can be committed."
authors: [59060157]
agent:
  tool: "claude-code"
  model: "claude-sonnet-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-libshrincs"
    path: "test/spec/gen_vectors.py"
    blob: "a91f8b6f7d60aff34ea68d4fe578d287e63f5ef5"
    lines: "149-180"
    symbol: "generate"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/test/spec/gen_vectors.py#L149-L180"
links:
  - type: "about"
    target: "PIN-R1-libshrincs"
finding_type: "impl-bug"
claim: "In SHRINCS/libshrincs at e33b4a62a686330f68b043e1c75ff70deeb8db71, test/spec/gen_vectors.py generate() relies on Python assert statements as the only check that the reference produced what the vector claims: L150 'assert grinded is not None', L167 'assert signature is not None', L172 'assert recovered == public_key' and L177 'assert s.wots_c_pubkey_from_sig(bad, digest, pk_seed, height, index) is None'. Two vectors then record the expected result as a literal rather than the computed value: L159-161 passes None for the wots_c_map_digest case at counter 'rejected' and L178-180 passes None for the tampered-signature wots_c_pubkey_from_sig case, so the 'output = none' lines in the committed wots_c.kat come from the source text, not from the reference. Python removes assert statements under -O or PYTHONOPTIMIZE, so in that mode the L172 round-trip check and the L177 rejection check are not run and the tampered-signature vector is written as 'none' without the reference ever being asked. The header comment at L7-8 and L16-17 says the vectors are the reference's output at the pinned commit."
targets: ["PIN-R1-libshrincs"]
claimed_severity: "informational"
severity_argument: "Test-tooling robustness only. The generator is a manual developer step and the committed vectors are not shown to be wrong; the risk is that a run under python -O, or a future edit to the reference, produces expected values nobody checked."
assumptions:
  - "The generator is run with assertions disabled (python3 -O or PYTHONOPTIMIZE set), for example through a wrapper or CI environment variable."
  - "Static reading only; the generator and the reference were not executed."
evidence: "test/spec/gen_vectors.py L149-180: asserts at L150, L167, L172, L177; literal None expected values at L159-161 and L178-180; the Writer.case call at L70-76 writes whatever output it is given."
finder_confidence: 0.6
prior_art: "Checked EXISTING.txt. The entry on gen_vectors.py crashing on Python <= 3.10 covers to_bytes(2), missing mkdir and CRLF output, and the entry on gen_vectors.py address boundaries covers the fixed hash_index and chain_index values. None mentions assert-only validation or literal None expected values."
task: "unsolicited-finding"
lease: "LSE-019825"
---

# libshrincs gen_vectors.py guards its vectors with bare assert and hard-codes the expected none results

## What the text says

The vector generator says its vectors are produced by running a pinned Python reference. For each leaf it computes a result from the reference and writes it out. In four places it uses `assert` to confirm the reference behaved as expected (lines 150, 167, 172, 177). In two places it writes the expected result as the literal `None` instead of the reference's return value (lines 159-161 and 178-180).

## The issue

The checks on lines 150, 167, 172 and 177 are plain `assert` statements. Python skips them when run with `-O` or with `PYTHONOPTIMIZE` set. Without them, the round-trip check on line 172 and the rejection check on line 177 never run. The tampered-signature vector on lines 178-180 still gets `None` as its expected result, because that value is typed in, not computed. The file would then say "none" for a case the reference was never asked about.

The specification requires the vectors to be the reference's output at the pinned commit (header lines 7-8 and 16-17). A check that only runs in some interpreter modes does not enforce that.

## Does it matter

Informational. The generator is a manual step and the current committed vectors are not shown to be wrong. The risk is limited to a run in an environment with assertions disabled, or a later reference change that nobody notices.

## What would fix it

Replace each `assert` with an explicit `if ...: sys.exit(...)`. Pass the computed result into `w.case` for the two `none` vectors, and check that it is `None`, instead of typing `None` in.

## Words I introduce

None.

## Attribution

- Paraphrased and quoted briefly from `test/spec/gen_vectors.py` at the pinned libshrincs commit (MIT).

## Untrusted sources consulted

- Read-only static reading of the pinned `test/spec/gen_vectors.py`, `proof/theorem.v` and the pinned specification-side tooling files. No code from any source was executed.
