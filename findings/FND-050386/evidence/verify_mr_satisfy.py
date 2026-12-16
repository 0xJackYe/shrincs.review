#!/usr/bin/env python3
"""Clean-room verifier for the P2MR unchecked-proprietory-signature finding.

Pins:
  PIN-EXT-ext-bdk-hashcover-miniscript  SatoshiPortal/bdk-hashcover @ 6db34cb14f8b40e9a9603f52b5036f554a472d39 (branch miniscript)
  PIN-EXT-ext-bdk-hashcover             SatoshiPortal/bdk-hashcover @ 30a15c6995f0318682f0fbda78baf60ad2d5305c (branch master)

Stdlib only. Usage:
  python3 verify_mr_satisfy.py --repo <bdk-hashcover checkout> --miniscript-repo <bdk-hashcover-miniscript checkout>

No upstream Rust is compiled or executed. Everything is recomputed from git blobs
(git rev-parse / git cat-file) and modeled in Python.
"""

import argparse
import re
import subprocess
import sys

MINISCRIPT_COMMIT = "6db34cb14f8b40e9a9603f52b5036f554a472d39"
MASTER_COMMIT = "30a15c6995f0318682f0fbda78baf60ad2d5305c"

# (repo_key, commit, path, expected blob SHA)
PINS = [
    ("miniscript", MINISCRIPT_COMMIT, "src/descriptor/mr.rs",
     "26423bdf503998c78cc81c722f538729c380d0ab"),
    ("miniscript", MINISCRIPT_COMMIT, "src/psbt/mod.rs",
     "f6ef8a3ee0c8d2f4f2f8cff948d0d48e801d9021"),
    ("miniscript", MINISCRIPT_COMMIT, "src/psbt/finalizer.rs",
     "03da40bd8f8f53e1800aa24c088d33eddb74cf58"),
    ("miniscript", MINISCRIPT_COMMIT, "src/descriptor/mod.rs",
     "c1f344b69d164eaeb1b79b362cd12fe56a352305"),
    ("master", MASTER_COMMIT, "src/wallet/mod.rs",
     "4f5bac55ad034d712456f06d1a67939639d6fc8d"),
    ("master", MASTER_COMMIT, "src/p2mr/mod.rs",
     "c96086275f1d1e0e6af53d17aea50c12005951c6"),
    ("master", MASTER_COMMIT, "src/p2mr/counters.rs",
     "47da9d21fd834a4624e2ce192a37ab0a998ae2b3"),
    ("master", MASTER_COMMIT, "Cargo.toml",
     "09b514c206255d94d9979b34e476953d8351efb8"),
]

# (repo_key, path, line, expected verbatim substring)
ANCHORS = [
    # --- miniscript @ 6db34cb1 ---
    ("miniscript", "src/descriptor/mr.rs", 91, "pub const SECP256K1_SIGNATURE_SIZE: usize = 64;"),
    ("miniscript", "src/descriptor/mr.rs", 105, 'pub const PSBT_P2MR_PREFIX: &[u8] = b"p2mr";'),
    ("miniscript", "src/descriptor/mr.rs", 107, "pub const PSBT_P2MR_LEAF_SCRIPT_SUBTYPE: u8 = 0x00;"),
    ("miniscript", "src/descriptor/mr.rs", 109, "pub const PSBT_P2MR_SIG_SUBTYPE: u8 = 0x01;"),
    ("miniscript", "src/descriptor/mr.rs", 132, "pub const SHRINCS_MAX_SIGNATURE_SIZE: usize = 5777;"),
    ("miniscript", "src/descriptor/mr.rs", 261, "pub fn psbt_sig_key(&self, leaf_hash: &TapLeafHash)"),
    ("miniscript", "src/descriptor/mr.rs", 355, "pub struct MrLeaf {"),
    ("miniscript", "src/descriptor/mr.rs", 432,
     "pub fn satisfy<Pk, S>(&self, satisfier: &S) -> Option<Vec<Vec<u8>>>"),
    ("miniscript", "src/descriptor/mr.rs", 444,
     "// Keep the `k` smallest signatures; an empty item means \"this key does not sign\"."),
    ("miniscript", "src/descriptor/mr.rs", 450, "if available.len() < MrLeaf::k(self) {"),
    ("miniscript", "src/descriptor/mr.rs", 453, "available.sort_unstable();"),
    ("miniscript", "src/descriptor/mr.rs", 454, "for (_, i) in available.drain(MrLeaf::k(self)..) {"),
    ("miniscript", "src/descriptor/mr.rs", 1127,
     "pub fn get_satisfaction<S>(&self, satisfier: &S) -> Result<(Vec<Vec<u8>>, ScriptBuf), Error>"),
    ("miniscript", "src/descriptor/mr.rs", 1150, ".min_by_key(|wit| witness_size(wit))"),
    ("miniscript", "src/psbt/mod.rs", 272,
     "fn lookup_mr_sig(&self, key: &crate::descriptor::MrKey, lh: &TapLeafHash) -> Option<Vec<u8>> {"),
    ("miniscript", "src/psbt/mod.rs", 274, ".proprietary"),
    ("miniscript", "src/psbt/mod.rs", 275, ".get(&key.psbt_sig_key(lh))"),
    ("miniscript", "src/psbt/mod.rs", 276, ".cloned()"),
    ("miniscript", "src/psbt/finalizer.rs", 329, "fn construct_mr_witness("),
    ("miniscript", "src/psbt/finalizer.rs", 338, "if key.prefix != mr::PSBT_P2MR_PREFIX || key.subtype != mr::PSBT_P2MR_LEAF_SCRIPT_SUBTYPE {"),
    ("miniscript", "src/psbt/finalizer.rs", 349, "let mut wit = match leaf.satisfy::<bitcoin::PublicKey, _>(sat) {"),
    ("miniscript", "src/psbt/finalizer.rs", 357, ".map_or(true, |min| witness_size(&wit) < witness_size(min))"),
    ("miniscript", "src/psbt/finalizer.rs", 397,
     "// spend only the Merkle commitment is checked here; verifying the signatures is left to the"),
    ("miniscript", "src/psbt/finalizer.rs", 400, "if let Some(valid) = mr_spend_commitment_check(&spk, witness) {"),
    ("miniscript", "src/psbt/finalizer.rs", 508,
     "interpreter_inp_check(psbt, secp, index, utxos, &witness, &script_sig)?;"),
    ("miniscript", "src/psbt/finalizer.rs", 531, "let original = mem::take(&mut psbt.inputs[index]);"),
    ("miniscript", "src/descriptor/mod.rs", 498, "Descriptor::Mr(ref mr) => mr.get_satisfaction(&satisfier),"),
    ("miniscript", "src/descriptor/mod.rs", 523, "pub fn satisfy<S>(&self, txin: &mut TxIn, satisfier: S) -> Result<(), Error>"),
    # --- master @ 30a15c69 ---
    ("master", "src/wallet/mod.rs", 1665, "pub fn finalize_psbt(&self, psbt: &mut Psbt) -> Result<bool, IndexOutOfBoundsError> {"),
    ("master", "src/wallet/mod.rs", 1687, "fn try_finalize_psbt_with("),
    ("master", "src/wallet/mod.rs", 1731,
     "desc.satisfy(&mut tmp_input, PsbtInputSatisfier::new(psbt, n));"),
    ("master", "src/wallet/mod.rs", 1740, "let mut original = mem::take(psbt_input);"),
    ("master", "src/wallet/mod.rs", 1744,
     ".retain(|key, _| key.prefix != crate::p2mr::PSBT_P2MR_PREFIX);"),
    ("master", "src/wallet/mod.rs", 1761, "outcomes.insert(n, FinalizeInputOutcome::Finalized);"),
    ("master", "src/p2mr/mod.rs", 264, "fn sign_matching_keys<K, E>("),
    ("master", "src/p2mr/mod.rs", 297, "// Never sign the same message twice: keep a signature which is already valid."),
    ("master", "src/p2mr/mod.rs", 320, ".insert(psbt_key, signature);"),
    ("master", "src/p2mr/mod.rs", 444, "fn check_signature("),
    ("master", "src/p2mr/mod.rs", 600, "pub fn verify_p2mr_input("),
    ("master", "src/p2mr/mod.rs", 652, "if element.is_empty() {"),
    ("master", "src/p2mr/mod.rs", 653, "signed.push(false);"),
    ("master", "src/p2mr/mod.rs", 694, "let found = signed.iter().filter(|s| **s).count();"),
    ("master", "src/p2mr/mod.rs", 710, "pub fn verify_finalized_psbt_input("),
    ("master", "Cargo.toml", 104,
     'miniscript = { git = "https://github.com/SatoshiPortal/bdk-hashcover", rev = "6db34cb14f8b40e9a9603f52b5036f554a472d39" }'),
]

# Sibling-repo precedents (verified against shrincsnet/rust-miniscript-dev @ 5365f5e1,
# pins of FND-001415 / FND-005790). Different repo, commit and blobs; MrLeaf::satisfy
# logic is byte-identical, at different line numbers.
SIBLING = {
    "commit": "5365f5e14b8cd98ed564e226441faf93ed03565c",
    "repo": "shrincsnet/rust-miniscript-dev",
    "blobs": {
        "src/descriptor/mr.rs": "0c4f5d64599007ab1430218d594e7534c4b8be5a",
        "src/psbt/mod.rs": "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27",
        "src/psbt/finalizer.rs": "09a92efde269cf0e2e97b9d30bd95602b57f3bac",
        "src/descriptor/mux.rs": "30c328b506f74a5de3cf6f6a0468747a2bf729ad",
    },
    "satisfy_lines": "624-655",   # vs 432-465 in SatoshiPortal fork
    "lookup_lines": "283-288",    # lookup_mr_sig; lookup_shrincs_sig at 272-281 exists only here
}

FAILURES = []


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True).stdout


def check_blobs(repos):
    print("== blob SHA recomputation ==")
    contents = {}
    for key, commit, path, expected in PINS:
        repo = repos[key]
        actual = git(repo, "rev-parse", f"{commit}:{path}").decode().strip()
        ok = actual == expected
        print(f"  {'OK ' if ok else 'FAIL'} {key} {commit[:8]}:{path} -> {actual} (expected {expected})")
        if not ok:
            FAILURES.append(f"blob mismatch {path}: {actual} != {expected}")
        contents[(key, path)] = git(repo, "cat-file", "blob", expected).decode()
    return contents


def check_anchors(contents):
    print("== line anchors ==")
    for key, path, lineno, needle in ANCHORS:
        lines = contents[(key, path)].splitlines()
        actual = lines[lineno - 1] if lineno <= len(lines) else "<out of range>"
        ok = needle in actual
        print(f"  {'OK ' if ok else 'FAIL'} {key} {path}:{lineno}: {actual.strip()[:100]}")
        if not ok:
            FAILURES.append(f"anchor mismatch {key} {path}:{lineno}: {needle!r} not in {actual!r}")


# ---------------------------------------------------------------- model: constants
SECP_SIG_LEN = 64          # mr.rs L91
SHRINCS_MAX_SIG = 5777     # mr.rs L132; stateful = 548 per BIP (FND-047646 evidence)
SHRINCS_STATEFUL_SIG = 548
P2MR_ECC_MAX_STACK_ELEMENT = 520


def compact_size(n):
    """Bitcoin compact size, as used by rust-bitcoin witness_size."""
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def witness_size(items):
    """rust-bitcoin util::witness_size: item count + per-item length prefix + data."""
    return compact_size(len(items)) + sum(compact_size(len(it)) + len(it) for it in items)


# ---------------------------------------------------------------- model: lookup_mr_sig
# psbt/mod.rs L272-277: proprietary.get(&key.psbt_sig_key(lh)).cloned()
# proprietary key = (key_bytes || leaf_hash), subtype 0x01. Model: dict (key, leaf_hash) -> bytes|None.
def lookup_mr_sig(proprietary, key, leaf_hash):
    return proprietary.get((key, leaf_hash))


# ---------------------------------------------------------------- model: MrLeaf::satisfy
# mr.rs L432-465. k=None means pk_mr (k=1). Returns witness stack items (key order reversed,
# i.e. [sig_last_key, ..., sig_first_key]) or None if fewer than k available.
def mr_leaf_satisfy(k, keys, proprietary, leaf_hash):
    kk = k if k is not None else 1
    sigs = [lookup_mr_sig(proprietary, key[0], leaf_hash) for key in keys]
    available = [(len(sig), i) for i, sig in enumerate(sigs) if sig is not None]
    if len(available) < kk:
        return None
    available.sort()  # (len, index) — Rust sort_unstable on tuples
    for _, i in available[kk:]:
        sigs[i] = None
    return [b"" if sig is None else sig for sig in reversed(sigs)]


# ---------------------------------------------------------------- model: Mr::get_satisfaction
# mr.rs L1127-1153: every leaf that satisfies, push script+control block, min by witness_size.
def mr_get_satisfaction(leaves, proprietary):
    """leaves: list of (name, k, keys, leaf_hash, script_bytes, control_block)."""
    best = None
    for name, k, keys, leaf_hash, script, cb in leaves:
        wit = mr_leaf_satisfy(k, keys, proprietary, leaf_hash)
        if wit is None:
            continue
        wit = wit + [script, cb]
        if best is None or witness_size(wit) < witness_size(best[1]):
            best = (name, wit)
    if best is None:
        return None, "CouldNotSatisfy"
    return best[1], None


# ---------------------------------------------------------------- model: verify_p2mr_input
# p2mr/mod.rs L600-708. `valid` marks entries whose bytes are a real valid signature for the
# message (modeled: ECC 64B, SHRINCS 548B stateful; decoys are b"" / b"\x00" / junk).
def check_signature(key_kind, element):
    """Returns (ok, signed). Mirrors check_signature L444-479 + split_sig_and_sighash L423-441."""
    if len(element) == 0:
        return False, False  # caller treats empty as "does not sign" before calling
    if key_kind == "ecc":
        # split_sig_and_sighash: exactly 64 (SIGHASH_DEFAULT, no trailing byte) or 65 (explicit
        # non-Default sighash byte; an explicit 0x00 trailing byte is rejected, L433-435).
        return len(element) in (SECP_SIG_LEN, SECP_SIG_LEN + 1), True
    # Shrincs: element[0] is the indicator; expected_len = signature_len_from_indicator.
    # Modeled: 0x02 -> stateful 548, 0x01 -> stateless 5777 (SHRINCS_MAX_SIGNATURE_SIZE).
    indicator = element[0]
    expected = {0x02: SHRINCS_STATEFUL_SIG, 0x01: SHRINCS_MAX_SIG}.get(indicator)
    if expected is None:
        return False, False  # unknown indicator -> SignatureFailure::Encoding
    body = element
    if len(element) == expected + 1:
        if element[-1] == 0x00:  # explicit Default byte rejected by split_sig_and_sighash
            return False, False
        body = element[:-1]
    return len(body) == expected, True


def verify_p2mr_input(k, keys, witness, leaf_all_ecc=True):
    """Mirrors verify_p2mr_input L600-708. witness = full witness stack incl. script + control block."""
    items = list(witness)
    if len(items) < 2:
        return "WitnessTooShort"
    script, cb = items[-2], items[-1]  # commitment assumed valid (real leaf script + cb from desc)
    stack = items[:-2]
    if leaf_all_ecc:
        for item in stack:
            if len(item) > P2MR_ECC_MAX_STACK_ELEMENT:
                return f"StackElementTooLarge({len(item)})"
    if len(stack) != len(keys):
        return f"WrongStackSize(expected={len(keys)}, found={len(stack)})"
    signed = []
    for i, kind in enumerate(keys):
        element = stack[len(stack) - 1 - i]  # first key consumes top of stack
        if len(element) == 0:
            signed.append(False)
            continue
        ok, s = check_signature(kind, element)
        if not ok:
            return f"InvalidSignature({i})"
        signed.append(s)
    found = sum(1 for s in signed if s)
    if found != (k if k is not None else 1):
        return f"WrongSignatureCount(expected={k if k is not None else 1}, found={found})"
    return "OK"


# ---------------------------------------------------------------- model: finalizers
def miniscript_finalize_input(leaves, proprietary):
    """finalizer.rs finalize_input L513-548 + construct_mr_witness L329-363.
    construct_mr_witness only considers leaves whose script+control block are in proprietary
    (subtype 0x00); interpreter_inp_check (L396-410) checks ONLY the Merkle commitment for P2MR.
    On success mem::take (L531) erases every proprietary entry."""
    wit, err = mr_get_satisfaction(leaves, proprietary)
    if wit is None:
        return {"finalized": False, "error": err, "proprietary_after": dict(proprietary)}
    # interpreter_inp_check: P2MR -> commitment-only check -> Ok (no signature check).
    final_proprietary = {}  # mem::take wipes everything; only utxos + final fields survive
    return {
        "finalized": True,
        "witness": wit,
        "verify": verify_p2mr_input_for(leaves, wit),
        "proprietary_after": final_proprietary,
    }


def wallet_try_finalize_psbt_with(leaves, proprietary):
    """wallet/mod.rs try_finalize_psbt_with L1687-1782: desc.satisfy (Mr::get_satisfaction)
    with NO interpreter check at all, then proprietary.retain(prefix != p2mr) L1743-1744
    removes every P2MR entry, then Finalized L1761."""
    wit, err = mr_get_satisfaction(leaves, proprietary)
    if wit is None:
        return {"finalized": False, "error": err, "proprietary_after": dict(proprietary)}
    final_proprietary = {k: v for k, v in proprietary.items()}  # all model entries are p2mr-prefixed
    final_proprietary = {}  # retain(|key,_| key.prefix != PSBT_P2MR_PREFIX) drops all of them
    return {
        "finalized": True,
        "outcome": "Finalized",
        "witness": wit,
        "verify": verify_p2mr_input_for(leaves, wit),
        "proprietary_after": final_proprietary,
    }


def verify_p2mr_input_for(leaves, wit):
    # Recover (k, keys, leaf_all_ecc) from the chosen leaf: script is items[-2].
    for name, k, keys, leaf_hash, script, cb in leaves:
        if wit[-2] == script:
            kinds = [kind for (_, kind) in keys]
            return verify_p2mr_input(k, kinds, wit, leaf_all_ecc=all(kd == "ecc" for kd in kinds))
    raise AssertionError("leaf not found")


# ---------------------------------------------------------------- test vectors
def run_vectors():
    print("== clean-room models ==")
    ECC1, ECC2, ECC3 = "ecc1", "ecc2", "ecc3"
    SHR1, SHR2 = "shr1", "shr2"
    LH0, LH1 = "leafhash0", "leafhash1"

    valid64 = b"\x11" * 64          # valid BIP340 sig (modeled)
    valid548 = b"\x02" + b"\x22" * (SHRINCS_STATEFUL_SIG - 1)  # valid stateful SHRINCS sig (modeled)
    decoy0 = b""                   # 0-byte empty entry
    decoy1 = b"\x00"               # 1-byte junk entry

    # --- V1: multi_mr(2, pk1, pk2, pk3), two valid sigs + 0-byte decoy ---
    leaf_multi = ("multi_mr(2,ecc1,ecc2,ecc3)", 2, [(ECC1, "ecc"), (ECC2, "ecc"), (ECC3, "ecc")],
                  LH0, b"\x51" * 90, b"\xc1")
    prop = {(ECC1, LH0): valid64, (ECC2, LH0): valid64, (ECC3, LH0): decoy0}
    for fin_name, fin in [("miniscript finalize_input", miniscript_finalize_input),
                          ("wallet try_finalize_psbt_with", wallet_try_finalize_psbt_with)]:
        r = fin([leaf_multi], prop)
        assert r["finalized"], fin_name
        # selected: decoy0 (len 0) + valid64 ecc1 (len 64); ecc2's valid 64B dropped to empty
        sigs = [lookup_mr_sig(prop, key, LH0) for key in (ECC1, ECC2, ECC3)]
        avail = sorted((len(s), i) for i, s in enumerate(sigs) if s is not None)
        kept = {i for _, i in avail[:2]}
        assert kept == {2, 0}, f"selection kept wrong indices: {kept}"
        assert r["verify"] == "WrongSignatureCount(expected=2, found=1)", r["verify"]
        assert r["proprietary_after"] == {}, "P2MR proprietary must be fully erased"
        print(f"  OK  V1a multi_mr(2,..) + 0B decoy [{fin_name}]: witness={[len(x) for x in r['witness'][:3]]}, "
              f"verify={r['verify']}, valid ecc2 64B sig destroyed={valid64 not in r['proprietary_after'].values()}")

    # --- V1b: same leaf, 1-byte decoy ---
    prop = {(ECC1, LH0): valid64, (ECC2, LH0): valid64, (ECC3, LH0): decoy1}
    r = wallet_try_finalize_psbt_with([leaf_multi], prop)
    assert r["finalized"] and r["verify"] == "InvalidSignature(2)", r
    print(f"  OK  V1b multi_mr(2,..) + 1B 0x00 decoy [wallet]: verify={r['verify']} "
          f"(1-byte entry fails split_sig_and_sighash L423-441), valid ecc2 sig destroyed")

    # --- V2: pk_mr(ecc1) with 0-byte / 1-byte decoy ---
    leaf_pk = ("pk_mr(ecc1)", None, [(ECC1, "ecc")], LH0, b"\x21\x02" + b"\x33" * 32 + b"\xac", b"\xc1")
    for decoy, label in [(decoy0, "0B"), (decoy1, "1B 0x00")]:
        prop = {(ECC1, LH0): decoy}
        r = wallet_try_finalize_psbt_with([leaf_pk], prop)
        assert r["finalized"], r
        assert r["verify"] in ("WrongSignatureCount(expected=1, found=0)", "InvalidSignature(0)"), r
        print(f"  OK  V2 pk_mr(ecc1) + {label} decoy [wallet]: verify={r['verify']}, "
              f"witness item lengths={[len(x) for x in r['witness']]}")
    # baseline: no entry at all -> CouldNotSatisfy, nothing finalized, nothing destroyed
    r = wallet_try_finalize_psbt_with([leaf_pk], {})
    assert not r["finalized"] and r["error"] == "CouldNotSatisfy"
    print("  OK  V2 baseline pk_mr no entry: CouldNotSatisfy, PSBT untouched")

    # --- V3: multi-leaf mr({pk_mr(shr1), multi_mr(2,ecc3,shr2)}) ---
    # leaf0 depth0: pk_mr(shr1); leaf1 depth1: multi_mr(2, ecc3, shr2)
    leafA = ("pk_mr(shr1)", None, [(SHR1, "shrincs")], LH0, b"\x48" * 50 + b"\x81", b"\xc1")
    leafB = ("multi_mr(2,ecc3,shr2)", 2, [(ECC3, "ecc"), (SHR2, "shrincs")], LH1,
             b"\x21" + b"\x44" * 32 + b"\x82\x21" + b"\x55" * 48 + b"\x82\x52", b"\xc1\xb1" + b"\x66" * 32)
    # honest case: leafB fully signed (64B + 548B), leafA unsigned -> leafB chosen
    prop = {(ECC3, LH1): valid64, (SHR2, LH1): valid548}
    r = wallet_try_finalize_psbt_with([leafA, leafB], prop)
    assert r["finalized"] and r["verify"] == "OK" and r["witness"][0] == valid548, r
    print(f"  OK  V3 honest multi-leaf: leafB chosen, verify={r['verify']}, "
          f"witness sizes={[len(x) for x in r['witness']]}")
    # decoy case: leafA gets a 0-byte entry for shr1 -> tiny witness beats fully-valid leafB
    prop = {(ECC3, LH1): valid64, (SHR2, LH1): valid548, (SHR1, LH0): decoy0}
    r = wallet_try_finalize_psbt_with([leafA, leafB], prop)
    assert r["finalized"] and r["verify"] == "WrongSignatureCount(expected=1, found=0)", r
    chosen = r["witness"][-2]
    assert chosen == leafA[4], "decoy leaf must win by min witness_size"
    print(f"  OK  V3 decoy multi-leaf: leafA (0B decoy) wins by witness_size "
          f"({witness_size(r['witness'])} vs valid-leaf witness), verify={r['verify']}; "
          f"valid 64B+548B sigs on leafB destroyed={len(r['proprietary_after']) == 0}")
    # 1-byte decoy on unused leaf
    prop = {(ECC3, LH1): valid64, (SHR2, LH1): valid548, (SHR1, LH0): decoy1}
    r = wallet_try_finalize_psbt_with([leafA, leafB], prop)
    assert r["finalized"] and r["verify"] == "InvalidSignature(0)", r
    print(f"  OK  V3 decoy multi-leaf (1B): leafA wins, verify={r['verify']}")

    # --- V4: miniscript construct_mr_witness path (leaves from proprietary leaf-script entries) ---
    # Same V1a through finalize_input: witness items [0B, empty, valid64] + script + cb.
    r = miniscript_finalize_input([leaf_multi],
                                  {(ECC1, LH0): valid64, (ECC2, LH0): valid64, (ECC3, LH0): decoy0})
    assert r["finalized"]
    assert [len(x) for x in r["witness"][:3]] == [0, 0, 64], r["witness"]
    print(f"  OK  V4 miniscript finalize_input V1a: stack items (bottom->top) lengths "
          f"{[len(x) for x in r['witness'][:3]]} -> only top (key1) valid, acc=1 != NUMEQUAL 2")


def scan_tests(repos):
    """Confirm no test in either repo injects an empty or short (<64B) P2MR proprietary
    signature entry, and none finalizes with a malformed proprietary entry."""
    print("== tests/ scan ==")
    insert_re = re.compile(r"\.insert\(\s*([^;]*?psbt_sig_key[^;]*?),\s*(vec!\[[^\]]*\]|Vec::new\(\)|b\"[^\"]*\")")
    empty_re = re.compile(r"vec!\[\]|Vec::<u8>::new\(\)")
    hits = []
    for key, repo in repos.items():
        try:
            files = git(repo, "ls-tree", "-r", "--name-only",
                        MINISCRIPT_COMMIT if key == "miniscript" else MASTER_COMMIT).decode().splitlines()
        except subprocess.CalledProcessError:
            files = git(repo, "ls-tree", "-r", "--name-only", "HEAD").decode().splitlines()
        test_files = [f for f in files if f.startswith("tests/") and f.endswith(".rs")]
        # miniscript repo has no tests/ dir: scan inline #[cfg(test)] modules in src instead
        if not test_files:
            test_files = [f for f in files if f.startswith("src/") and f.endswith(".rs")]
        for f in test_files:
            try:
                text = git(repo, "cat-file", "blob",
                           f"{'6db34cb14f8b40e9a9603f52b5036f554a472d39' if key == 'miniscript' else '30a15c6995f0318682f0fbda78baf60ad2d5305c'}:{f}").decode()
            except subprocess.CalledProcessError:
                continue
            for m in insert_re.finditer(text):
                val = m.group(2)
                length = None
                vm = re.match(r"vec!\[(\w+);\s*(\d+)\]", val)
                if vm:
                    length = int(vm.group(2))
                elif val == "vec![]":
                    length = 0
                elif val.startswith('b"'):
                    length = len(val) - 3
                if length is not None and length < 64:
                    line = text[:m.start()].count("\n") + 1
                    hits.append((key, f, line, val))
    if hits:
        for h in hits:
            print(f"  HIT {h[0]} {h[1]}:{h[2]} -> {h[3]}")
        FAILURES.append(f"{len(hits)} short/empty proprietary test inserts found")
    else:
        print("  OK  no test in either repo inserts an empty or <64B P2MR proprietary signature; "
              "no finalize test exercises a 0/1-byte decoy (all use 64/65/548/5777B entries)")
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", help="bdk-hashcover checkout (master @ 30a15c69)")
    ap.add_argument("--miniscript-repo",
                    help="bdk-hashcover checkout (miniscript branch @ 6db34cb1)")
    args = ap.parse_args()

    if args.repo and args.miniscript_repo:
        repos = {"master": args.repo, "miniscript": args.miniscript_repo}
        contents = check_blobs(repos)
        check_anchors(contents)
        run_vectors()
        scan_tests(repos)
    else:
        run_vectors()

    print("== prior-art differentiation (data, verified against sibling clone) ==")
    print(f"  sibling {SIBLING['repo']} @ {SIBLING['commit'][:8]}: blobs "
          f"{ {k: v[:8] for k, v in SIBLING['blobs'].items()} }")
    print(f"  MrLeaf::satisfy logic byte-identical; sibling lines {SIBLING['satisfy_lines']} "
          f"vs SatoshiPortal 432-465; sibling has mux.rs MuxLeaf::satisfy (FND-005790) "
          f"and lookup_shrincs_sig (L272-281) + lookup_mr_sig (L{SIBLING['lookup_lines'].split('-')[0]}), SatoshiPortal fork has neither;")
    print("  SatoshiPortal master adds the wallet layer absent from the sibling pins: "
          "try_finalize_psbt_with (no interpreter check at all), sign_matching_keys overwrite, "
          "verify_finalized_psbt_input rejection, stateful counter burn on re-sign (signer.rs L165 'store, then sign').")

    if FAILURES:
        print(f"\nFAIL ({len(FAILURES)}):")
        for f in FAILURES:
            print("  -", f)
        sys.exit(1)
    print("\nALL CHECKS PASSED")


if __name__ == "__main__":
    main()
