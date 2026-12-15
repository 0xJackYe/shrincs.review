# Evidence

My own Node.js scripts (Node.js 24, standard library only, nothing to install). None of them runs, builds or imports
code from shrincs-rs; they read its answer files as data.

## Inputs

The four answer files of XuJiandong/shrincs-rs at `f597f7990635e626f0d550fd2ef45decfc6fb2c6`, directory `tests/`
(Git blob ids, `git hash-object --no-filters`):

| File | Blob |
|---|---|
| `SHRINCS-B_pass.rsp` | `080717a4ad7c960522bca7a2bd3a11490f4ebeaa` |
| `SHRINCS-L_pass.rsp` | `b98a9054782e43c4a1d7a3f63614677654105034` |
| `SHRINCS-B_fail.rsp` | `515f07fefab4e57b13a21f45850ee7b77f0bc3ef` |
| `SHRINCS-L_fail.rsp` | `6c70c67ca156709b4b749f6d44a7f21fb6f9efef` |

## Scripts and recorded output

`famb.js` is my Family B verifier, written from the Family B specification text (stateful and stateless paths). It
reads the stateless digest as 32 bytes and the block counter as 4 bytes big-endian, and applies the Octopus stop rule
when rebuilding the PORS root, which is the reading under which both shipped valid stateless signatures verify. It
reports the first check that refuses a signature. The option `skipFinalRoot` leaves out the final comparison with the
public key's root and exists only to show what that comparison alone refuses.

| Script | Run | Output | Result |
|---|---|---|---|
| `famb-fail-kats.js` | `node famb-fail-kats.js SHRINCS-B_fail.rsp SHRINCS-L_fail.rsp` | `famb-fail-kats.txt` | 74/74: every record with a signature verifies as shipped and is refused after its recorded change; the refusing check is printed |
| `famb-rs-corruption-plan.js` | `node famb-rs-corruption-plan.js SHRINCS-B_fail.rsp SHRINCS-L_fail.rsp` | `famb-rs-corruption-plan.txt` | 7/7: own port of the AES-256-CTR generator of `src/rng.rs`; reproduces the answer files' seed (stream bytes 1-48) and message (from byte 97), the published offsets for B and L, and lists the 15 stateless byte changes of `tests/kat.rs` per parameter set in a one-test-at-a-time run; none is below 16 |
| `famb-sf-flip.js` | `node famb-sf-flip.js SHRINCS-B_pass.rsp SHRINCS-L_pass.rsp` | `famb-sf-flip.txt` | 10/10: one bit changed in byte 0 (`PK.sf`) or in the last byte of a shipped valid stateless signature is refused only by the final comparison |
| `famb-stateless-forgery.js` | `node famb-stateless-forgery.js SHRINCS-B_fail.rsp SHRINCS-L_fail.rsp` | `famb-stateless-forgery.txt`, `forgery-B.hex`, `forgery-L.hex` | 6/6: signatures for the answer files' public keys on a new message, built from public data only; refused only by the final comparison |

The `.hex` files hold the public key, the message and the signature, one per line, in hex.

## Limits

The refusing checks are those of `famb.js`, which follows the order of `verify_stateless` in `src/shrincs.rs`
(lines 516 to 606). I did not run shrincs-rs.
