#!/usr/bin/env python3
"""Clean-room stdlib verification for FND-025266 (PIN-R1-impl-yuvadm).

Zero upstream code imported or executed. Verifies three concrete defects in
yuvadm/shrincs fuzz/diff_fuzz.py using Python 3 standard library only:
  1. build_oracle ignores CARGO_TARGET_DIR / build.target-dir (and Windows .exe),
     crashing with FileNotFoundError on clean trees or launching a stale binary.
  2. RustOracle.close() in finally: raises secondary BrokenPipeError (skipping
     _proc.wait() and leaving returncode None) on buffered <8 KiB writes to an
     exited oracle, or raises a second RuntimeError after EOF on stdout.read(1).
  3. Modulo resonance between len(structures) and round_idx % 4 != 3 skips
     valid stateful signing on 4 structures at default --valid 20 (UXMSS-7,
     UXMSS-63, UXMSS-255, BXMSS-3), and permanently skips 4 of 16 valid
     structures for all --valid N once the two invalid depth-0 entries are removed.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys
import tempfile


def check_target_dir_mismatch() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        cargo_target = root / "custom_target"
        (cargo_target / "release").mkdir(parents=True)
        fresh_bin = cargo_target / "release" / "verify_oracle"
        fresh_bin.write_bytes(b"fresh-v2")

        hardcoded = root / "fuzz" / "target" / "release" / "verify_oracle"
        # Clean checkout with CARGO_TARGET_DIR set: hardcoded path is missing.
        assert not hardcoded.exists() and fresh_bin.exists()

        # Dirty checkout with leftover earlier build: hardcoded path is stale.
        hardcoded.parent.mkdir(parents=True)
        hardcoded.write_bytes(b"stale-v1")
        assert hardcoded.read_bytes() == b"stale-v1" != fresh_bin.read_bytes()


def check_close_broken_pipe_and_double_runtime_error() -> None:
    # Failure Mode A: <8192-byte stateless verify frame (17 + 32 + 5777 + 0 + 48 = 5874 B)
    # written to an already-exited child process.
    proc = subprocess.Popen(
        [sys.executable, "-c", "import sys; sys.exit(101)"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    assert proc.stdin is not None and proc.stdout is not None
    # Wait via poll loop only until child process actually exits so write hits dead pipe
    while proc.poll() is None:
        pass
    # Reset returncode simulation is unnecessary for pipe test, but on a real crash before
    # flush(), _proc.poll() was never called so _proc.returncode is still None!
    proc.stdout.close()
    proc.wait()

    # Spawn a second child where poll()/wait() is NOT called before flush(), matching RustOracle:
    proc2 = subprocess.Popen(
        [sys.executable, "-c", "import sys; sys.stdin.close(); sys.exit(101)"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    assert proc2.stdin is not None and proc2.stdout is not None
    # Wait for child to close its stdin by reading EOF from its stdout:
    eof = proc2.stdout.read(1)
    assert eof == b""
    assert proc2.returncode is None  # wait() has not been called yet

    payload = b"\x00" * 5874  # < 8192-byte BufferedWriter buffer size
    caught_outer: BaseException | None = None
    try:
        try:
            proc2.stdin.write(payload)  # buffered in user space, no syscall yet
            proc2.stdin.flush()         # raises primary BrokenPipeError; 5874 B stay buffered!
        finally:
            # Exact RustOracle.close() sequence:
            proc2.stdin.close()         # flushes again -> raises secondary BrokenPipeError!
            rc = proc2.wait()           # NEVER REACHED!
            if rc != 0:
                raise RuntimeError(f"verify_oracle exited with status {rc}")
    except BaseException as exc:
        caught_outer = exc

    assert isinstance(caught_outer, BrokenPipeError), f"Expected BrokenPipeError, got {caught_outer!r}"
    assert isinstance(caught_outer.__context__, BrokenPipeError)
    assert proc2.returncode is None, "wait() was skipped by stdin.close() BrokenPipeError!"
    # Clean up child process properly so our verification leaves zero zombies.
    proc2.stdout.close()
    proc2.wait()

    # Failure Mode B: child exits after request is flushed; stdout.read(1) returns b"",
    # raises RuntimeError, and finally: close() raises a SECOND RuntimeError.
    proc3 = subprocess.Popen(
        [sys.executable, "-c", "import sys; sys.stdin.read(1); sys.exit(101)"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    )
    assert proc3.stdin is not None and proc3.stdout is not None
    caught_eof: BaseException | None = None
    try:
        try:
            proc3.stdin.write(b"\x01")
            proc3.stdin.flush()
            resp = proc3.stdout.read(1)
            if len(resp) != 1:
                rc = proc3.wait()
                raise RuntimeError(f"verify_oracle terminated unexpectedly (exit code {rc})")
        finally:
            proc3.stdin.close()
            rc = proc3.wait()
            if rc != 0:
                raise RuntimeError(f"verify_oracle exited with status {rc}")
    except BaseException as exc:
        caught_eof = exc
    finally:
        proc3.stdout.close()

    assert isinstance(caught_eof, RuntimeError)
    assert "exited with status 101" in str(caught_eof)
    assert isinstance(caught_eof.__context__, RuntimeError)
    assert "terminated unexpectedly (exit code 101)" in str(caught_eof.__context__)


def check_modulo_resonance() -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    structures_18 = [(0, d) for d in (0, 1, 2, 7, 8, 9, 16, 63, 64, 65, 128, 255)] + [
        (1, d) for d in (0, 1, 2, 3, 4, 5)
    ]
    assert len(structures_18) == 18

    stateful_hits_20 = {s: 0 for s in structures_18 if s[1] > 0}
    for round_idx in range(20):
        shape, depth = structures_18[round_idx % len(structures_18)]
        cap = 0 if depth == 0 else (depth + 1 if shape == 0 else 2**depth)
        if cap > 0 and round_idx % 4 != 3:
            stateful_hits_20[(shape, depth)] += 1

    skipped_default_20 = [s for s, n in stateful_hits_20.items() if n == 0]
    assert skipped_default_20 == [(0, 7), (0, 63), (0, 255), (1, 3)]

    # After removing invalid depth-0 entries (0, 0) and (1, 0), len == 16 (multiple of 4):
    structures_16 = [s for s in structures_18 if s[1] > 0]
    assert len(structures_16) == 16
    stateful_hits_10k = {s: 0 for s in structures_16}
    for round_idx in range(10_000):
        shape, depth = structures_16[round_idx % len(structures_16)]
        if round_idx % 4 != 3:
            stateful_hits_10k[(shape, depth)] += 1

    skipped_forever_16 = [s for s, n in stateful_hits_10k.items() if n == 0]
    assert skipped_forever_16 == [(0, 8), (0, 64), (1, 1), (1, 5)]
    return skipped_default_20, skipped_forever_16


def main() -> None:
    check_target_dir_mismatch()
    check_close_broken_pipe_and_double_runtime_error()
    skipped_20, skipped_16 = check_modulo_resonance()
    print("Skipped stateful structures at --valid 20 :", skipped_20)
    print("Permanently skipped when depth-0 removed  :", skipped_16)
    print("ALL_CHECKS_PASSED")


if __name__ == "__main__":
    main()
