#!/usr/bin/env python3
"""Clean-room static and behavioural model of bdk-dev's four finalized-input
verifiers vs. bitcoin-dev's VerifyScript empty-scriptSig rule (BIP 141).

Usage:
    python3 verify_scriptsig_omission.py [<dir-with-bdk-and-node-checkouts>]

Without arguments, runs the self-contained control-flow model only.
With a directory containing bdk/ and node/ checkouts at the pinned R1 commits,
also verifies git blob SHA-1s and audits every occurrence of 'script_sig'.
"""
import hashlib
import sys
from pathlib import Path
from typing import Optional


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def run_static_audit(root: Path) -> None:
    expected_blobs = {
        root / "bdk/src/p2mr/mod.rs": "12f145413f5d8f2e7dcca5eb236260eee36381f1",
        root / "bdk/src/shrincs/verify.rs": "65cf6b778df5f0a9b7d2ba64efe7195a052230d5",
        root / "bdk/examples/p2mr_signet.rs": "31dd1b092a5ea646e38bfa31f990ca9b59903115",
        root / "bdk/examples/shrincs.rs": "a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee",
        root / "node/src/script/interpreter.cpp": "2f3989308d270872db9e1c869b9084d232eb8925",
    }
    print("=== 1. Pinned Git Blob SHA-1 Verification ===")
    for path, expected in expected_blobs.items():
        actual = git_blob_sha1(path.read_bytes())
        assert actual == expected, f"Mismatch for {path}: {actual} != {expected}"
        print(f"  OK {path.name}: {actual}")

    print("\n=== 2. Static Reference Audit for script_sig / final_script_sig ===")
    for rel, fname in [
        (root / "bdk/src/p2mr/mod.rs", "src/p2mr/mod.rs"),
        (root / "bdk/src/shrincs/verify.rs", "src/shrincs/verify.rs"),
    ]:
        lines = rel.read_text().splitlines()
        hits = [(i + 1, line.strip()) for i, line in enumerate(lines) if "script_sig" in line]
        print(f"  {fname}: {len(hits)} occurrence(s) of 'script_sig':")
        for ln, text in hits:
            print(f"    L{ln}: {text}")


def node_verify_native_witness(script_sig: bytes, witness_valid: bool) -> str:
    # Mirrors shrincsnet/bitcoin-dev src/script/interpreter.cpp L2342-2351
    if len(script_sig) != 0:
        return "REJECT (SCRIPT_ERR_WITNESS_MALLEATED)"
    return "ACCEPT" if witness_valid else "REJECT (witness)"


def bdk_verify_tx_input(script_sig: bytes, witness_valid: bool) -> str:
    # Mirrors verify_p2mr_input (src/p2mr/mod.rs L699-797) and
    # verify_mux_input (src/shrincs/verify.rs L123-247): txin.script_sig is never read.
    _ = script_sig
    return "ACCEPT (Ok)" if witness_valid else "REJECT (Err)"


def bdk_verify_finalized_psbt_input(
    final_script_sig: Optional[bytes],
    final_script_witness_valid: bool,
) -> str:
    # Mirrors p2mr::verify_finalized_psbt_input (L800-818) and
    # shrincs::verify_finalized_psbt_input (L252-265): neither copies final_script_sig
    # onto tx.input[i].script_sig nor rejects non-empty final_script_sig.
    _ = final_script_sig
    return bdk_verify_tx_input(b"", final_script_witness_valid)


def main() -> None:
    if len(sys.argv) > 1:
        run_static_audit(Path(sys.argv[1]))
        print()

    print("=== Clean-Room Control-Flow Model (4 Verifiers vs. bitcoin-dev VerifyScript) ===")
    cases = [
        ("Valid native P2MR/P2TR witness, empty scriptSig", b"", None, True),
        ("Valid witness + OP_1 (0x51) in txin.script_sig", b"\x51", None, True),
        ("Valid witness + OP_1 (0x51) in psbt.final_script_sig", b"", b"\x51", True),
        ("Valid witness + push-only 0x0101 in psbt.final_script_sig", b"", b"\x01\x01", True),
    ]
    for label, tx_ss, psbt_ss, w_ok in cases:
        extracted_ss = psbt_ss if psbt_ss is not None else tx_ss
        n_res = node_verify_native_witness(extracted_ss, w_ok)
        tx_res = bdk_verify_tx_input(tx_ss, w_ok)
        psbt_res = bdk_verify_finalized_psbt_input(psbt_ss, w_ok)
        print(f"  Case: {label}")
        print(f"    bitcoin-dev VerifyScript:        {n_res}")
        print(f"    bdk verify_{{p2mr,mux}}_input:     {tx_res}")
        print(f"    bdk verify_finalized_psbt_input: {psbt_res}")
        if extracted_ss:
            assert n_res.startswith("REJECT")
            assert tx_res.startswith("ACCEPT") and psbt_res.startswith("ACCEPT")


if __name__ == "__main__":
    main()
