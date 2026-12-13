---
id: "FND-005973"
type: "finding"
title: "sign_mux_schnorr breaks single-key and multi-cosigner GetKey lookup"
summary: "In bdk-dev and rust-miniscript-dev, update_item_with_descriptor_helper inserts synthetic tap_key_origins for single keys in 0xc2 leaves, while sign_mux_schnorr never falls back from Bip32 to XOnlyPubkey and aborts on GetKeyError::NotSupported, breaking single-key and multi-cosigner signing."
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
task: "unsolicited-finding"
lease: "LSE-007319"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "386-472"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L386-L472"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2090-2105"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2090-L2105"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1158-1174"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1158-L1174"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/key.rs"
    blob: "a343a82c57763069d32664134a1aad17271e18da"
    lines: "519-582"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs#L519-L582"
links:
  - type: "about"
    target: "COD-net-wallet-schnorr"
  - type: "about"
    target: "COD-net-miniscript-psbt-origins"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "PIN-R1-net-wallet"
  - type: "cites"
    target: "PIN-R1-net-miniscript"
finding_type: "impl-bug"
claim: "In shrincsnet/bdk-dev at 88a2202a, sign_mux_schnorr (src/shrincs/signer.rs L436-445) sends only a single KeyRequest per BIP 340 key (Bip32 if xonly is in input.tap_key_origins, else XOnlyPubkey), never falls back from Bip32 to XOnlyPubkey, and immediately aborts via map_err(MuxSchnorrSignError::GetKey)? on any Err. Because shrincsnet/rust-miniscript-dev at 5365f5e1 unconditionally populates tap_key_origins for every 0xc2 MuxLeaf key in update_item_with_descriptor_helper (src/psbt/mod.rs L1158-1174) — including DescriptorPublicKey::Single with a synthetic self-fingerprint and empty path m (src/descriptor/key.rs L535-579) — sign_mux_schnorr silently signs zero keys for KeyMapWrapper holding single/WIF keys, aborts with GetKey(NotSupported) for BTreeMap<XOnlyPublicKey, PrivateKey>, BTreeMap<PublicKey, PrivateKey>, and DescriptorSecretKey::Single on any BDK/miniscript-updated PSBT, and aborts for Xpriv/BTreeSet<Xpriv>/DescriptorSecretKey::XPrv on multi_mux PSBTs whenever an earlier cosigner key lacks a tap_key_origins entry."
targets:
  - "COD-net-wallet-schnorr"
  - "COD-net-miniscript-psbt-origins"
  - "IMP-net-wallet"
  - "IMP-net-miniscript"
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml low ('edge-case non-interoperability with no security effect'). Signing fails or silently skips valid BIP 340 keys in 0xc2 leaves for standard rust-bitcoin and rust-miniscript GetKey providers (single/WIF keys on updated PSBTs and multi-cosigner Xpriv PSBTs), breaking usability and interoperability without causing forgery, key leakage, or state reuse."
assumptions:
  - "PSBT spending a Taproot output with a 0xc2 pk_mux or multi_mux leaf containing at least one BIP 340 key, signed via bdk_wallet::shrincs::sign_mux_schnorr using standard rust-bitcoin 0.32.x or rust-miniscript-dev GetKey providers."
  - "Purely static source inspection of pinned commits 88a2202a and 5365f5e1 plus clean-room stdlib Python 3 verification; no untrusted code executed."
evidence: "Static inspection of shrincsnet/bdk-dev at 88a2202a (src/shrincs/signer.rs L386-472, src/wallet/mod.rs L2090-2105), shrincsnet/rust-miniscript-dev at 5365f5e1 (src/psbt/mod.rs L1158-1174, src/descriptor/key.rs L519-582, src/descriptor/key_map.rs L18-94), rust-bitcoin 0.32.x Psbt::sign_taproot and GetKey implementations, and the inlined clean-room stdlib Python 3 verification script below."
finder_confidence: 0.99
prior_art: "Checked all merged findings, coverage notes, graveyard entries, and open PRs on shrincsnet/shrincs.review. No existing finding or open PR covers the missing Bip32-to-XOnlyPubkey fallback and NotSupported abort in sign_mux_schnorr or its interaction with synthetic tap_key_origins populated by update_item_with_descriptor_helper for DescriptorPublicKey::Single."
---

## What the text says

In `bdk-dev` (`src/shrincs/signer.rs`, lines 394–395), `sign_mux_schnorr` documents that BIP 340 keys in `0xc2` leaves are looked up by the BIP 32 origin in `input.tap_key_origins` or, for keys without an origin, by x-only public key. It accepts any `GetKey` provider from `rust-bitcoin` or `rust-miniscript-dev`.

## The issue

`sign_mux_schnorr` (lines 436–445) matches `input.tap_key_origins.get(xonly)` to issue only one `KeyRequest`, never falls back from `Bip32` to `XOnlyPubkey`, and aborts immediately on `Err`. Meanwhile, `rust-miniscript-dev`'s PSBT updater (`src/psbt/mod.rs`, lines 1158–1174) inserts a synthetic `(self-fingerprint, m)` origin into `tap_key_origins` even for raw single keys (`src/descriptor/key.rs`, lines 535–579).

## Does it matter

On any PSBT updated by BDK or `rust-miniscript-dev`, `sign_mux_schnorr` silently signs zero keys when given `KeyMapWrapper` with a single/WIF key (whose `NotSupported` error is swallowed as `None`), and aborts with `GetKey(NotSupported)` when given a `BTreeMap` of keys or `DescriptorSecretKey::Single`. On a `multi_mux` PSBT where an earlier cosigner key lacks `tap_key_origins`, `Xpriv` and `BTreeSet<Xpriv>` abort with `NotSupported` before signing the caller's own BIP 32 keys.

## What would fix it

In `src/shrincs/signer.rs` (lines 436–445), mirror `bitcoin::Psbt::sign`: when `tap_key_origins` has an entry, try `KeyRequest::Bip32` first and fall back to `KeyRequest::XOnlyPubkey` on `Ok(None)` or `Err`, skipping the key if neither lookup returns a secret key instead of aborting on `NotSupported`.

## Words I introduce

None.

---

## Technical Analysis

### 1. Synthetic `tap_key_origins` for Raw Single Keys in `rust-miniscript-dev`

When BDK builds or updates a PSBT (`src/wallet/mod.rs` L2097–2099), it invokes `psbt.update_input_with_descriptor(index, &desc)`. In `rust-miniscript-dev`, `update_item_with_descriptor_helper` (`src/psbt/mod.rs` L1158–1174) iterates over every BIP 340 key in a `TapLeaf::Mux` leaf and unconditionally inserts an entry into `input.tap_key_origins`:

- Key: `pk_derived.to_x_only_pubkey()`
- Value: `(vec![], (xpk.master_fingerprint(), xpk_full_derivation_path))`

For `DescriptorPublicKey::Single` without an explicit `[fingerprint/path]` origin (for example, raw x-only keys or WIF keys in `tr(INT, pk_mux(KEY))` or `multi_mux(...)`), `DescriptorPublicKey::master_fingerprint` (`src/descriptor/key.rs` L535–552) synthesizes a 4-byte `XKeyIdentifier` fingerprint from the single public key itself, and `DescriptorPublicKey::full_derivation_path` (`src/descriptor/key.rs` L573–579) returns `Some(DerivationPath::from(vec![]))` (`m`). Every BIP 340 key in a BDK/miniscript-updated PSBT therefore has a `Some` entry in `input.tap_key_origins`, even when it has no BIP 32 origin.

### 2. Single-Attempt Dispatch and Immediate Error Abort in `sign_mux_schnorr`

In `bdk-dev` (`src/shrincs/signer.rs` L436–445), `sign_mux_schnorr` resolves each `MuxKey::Schnorr(xonly)` as follows:

1. If `input.tap_key_origins.get(xonly)` is `Some((_, source))`, it issues ONLY `KeyRequest::Bip32(source.clone())`.
2. Only if `tap_key_origins.get(xonly)` is `None` does it issue `KeyRequest::XOnlyPubkey(*xonly)`.
3. It immediately propagates any `Err` via `.map_err(MuxSchnorrSignError::GetKey)?`, aborting the entire `sign_mux_schnorr` call across all remaining keys and inputs.

By contrast, `rust-bitcoin` 0.32.x's `Psbt::sign_taproot` (`bitcoin/src/psbt/mod.rs` L421–430) tries `KeyRequest::Bip32(key_source.clone())`, falls back to `KeyRequest::XOnlyPubkey(xonly)` whenever the first call returns `Ok(None)` or `Err(_)`, and executes `continue` if neither yields a key.

### 3. Three Concrete Failure Modes Across Standard `GetKey` Providers

Inspecting the standard `GetKey` implementations in `rust-bitcoin` 0.32.x and `shrincsnet/rust-miniscript-dev` ([`src/descriptor/key_map.rs` L18–94](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key_map.rs#L18-L94)):

1. **Silent 0-key sign for `KeyMapWrapper` holding `DescriptorSecretKey::Single`**:
   On any BDK/miniscript-updated PSBT, `tap_key_origins.get(xonly)` returns `Some` (synthetic `(self_fp, m)`). `sign_mux_schnorr` sends `KeyRequest::Bip32`. `DescriptorSecretKey::Single::get_key` (`key_map.rs` L49–54) delegates to `BTreeMap<PublicKey, PrivateKey>::get_key`, which returns `Err(GetKeyError::NotSupported)` for `KeyRequest::Bip32`. `KeyMapWrapper::get_key` (`key_map.rs` L29–36) maps `Ok(None) | Err(_) => None`, so `sign_mux_schnorr` hits `continue` and returns `Ok(vec![])` without signing the key it actually holds.
2. **Hard `GetKey(NotSupported)` abort for `BTreeMap<XOnlyPublicKey, PrivateKey>`, `BTreeMap<PublicKey, PrivateKey>`, and `DescriptorSecretKey::Single`**:
   On any BDK/miniscript-updated PSBT, `tap_key_origins.get(xonly)` is `Some`, so `sign_mux_schnorr` sends `KeyRequest::Bip32`. All three providers return `Err(GetKeyError::NotSupported)` on `KeyRequest::Bip32`, causing `?` at L442 to abort signing immediately.
3. **Hard `GetKey(NotSupported)` abort for `Xpriv`, `BTreeSet<Xpriv>`, and `DescriptorSecretKey::XPrv` on multi-cosigner `multi_mux` PSBTs**:
   When a `multi_mux` leaf contains a cosigner key `A` without a `tap_key_origins` entry (e.g., an external cosigner's raw x-only key) positioned before the caller's own BIP 32 key `B` (or in an earlier input), `tap_key_origins.get(&A)` is `None`. `sign_mux_schnorr` sends `KeyRequest::XOnlyPubkey(A)`, on which `Xpriv`, `BTreeSet<Xpriv>`, and `DescriptorSecretKey::XPrv` (`key_map.rs` L91–93) return `Err(GetKeyError::NotSupported)`. The `?` at L442 aborts the call before `sign_mux_schnorr` ever reaches key `B`.

Existing `bdk-dev` tests (`tests/shrincs.rs` L274, L295; `tests/shrincs_regtest.rs` L122) pass only because every BIP 340 key in those tests is an `Xpriv` key that already has a `tap_key_origins` entry.

---

## Reproducible Verification Script

Self-contained Python 3 (stdlib only) script modeling the `tap_key_origins` population in `update_item_with_descriptor_helper` and the `GetKey` dispatch matrix across all four standard providers:

```python
import hashlib

# Clean-room model of:
# - rust-miniscript-dev src/descriptor/key.rs L519-579 (Single::master_fingerprint, Single::full_derivation_path)
# - rust-miniscript-dev src/psbt/mod.rs L1158-1174 (update_item_with_descriptor_helper TapLeaf::Mux branch)
# - rust-miniscript-dev src/descriptor/key_map.rs L18-94 (KeyMapWrapper, DescriptorSecretKey)
# - rust-bitcoin 0.32.x src/psbt/mod.rs L421-430, L757-900 (Psbt::sign_taproot, Xpriv, BTreeMap GetKey impls)
# - bdk-dev src/shrincs/signer.rs L425-471 (sign_mux_schnorr)

XONLY_A = hashlib.sha256(b"key-A").digest()
XONLY_B = hashlib.sha256(b"key-B").digest()

# DescriptorPublicKey::Single::master_fingerprint (key.rs L535-552) computes a 4-byte self-fingerprint
# and full_derivation_path (key.rs L573-579) returns Some(empty path `m`) when single.origin is None.
def single_synthetic_origin(xonly: bytes) -> tuple[bytes, tuple[int, ...]]:
    return (hashlib.sha256(xonly).digest()[:4], ())

# update_item_with_descriptor_helper (psbt/mod.rs L1158-1174) for TapLeaf::Mux
def miniscript_update_mux_tap_key_origins(leaf_keys):
    tap_key_origins = {}
    for xonly, explicit_origin in leaf_keys:
        origin = explicit_origin if explicit_origin is not None else single_synthetic_origin(xonly)
        tap_key_origins.setdefault(xonly, ([], origin))
    return tap_key_origins

class BTreeMapXOnly:
    """rust-bitcoin BTreeMap<XOnlyPublicKey, PrivateKey> (psbt/mod.rs L871-900)."""
    def __init__(self, keys: dict[bytes, bytes]):
        self.keys = keys
    def get_key(self, kind: str, arg):
        if kind == "Bip32":
            return ("Err", "NotSupported")
        if kind == "XOnlyPubkey":
            return ("Ok", self.keys.get(arg))
        return ("Err", "NotSupported")

class DescriptorSecretKeySingle:
    """rust-miniscript DescriptorSecretKey::Single (key_map.rs L49-54 -> BTreeMap<PublicKey, PrivateKey>)."""
    def __init__(self, xonly: bytes, sk: bytes):
        self.inner = BTreeMapXOnly({xonly: sk})
    def get_key(self, kind: str, arg):
        return self.inner.get_key(kind, arg)

class KeyMapWrapper:
    """rust-miniscript KeyMapWrapper (key_map.rs L18-38): maps Ok(None) | Err(_) => None."""
    def __init__(self, entries: list):
        self.entries = entries
    def get_key(self, kind: str, arg):
        for entry in self.entries:
            status, val = entry.get_key(kind, arg)
            if status == "Ok" and val is not None:
                return ("Ok", val)
        return ("Ok", None)

class XprivProvider:
    """rust-bitcoin Xpriv / BTreeSet<Xpriv> (psbt/mod.rs L757-824) and DescriptorSecretKey::XPrv (key_map.rs L91-93)."""
    def __init__(self, fp: bytes, derived: dict[tuple[int, ...], bytes]):
        self.fp = fp
        self.derived = derived
    def get_key(self, kind: str, arg):
        if kind == "XOnlyPubkey":
            return ("Err", "NotSupported")
        if kind == "Bip32":
            fp, path = arg
            if fp == self.fp and path in self.derived:
                return ("Ok", self.derived[path])
            return ("Ok", None)
        return ("Err", "NotSupported")

def sign_mux_schnorr_buggy(leaf_xonly_keys: list[bytes], tap_key_origins: dict, provider):
    """Faithful model of bdk-dev src/shrincs/signer.rs L428-468."""
    signed = []
    for xonly in leaf_xonly_keys:
        if xonly in tap_key_origins:
            _, source = tap_key_origins[xonly]
            kind, arg = ("Bip32", source)
        else:
            kind, arg = ("XOnlyPubkey", xonly)
        status, val = provider.get_key(kind, arg)
        if status == "Err":
            return ("Err", f"MuxSchnorrSignError::GetKey({val})")
        if val is None:
            continue
        signed.append(xonly)
    return ("Ok", signed)

def sign_mux_schnorr_fixed(leaf_xonly_keys: list[bytes], tap_key_origins: dict, provider):
    """Fallback lookup matching rust-bitcoin Psbt::sign_taproot (psbt/mod.rs L421-430)."""
    signed = []
    for xonly in leaf_xonly_keys:
        sk = None
        if xonly in tap_key_origins:
            _, source = tap_key_origins[xonly]
            st, val = provider.get_key("Bip32", source)
            if st == "Ok" and val is not None:
                sk = val
        if sk is None:
            st, val = provider.get_key("XOnlyPubkey", xonly)
            if st == "Ok" and val is not None:
                sk = val
        if sk is None:
            continue
        signed.append(xonly)
    return ("Ok", signed)

# Cases 1 & 2: BDK/miniscript-updated PSBT for tr(INT, pk_mux(SINGLE_A))
origins_single = miniscript_update_mux_tap_key_origins([(XONLY_A, None)])
assert XONLY_A in origins_single and origins_single[XONLY_A][1][1] == ()

kmw = KeyMapWrapper([DescriptorSecretKeySingle(XONLY_A, b"sk-A")])
bmap = BTreeMapXOnly({XONLY_A: b"sk-A"})
dsk_single = DescriptorSecretKeySingle(XONLY_A, b"sk-A")

res_kmw_bug = sign_mux_schnorr_buggy([XONLY_A], origins_single, kmw)
res_kmw_fix = sign_mux_schnorr_fixed([XONLY_A], origins_single, kmw)
res_bmap_bug = sign_mux_schnorr_buggy([XONLY_A], origins_single, bmap)
res_bmap_fix = sign_mux_schnorr_fixed([XONLY_A], origins_single, bmap)
res_dsk_bug = sign_mux_schnorr_buggy([XONLY_A], origins_single, dsk_single)
res_dsk_fix = sign_mux_schnorr_fixed([XONLY_A], origins_single, dsk_single)

assert res_kmw_bug == ("Ok", [])
assert res_kmw_fix == ("Ok", [XONLY_A])
assert res_bmap_bug == ("Err", "MuxSchnorrSignError::GetKey(NotSupported)")
assert res_bmap_fix == ("Ok", [XONLY_A])
assert res_dsk_bug == ("Err", "MuxSchnorrSignError::GetKey(NotSupported)")
assert res_dsk_fix == ("Ok", [XONLY_A])

# Case 3: multi_mux(2, A, B) where cosigner A has no tap_key_origins entry and cosigner B has a BIP 32 origin
fp_b = b"\xde\xad\xbe\xef"
origins_multi = {XONLY_B: ([], (fp_b, (86 | 0x80000000, 0, 0)))}
xpriv_b = XprivProvider(fp_b, {(86 | 0x80000000, 0, 0): b"sk-B"})

res_xpriv_bug = sign_mux_schnorr_buggy([XONLY_A, XONLY_B], origins_multi, xpriv_b)
res_xpriv_fix = sign_mux_schnorr_fixed([XONLY_A, XONLY_B], origins_multi, xpriv_b)
assert res_xpriv_bug == ("Err", "MuxSchnorrSignError::GetKey(NotSupported)")
assert res_xpriv_fix == ("Ok", [XONLY_B])

print(f"Updated PSBT inserts synthetic tap_key_origins entry for Single key: path=m, present={XONLY_A in origins_single}")
print(f"Case 1 (KeyMapWrapper + Single key on updated PSBT): buggy={res_kmw_bug} (0 signed), fixed=Ok(1 signed)")
print(f"Case 2a (BTreeMap<XOnlyPublicKey, PrivateKey> on updated PSBT): buggy={res_bmap_bug}, fixed=Ok(1 signed)")
print(f"Case 2b (DescriptorSecretKey::Single on updated PSBT): buggy={res_dsk_bug}, fixed=Ok(1 signed)")
print(f"Case 3 (Xpriv on multi_mux with originless cosigner A before own key B): buggy={res_xpriv_bug}, fixed=Ok(1 signed: B)")
print("SCRIPT_1_OK")
```

### Observed Output

```text
Updated PSBT inserts synthetic tap_key_origins entry for Single key: path=m, present=True
Case 1 (KeyMapWrapper + Single key on updated PSBT): buggy=('Ok', []) (0 signed), fixed=Ok(1 signed)
Case 2a (BTreeMap<XOnlyPublicKey, PrivateKey> on updated PSBT): buggy=('Err', 'MuxSchnorrSignError::GetKey(NotSupported)'), fixed=Ok(1 signed)
Case 2b (DescriptorSecretKey::Single on updated PSBT): buggy=('Err', 'MuxSchnorrSignError::GetKey(NotSupported)'), fixed=Ok(1 signed)
Case 3 (Xpriv on multi_mux with originless cosigner A before own key B): buggy=('Err', 'MuxSchnorrSignError::GetKey(NotSupported)'), fixed=Ok(1 signed: B)
SCRIPT_1_OK
```

---

## Provenance and Attribution

- `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/shrincs/signer.rs` lines 386–472 and `src/wallet/mod.rs` lines 2090–2105, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub (`PIN-R1-net-wallet`). Not copied into this repository.
- `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0 (`PIN-R1-net-miniscript`). Not copied into this repository.
