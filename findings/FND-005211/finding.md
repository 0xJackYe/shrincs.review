---
id: "FND-005211"
type: "finding"
title: "ledger_shrincs SIGN APDU retains rejected raw_tx, spoofs signed status screen, and skips P1/path checks"
summary: "In DmitriiKJ/ledger_shrincs at 197c36ef, SIGN leaves review_finished true so later non-final chunks flash 'Transaction signed' without signing, keeps rejected/failed raw_tx bytes across sessions, skips chunk 0 and monotonic P1 checks, and accepts empty paths and 0-byte messages."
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
  - pin: "PIN-R1-famB-ledger"
    path: "src/handlers/sign_tx.rs"
    lines: "12-77"
    symbol: "TxContext and handler_sign_tx chunk reassembly and denial handling"
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/blob/197c36ef63aa069c190b3345f74308d382dd31cd/src/handlers/sign_tx.rs#L12-L77"
  - pin: "PIN-R1-famB-ledger"
    path: "src/handlers/sign_tx.rs"
    lines: "126-135"
    symbol: "compute_signature_and_append success-only raw_tx.clear()"
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/blob/197c36ef63aa069c190b3345f74308d382dd31cd/src/handlers/sign_tx.rs#L126-L135"
  - pin: "PIN-R1-famB-ledger"
    path: "src/main.rs"
    lines: "70-107"
    symbol: "Instruction::try_from and show_status_and_home_if_needed"
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/blob/197c36ef63aa069c190b3345f74308d382dd31cd/src/main.rs#L70-L107"
  - pin: "PIN-R1-famB-ledger"
    path: "src/utils.rs"
    lines: "14-30"
    symbol: "Bip32Path::try_from accepting zero-component paths"
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/blob/197c36ef63aa069c190b3345f74308d382dd31cd/src/utils.rs#L14-L30"
links:
  - type: "about"
    target: "IMP-famb-ledger"
  - type: "about"
    target: "PIN-R1-famB-ledger"
finding_type: "impl-bug"
claim: >-
  In DmitriiKJ/ledger_shrincs at 197c36ef, the SIGN APDU state machine across src/handlers/sign_tx.rs (L12-77, L126-135), src/main.rs (L70-107), and src/utils.rs (L14-30) has four coupled defects: (1) ctx.review_finished is set true on approval or denial (sign_tx.rs L66, L69) and is never reset after show_status_and_home_if_needed (main.rs L92-102), so any subsequent non-final chunk SIGN(P1=1..=3, P2=0x80) returns AppSW::Ok and displays the NBGL "Transaction signed" status screen without reviewing or signing anything; (2) ctx.raw_tx.clear() runs only on signing success (sign_tx.rs L134), leaving rejected (AppSW::Deny), overflowed (AppSW::TxWrongLength), or failed (AppSW::TxSignFail / AppSW::CommError) bytes in ctx.raw_tx so subsequent P1 >= 1 chunks silently concatenate onto the rejected payload or trigger persistent TxWrongLength (0xB004) failures; (3) neither a preceding chunk 0 nor monotonic P1 sequencing is enforced, allowing P1 = 1 immediately after boot with an empty Bip32Path and bypassing P1_SIGN_TX_MAX = 3 via up to 510 repeated P1 = 1 chunks; and (4) Bip32Path::try_from accepts [0x00] (0 components) and handler_sign_tx signs empty 0-byte messages (P1 = 1, P2 = 0x00, data = b"").
targets: ["IMP-famb-ledger", "PIN-R1-famB-ledger"]
claimed_severity: "low"
severity_argument: >-
  Fits the low row of policy/severity.yaml ("A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect"). Because ui_display_message still displays the full hex encoding of ctx.raw_tx before signing, these APDU state-machine bugs do not bypass on-device review or break signature unforgeability, but they cause false "Transaction signed" UI feedback on non-signing APDUs, cross-session buffer contamination and TxWrongLength DoS after user denial, P1_SIGN_TX_MAX bypass, and empty-path / empty-message signing.
assumptions:
  - "Host communicates over CLA 0xE0 INS 0x06 (SIGN) APDU sequences against the pinned Ledger Rust app."
  - "Static source inspection at commit 197c36ef63aa069c190b3345f74308d382dd31cd plus clean-room Python 3 state-machine verification; upstream code was not compiled or executed."
evidence: >-
  Static audit of DmitriiKJ/ledger_shrincs at 197c36ef63aa069c190b3345f74308d382dd31cd (src/handlers/sign_tx.rs L12-77, L126-135; src/main.rs L70-107; src/utils.rs L14-30) and clean-room Python 3 stdlib state-machine model below reproducing all four traces: post-deny false "Transaction signed" banner on P1=1 P2=0x80, post-deny raw_tx concatenation and TxWrongLength DoS, 10-chunk P1_SIGN_TX_MAX=3 bypass without chunk 0, and 0-component Bip32Path plus 0-byte message signing.
finder_confidence: 0.99
prior_art: >-
  Checked all merged findings, graveyard records, and open PRs on shrincsnet/shrincs.review. Graveyard null-results GRV-001890 (merged PR #3466) and GRV-002309 (open PR #3932) answered TASK-003884 ("can chunking bypass review or reuse a counter?") as null and noted in passing that P1 order is unchecked, rejected buffers persist, and review_finished stays stale, without filing a finding. No finding records these four coupled APDU state-machine defects and their concrete traces.
task: "unsolicited-finding"
lease: "LSE-006223"
---

# ledger_shrincs SIGN APDU retains rejected raw_tx, spoofs signed status screen, and skips P1/path checks

## What the text says

In `DmitriiKJ/ledger_shrincs`, `Instruction::try_from` in `src/main.rs` accepts `SIGN` (`INS = 6`) with `P1 = 0, P2 = 0x80` for the BIP32 path or `P1 = 1..=3` with `P2 = 0x80` (more) or `P2 = 0x00` (last) for message chunks. `handler_sign_tx` in `src/handlers/sign_tx.rs` resets `TxContext` on `chunk == 0`, buffers up to 510 bytes, shows the review screen on `more == false`, sets `ctx.review_finished = true`, signs on approval, and clears `ctx.raw_tx` at the end of `compute_signature_and_append`.

## The issue

Four state-machine defects arise. First, `ctx.review_finished` is never reset after `show_status_and_home_if_needed`, so later non-final chunks (`P1 = 1..=3, P2 = 0x80`) return `Ok` and flash "Transaction signed" without reviewing or signing. Second, `ctx.raw_tx.clear()` runs only on signing success, so denied, overflowed, or failed payloads remain buffered and concatenate onto later chunks or cause persistent `TxWrongLength` errors. Third, neither `chunk == 0` nor monotonic `P1` ordering is enforced, bypassing `P1_SIGN_TX_MAX = 3`. Fourth, `Bip32Path::try_from` accepts `[0x00]` (zero components) and `handler_sign_tx` signs empty messages.

## Does it matter

Low severity. On-device review still displays the concatenated hex buffer before signing, so approval is not bypassed, but users see false "Transaction signed" screens on buffered chunks and rejected payloads leak across sessions.

## What would fix it

Reset `ctx` (including `raw_tx`, `path`, `review_finished`, and an `expected_chunk` counter) on every terminal or error path, require `chunk == 0` with a non-empty path before `chunk == expected_chunk`, reject empty messages, and clear `review_finished` inside `show_status_and_home_if_needed`.

## Words I introduce

None.

## Attribution

> `DmitriiKJ/ledger_shrincs` at commit `197c36ef63aa069c190b3345f74308d382dd31cd`, https://github.com/DmitriiKJ/ledger_shrincs/tree/197c36ef63aa069c190b3345f74308d382dd31cd. Licensed as stated in that repository: no license stated. Not copied into this repository.

## Verified Source Locations and Blob SHAs

| Pin | Path | Lines | Verified Git Blob SHA-1 |
| --- | --- | --- | --- |
| `PIN-R1-famB-ledger` | `src/handlers/sign_tx.rs` | 12–77, 126–135 | `ad812cb52b0d33daaaf0f13a281c9aafb485665a` |
| `PIN-R1-famB-ledger` | `src/main.rs` | 28–31, 70–107 | `303cccacc554ba08aa9db45b53de040ba847954a` |
| `PIN-R1-famB-ledger` | `src/utils.rs` | 14–30 | `7d04cc87e463b7ec763327ee22525675beace6c0` |

## Technical Walkthrough

1. **Stale `ctx.review_finished` spoofs `"Transaction signed"` (`src/main.rs` L92–102; `src/handlers/sign_tx.rs` L33–37, L66, L69):** `review_finished` is cleared only in `ctx.reset()` (`chunk == 0`). After any approval or denial, `review_finished` remains `true`. When the next APDU is `SIGN(P1=1..=3, P2=0x80)` (`more == true`), `handler_sign_tx` appends bytes and returns `Ok` without invoking `ui_display_message` or `compute_signature_and_append`. `show_status_and_home_if_needed` matches `(SignTx { .. }, AppSW::Ok)` with `tx_ctx.finished() == true` and calls `NbglReviewStatus::new().status_type(StatusType::Transaction).show(comm, true)`.
2. **Residual `ctx.raw_tx` after `Deny` and error paths (`src/handlers/sign_tx.rs` L55–58, L68–71, L126–135):** `ctx.raw_tx.clear()` appears solely at L134 after `response.append(...)` succeeds. A user denial (`AppSW::Deny`), length overflow (`AppSW::TxWrongLength`), signer failure (`AppSW::TxSignFail`), or response overflow (`AppSW::CommError`) leaves the buffered bytes in `ctx.raw_tx`. Any follow-up `P1 >= 1` chunk appends directly onto the stale buffer (concatenating rejected data or causing persistent `0xB004` errors once `stale + new > 510`).
3. **Unchecked `chunk == 0` prerequisite and `P1` ordering (`src/main.rs` L73–79; `src/handlers/sign_tx.rs` L49–62):** `TxContext` stores no `started` flag or `next_chunk` counter. A host can send `P1 = 1` immediately after launch (leaving `ctx.path` empty) or repeat `P1 = 1, P2 = 0x80` up to 510 times, defeating the `P1_SIGN_TX_MAX = 3` framing cap.
4. **Zero-component path and empty message (`src/utils.rs` L20–23; `src/handlers/sign_tx.rs` L55–68):** `data = &[0x00]` satisfies `data[0] * 4 == data.len() - 1` (`0 == 0`), producing `Bip32Path(vec![])`, and `P1 = 1, P2 = 0x00` with `data = b""` proceeds to review and signs a 0-byte payload.

## Reproducible Verification Script

Self-contained Python 3 stdlib model faithfully reproducing the exact `TxContext`, `Instruction::try_from`, `Bip32Path::try_from`, `handler_sign_tx`, and `show_status_and_home_if_needed` transitions:

```python
MAX_TRANSACTION_LEN = 510
P1_SIGN_TX_START, P1_SIGN_TX_MAX = 0x00, 0x03
P2_SIGN_TX_LAST, P2_SIGN_TX_MORE = 0x00, 0x80

class LedgerShrincsStateMachine:
    def __init__(self):
        self.raw_tx = bytearray()
        self.path = []
        self.review_finished = False

    def decode(self, ins, p1, p2):
        if (ins, p1, p2) == (7, 0, 0):
            return ("GenKey", None, None)
        if ins == 6 and ((p1 == P1_SIGN_TX_START and p2 == P2_SIGN_TX_MORE)
                         or (1 <= p1 <= P1_SIGN_TX_MAX and p2 in (P2_SIGN_TX_LAST, P2_SIGN_TX_MORE))):
            return ("SignTx", p1, p2 == P2_SIGN_TX_MORE)
        return ("Err", 0x6A86 if ins in (6, 7) else 0x6D00, None)

    def parse_bip32(self, data):
        if len(data) == 0 or data[0] * 4 != len(data) - 1:
            return None
        return [int.from_bytes(data[1 + 4*i:5 + 4*i], "big") for i in range(data[0])]

    def exchange(self, ins, p1, p2, data, user_approves=True):
        kind, chunk, more = self.decode(ins, p1, p2)
        if kind == "Err":
            return (chunk, None, None)
        signed_payload = None
        if chunk == 0:
            self.raw_tx.clear(); self.path = []; self.review_finished = False
            parsed = self.parse_bip32(data)
            if parsed is None: sw = 0x6700
            else: self.path = parsed; sw = 0x9000
        else:
            if len(self.raw_tx) + len(data) > MAX_TRANSACTION_LEN:
                sw = 0xB004
            else:
                self.raw_tx.extend(data)
                if more: sw = 0x9000
                elif user_approves:
                    self.review_finished = True
                    signed_payload = bytes(self.raw_tx)
                    self.raw_tx.clear()
                    sw = 0x9000
                else:
                    self.review_finished = True
                    sw = 0x6985
        ui_banner = None
        if kind == "SignTx" and sw in (0x6985, 0x9000) and self.review_finished:
            ui_banner = "Transaction signed" if sw == 0x9000 else "Transaction rejected"
        return (sw, signed_payload, ui_banner)

sm = LedgerShrincsStateMachine()
assert sm.exchange(6, 0, 0x80, bytes([1, 0x80, 0, 0, 44])) == (0x9000, None, None)
sw1, _, ui1 = sm.exchange(6, 1, 0x00, b"A" * 300, user_approves=False)
assert sw1 == 0x6985 and ui1 == "Transaction rejected" and len(sm.raw_tx) == 300
sw2, sig2, ui2 = sm.exchange(6, 1, 0x80, b"B" * 10)
assert sw2 == 0x9000 and sig2 is None and ui2 == "Transaction signed" and sm.raw_tx == b"A" * 300 + b"B" * 10
sw3, _, _ = sm.exchange(6, 2, 0x00, b"C" * 250, user_approves=True)
assert sw3 == 0xB004 and len(sm.raw_tx) == 310
sw4, sig4, ui4 = sm.exchange(6, 2, 0x00, b"D" * 10, user_approves=True)
assert sw4 == 0x9000 and sig4 == b"A" * 300 + b"B" * 10 + b"D" * 10

sm2 = LedgerShrincsStateMachine()
for _ in range(9):
    assert sm2.exchange(6, 1, 0x80, b"x")[:2] == (0x9000, None)
sw, sig, _ = sm2.exchange(6, 1, 0x00, b"y", user_approves=True)
assert sw == 0x9000 and sig == b"x" * 9 + b"y" and sm2.path == []

sm3 = LedgerShrincsStateMachine()
assert sm3.exchange(6, 0, 0x80, bytes([0x00])) == (0x9000, None, None) and sm3.path == []
assert sm3.exchange(6, 1, 0x00, b"", user_approves=True)[:2] == (0x9000, b"")

print("Trace 1 (Deny -> stale raw_tx + spoofed UI banner + DoS + concat): VERIFIED")
print(f"  After Deny(300B): sw={hex(sw1)}, ui={ui1!r}, residual_raw_tx={300}B")
print(f"  Intermediate P1=1,P2=0x80 (10B, NO signing): sw={hex(sw2)}, sig={sig2}, ui={ui2!r}, raw_tx_len=310")
print(f"  250B follow-up: sw={hex(sw3)} (TxWrongLength DoS), raw_tx_len=310 retained")
print(f"  Final 10B chunk signed len={len(sig4)}B (includes 300B denied prefix)")
print("Trace 2 (10x P1=1 bypasses P1_SIGN_TX_MAX=3, no chunk 0, empty path=[]): VERIFIED")
print("Trace 3 (chunk 0 data=[0x00] -> path=[], 0-byte msg signed): VERIFIED")
```

Exact verified output:

```text
Trace 1 (Deny -> stale raw_tx + spoofed UI banner + DoS + concat): VERIFIED
  After Deny(300B): sw=0x6985, ui='Transaction rejected', residual_raw_tx=300B
  Intermediate P1=1,P2=0x80 (10B, NO signing): sw=0x9000, sig=None, ui='Transaction signed', raw_tx_len=310
  250B follow-up: sw=0xb004 (TxWrongLength DoS), raw_tx_len=310 retained
  Final 10B chunk signed len=320B (includes 300B denied prefix)
Trace 2 (10x P1=1 bypasses P1_SIGN_TX_MAX=3, no chunk 0, empty path=[]): VERIFIED
Trace 3 (chunk 0 data=[0x00] -> path=[], 0-byte msg signed): VERIFIED
```
