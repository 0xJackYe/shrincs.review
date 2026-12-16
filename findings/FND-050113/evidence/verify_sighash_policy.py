#!/usr/bin/env python3
"""Clean-room verifier for FND-050113 on SatoshiPortal/bdk-hashcover (30a15c69)
and its miniscript branch (6db34cb1).

Protocol F2 compliant: uses Python 3 standard library only; executes no upstream
Rust code or cargo build. Pass --repo and --miniscript-repo to additionally
verify pinned git HEADs, blob SHAs, line anchors, SignOptions absence, and
tests/ sighash coverage against local read-only checkouts.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from typing import Callable, Optional

EXPECTED_MASTER_COMMIT = "30a15c6995f0318682f0fbda78baf60ad2d5305c"
EXPECTED_MINI_COMMIT = "6db34cb14f8b40e9a9603f52b5036f554a472d39"

EXPECTED_MASTER_BLOBS = {
    "src/p2mr/mod.rs": "c96086275f1d1e0e6af53d17aea50c12005951c6",
    "src/shrincs/signer.rs": "ddd13dd77816c4d6c32c3c3f2e3673d2ff87fc94",
    "src/shrincs/state.rs": "783e56d97bda13495722319a70db2b6bd71c3b44",
    "src/wallet/mod.rs": "4f5bac55ad034d712456f06d1a67939639d6fc8d",
    "crates/shrincs/src/lib.rs": "1a254b48903249262a0626039f0dc5ef31979941",
    "crates/shrincs/src/wots.rs": "3b0d213eefd015cb38d0e433f6d4969aacf0a25b",
    "crates/shrincs/src/stateless.rs": "54200a8982b0dfc4144072e2091a06c1ded0d79d",
    "tests/p2mr.rs": "da2663c1c8abcc929ddecd4b4017f2428228d4e5",
    "tests/p2mr_regtest.rs": "8b867d59259bff992f9adb7775e9d4fd678a0ffb",
    "tests/p2mr_vectors.rs": "1128392cb6aca29a26f15fddd87064ff8921b0ee",
    "examples/signing_checks.rs": "4cef70854cd52e0c0ebc14e4aa390dd9dbd9ca3c",
    "README.md": "fd6869e3ad38a9d5353c64b42fd5dd35f9a47186",
    "SECURITY.md": "d6d0ddb498db431b023416a1cac18e5dc1be8790",
    "Cargo.toml": "09b514c206255d94d9979b34e476953d8351efb8",
}

EXPECTED_MINI_BLOBS = {
    "src/descriptor/mr.rs": "26423bdf503998c78cc81c722f538729c380d0ab",
    "src/psbt/mod.rs": "f6ef8a3ee0c8d2f4f2f8cff948d0d48e801d9021",
}

N = 16
FXMSS_HEIGHT = 255
FXMSS_INDEX_BITS = 64
WOTS_C_SIGNATURE_SIZE = 2 + 32 * N  # 514
SPHX_SIGNATURE_SIZE = N + (N * 10 * 14) + (5 * (35 * N + N * 9))  # 5776
STATELESS_SIGNATURE_SIZE = 1 + SPHX_SIGNATURE_SIZE  # 5777
SECP256K1_SIGNATURE_SIZE = 64

TAP_SIGHASH_TYPES = {
    0x00: "Default",
    0x01: "All",
    0x02: "None",
    0x03: "Single",
    0x81: "All|ACP",
    0x82: "None|ACP",
    0x83: "Single|ACP",
}

checks_passed = 0
checks_failed = 0


def check(cond: bool, msg: str) -> None:
    global checks_passed, checks_failed
    if cond:
        checks_passed += 1
        print(f"  ok:   {msg}")
    else:
        checks_failed += 1
        print(f"  FAIL: {msg}")


def git_blob_sha(path: str) -> str:
    with open(path, "rb") as f:
        data = f.read()
    header = f"blob {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()


def leaf_index_size(leaf_depth: int) -> int:
    bits = min(leaf_depth, FXMSS_INDEX_BITS)
    return (bits + 7) // 8


def signature_len_from_indicator(indicator: int) -> int:
    if indicator == FXMSS_HEIGHT:
        return STATELESS_SIGNATURE_SIZE
    leaf_depth = FXMSS_HEIGHT - indicator
    return 1 + N + leaf_index_size(leaf_depth) + WOTS_C_SIGNATURE_SIZE + leaf_depth * N


@dataclass(frozen=True)
class UnbalancedStructure:
    depth: int

    def leaf_count(self) -> int:
        return self.depth + 1

    def leaf_position(self, state_ctr: int) -> Optional[tuple[int, int]]:
        if self.depth == 0:
            return None
        if state_ctr == self.depth:
            return (0, FXMSS_HEIGHT - self.depth)
        if state_ctr < self.depth:
            return (1, FXMSS_HEIGHT - 1 - state_ctr)
        return None

    def signature_size(self, state_ctr: Optional[int]) -> int:
        pos = self.leaf_position(state_ctr) if state_ctr is not None else None
        if pos is None:
            return STATELESS_SIGNATURE_SIZE
        return signature_len_from_indicator(pos[1])


@dataclass
class MemoryStateStore:
    # Mirrors src/shrincs/state.rs KeyState::{Next(u64), Exhausted} + reserve()
    states: dict[bytes, Optional[int]] = field(default_factory=dict)

    def register(self, pk: bytes) -> None:
        self.states[pk] = 0

    def reserve(self, pk: bytes, structure: UnbalancedStructure) -> Optional[int]:
        if pk not in self.states:
            raise KeyError("UnregisteredKey")
        cur = self.states[pk]
        if cur is None:
            return None
        if structure.leaf_position(cur) is None:
            self.states[pk] = None
            return None
        nxt = cur + 1
        self.states[pk] = nxt if structure.leaf_position(nxt) is not None else None
        return cur


def psbt_sighash_type(raw_u32: Optional[int]) -> int:
    """Mirrors src/p2mr/mod.rs L155-166 + rust-bitcoin 0.32.8 taproot_hash_ty()."""
    if raw_u32 is None:
        return 0x00
    if raw_u32 < 0 or raw_u32 > 0xFF or raw_u32 not in TAP_SIGHASH_TYPES:
        raise ValueError("InvalidSighashType")
    return raw_u32


def bip342_p2mr_sighash(
    tx: dict,
    input_index: int,
    prevouts: list[dict],
    leaf_hash: bytes,
    key_version: int,
    sighash_type: int,
) -> bytes:
    """Clean-room BIP 342 / p2mr_sighash commitment model (src/p2mr/mod.rs L170-204)."""
    if input_index >= len(tx["inputs"]):
        raise ValueError("InputIndexOutOfRange")
    anyonecanpay = bool(sighash_type & 0x80)
    base_type = sighash_type & 0x03  # 0=Default(All), 1=All, 2=None, 3=Single
    h = hashlib.sha256()
    h.update(b"TapSighash/cleanroom")
    h.update(bytes([sighash_type]))
    h.update(tx["version"].to_bytes(4, "little"))
    h.update(tx["locktime"].to_bytes(4, "little"))
    if not anyonecanpay:
        for inp in tx["inputs"]:
            h.update(inp["outpoint"].encode())
            h.update(inp["sequence"].to_bytes(4, "little"))
        for p in prevouts:
            h.update(p["amount"].to_bytes(8, "little"))
            h.update(p["spk"].encode())
    if base_type in (0, 1):  # Default or All: commits all outputs
        for out in tx["outputs"]:
            h.update(out["amount"].to_bytes(8, "little"))
            h.update(out["spk"].encode())
    elif base_type == 2:  # None: commits NO outputs
        pass
    elif base_type == 3:  # Single: commits only outputs[input_index]
        if input_index >= len(tx["outputs"]):
            raise ValueError("Unsignable:SingleMissingOutput")
        out = tx["outputs"][input_index]
        h.update(out["amount"].to_bytes(8, "little"))
        h.update(out["spk"].encode())
    if anyonecanpay:
        inp = tx["inputs"][input_index]
        p = prevouts[input_index]
        h.update(inp["outpoint"].encode())
        h.update(p["amount"].to_bytes(8, "little"))
        h.update(p["spk"].encode())
        h.update(inp["sequence"].to_bytes(4, "little"))
    else:
        h.update(input_index.to_bytes(4, "little"))
    h.update(leaf_hash)
    h.update(bytes([key_version]))
    h.update((0xFFFFFFFF).to_bytes(4, "little"))
    return h.digest()


def split_sig_and_sighash(element: bytes, expected_len: int) -> Optional[tuple[bytes, int]]:
    """Mirrors src/p2mr/mod.rs L423-439."""
    if len(element) == expected_len:
        return (element, 0x00)
    if len(element) == expected_len + 1:
        ty = element[-1]
        if ty == 0x00 or ty not in TAP_SIGHASH_TYPES:
            return None
        return (element[:-1], ty)
    return None


def make_model_shrincs_sig(
    pk: bytes, structure: UnbalancedStructure, counter: Optional[int], message: bytes
) -> bytes:
    """Deterministic structural model preserving exact indicator byte & byte length."""
    if counter is None:
        ind = FXMSS_HEIGHT
        ln = STATELESS_SIGNATURE_SIZE
        tag = b"STATELESS" + pk + message
    else:
        pos = structure.leaf_position(counter)
        assert pos is not None
        ind = pos[1]
        ln = signature_len_from_indicator(ind)
        tag = b"STATEFUL" + pk + counter.to_bytes(8, "little") + message
    digest = hashlib.sha256(tag).digest()
    payload = digest + (b"\x00" * max(0, ln - 1 - len(digest)))
    return bytes([ind]) + payload[: ln - 1]


def verify_model_shrincs_sig(
    pk: bytes,
    structure: UnbalancedStructure,
    sig: bytes,
    message: bytes,
    issued_counters: list[Optional[int]],
) -> bool:
    for c in issued_counters:
        if make_model_shrincs_sig(pk, structure, c, message) == sig:
            return True
    return False


def make_model_ecc_sig(pk: bytes, message: bytes) -> bytes:
    d1 = hashlib.sha256(b"ECC1" + pk + message).digest()
    d2 = hashlib.sha256(b"ECC2" + pk + message).digest()
    return d1 + d2


def psbt_sig_key(key_bytes: bytes, leaf_hash: bytes) -> bytes:
    """Mirrors MrKey::psbt_sig_key (miniscript src/descriptor/mr.rs L261-269): NO sighash_type."""
    return b"p2mr\x02" + key_bytes + leaf_hash


def run_repo_checks(repo: str, mini_repo: str) -> None:
    print("== Part 1: Pinned commits & blob SHAs ==")
    head_m = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
    head_s = subprocess.check_output(["git", "-C", mini_repo, "rev-parse", "HEAD"], text=True).strip()
    check(head_m == EXPECTED_MASTER_COMMIT, f"bdk-hashcover HEAD == {EXPECTED_MASTER_COMMIT}")
    check(head_s == EXPECTED_MINI_COMMIT, f"bdk-hashcover-miniscript HEAD == {EXPECTED_MINI_COMMIT}")

    for rel, want in EXPECTED_MASTER_BLOBS.items():
        got = git_blob_sha(os.path.join(repo, rel))
        check(got == want, f"master blob {rel} == {want[:12]}")
    for rel, want in EXPECTED_MINI_BLOBS.items():
        got = git_blob_sha(os.path.join(mini_repo, rel))
        check(got == want, f"miniscript blob {rel} == {want[:12]}")

    print("\n== Part 2: Exact line anchors, SignOptions absence, & tests/ coverage ==")
    p2mr_lines = open(os.path.join(repo, "src/p2mr/mod.rs")).read().splitlines()
    signer_lines = open(os.path.join(repo, "src/shrincs/signer.rs")).read().splitlines()
    state_lines = open(os.path.join(repo, "src/shrincs/state.rs")).read().splitlines()
    wallet_text = open(os.path.join(repo, "src/wallet/mod.rs")).read()
    examples_lines = open(os.path.join(repo, "examples/signing_checks.rs")).read().splitlines()
    mr_lines = open(os.path.join(mini_repo, "src/descriptor/mr.rs")).read().splitlines()

    check("fn psbt_sighash_type(" in p2mr_lines[154], "src/p2mr/mod.rs:155 declares psbt_sighash_type")
    check("pub fn p2mr_sighash<" in p2mr_lines[169], "src/p2mr/mod.rs:170 declares p2mr_sighash")
    check("fn sign_matching_keys<" in p2mr_lines[263], "src/p2mr/mod.rs:264 declares sign_matching_keys")
    check("let sighash_type = psbt_sighash_type(psbt, input_index)?;" in p2mr_lines[278],
          "src/p2mr/mod.rs:279 reads psbt_sighash_type with no policy gate")
    check("let psbt_key = key.psbt_sig_key(&leaf_hash);" in p2mr_lines[294],
          "src/p2mr/mod.rs:295 keys proprietary slot on (key, leaf_hash) only")
    check("(ty == sighash_type).then_some(message)" in p2mr_lines[299],
          "src/p2mr/mod.rs:300 deduplicates strictly on ty == sighash_type")
    check("let (mut signature, shrincs) = make_sig(&mut key_data, &message)?;" in p2mr_lines[306],
          "src/p2mr/mod.rs:307 re-signs on sighash_type mismatch")
    check("if sighash_type != TapSighashType::Default {" in p2mr_lines[307],
          "src/p2mr/mod.rs:308 omits trailing byte only for TapSighashType::Default")
    check(".insert(psbt_key, signature);" in p2mr_lines[319],
          "src/p2mr/mod.rs:320 overwrites prior signature under psbt_key")
    check("pub fn sign_ecc(" in p2mr_lines[331], "src/p2mr/mod.rs:332 declares sign_ecc")
    check("pub fn sign_ecc_xpriv(" in p2mr_lines[360], "src/p2mr/mod.rs:361 declares sign_ecc_xpriv")
    check("pub fn sign_shrincs<" in p2mr_lines[397], "src/p2mr/mod.rs:398 declares sign_shrincs")
    check("pub(super) fn split_sig_and_sighash(" in p2mr_lines[422],
          "src/p2mr/mod.rs:423 declares split_sig_and_sighash")
    check("fn check_signature(" in p2mr_lines[443], "src/p2mr/mod.rs:444 declares check_signature")
    check("pub(crate) fn sign_message(" in signer_lines[167],
          "src/shrincs/signer.rs:168 declares ShrincsSigner::sign_message")
    check(".reserve(&self.public_key, structure)" in signer_lines[184],
          "src/shrincs/signer.rs:185 durably reserves counter before signing")
    check("fn after(counter: u64, structure: Structure)" in state_lines[43],
          "src/shrincs/state.rs:44 defines KeyState::after")
    check("fn reserve(" in state_lines[196], "src/shrincs/state.rs:197 defines MemoryStateStore::reserve")
    check("fn reserve(" in state_lines[391], "src/shrincs/state.rs:392 defines FileStateStore::reserve")
    check("pub fn psbt_sig_key(" in mr_lines[260],
          "miniscript src/descriptor/mr.rs:261 defines MrKey::psbt_sig_key")
    check("fn check_sighashes(psbt: &Psbt)" in examples_lines[140],
          "examples/signing_checks.rs:141 has standalone check_sighashes example")

    # Confirm zero SignOptions / allow_all_sighashes in src/ and crates/
    sign_opt_hits = []
    for root_dir in (os.path.join(repo, "src"), os.path.join(repo, "crates")):
        for dp, _, fns in os.walk(root_dir):
            for fn in fns:
                if fn.endswith(".rs"):
                    txt = open(os.path.join(dp, fn)).read()
                    if "SignOptions" in txt or "allow_all_sighashes" in txt or "check_sighashes" in txt:
                        sign_opt_hits.append(fn)
    check(len(sign_opt_hits) == 0, "zero SignOptions/allow_all_sighashes/check_sighashes references in src/ and crates/")
    check(re.search(r"\bpub\s+fn\s+sign(_|\b)", wallet_text) is None, "Wallet has no pub fn sign* method")

    # Tests coverage scan
    p2mr_tests = "\n".join(
        open(os.path.join(repo, f)).read()
        for f in ("tests/p2mr.rs", "tests/p2mr_regtest.rs", "tests/p2mr_vectors.rs")
    )
    for absent in ("TapSighashType::None", "TapSighashType::Single", "PlusAnyoneCanPay"):
        check(absent not in p2mr_tests, f"tests/p2mr*.rs never tests {absent}")


def run_cleanroom_model() -> None:
    print("\n== Part 3: Clean-room BIP 342 commitment & sighash-toggle counter drain ==")
    structure = UnbalancedStructure(16)
    check(WOTS_C_SIGNATURE_SIZE == 514, "WOTS_C_SIGNATURE_SIZE == 514")
    check(STATELESS_SIGNATURE_SIZE == 5777, "STATELESS_SIGNATURE_SIZE == 5777")
    check(structure.leaf_count() == 17, "unbalanced(16) has 17 stateful leaves (counters 0..=16)")

    expected_sizes = [
        548, 564, 580, 596, 612, 628, 644, 660,  # counters 0..7 (leaf_depth 1..8, index 1B)
        677, 693, 709, 725, 741, 757, 773, 789,  # counters 8..15 (leaf_depth 9..16, index 2B)
        789,                                      # counter 16 (leaf_depth 16, index 2B)
    ]
    actual_sizes = [structure.signature_size(c) for c in range(17)]
    check(actual_sizes == expected_sizes,
          f"unbalanced(16) exact per-counter bare sizes 548..789 match lib.rs formula")
    check(structure.signature_size(17) == 5777, "counter 17 -> Exhausted -> 5777-byte stateless fallback")

    # 3a: All 7 Taproot sighash types accepted; commitment behavior
    base_tx = {
        "version": 2,
        "locktime": 0,
        "inputs": [
            {"outpoint": "aa" * 32 + ":0", "sequence": 0xFFFFFFFD},
            {"outpoint": "bb" * 32 + ":1", "sequence": 0xFFFFFFFD},
        ],
        "outputs": [
            {"amount": 50_000_000, "spk": "5120" + "11" * 32},
            {"amount": 49_000_000, "spk": "5120" + "22" * 32},
        ],
    }
    prevouts = [
        {"amount": 60_000_000, "spk": "5120" + "33" * 32},
        {"amount": 40_000_000, "spk": "5120" + "44" * 32},
    ]
    leaf_hash = hashlib.sha256(b"leaf").digest()
    tx_redirected = {
        **base_tx,
        "outputs": [{"amount": 99_900_000, "spk": "5120" + "ee" * 32}],
    }
    tx_other_input = {
        **base_tx,
        "inputs": [base_tx["inputs"][0], {"outpoint": "cc" * 32 + ":9", "sequence": 0}],
    }
    tx_single_missing = {**base_tx, "outputs": []}

    check(psbt_sighash_type(None) == 0x00, "unset input.sighash_type -> Default (0x00)")
    check(psbt_sighash_type(0x00) == 0x00, "explicit 0x00 -> Default (0x00)")
    for raw in (0x00, 0x01, 0x02, 0x03, 0x81, 0x82, 0x83):
        check(psbt_sighash_type(raw) == raw, f"psbt_sighash_type accepts 0x{raw:02x} ({TAP_SIGHASH_TYPES[raw]})")
    try:
        psbt_sighash_type(0x04)
        check(False, "0x04 rejected")
    except ValueError:
        check(True, "0x04 rejected as InvalidSighashType")

    # Output commitment checks
    h_all_orig = bip342_p2mr_sighash(base_tx, 0, prevouts, leaf_hash, 0x02, 0x01)
    h_all_red = bip342_p2mr_sighash(tx_redirected, 0, prevouts, leaf_hash, 0x02, 0x01)
    check(h_all_orig != h_all_red, "SIGHASH_ALL (0x01) commits outputs (redirected tx changes digest)")

    h_none_orig = bip342_p2mr_sighash(base_tx, 0, prevouts, leaf_hash, 0x02, 0x02)
    h_none_red = bip342_p2mr_sighash(tx_redirected, 0, prevouts, leaf_hash, 0x02, 0x02)
    check(h_none_orig == h_none_red, "SIGHASH_NONE (0x02) leaves digest identical when all outputs are redirected")

    h_nacp_orig = bip342_p2mr_sighash(base_tx, 0, prevouts, leaf_hash, 0x02, 0x82)
    h_nacp_mod = bip342_p2mr_sighash(
        {**tx_other_input, "outputs": tx_redirected["outputs"]}, 0, prevouts, leaf_hash, 0x02, 0x82
    )
    check(h_nacp_orig == h_nacp_mod, "SIGHASH_NONE|ANYONECANPAY (0x82) leaves digest identical when outputs & other inputs change")

    try:
        bip342_p2mr_sighash(tx_single_missing, 0, prevouts, leaf_hash, 0x02, 0x03)
        check(False, "SINGLE without matching output errors")
    except ValueError as e:
        check("SingleMissingOutput" in str(e), "SIGHASH_SINGLE (0x03) with input_index >= outputs.len() -> Unsignable")

    # 3b: Output redirection verification under SIGHASH_NONE for fresh unbalanced(16) key (counter 0)
    pk_none = b"\x02" * 48
    store_none = MemoryStateStore()
    store_none.register(pk_none)
    c0 = store_none.reserve(pk_none, structure)
    sig_none_bare = make_model_shrincs_sig(pk_none, structure, c0, h_none_orig)
    sig_none_wire = sig_none_bare + bytes([0x02])
    check(len(sig_none_bare) == 548 and len(sig_none_wire) == 549,
          "fresh unbalanced(16) counter=0 under SIGHASH_NONE: 548B bare + 0x02 = 549B")
    sp = split_sig_and_sighash(sig_none_wire, signature_len_from_indicator(sig_none_wire[0]))
    check(sp is not None and sp[1] == 0x02 and verify_model_shrincs_sig(pk_none, structure, sp[0], h_none_red, [c0]),
          "SIGHASH_NONE signature verifies cleanly against the redirected-output transaction")

    # 3c: Sighash-toggle dedup bypass draining all 17 stateful counters of unbalanced(16)
    pk = b"\x01" * 48
    store = MemoryStateStore()
    store.register(pk)
    prop: dict[bytes, bytes] = {}
    slot = psbt_sig_key(pk, leaf_hash)
    issued: list[Optional[int]] = []
    sizes_seen: list[int] = []
    overwrites = 0

    for round_idx in range(18):
        ty = 0x00 if round_idx % 2 == 0 else 0x01  # alternate Default (0x00) <-> All (0x01)
        msg = bip342_p2mr_sighash(base_tx, 0, prevouts, leaf_hash, 0x02, ty)
        # Dedup check (src/p2mr/mod.rs L298-305)
        keep = False
        if slot in prop:
            existing = prop[slot]
            sp_ex = split_sig_and_sighash(existing, signature_len_from_indicator(existing[0]))
            if sp_ex is not None and sp_ex[1] == ty and verify_model_shrincs_sig(pk, structure, sp_ex[0], msg, issued):
                keep = True
        if not keep:
            ctr = store.reserve(pk, structure)
            issued.append(ctr)
            raw_sig = make_model_shrincs_sig(pk, structure, ctr, msg)
            wire_sig = raw_sig if ty == 0x00 else raw_sig + bytes([ty])
            if slot in prop:
                overwrites += 1
            prop[slot] = wire_sig
            sizes_seen.append(len(wire_sig))

    check(issued[:17] == list(range(17)), "17 alternating Default<->All calls on unchanged tx consume counters 0..=16")
    check(store.states[pk] is None and issued[17] is None,
          "after 17 calls KeyState is Exhausted; call 18 falls back to stateless (None)")
    check(sizes_seen[0] == 548 and sizes_seen[16] == 789 and sizes_seen[17] == 5778,
          f"wire sizes progress 548B (c=0, Default) -> 789B (c=16, Default) -> 5778B (stateless + 0x01)")
    check(overwrites == 17, "17 valid prior signatures silently overwritten in single (key, leaf_hash) slot")
    check(len(set(issued[:17])) == 17, "all 17 stateful counters distinct (store-then-sign: no one-time key reuse)")

    # Confirm same-type re-run IS idempotent (no new counter spent)
    msg_same = bip342_p2mr_sighash(base_tx, 0, prevouts, leaf_hash, 0x02, 0x01)
    sp_same = split_sig_and_sighash(prop[slot], signature_len_from_indicator(prop[slot][0]))
    check(sp_same is not None and sp_same[1] == 0x01 and verify_model_shrincs_sig(pk, structure, sp_same[0], msg_same, issued),
          "same-type re-run hits dedup cache and consumes 0 additional counters")

    # 3d: ECC encoding check (explicit trailing 0x00 rejected by split_sig_and_sighash)
    ecc_pk = b"\x03" * 32
    ecc_sig = make_model_ecc_sig(ecc_pk, h_all_orig)
    check(split_sig_and_sighash(ecc_sig, SECP256K1_SIGNATURE_SIZE) == (ecc_sig, 0x00),
          "64-byte ECC sig -> Default (0x00)")
    check(split_sig_and_sighash(ecc_sig + b"\x01", SECP256K1_SIGNATURE_SIZE) == (ecc_sig, 0x01),
          "65-byte ECC sig with trailing 0x01 -> All (0x01)")
    check(split_sig_and_sighash(ecc_sig + b"\x00", SECP256K1_SIGNATURE_SIZE) is None,
          "65-byte ECC sig with trailing 0x00 rejected (Encoding)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", help="Path to read-only bdk-hashcover checkout at 30a15c69")
    ap.add_argument("--miniscript-repo", help="Path to read-only bdk-hashcover miniscript checkout at 6db34cb1")
    args = ap.parse_args()
    if args.repo and args.miniscript_repo:
        run_repo_checks(args.repo, args.miniscript_repo)
    run_cleanroom_model()
    print(f"\n== Summary: {checks_passed} checks passed, {checks_failed} failed ==")
    return 0 if checks_failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
