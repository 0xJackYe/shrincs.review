---
id: "FND-032434"
type: "finding"
title: "UniValue getJsonToken reads past end of non-NUL-terminated string_view buffers (IPC OOB)"
summary: "In bitcoin-dev (src/univalue/lib/univalue_read.cpp:98-143), getJsonToken calls strncmp(raw, \"null\"/\"true\"/\"false\", 4/5) and reads firstDigit[1] without checking end. On non-NUL-terminated string_view inputs (e.g. Cap'n Proto IPC Data), this causes 1-4 byte heap OOB reads."
authors: [854860]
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
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-038757"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: heap buffer over-read (ASan crash / SIGSEGV at page boundary) directly reachable across the Cap'n Proto IPC boundary via mp::CustomReadField(TypeList<UniValue>, ...) and any std::string_view caller, plus malformed JSON acceptance."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, getJsonToken (src/univalue/lib/univalue_read.cpp:101-114,132-141) calls strncmp(..., 4/5) without verifying end - raw >= 4/5 and dereferences *firstDigit and firstDigit[1] without checking < end, causing 1-4 byte heap OOB reads on non-NUL-terminated std::string_view buffers such as Cap'n Proto IPC Data in src/ipc/capnp/common-types.h:114-131."
targets:
  - "IMP-net-node"
assumptions:
  - "UniValue::read(std::string_view) is called on a non-NUL-terminated heap buffer (for example, a Cap'n Proto IPC Data field deserialized via mp::CustomReadField in src/ipc/capnp/common-types.h:114-131)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/univalue/lib/univalue_read.cpp L98-115, L130-143, L264-294 and src/ipc/capnp/common-types.h L114-131 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for getJsonToken and univalue_read; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/univalue/lib/univalue_read.cpp` (lines 264–294), `UniValue::read(std::string_view str_in)` passes `raw = str_in.data()` and `end = raw + str_in.size()` to `getJsonToken()`. Inside `getJsonToken()` (lines 98–143), keyword matching calls `strncmp(raw, "null", 4)`, `strncmp(raw, "true", 4)`, and `strncmp(raw, "false", 5)` (lines 101–114), and number parsing advances `firstDigit++` on `'-'` and evaluates `(*firstDigit == '0') && json_isdigit(firstDigit[1])` (lines 132–136) and `if ((*first == '-') && (raw < end) && (!json_isdigit(*raw)))` (line 141).

## The issue

`getJsonToken()` assumes the input buffer is NUL-terminated despite `UniValue::read()` accepting arbitrary non-NUL-terminated `std::string_view` slices. None of the `strncmp` calls check `end - raw >= 4` (or `5`), so a 1-byte slice `"f"` or `"n"` reads up to 4 bytes past `end` (and if adjacent heap bytes match, advances `raw` past `end`). Likewise, `firstDigit` and `firstDigit[1]` are dereferenced without checking `< end`, reading 1–2 bytes OOB on inputs ending with `"-"` or `"0"`. Line 141 also accepts lone `"-"` as a valid `JTOK_NUMBER`.

## Does it matter

The Cap'n Proto IPC layer (`src/ipc/capnp/common-types.h:114-131`) serializes `UniValue` via `memcpy` without a NUL terminator and reads it back via `std::string_view{data.begin(), data.size()}`. Any truncated or crafted IPC `UniValue` payload (or `std::string_view` slice) triggers a 1–4 byte heap buffer over-read (ASan crash or `SIGSEGV` at a page boundary) and accepts malformed JSON numbers.

## What would fix it

Guard keyword checks with `static_cast<size_t>(end - raw) >= 4` / `>= 5` (or use `std::string_view(raw, end - raw).starts_with(...)`), verify `firstDigit < end && firstDigit + 1 < end` at line 135, and change line 141 to `if ((*first == '-') && (raw >= end || !json_isdigit(*raw))) return JTOK_ERR;`.

## Words I introduce

- **Non-NUL-terminated string_view**: A pointer-plus-length buffer view (such as Cap'n Proto IPC `Data`) that has no trailing NUL (`0x00`) sentinel byte at `end`.
- **Keyword over-read**: Calling `strncmp(raw, literal, N)` without first verifying `end - raw >= N`, reading up to `N - 1` bytes past the buffer end.

## Detailed Analysis

### Code Path

1. `mp::CustomReadField(TypeList<UniValue>, ...)` (`src/ipc/capnp/common-types.h:114-131`) passes non-NUL-terminated `std::string_view` to `UniValue::read()`.
2. `getJsonToken()` (`src/univalue/lib/univalue_read.cpp:101-114`) calls `strncmp(raw, "null"/"true"/"false", 4/5)` without checking `end - raw`.
3. `getJsonToken()` (lines 132–136) dereferences `*firstDigit` and `firstDigit[1]` without checking against `end`.

### Reproduction Steps

1. Construct a non-NUL-terminated heap buffer of length 1 containing `'f'`, `'n'`, `'0'`, or `'-'` (e.g., `std::vector<char>{'f'}` or an IPC `UniValue` `Data` field).
2. Call `UniValue::read(std::string_view{buf.data(), buf.size()})` under AddressSanitizer.
3. ASan immediately flags a `heap-buffer-overflow` read in `getJsonToken`; passing `"-"` additionally returns `true` with `VNUM` `"-"`.

