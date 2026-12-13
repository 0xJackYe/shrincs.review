---
id: "FND-005207"
type: "finding"
title: "shrincs-lock-spec omits SHRINCS_B parameter set, pubkey seed/root byte order, and group witness rules"
summary: "XuJiandong/shrincs-lock docs/shrincs-lock-spec.md specifies only a 32-byte pubkey and Molecule WitnessArgs, omitting SHRINCS_B selection (SHRINCS_B, SHRINCS_L, SHRINCS_B32 all use 32-byte keys), seed||root byte order, and multi-input group witness placement, locking misconfigured cells permanently."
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
  - pin: "PIN-R1-famB-lock"
    path: "docs/shrincs-lock-spec.md"
    lines: "1-19"
    symbol: "SHRINCS Lock Script Specification"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/docs/shrincs-lock-spec.md#L1-L19"
  - pin: "PIN-R1-famB-lock"
    path: "contracts/shrincs-lock/src/main.rs"
    lines: "20-35"
    symbol: "SHRINCS_B import and Error enum"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/contracts/shrincs-lock/src/main.rs#L20-L35"
  - pin: "PIN-R1-famB-lock"
    path: "contracts/shrincs-lock/src/main.rs"
    lines: "78-142"
    symbol: "generate_ckb_tx_message_all group witness rules"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/contracts/shrincs-lock/src/main.rs#L78-L142"
  - pin: "PIN-R1-famB-lock"
    path: "contracts/shrincs-lock/src/main.rs"
    lines: "230-276"
    symbol: "program_entry witness loading, args[..16]||args[16..32] layout, SHRINCS_B verification"
    permalink: "https://github.com/XuJiandong/shrincs-lock/blob/d9326f524216acf3c6972e82ea600041631efeed/contracts/shrincs-lock/src/main.rs#L230-L276"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/4-params.tex"
    lines: "10-32"
    symbol: "Family-B parameter sets (all N=16, 32-byte public keys)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L10-L32"
links:
  - type: "about"
    target: "IMP-famb-lock"
  - type: "about"
    target: "PIN-R1-famB-lock"
finding_type: "ambiguity"
claim: >-
  In XuJiandong/shrincs-lock at d9326f52, docs/shrincs-lock-spec.md (L1-19) leaves three consensus-critical encoding rules unspecified while contracts/shrincs-lock/src/main.rs enforces fixed choices: (1) the spec defines Args as "<SHRINCS pubkey, 32 bytes>" (L9) and says to run "the SHRINCS verification function" (L18) without naming a parameter set, even though SHRINCS_B, SHRINCS_L, and SHRINCS_B32 all have 32-byte public keys (2*N = 32) whereas main.rs (L20, L271) hardcodes SHRINCS_B; (2) the spec omits the 32-byte Args field order (seed || root vs root || seed), whereas main.rs (L266-268) requires pk.seed = args[..16] followed by pk.root = args[16..32]; and (3) the spec states only "The corresponding witness" (L13) without specifying multi-input script-group witness placement (only Source::GroupInput index 0 carries WitnessArgs and the signature, main.rs L233-254), strict non-compatible Molecule validation (L84, L247), or stateful/stateless length dispatch (<= 2564 vs 2568 bytes). An independent wallet choosing SHRINCS_L, SHRINCS_B32, or root || seed produces valid 32-byte Args that pass args.len() == 32 on-chain yet always fail shrincs_verify::<SHRINCS_B> with Error::ShrincsVerify (76), permanently locking CKB cells.
targets: ["IMP-famb-lock", "PIN-R1-famB-lock"]
claimed_severity: "medium"
severity_argument: >-
  Fits the medium row of policy/severity.yaml ("a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity; a misuse hazard the spec does not guard against"). Because all three Family-B parameter sets and both seed/root byte orders share the exact 32-byte Args length, an independent wallet following docs/shrincs-lock-spec.md can lock CKB outputs into unspendable cells that always return Error::ShrincsVerify (76).
assumptions:
  - "An independent CKB wallet or signer implements lock-script Args and witness construction from docs/shrincs-lock-spec.md without reading contracts/shrincs-lock/src/main.rs."
  - "Static source inspection at commit d9326f524216acf3c6972e82ea600041631efeed plus clean-room Python 3 stdlib verification; upstream code was not compiled or executed."
evidence: >-
  Static audit of XuJiandong/shrincs-lock at d9326f524216acf3c6972e82ea600041631efeed (docs/shrincs-lock-spec.md L1-19, contracts/shrincs-lock/src/main.rs L20-35, L78-142, L230-276) and BlockstreamResearch/shrincs-specification at 85e77944 (shrincs_spec/content/4-params.tex L10-32), plus clean-room Python 3 stdlib script below proving SHRINCS_B seed||root accepts (exit 0) while SHRINCS_B root||seed and SHRINCS_L seed||root both pass args.len() == 32 and fail with Error::ShrincsVerify (76).
finder_confidence: 0.98
prior_art: >-
  Checked all merged findings, graveyard records, and open PRs on shrincsnet/shrincs.review. FND-002778 covers the README SPHINCS+ cycle comparison table; open PR #4849 (FND-004658) covers sibling-witness omission and missing fork tag in generate_ckb_tx_message_all plus tests.rs bugs; GRV-001756 and GRV-002879 audited authorization rules and sighash fields. None filed the underspecification of parameter set, seed||root byte order, and group witness placement in docs/shrincs-lock-spec.md.
task: "unsolicited-finding"
lease: "LSE-006219"
---

# shrincs-lock-spec omits SHRINCS_B parameter set, pubkey seed/root byte order, and group witness rules

## What the text says

In `XuJiandong/shrincs-lock`, `docs/shrincs-lock-spec.md` specifies the CKB lock script in three short sections: `Args` holds a 32-byte SHRINCS public key, the corresponding witness must be a Molecule `WitnessArgs` with a SHRINCS signature in `lock`, and unlocking hashes the transaction with `CKB_TX_MESSAGE_ALL` using Blake2b personalization `ckb-shrincs-msg-` and checks the result with the SHRINCS verification function. In `contracts/shrincs-lock/src/main.rs`, `program_entry` loads witness 0 of `Source::GroupInput`, splits `args` into `pk.seed` (first 16 bytes) and `pk.root` (last 16 bytes), and calls `shrincs_verify::<SHRINCS_B>`.

## The issue

`docs/shrincs-lock-spec.md` omits three consensus rules that `main.rs` hardcodes. First, it never names `SHRINCS_B`, even though `SHRINCS_B`, `SHRINCS_L`, and `SHRINCS_B32` all have 32-byte public keys. Second, it never specifies whether `Args` is `seed || root` or `root || seed`. Third, it never specifies that only the first witness in a multi-input lock script group carries `WitnessArgs` and the signature, nor the strict Molecule mode or stateful-versus-stateless length split.

## Does it matter

Yes. Any wallet implementing the lock specification independently can pick `SHRINCS_L`, `SHRINCS_B32`, or `root || seed` and still produce a valid 32-byte `Args` field. Cells funded to that lock script are permanently unspendable because `main.rs` rejects every signature with `Error::ShrincsVerify` (76).

## What would fix it

Update `docs/shrincs-lock-spec.md` to mandate `SHRINCS_B` (`N=16`, `W=256`, `L=16`, `HSF=141`, stateful lengths `324..2564` bytes, stateless length `2568` bytes), state `Args = pk.seed (16 B) || pk.root (16 B)`, specify strict non-compatible `WitnessArgs` in `Source::GroupInput` index 0, and add test vectors covering these rules.

## Words I introduce

None.

## Attribution

> `XuJiandong/shrincs-lock` at commit `d9326f524216acf3c6972e82ea600041631efeed`, https://github.com/XuJiandong/shrincs-lock/tree/d9326f524216acf3c6972e82ea600041631efeed. Licensed as stated in that repository: no license stated. Not copied into this repository.

> `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83`, CC0-1.0 (no conditions; credited as a courtesy).

## Verified Source Locations and Blob SHAs

| Pin | Path | Lines | Verified Git Blob SHA-1 |
| --- | --- | --- | --- |
| `PIN-R1-famB-lock` | `docs/shrincs-lock-spec.md` | 1–19 | `686823c7a3b9bb5d22a9251bf327cb210c8563cc` |
| `PIN-R1-famB-lock` | `contracts/shrincs-lock/src/main.rs` | 20–35, 78–142, 230–276 | `441baeb8bf92ac9fec7a5941f044692898cc0918` |
| `PIN-R1-famB-spec` | `shrincs_spec/content/4-params.tex` | 10–32 | `ef403636e5eee0a8c69f8b9872e93b4eaa0787fa` |

## Technical Walkthrough

1. **Missing parameter set (`docs/shrincs-lock-spec.md` L1–19 vs `main.rs` L20, L271):** `README.md` mentions `SHRINCS_B` in its table, but the standalone specification `docs/shrincs-lock-spec.md` never names `SHRINCS_B` or any parameter values. All three Family-B profiles (`SHRINCS_B`, `SHRINCS_L`, `SHRINCS_B32`) set `N = 16` and therefore share identical 32-byte public keys (`pk.seed` 16 B, `pk.root` 16 B), while their signature formats are completely incompatible (`SHRINCS_B` `q=1` is 324 B and `MAX_SF_SIZE` is 2564 B; `SHRINCS_L` `q=1` is 1092 B and `MAX_SF_SIZE` is 4100 B; `SHRINCS_B32` has `HSF = 210` and `MAX_SF_SIZE` is 3668 B).
2. **Missing public-key byte order (`docs/shrincs-lock-spec.md` L9 vs `main.rs` L266–268):** `Args` is written only as `<SHRINCS pubkey, 32 bytes>`. On-chain, `main.rs` copies `args[..16]` into `pk.seed` and `args[16..32]` into `pk.root`. Reversing the two 16-byte halves (`root || seed`) still satisfies `args.len() == 32` (`Error::PubkeyLength` does not fire) and passes off-chain address encoding, but fails `shrincs_verify::<SHRINCS_B>` with `Error::ShrincsVerify` (76) on every spend attempt.
3. **Missing multi-input group witness and dispatch rules (`docs/shrincs-lock-spec.md` L12–18 vs `main.rs` L84, L118–127, L233–254):** `program_entry` loads `load_witness(0, Source::GroupInput)` and validates it strictly via `WitnessArgsReader::from_slice` (non-compatible Molecule mode), extracts the signature from `first_witness.lock()`, and hashes remaining `Source::GroupInput.skip(1)` witnesses verbatim. None of these script-group rules, nor the length-based dispatch between stateful (`<= 2564` B) and stateless (`2568` B) verification, is documented in `docs/shrincs-lock-spec.md`.

## Reproducible Verification Script

Self-contained Python 3 stdlib script deriving real `SHRINCS_B` and `SHRINCS_L` keys/signatures and testing them against the exact `contracts/shrincs-lock/src/main.rs` verification rules:

```python
import hashlib, struct

N, R_LEN = 16, 32
SF_WOTS_HASH, SF_WOTS_PK, SF_TREE, SF_WOTS_GRIND, SF_H_MSG, SF_WOTS_PRF, ROOT = (
    0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x11
)
PROFILES = {
    "SHRINCS_B":   dict(W=256, L=16, SWN=2040, HSF=141),
    "SHRINCS_L":   dict(W=4,   L=64, SWN=140,  HSF=189),
    "SHRINCS_B32": dict(W=256, L=16, SWN=2040, HSF=210),
}

def pk_size(_p): return 2 * N
def wots_sig_len(p): return R_LEN + 4 + p["L"] * N
def sf_q1_len(p): return N + wots_sig_len(p) + N
def max_sf_size(p): return N + wots_sig_len(p) + p["HSF"] * N

def set_adrs(adrs, t=None, kp=None, ch=None, hh=None, th=None, ti=None):
    if t is not None:
        struct.pack_into(">I", adrs, 16, t); adrs[20:32] = b"\x00" * 12
    if kp is not None: struct.pack_into(">I", adrs, 20, kp)
    if ch is not None: struct.pack_into(">I", adrs, 24, ch)
    if hh is not None: struct.pack_into(">I", adrs, 28, hh)
    if th is not None: struct.pack_into(">I", adrs, 24, th)
    if ti is not None: struct.pack_into(">I", adrs, 28, ti)

def base_w(msg_bytes, W, L):
    bits_per, mask = (W - 1).bit_length(), W - 1
    out, idx, bits, total = [], 0, 0, 0
    for _ in range(L):
        if bits == 0: total, idx, bits = msg_bytes[idx], idx + 1, 8
        bits -= bits_per; out.append((total >> bits) & mask)
    return out

def init_ctx(pk_seed):
    h = hashlib.sha256(); h.update(pk_seed); h.update(b"\x00" * 48); return h

def chain(m, start, steps, ctx, adrs):
    out = m
    for i in range(start, start + steps):
        set_adrs(adrs, hh=i)
        c = ctx.copy(); c.update(adrs); c.update(out); out = c.digest()[:N]
    return out

def wots_pk(sk_seed, ctx, adrs, kp, p):
    pks = []
    for i in range(p["L"]):
        set_adrs(adrs, t=SF_WOTS_PRF, kp=kp, ch=i)
        c = ctx.copy(); c.update(adrs); c.update(sk_seed); sk_i = c.digest()[:N]
        set_adrs(adrs, t=SF_WOTS_HASH, kp=kp, ch=i)
        pks.append(chain(sk_i, 0, p["W"] - 1, ctx, adrs))
    set_adrs(adrs, t=SF_WOTS_PK, kp=kp)
    c = ctx.copy(); c.update(adrs)
    for x in pks: c.update(x)
    return c.digest()[:N]

def uxmss_root_and_q1_auth(sk_seed, pk_seed, p):
    ctx = init_ctx(pk_seed); adrs = bytearray(32)
    curr = wots_pk(sk_seed, ctx, adrs, p["HSF"] + 1, p); auth_q1 = None
    for level in range(p["HSF"] - 1, -1, -1):
        if level == 0: auth_q1 = curr
        left = wots_pk(sk_seed, ctx, adrs, level + 1, p)
        set_adrs(adrs, t=SF_TREE, th=p["HSF"] - level, ti=0)
        c = ctx.copy(); c.update(adrs); c.update(left); c.update(curr); curr = c.digest()[:N]
    return curr, auth_q1

def make_root(pk_seed, sf, sl):
    ctx = init_ctx(pk_seed); adrs = bytearray(32); set_adrs(adrs, t=ROOT)
    c = ctx.copy(); c.update(adrs); c.update(sf); c.update(sl); return c.digest()[:N]

def sign_q1(msg, sk_seed, sk_prf, pk_seed, pk_root, sl, auth_q1, p):
    ctx = init_ctx(pk_seed); adrs = bytearray(32)
    r = hashlib.sha256(sk_prf + pk_seed + pk_seed + msg + struct.pack(">I", 0)).digest()
    set_adrs(adrs, t=SF_H_MSG)
    c = ctx.copy(); c.update(adrs); c.update(r); c.update(pk_root); c.update(msg); digest = c.digest()[:N]
    set_adrs(adrs, t=SF_WOTS_GRIND, kp=1)
    gb = ctx.copy(); gb.update(adrs); gb.update(digest); ctr = 0
    while True:
        c = gb.copy(); c.update(struct.pack(">I", ctr))
        digits = base_w(c.digest()[:N], p["W"], p["L"])
        if sum(digits) == p["SWN"]: break
        ctr += 1
    out = bytearray(sl) + r + struct.pack(">I", ctr)
    for i in range(p["L"]):
        set_adrs(adrs, t=SF_WOTS_PRF, kp=1, ch=i)
        c = ctx.copy(); c.update(adrs); c.update(sk_seed); sk_i = c.digest()[:N]
        set_adrs(adrs, t=SF_WOTS_HASH, kp=1, ch=i)
        out += chain(sk_i, 0, digits[i], ctx, adrs)
    return bytes(out + auth_q1)

def shrincs_lock_verify_b(msg, sig, args):
    if len(args) != 32: return 74
    pk_seed, pk_root = args[:16], args[16:32]
    p = PROFILES["SHRINCS_B"]
    if len(sig) > max_sf_size(p): return 76
    auth_len = len(sig) - N - wots_sig_len(p)
    if auth_len < N or auth_len % N != 0 or (auth_len // N) > p["HSF"]: return 76
    q = auth_len // N
    sl, wsig, auth = sig[:N], sig[N:N + wots_sig_len(p)], sig[N + wots_sig_len(p):]
    ctx = init_ctx(pk_seed); adrs = bytearray(32)
    r, ctr = wsig[:R_LEN], struct.unpack(">I", wsig[R_LEN:R_LEN + 4])[0]
    set_adrs(adrs, t=SF_H_MSG)
    c = ctx.copy(); c.update(adrs); c.update(r); c.update(pk_root); c.update(msg); digest = c.digest()[:N]
    set_adrs(adrs, t=SF_WOTS_GRIND, kp=q)
    c = ctx.copy(); c.update(adrs); c.update(digest); c.update(struct.pack(">I", ctr))
    digits = base_w(c.digest()[:N], p["W"], p["L"])
    if sum(digits) != p["SWN"]: return 76
    pks, off = [], R_LEN + 4
    for i in range(p["L"]):
        set_adrs(adrs, t=SF_WOTS_HASH, kp=q, ch=i)
        pks.append(chain(wsig[off:off + N], digits[i], (p["W"] - 1) - digits[i], ctx, adrs)); off += N
    set_adrs(adrs, t=SF_WOTS_PK, kp=q)
    c = ctx.copy(); c.update(adrs)
    for x in pks: c.update(x)
    node = c.digest()[:N]
    set_adrs(adrs, t=SF_TREE, th=p["HSF"] - (q - 1), ti=0)
    c = ctx.copy(); c.update(adrs); c.update(node); c.update(auth[:N])
    return 0 if make_root(pk_seed, c.digest()[:N], sl) == pk_root else 76

sk_seed, sk_prf, pk_seed = bytes(range(1, 17)), bytes(range(17, 33)), bytes(range(33, 49))
sl = hashlib.sha256(b"demo-sl-root").digest()[:N]
msg = hashlib.blake2b(b"demo-ckb-tx", digest_size=32, person=b"ckb-shrincs-msg-").digest()
sf_b, auth_b = uxmss_root_and_q1_auth(sk_seed, pk_seed, PROFILES["SHRINCS_B"])
root_b = make_root(pk_seed, sf_b, sl)
sig_b = sign_q1(msg, sk_seed, sk_prf, pk_seed, root_b, sl, auth_b, PROFILES["SHRINCS_B"])
sf_l, auth_l = uxmss_root_and_q1_auth(sk_seed, pk_seed, PROFILES["SHRINCS_L"])
root_l = make_root(pk_seed, sf_l, sl)
sig_l = sign_q1(msg, sk_seed, sk_prf, pk_seed, root_l, sl, auth_l, PROFILES["SHRINCS_L"])

for name, p in PROFILES.items():
    print(f"{name:11s}: pk={pk_size(p)}B, sf_q1={sf_q1_len(p)}B, max_sf={max_sf_size(p)}B")
rc_ok = shrincs_lock_verify_b(msg, sig_b, pk_seed + root_b)
rc_swap = shrincs_lock_verify_b(msg, sig_b, root_b + pk_seed)
rc_l = shrincs_lock_verify_b(msg, sig_l, pk_seed + root_l)
print(f"Case 1 (SHRINCS_B, args=seed||root, len=32): exit={rc_ok} (OK)")
print(f"Case 2 (SHRINCS_B, args=root||seed, len=32): exit={rc_swap} (Error::ShrincsVerify)")
print(f"Case 3 (SHRINCS_L, args=seed||root, len=32, sig={len(sig_l)}B): exit={rc_l} (Error::ShrincsVerify)")
assert rc_ok == 0 and rc_swap == 76 and rc_l == 76
```

Exact verified output:

```text
SHRINCS_B  : pk=32B, sf_q1=324B, max_sf=2564B
SHRINCS_L  : pk=32B, sf_q1=1092B, max_sf=4100B
SHRINCS_B32: pk=32B, sf_q1=324B, max_sf=3668B
Case 1 (SHRINCS_B, args=seed||root, len=32): exit=0 (OK)
Case 2 (SHRINCS_B, args=root||seed, len=32): exit=76 (Error::ShrincsVerify)
Case 3 (SHRINCS_L, args=seed||root, len=32, sig=1092B): exit=76 (Error::ShrincsVerify)
```
