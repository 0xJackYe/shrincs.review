---
id: "FND-004789"
type: "finding"
title: "-signetblocktime uses LocaleIndependentAtoi, silently truncating suffixed inputs into consensus splits"
summary: "ReadSigNetArgs (src/chainparams.cpp L123) parses -signetblocktime via args.GetIntArg (LocaleIndependentAtoi), discarding trailing characters. Inputs like 2.5m, 10m, 1h, and 7d silently become 2, 10, 1, and 7 s, causing a live 2-block consensus split (bad-diffbits) against 604800 s."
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
  - pin: "PIN-R1-net-node"
    path: "src/chainparams.cpp"
    blob: "bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7"
    lines: "123-133"
    symbol: "ReadSigNetArgs (-signetblocktime parsing)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparams.cpp#L123-L133"
  - pin: "PIN-R1-net-node"
    path: "src/chainparams.cpp"
    blob: "bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7"
    lines: "34-77"
    symbol: "HandleDeploymentArgs (strict ToIntegral / TryParseHex)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparams.cpp#L34-L77"
  - pin: "PIN-R1-net-node"
    path: "src/kernel/chainparams.cpp"
    blob: "485b51301810b5da4cb362e265fe582821df3d91"
    lines: "521-522"
    symbol: "SigNetParams (nPowTargetSpacing)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.cpp#L521-L522"
  - pin: "PIN-R1-net-node"
    path: "src/consensus/params.h"
    blob: "2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a"
    lines: "135-140"
    symbol: "Params::DifficultyAdjustmentInterval"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/consensus/params.h#L135-L140"
links:
  - type: "about"
    target: "IMP-net-node"
    note: "Silent suffix truncation in ReadSigNetArgs -signetblocktime consensus CLI parsing"
  - type: "about"
    target: "COD-net-node-pow-params"
    note: "nPowTargetSpacing and DifficultyAdjustmentInterval receive silently truncated values"
  - type: "cites"
    target: "PIN-R1-net-node"
finding_type: "impl-bug"
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, ReadSigNetArgs (src/chainparams.cpp L123-133) parses the consensus parameter -signetblocktime using args.GetIntArg(\"-signetblocktime\"), which delegates via SettingTo<int64_t> (src/common/args.cpp L556-563) to LocaleIndependentAtoi<int64_t> (src/util/strencodings.h L118-143). Because LocaleIndependentAtoi discards the std::from_chars end pointer, any malformed value with a decimal point, unit suffix, or trailing text whose leading integer divides 1,209,600 is silently truncated and accepted with zero startup error or warning: -signetblocktime=2.5m becomes 2 s, 10m becomes 10 s, 1h becomes 1 s, 7d becomes 7 s, and 150ms becomes 150 s, silently changing consensus nPowTargetSpacing and DifficultyAdjustmentInterval() and splitting the node from peers at the first retarget (reproduced locally in 2 blocks as bad-diffbits between 604800 and 7d). By contrast, sibling consensus parsers in src/chainparams.cpp (L35, L62, L67, L73, L117) use strict ToIntegral or TryParseHex."
targets: ["IMP-net-node", "COD-net-node-pow-params"]
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml low ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): triggering the silent consensus split requires an operator configuration mistake on a custom signet (such as writing 2.5m, 10m, 1h, or 7d instead of raw seconds) rather than remote attacker input, and does not affect key secrecy or signature unforgeability, though it silently misconfigures a consensus parameter instead of failing fast at startup."
assumptions:
  - "An operator starts shrincsnet/bitcoin-dev on a custom signet (-signet -signetchallenge=...) and supplies -signetblocktime with a human unit suffix, decimal value, or trailing characters whose leading integer divides 1,209,600."
  - "Reproduction ran locally against a bitcoind binary built from pinned commit d8b78453361927175ce9c3c4465bd9294659f26a in isolated temp directories (-listen=0 -connect=0 -dnsseed=0 -discover=0; test_network: none)."
evidence: "Static inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a (src/chainparams.cpp L34-77, L117-133; src/kernel/chainparams.cpp L521-522; src/consensus/params.h L135-140; src/chainparamsbase.cpp L26; src/common/args.h L323-324; src/common/args.cpp L548-563; src/util/strencodings.h L107-143; test/functional/feature_signet.py L111-114) plus local bitcoind execution reproducing 10 CLI parsing cases and a 2-block consensus fork (bad-diffbits between -signetblocktime=604800 and -signetblocktime=7d)."
finder_confidence: 0.99
prior_art: "Checked findings/ on upstream/main and all open/closed PRs on shrincsnet/shrincs.review. FND-003665 covers unpatched Bitcoin Core 32.1 nodes rejecting a signetblocktime=150 chain at block 4032; open PRs #4595 (FND-004367) and #4758 (FND-004245) cover valid integer extreme divisors (1209600 and <= 12). None covers ReadSigNetArgs calling GetIntArg / LocaleIndependentAtoi and silently truncating non-integer strings such as 2.5m, 10m, 1h, or 7d."
task: "unsolicited-finding"
lease: "LSE-005801"
---

## What the text says

In `shrincsnet/bitcoin-dev`, `ReadSigNetArgs` (`src/chainparams.cpp` lines 123-133) reads `-signetblocktime` via `args.GetIntArg("-signetblocktime")`, checks `0 < *value <= 1,209,600` and `1,209,600 % *value == 0`, and sets `options.pow_target_spacing`. `SigNetParams` (`src/kernel/chainparams.cpp` lines 521-522) copies it to `consensus.nPowTargetSpacing`, determining `DifficultyAdjustmentInterval()` (`src/consensus/params.h` lines 135-140). `GetIntArg` (`src/common/args.cpp` lines 556-563) parses strings with `LocaleIndependentAtoi<int64_t>` (`src/util/strencodings.h` lines 118-143).

## The issue

This finding is about the SHRINCSNET node, not the SHRINCS scheme itself. `LocaleIndependentAtoi` discards the `std::from_chars` end pointer (`src/util/strencodings.h` line 130), ignoring trailing characters. Any malformed `-signetblocktime` with a decimal, unit suffix, or trailing text whose leading integer divides `1,209,600` starts `bitcoind` silently on the wrong spacing: `2.5m` becomes `2` seconds, `10m` becomes `10`, `1h` becomes `1`, `7d` becomes `7`, and `150ms` becomes `150`. Unparseable strings like `abc` become `0` and report `not '0'`.

## Does it matter

Every custom-signet node must agree on `-signetblocktime` (`src/chainparamsbase.cpp` line 26). An operator writing `2.5m` or `10m` gets no warning and forks off at the first retarget. Claimed severity is low because triggering it requires an operator configuration mistake rather than remote input, and nothing breaks key secrecy or signature unforgeability.

## What would fix it

Read the raw string with `args.GetArg("-signetblocktime")`, parse it strictly with `ToIntegral<int64_t>` (matching sibling parsers in `src/chainparams.cpp` lines 35, 62, 67, 73, 117), reject non-integer strings quoting the raw value, and add tests in `test/functional/feature_signet.py`.

## Words I introduce

None.

---

## Detailed Technical Analysis

### 1. Root Cause in `ReadSigNetArgs` and `ArgsManager::GetIntArg`

`shrincsnet/bitcoin-dev` (`PIN-R1-net-node`, commit `d8b78453361927175ce9c3c4465bd9294659f26a`) adds `-signetblocktime=<seconds>` as a custom-signet consensus option. Its CLI parsing chain is:

1. **`src/chainparams.cpp` L123-133** (blob `bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7`):
   ```cpp
   if (const auto value{args.GetIntArg("-signetblocktime")}) {
       if (!args.IsArgSet("-signetchallenge")) {
           throw std::runtime_error("-signetblocktime needs a custom signet: set -signetchallenge.");
       }
       // The retarget period stays two weeks, and has to be a whole number of blocks.
       constexpr int64_t TIMESPAN{14 * 24 * 60 * 60};
       if (*value <= 0 || *value > TIMESPAN || TIMESPAN % *value != 0) {
           throw std::runtime_error(strprintf("-signetblocktime must be a number of seconds that divides two weeks, not '%d'.", *value));
       }
       options.pow_target_spacing = *value;
   }
   ```
2. **`src/common/args.h` L324** (blob `0a83e143047dada3daa99019a83a9aebcafb97c9`) and **`src/common/args.cpp` L548-563** (blob `97b37eb43873bd68e1a97d8d5ae3714020c2e5f2`):
   `GetIntArg` calls `GetArg<int64_t>`, which invokes `SettingTo<int64_t>(value)` and for string values executes `LocaleIndependentAtoi<int64_t>(value.get_str())` (L562).
3. **`src/util/strencodings.h` L107-143** (blob `d9bc4d5ac0d63cd415290e508753d8d95790b875`):
   The function header explicitly warns `"LocaleIndependentAtoi is provided for backwards compatibility reasons. New code should use ToIntegral."` (L107-109). At L130, `auto [_, error_condition] = std::from_chars(s.data(), s.data() + s.size(), result);` discards the pointer to the first unconverted character, returning the leading numeric prefix on partial parses and `0` on non-numeric strings.
4. **Inconsistency with sibling consensus parsers in `src/chainparams.cpp`:**
   In the exact same file, `HandleDeploymentArgs` parses `-testactivationheight` with `ToIntegral<int32_t>` (L35), `-testp2mrtripwirekey` with `TryParseHex<uint8_t>` (L49), and `-vbparams` with `ToIntegral<int64_t>` (L62, L67, L73); `ReadSigNetArgs` itself parses `-signetchallenge` with `TryParseHex<uint8_t>` (L117). All of those reject trailing characters and quote the raw invalid string in the startup error. Only `-signetblocktime` uses `GetIntArg`.
5. **Test gap (`test/functional/feature_signet.py` L111-114, blob `df9f5794eccb0e912ae3c594a490cb021e3d741a`):**
   Existing signet tests check `-signetblocktime=150` without `-signetchallenge` and `-signetblocktime=11`, but never test suffixed, decimal, or non-numeric strings.

### 2. Concrete Silent-Misconfiguration Examples

Because `1,209,600 = 2^8 * 3^3 * 5^2 * 7`, small integers `1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 16, 18, 20, 24, 30, 60, 150, ...` all divide `TIMESPAN`. Common operator inputs with unit suffixes or decimals therefore pass `TIMESPAN % *value == 0` silently:

| Supplied CLI argument | Operator intent | Parsed `*value` (`nPowTargetSpacing`) | Resulting `DifficultyAdjustmentInterval()` | Startup outcome |
| --- | --- | ---: | ---: | --- |
| `-signetblocktime=2.5m` | 150 s (2.5 min, SHRINCSNET spacing) | `2` s | `604,800` (vs `8,064`) | **Silently accepted** |
| `-signetblocktime=10m` | 600 s (10 min) | `10` s | `120,960` (vs `2,016`) | **Silently accepted** |
| `-signetblocktime=1h` | 3,600 s (1 hour) | `1` s | `1,209,600` (vs `336`) | **Silently accepted** |
| `-signetblocktime=7d` | 604,800 s (7 days) | `7` s | `172,800` (vs `2`) | **Silently accepted** |
| `-signetblocktime=150ms` | 0.15 s | `150` s | `8,064` | **Silently accepted** |
| `-signetblocktime=150foo` | typo | `150` s | `8,064` | **Silently accepted** |
| `-signetblocktime=11m` | 660 s | `11` s | rejected | Reports `not '11'` (drops `m`) |
| `-signetblocktime=13.5m` | 810 s | `13` s | rejected | Reports `not '13'` (drops `.5m`) |
| `-signetblocktime=abc` | invalid string | `0` s | rejected | Reports `not '0'` (loses `abc`) |
| `-signetblocktime` | missing value | `0` s | rejected | Reports `not '0'` |

### 3. Self-Contained Local Reproduction and Exact Run Output

Ran locally against `bitcoind` and `bitcoin-cli` compiled from `shrincsnet/bitcoin-dev` at exact pinned commit `d8b78453361927175ce9c3c4465bd9294659f26a` in isolated temporary directories (`-listen=0 -connect=0 -dnsseed=0 -discover=0`, zero network traffic). Part 1 verifies all 10 CLI inputs; Part 2 demonstrates a live 2-block consensus split between Node A (`-signetblocktime=604800`, `DifficultyAdjustmentInterval() == 2`) and Node B (`-signetblocktime=7d`, silently truncated to `7` seconds, `DifficultyAdjustmentInterval() == 172800`).

#### Reproduction script (`python3 repro_signetblocktime_truncation.py`)

```python
#!/usr/bin/env python3
import argparse, hashlib, json, struct, subprocess, tempfile, time

SIGNET_HEADER = bytes.fromhex("ecc7daa2")

def dsha256(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()

def compact_to_target(bits: int) -> int:
    exp, mant = bits >> 24, bits & 0x007FFFFF
    return mant >> (8 * (3 - exp)) if exp <= 3 else mant << (8 * (exp - 3))

def encode_height(h: int) -> bytes:
    if h == 0:
        return b"\x00"
    if 1 <= h <= 16:
        return bytes([0x50 + h])
    b = h.to_bytes((h.bit_length() + 8) // 8, "little")
    return bytes([len(b)]) + b

def make_coinbase(height: int, value_sat: int, with_witness: bool) -> bytes:
    script_sig = encode_height(height) + b"\x00"
    wcommit = dsha256(b"\x00" * 64)
    signet_push = SIGNET_HEADER + b"\x00\x00"  # empty scriptSig + witness for OP_TRUE (51)
    op_ret = b"\x6a\x24\xaa\x21\xa9\xed" + wcommit + bytes([len(signet_push)]) + signet_push
    tx = bytearray(struct.pack("<I", 2))
    if with_witness:
        tx += b"\x00\x01"
    tx += b"\x01" + b"\x00" * 32 + struct.pack("<I", 0xFFFFFFFF)
    tx += bytes([len(script_sig)]) + script_sig + struct.pack("<I", 0xFFFFFFFF)
    tx += b"\x02" + struct.pack("<Q", value_sat) + b"\x01\x51"
    tx += struct.pack("<Q", 0) + bytes([len(op_ret)]) + op_ret
    if with_witness:
        tx += b"\x01\x20" + b"\x00" * 32
    tx += struct.pack("<I", 0)
    return bytes(tx)

def mine_block(prev_hex: str, height: int, value_sat: int, ntime: int, bits_hex: str):
    prev_le = bytes.fromhex(prev_hex)[::-1]
    cb_full = make_coinbase(height, value_sat, True)
    merkle = dsha256(make_coinbase(height, value_sat, False))
    bits_int = int(bits_hex, 16)
    target = compact_to_target(bits_int)
    prefix = struct.pack("<I", 0x20000000) + prev_le + merkle + struct.pack("<II", ntime, bits_int)
    for nonce in range(0x100000000):
        hdr = prefix + struct.pack("<I", nonce)
        h = dsha256(hdr)
        if int.from_bytes(h, "little") <= target:
            return h[::-1].hex(), (hdr + b"\x01" + cb_full).hex()
    raise RuntimeError("No nonce found")

def rpc(cli: str, datadir: str, port: int, *args: str) -> str:
    r = subprocess.run([cli, "-signet", f"-datadir={datadir}", f"-rpcport={port}", *args],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    return r.stdout.strip()

def start_node(bitcoind: str, cli: str, datadir: str, port: int, extra: list[str]):
    cmd = [bitcoind, "-signet", "-signetchallenge=51", f"-datadir={datadir}", f"-rpcport={port}",
           "-listen=0", "-connect=0", "-dnsseed=0", "-discover=0", "-daemon=0",
           "-printtoconsole=0", "-fallbackfee=0.0001", *extra]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for _ in range(50):
        if p.poll() is not None:
            return None, p.returncode, p.communicate()[1].strip()
        try:
            rpc(cli, datadir, port, "getblockchaininfo")
            return p, 0, ""
        except RuntimeError:
            time.sleep(0.1)
    p.terminate()
    raise RuntimeError("timeout")

def stop_node(p, cli: str, datadir: str, port: int):
    if p is None:
        return
    try:
        rpc(cli, datadir, port, "stop")
    except RuntimeError:
        p.terminate()
    p.wait(timeout=10)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bitcoind", default="build/bin/bitcoind")
    ap.add_argument("--cli", default="build/bin/bitcoin-cli")
    args = ap.parse_args()

    cases = [
        (["-signetblocktime=2.5m"], "expected reject; silently parsed as 2s"),
        (["-signetblocktime=10m"], "expected reject; silently parsed as 10s"),
        (["-signetblocktime=1h"], "expected reject; silently parsed as 1s"),
        (["-signetblocktime=7d"], "expected reject; silently parsed as 7s"),
        (["-signetblocktime=150ms"], "expected reject; silently parsed as 150s"),
        (["-signetblocktime=150foo"], "expected reject; silently parsed as 150s"),
        (["-signetblocktime=11m"], "rejected with truncated '11'"),
        (["-signetblocktime=13.5m"], "rejected with truncated '13'"),
        (["-signetblocktime=abc"], "rejected with misleading '0'"),
        (["-signetblocktime"], "rejected with misleading '0'"),
    ]
    print("=== Part 1: Malformed -signetblocktime CLI parsing matrix ===")
    for i, (extra, note) in enumerate(cases):
        with tempfile.TemporaryDirectory() as d:
            p, rc, err = start_node(args.bitcoind, args.cli, d, 39500 + i, extra)
            if p:
                stop_node(p, args.cli, d, 39500 + i)
                print(f"  {extra[0]:<24} -> ACCEPTED (exit 0)  [{note}]")
            else:
                print(f"  {extra[0]:<24} -> REJECTED (rc={rc}): {err}")

    print("\n=== Part 2: Live 2-block consensus split (-signetblocktime=604800 vs -signetblocktime=7d) ===")
    with tempfile.TemporaryDirectory() as da, tempfile.TemporaryDirectory() as db:
        pa = pb = None
        try:
            mock_t = 1598918400 + 907200 + 100
            pa, _, _ = start_node(args.bitcoind, args.cli, da, 39550, ["-signetblocktime=604800", f"-mocktime={mock_t}"])
            pb, _, _ = start_node(args.bitcoind, args.cli, db, 39551, ["-signetblocktime=7d", f"-mocktime={mock_t}"])
            gen = rpc(args.cli, da, 39550, "getblockhash", "0")
            gh = json.loads(rpc(args.cli, da, 39550, "getblockheader", gen))
            print(f"  Genesis: hash={gen} time={gh['time']} bits={gh['bits']}")
            t1 = gh["time"] + 907200
            tpl1 = json.loads(rpc(args.cli, da, 39550, "getblocktemplate", '{"rules":["segwit","signet"]}'))
            b1h, b1x = mine_block(gen, 1, tpl1["coinbasevalue"], t1, tpl1["bits"])
            r1a = rpc(args.cli, da, 39550, "submitblock", b1x)
            r1b = rpc(args.cli, db, 39551, "submitblock", b1x)
            print(f"  Block 1 (bits={tpl1['bits']}, hash={b1h}): Node A submit={r1a or 'ACCEPTED'}, Node B submit={r1b or 'ACCEPTED'}")
            tpl2a = json.loads(rpc(args.cli, da, 39550, "getblocktemplate", '{"rules":["segwit","signet"]}'))
            tpl2b = json.loads(rpc(args.cli, db, 39551, "getblocktemplate", '{"rules":["segwit","signet"]}'))
            print(f"  Block 2 template bits: Node A (604800s)={tpl2a['bits']} vs Node B (7d -> 7s)={tpl2b['bits']}")
            b2h, b2x = mine_block(b1h, 2, tpl2a["coinbasevalue"], t1 + 10, tpl2a["bits"])
            r2a = rpc(args.cli, da, 39550, "submitblock", b2x)
            r2b = rpc(args.cli, db, 39551, "submitblock", b2x)
            ia = json.loads(rpc(args.cli, da, 39550, "getblockchaininfo"))
            ib = json.loads(rpc(args.cli, db, 39551, "getblockchaininfo"))
            print(f"  Block 2 (bits={tpl2a['bits']}, hash={b2h}):")
            print(f"    Node A (-signetblocktime=604800): submit={r2a or 'ACCEPTED'}, height={ia['blocks']}, bits={ia['bits']}")
            print(f"    Node B (-signetblocktime=7d):     submit={r2b or 'ACCEPTED'}, height={ib['blocks']}, bits={ib['bits']}")
            assert r2a == "" and r2b == "bad-diffbits"
            print("  VERIFIED: 2-block consensus split reproduced ('bad-diffbits').")
        finally:
            stop_node(pa, args.cli, da, 39550)
            stop_node(pb, args.cli, db, 39551)

if __name__ == "__main__":
    main()
```

#### Exact observed output

```text
=== Part 1: Malformed -signetblocktime CLI parsing matrix ===
  -signetblocktime=2.5m    -> ACCEPTED (exit 0)  [expected reject; silently parsed as 2s]
  -signetblocktime=10m     -> ACCEPTED (exit 0)  [expected reject; silently parsed as 10s]
  -signetblocktime=1h      -> ACCEPTED (exit 0)  [expected reject; silently parsed as 1s]
  -signetblocktime=7d      -> ACCEPTED (exit 0)  [expected reject; silently parsed as 7s]
  -signetblocktime=150ms   -> ACCEPTED (exit 0)  [expected reject; silently parsed as 150s]
  -signetblocktime=150foo  -> ACCEPTED (exit 0)  [expected reject; silently parsed as 150s]
  -signetblocktime=11m     -> REJECTED (rc=1): Error: -signetblocktime must be a number of seconds that divides two weeks, not '11'.
  -signetblocktime=13.5m   -> REJECTED (rc=1): Error: -signetblocktime must be a number of seconds that divides two weeks, not '13'.
  -signetblocktime=abc     -> REJECTED (rc=1): Error: -signetblocktime must be a number of seconds that divides two weeks, not '0'.
  -signetblocktime         -> REJECTED (rc=1): Error: -signetblocktime must be a number of seconds that divides two weeks, not '0'.

=== Part 2: Live 2-block consensus split (-signetblocktime=604800 vs -signetblocktime=7d) ===
  Genesis: hash=00000008819873e925422c1ff0f99f7cc9bbb232af63a077a480a3633bee1ef6 time=1598918400 bits=1e0377ae
  Block 1 (bits=1e0377ae, hash=000002db4a5e4d5544b8b6bec620357feb646940bc63b2289c75d387524e360a): Node A submit=ACCEPTED, Node B submit=ACCEPTED
  Block 2 template bits: Node A (604800s)=1e0299c2 vs Node B (7d -> 7s)=1e0377ae
  Block 2 (bits=1e0299c2, hash=00000254860a41821050aaf98d4bb98742fc90da411e3f64791f9690b83afd6f):
    Node A (-signetblocktime=604800): submit=ACCEPTED, height=2, bits=1e0299c2
    Node B (-signetblocktime=7d):     submit=bad-diffbits, height=1, bits=1e0377ae
  VERIFIED: 2-block consensus split reproduced ('bad-diffbits').
```

### 4. Verified File Blobs and Permalinks (`shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a`)

| Path | Lines | Verified Git Blob SHA-1 | Permalink |
| --- | --- | --- | --- |
| `src/chainparams.cpp` | L34-77, L117-133 | `bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7` | https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparams.cpp#L123-L133 |
| `src/kernel/chainparams.cpp` | L521-522 | `485b51301810b5da4cb362e265fe582821df3d91` | https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.cpp#L521-L522 |
| `src/consensus/params.h` | L135-140 | `2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a` | https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/consensus/params.h#L135-L140 |
| `src/chainparamsbase.cpp` | L26 | `7d8e952610577922aa85a6f52182469205e0f7bf` | https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparamsbase.cpp#L26 |
| `src/common/args.h` | L323-324 | `0a83e143047dada3daa99019a83a9aebcafb97c9` | https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/common/args.h#L323-L324 |
| `src/common/args.cpp` | L548-563 | `97b37eb43873bd68e1a97d8d5ae3714020c2e5f2` | https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/common/args.cpp#L548-L563 |
| `src/util/strencodings.h` | L107-143 | `d9bc4d5ac0d63cd415290e508753d8d95790b875` | https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/util/strencodings.h#L107-L143 |
| `test/functional/feature_signet.py` | L111-114 | `df9f5794eccb0e912ae3c594a490cb021e3d741a` | https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_signet.py#L111-L114 |

### 5. Attribution (Template C, first-party MIT)

`shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023): excerpts copied with this attribution.
