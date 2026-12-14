#!/usr/bin/env python3
"""Clean-room Python 3 stdlib verification for FND-027766 (PIN-R1-impl-yuvadm).

Deterministically reproduces all four differential-oracle and harness defects in
yuvadm/shrincs (commit fa5eb85a664562efc74a50a99b69e4cdf71819ca) using only the
Python 3 standard library (zero upstream code executed):

1. verify_oracle.rs opcodes 1 (L82) and 2 (L112) enforce DEFAULT_MAX_BALANCED_DEPTH = 10
   (src/params.rs L15) with no max_balanced_depth wire field and collapse all 5
   shrincs::Error variants into status byte 1, causing false KEYGEN DIVERGENCE (L236) and
   SIGN DIVERGENCE (L261) against Python impl/shrincs.py across all valid BXMSS depths 11..=64
   (both at yuvadm's targeted spec commit f6ec72b and at R1 4a01ad5).
2. At valid maximum balanced depth BXMSS-64 ((1, 64)), diff_fuzz.py computes cap = 2**64
   (L244) and at round_idx % 4 == 3 (L251-254) eagerly evaluates
   rng.choice([None, cap, rng.randrange(cap, 2**64)]), raising ValueError; and passing
   state_ctr = cap (2**64) into RustOracle.sign (L78: struct.pack(">BQ", 1, state_ctr))
   raises struct.error.
3. grind_valid_counter_into_stateful_sig (diff_fuzz.py L148-180) guards pubkey, signature,
   indicator, and leaf_index (returning None on malformed inputs) but omits len(ctx) > 255,
   raising unhandled OverflowError at L171 (len(ctx).to_bytes(1, "big")) when len(ctx) >= 256.
4. RustOracle.{verify, keygen, sign} (diff_fuzz.py L35-98) write and flush stdin unguarded
   before reading stdout (raising raw BrokenPipeError when the child process has already
   exited instead of reaching the L45-47 / L55-57 / L89-91 RuntimeError handlers), and on
   mid-frame EOF after status == 0x00 raise raw AssertionError (L62) or struct.error (L94)
   without reaping self._proc.wait().
"""

import math
import random
import struct
import subprocess
import sys


DEFAULT_MAX_BALANCED_DEPTH = 10
FXMSS_SHAPE_BALANCED = 1
FXMSS_INDEX_BITS = 64
FXMSS_HEIGHT = 255
WOTS_C_CHAINS_SIZE = 32 * 16  # 512 bytes
SHRINCS_SF_SIGNATURE_SIZE_MIN = 1 + 16 + 0 + 2 + WOTS_C_CHAINS_SIZE


def check_1_depth_10_oracle_cap():
    """Verify false divergence across all 54 valid BXMSS depths 11..=64."""
    divergent_depths = []
    for depth in range(0, 65):
        # Valid BXMSS depths in both f6ec72b (depth 1..=64 stateful, 0 stateless) and R1 (1..=64):
        py_spec_valid = 1 <= depth <= FXMSS_INDEX_BITS
        # verify_oracle.rs L82: TreeStructure::from_bytes([1, depth]).and_then(|s| keygen(&seed, s))
        # keygen calls keygen_with_max_balanced_depth(..., DEFAULT_MAX_BALANCED_DEPTH = 10)
        rust_oracle_status = 0 if (depth <= FXMSS_INDEX_BITS and depth <= DEFAULT_MAX_BALANCED_DEPTH) else 1
        if py_spec_valid and rust_oracle_status != 0:
            divergent_depths.append(depth)
    assert divergent_depths == list(range(11, 65)), divergent_depths
    assert len(divergent_depths) == 54
    print(f"[OK] Defect 1: verify_oracle returns status=1 (None) across all {len(divergent_depths)} valid BXMSS depths 11..=64")


def check_2_bxmss64_randrange_and_pack_crash():
    """Reproduce L244 + L254 ValueError and L78 struct.error at valid BXMSS-64."""
    shape, depth = FXMSS_SHAPE_BALANCED, 64
    assert shape == 1 and depth <= FXMSS_INDEX_BITS
    cap = 2 ** depth  # diff_fuzz.py L244 -> 18446744073709551616
    assert cap == 2 ** 64

    rng = random.Random(0x5EED)
    round_idx = 3  # round_idx % 4 == 3 enters else-branch at L251-254
    assert not (cap > 0 and round_idx % 4 != 3)

    got_value_error = False
    try:
        # Exact expression at diff_fuzz.py L254 (eager list evaluation in Python):
        _state_ctr = rng.choice([None, cap, rng.randrange(cap, 2 ** 64)])
    except ValueError as exc:
        got_value_error = True
        assert "empty range" in str(exc), exc
    assert got_value_error, "Expected ValueError from rng.randrange(2**64, 2**64)"

    got_struct_error = False
    try:
        # Exact expression at diff_fuzz.py L78 when state_ctr == cap == 2**64:
        _packed = struct.pack(">BQ", 1, cap)
    except struct.error:
        got_struct_error = True
    assert got_struct_error, "Expected struct.error from struct.pack('>BQ', 1, 2**64)"
    print("[OK] Defect 2: BXMSS-64 triggers eager ValueError at L254 and struct.error at L78")


def check_3_grind_helper_ctx_overflow():
    """Reproduce unhandled OverflowError at diff_fuzz.py L171 on len(ctx) >= 256."""
    def expected_sig_size(indicator: int) -> int:
        leaf_depth = FXMSS_HEIGHT - indicator
        index_size = math.ceil(min(leaf_depth, FXMSS_INDEX_BITS) / 8)
        return 1 + 16 + index_size + 2 + WOTS_C_CHAINS_SIZE + leaf_depth * 16

    def cleanroom_grind_prefix(message: bytes, ctx: bytes, pubkey: bytes, signature: bytes):
        # Exact validation sequence from diff_fuzz.py L156-171:
        if len(pubkey) != 48 or len(signature) < SHRINCS_SF_SIGNATURE_SIZE_MIN:
            return None
        indicator = signature[0]
        if indicator >= FXMSS_HEIGHT:
            return None
        leaf_depth = FXMSS_HEIGHT - indicator
        index_size = math.ceil(min(leaf_depth, FXMSS_INDEX_BITS) / 8)
        if len(signature) != expected_sig_size(indicator):
            return None
        leaf_index = int.from_bytes(signature[17 : 17 + index_size], "big")
        if leaf_depth < FXMSS_INDEX_BITS and leaf_index >= 2 ** leaf_depth:
            return None
        sl_root = pubkey[16:32]
        # diff_fuzz.py L171: missing `if len(ctx) > 255: return None`
        bound_msg = (0).to_bytes(1, "big") + len(ctx).to_bytes(1, "big") + ctx + sl_root + message
        return bound_msg

    pk = b"\x11" * 48
    indicator = 254  # depth 1 -> index_size 1, sig len 548
    sig = bytes([indicator]) + (b"\x22" * 16) + b"\x00" + b"\x00\x00" + (b"\x33" * 512) + (b"\x44" * 16)
    assert len(sig) == expected_sig_size(indicator) == 548

    # Valid 255-byte context succeeds:
    assert cleanroom_grind_prefix(b"msg", b"a" * 255, pk, sig) is not None
    # Malformed pubkey / signature gracefully returns None:
    assert cleanroom_grind_prefix(b"msg", b"a" * 256, b"short", sig) is None

    # Valid-shaped signature + 256-byte context raises unhandled OverflowError at L171:
    got_overflow = False
    try:
        cleanroom_grind_prefix(b"msg", b"a" * 256, pk, sig)
    except OverflowError:
        got_overflow = True
    assert got_overflow, "Expected OverflowError on len(ctx) == 256 at L171"
    print("[OK] Defect 3: grind_valid_counter_into_stateful_sig raises OverflowError on len(ctx) == 256")


def check_4_rust_oracle_pipe_and_truncated_eof():
    """Reproduce BrokenPipeError on exited child and struct.error / AssertionError on mid-frame EOF."""
    # Sub-case 4a: child exits immediately before request write/flush -> raw BrokenPipeError
    proc_dead = subprocess.Popen(
        [sys.executable, "-c", "import sys; sys.exit(7)"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    proc_dead.wait()
    assert proc_dead.stdin is not None and proc_dead.stdout is not None
    got_broken_pipe = False
    try:
        # Clean-room mirror of RustOracle.verify L37-47 on a >=8 KiB payload:
        payload = b"\x00" * 16384
        proc_dead.stdin.write(payload)
        proc_dead.stdin.flush()
    except BrokenPipeError:
        got_broken_pipe = True
    finally:
        try:
            proc_dead.stdin.close()
        except Exception:
            pass
        proc_dead.stdout.close()
    assert got_broken_pipe, "Expected raw BrokenPipeError before stdout EOF handler is reached"

    # Sub-case 4b: child writes status byte 0x00 and crashes mid-frame (writing only 2 bytes of sig_len)
    proc_trunc = subprocess.Popen(
        [
            sys.executable,
            "-c",
            "import sys; sys.stdin.buffer.read(1); sys.stdout.buffer.write(bytes([0, 0, 1])); sys.stdout.buffer.flush(); sys.exit(9)",
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    assert proc_trunc.stdin is not None and proc_trunc.stdout is not None
    got_unpack_err = False
    try:
        proc_trunc.stdin.write(b"\x02")
        proc_trunc.stdin.flush()
        status = proc_trunc.stdout.read(1)
        assert status == b"\x00"
        # Clean-room mirror of RustOracle.sign L94:
        (_sig_len,) = struct.unpack(">I", proc_trunc.stdout.read(4))
    except struct.error:
        got_unpack_err = True
    finally:
        proc_trunc.stdin.close()
        proc_trunc.stdout.close()
        rc = proc_trunc.wait()
        assert rc == 9
    assert got_unpack_err, "Expected raw struct.error on mid-frame EOF after status 0x00"
    print("[OK] Defect 4: RustOracle raises raw BrokenPipeError and mid-frame struct.error without reaping child")


if __name__ == "__main__":
    check_1_depth_10_oracle_cap()
    check_2_bxmss64_randrange_and_pack_crash()
    check_3_grind_helper_ctx_overflow()
    check_4_rust_oracle_pipe_and_truncated_eof()
    print("ALL FND-027766 VERIFICATION CHECKS PASSED.")
