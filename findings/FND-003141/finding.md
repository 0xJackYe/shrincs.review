---
id: "FND-003141"
type: "finding"
title: "p2mr_signet Stored::load opens another wallet, with no error, when the wallet file is cut short or damaged"
summary: "The example wallet's loader treats a missing fourth line as 'no secp256k1 key' and any third line other than 'hybrid' as plain, and has no checksum. A wallet file cut short at a line end, or with a damaged mode line or seed digit, loads as another wallet with no warning."
authors: [4616062]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "98-118"
    symbol: "Stored; unhex"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L98-L118"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "125-157"
    symbol: "Stored::load; Stored::save"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L125-L157"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "169-182"
    symbol: "Stored::descriptor"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L169-L182"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "219-252"
    symbol: "main (init, then load on every other command)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L219-L252"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "PIN-R1-net-wallet"
license: "MIT"
finding_type: "impl-bug"
claim: "Under the condition that <dir>/wallet written by Stored::save in examples/p2mr_signet.rs (shrincsnet/bdk-dev 88a2202a) is later read back incomplete or altered, specifically (a) cut short exactly at the end of its third line, losing the fourth line that holds the secp256k1 secret, (b) with its third line damaged or cut short to anything other than the exact text 'hybrid', or (c) with a seed hex digit changed to another hex digit or a leading digit of a byte changed to '+', Stored::load (L125-137) returns Ok with a different Stored value (secp256k1_secret None, hybrid false, or a different seed byte) instead of an error, so main (L249-252) builds a different descriptor (L169-182) and shows a different address and balance with no warning, contrary to the loader's own error messages for a truncated or malformed file (L127, L129, L112)."
targets:
  - "IMP-net-wallet"
  - "PIN-R1-net-wallet"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions.' No key is exposed and no stateful counter is reused: when the SHRINCS seed is read correctly the signer uses the same key and the same state file, and when a seed digit is misread the SHRINCS key is a different, never-registered key. The effect is that the example opens the wrong wallet silently: coins at the address printed by init are not shown, and the wallet offers a different receive address. Not medium: the file is an example's plain-text seed file on a test signet, and reaching these states needs a crash, an incomplete copy or storage damage. Above informational because the loader already rejects other truncations with an explicit 'truncated wallet file' error, and these cases slip past it."
assumptions:
  - "The wallet file is damaged after init: a crash or power loss before the operating system has written the whole file (Stored::save issues several writes and never syncs, as COV-LSE-001132 notes), an incomplete copy or restore, editing, or storage damage."
  - "For case (a), the wallet was created with --secp256k1, so the saved file has four lines."
evidence: "Code reading at the wallet pin (shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab, examples/p2mr_signet.rs blob 31dd1b092a5ea646e38bfa31f990ca9b59903115). Stored::save L139-157 writes three lines with one writeln! and, only for a secp256k1 wallet, a fourth line with a second writeln!, with no sync_all. Stored::load L125-137: lines one and two go through unhex (exact length check at L112, then u8::from_str_radix per byte at L115); line three is compared with 'hybrid' (L133), any other text giving false; line four is read with lines.next().map(unhex).transpose() (L135), so a missing line gives None and no error; lines after the fourth are never read. Rust's str::lines strips a final CR before LF, so CRLF files load as written. u8::from_str_radix accepts an optional leading '+' (the same rule FND-001133 measured for u64::from_str in this repository's state.rs), so '+a' reads as 0x0a with the length check still passing. Stored::descriptor L169-182 picks one of four descriptor builders from (hybrid, secp256k1 key present), so cases (a) and (b) change the descriptor even when both seeds are intact. Cases that do fail with an error: missing or empty file (L126-127), fewer than three lines (L129), a hex line of the wrong length (L112), a non-hex character (L115). A two-byte UTF-8 character replacing two hex characters at an odd offset makes the slice at L115 fall inside the character and panics: the program stops rather than misreading. No code was built or run; the Rust toolchain is not installed on the operator's machine and was not installed for this. test_network: none."
finder_confidence: 0.85
prior_art: "Searched findings, graveyard and coverage records on main for Stored::load, unhex, from_str_radix, secp256k1_secret and the mode line. FND-001133 covers FileStateStore::read accepting truncated and non-canonical counter files (a different file and parser); it raised this question as a follow-up. COV-LSE-001132 notes that init never syncs the wallet file and says a crash can leave it missing or empty, after which Stored::load fails; it does not consider a file cut short at a line end, which loads without error. FND-000160, GRV-000566 and GRV-000576 cover restoring or missing state files, not the wallet file's parser. GRV-000340 lists the wallet file's secrets for a different question. TASK-900406 asks separately about the mode line alone; this record answers the broader question and includes it as case (b)."
task: "TASK-900338"
lease: "LSE-003989"
---

# p2mr_signet Stored::load opens another wallet, with no error, when the wallet file is cut short or damaged

## What the text says

The bdk-dev example wallet, examples/p2mr_signet.rs, saves its seeds to a plain-text file, `<dir>/wallet` (lines 139-157), and reads it back with `Stored::load` (lines 125-137). The file has two seed lines in hex, a third line that says `hybrid` or `plain`, and, for wallets made with a secp256k1 key, a fourth line holding that key.

## The issue

This is about the SHRINCSNET example wallet, not the SHRINCS scheme. The loader reports a truncated file only when fewer than three lines remain. A file that ends after the third line loads as a wallet without a secp256k1 key. Any third line other than exactly `hybrid`, including `hybrid` cut short, loads as `plain`. There is no checksum, so a seed digit changed to another hex digit, or to `+`, loads as a different seed.

## Does it matter

Each case opens a different wallet with no warning: a different descriptor, address and balance. Coins at the address that `init` printed are not shown, and the secp256k1 key in a lost fourth line is gone for good. No key leaks and no signing counter is reused. I claim low severity.

## What would fix it

Write the file through a temporary file, sync and rename, as the counter store does. On load, require exactly three lines, or four for a secp256k1 wallet, with the mode line being `hybrid` or `plain`. Add a checksum line, and accept only hex digits.

## Words I introduce

None.

## Answer to TASK-900338

**Question:** Does p2mr_signet `Stored::load` silently misread corrupted or truncated wallet files?

**Yes, in three narrow ways; most other damage is caught.** All line numbers refer to `examples/p2mr_signet.rs` at `shrincsnet/bdk-dev` commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (blob `31dd1b09`).

### How the file is written

`Stored::save` (L139-157) opens `<dir>/wallet` with `create_new` and mode 0600. It writes the first three lines (SHRINCS seed in hex, P-521 seed in hex, `hybrid` or `plain`) with one `writeln!` (L146-152), and, for a wallet created with `--secp256k1`, the secp256k1 secret in hex with a second `writeln!` (L153-155). It never calls `sync_all`. `std::fs::File` is unbuffered, so the formatted pieces reach the operating system as separate writes.

### How it is read

`Stored::load` (L125-137):

- Line 1 and line 2 go through `unhex` (L111-118): the length must be exactly twice the byte count (L112), then each pair of characters is parsed with `u8::from_str_radix(_, 16)` (L115).
- Line 3 is compared with the text `"hybrid"` (L133). Anything else, including an empty line, `hybri`, `Hybrid` or a damaged byte, gives `hybrid: false`.
- Line 4 is read with `lines.next().map(unhex).transpose()` (L135). A missing line gives `None` with no error. The comment at L134 explains why: wallets without a secp256k1 key have only three lines.
- Lines after the fourth are never read.

`Stored::descriptor` (L169-182) chooses one of four descriptor builders from `(hybrid, secp256k1 key present)`, and every command except `init` starts by calling `Stored::load` and opening that descriptor (L249-252).

### Cases that load the wrong wallet without an error

| Damage to `<dir>/wallet` | What `Stored::load` returns | Effect |
|---|---|---|
| (a) A four-line file loses its fourth line, cut at the end of line 3 | `secp256k1_secret: None` | Descriptor without the secp256k1 key: another address, balance 0. The secp256k1 secret is random (L233-236), not derived, so it cannot be recovered from the seeds. |
| (b) Line 3 damaged, or cut short (for example `hyb`) | `hybrid: false` | A hybrid wallet opens as a plain one: another descriptor and address. |
| (c) A seed hex digit changed to another hex digit, or the first digit of a byte changed to `+` | A different seed byte | A different SHRINCS or P-521 key, so another descriptor and address. `u8::from_str_radix` accepts a leading `+`, so `+a` reads as `0x0a`, and the length check at L112 still passes. |

Case (a) is the one an ordinary failure can produce: a crash or power loss after `init` has printed the address (L245) but before the operating system has written the last write of the file. COV-LSE-001132 already notes that `init` never syncs this file, but expects such a crash to leave the file missing or empty, which `Stored::load` rejects. A file cut at the end of line 3 is not rejected. Case (b) can come from the same crash cutting line 3 short, since the remaining lines are then gone too.

### Cases that are caught

- A missing or empty file: "no wallet in this directory" (L126-127).
- Fewer than three lines: "truncated wallet file" (L129).
- A hex line of the wrong length, for example a line cut short in the middle: "wrong length in wallet file" (L112).
- A non-hex character in a seed line: a parse error from `from_str_radix` (L115).
- A file saved with Windows line endings: `str::lines` strips the CR, so it loads as written.
- A two-byte UTF-8 character replacing two hex characters at an odd position: the slice at L115 falls inside the character and the program panics. It stops instead of misreading.

### What it does not cause

- **No signing counter reuse.** When the SHRINCS seed reads correctly, the signer uses the same key and the same state file. When a SHRINCS seed digit is misread, the key is different and has no registered state, so it signs statelessly.
- **No key exposure.** Nothing is written or sent because of the damage.

### Suggested fix

1. Save the file the way `FileStateStore::write` saves counters: write to a temporary file, `sync_all`, rename over `wallet`, and sync the directory.
2. Make the format explicit: a first line naming the format and version, the mode line accepted only as `hybrid` or `plain`, and a line count that must match (three, or four when a secp256k1 key is present, recorded in the mode line).
3. Add a final checksum line, for example the first bytes of SHA-256 of the preceding lines, and reject the file if it does not match.
4. In `unhex`, accept only ASCII hex digits (`is_ascii_hexdigit`) before parsing, which removes both the `+` case and the panic.

## Method

I read `examples/p2mr_signet.rs` in full at the pinned commit through the GitHub API. I compared it with the records named under prior art. I did not build or run the code, and used no network other than reading GitHub. The Rust behaviours relied on (`str::lines` stripping a CR before LF; integer `from_str_radix` accepting a leading `+`; slicing a `str` inside a character panicking) are those of the Rust standard library. The `+` rule was also measured for `u64::from_str` in FND-001133's evidence.

## Untrusted sources consulted

Merged records FND-001133, COV-LSE-001132, FND-000160, GRV-000566, GRV-000576 and GRV-000340 on main, and the task text of TASK-900338 and TASK-900406. They were read as data only.
