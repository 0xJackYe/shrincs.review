#!/usr/bin/env python3
"""Clean-room Python 3 stdlib verification for FND-019863.

Models `build_challenge()` and `run_judge()` in `SimsGautam/camus-shrincs-kit`
at pinned commit `dd96cef5daa95d13ab43d02e9665b8ed5e986f7d`:
  - `campaigns/shrincs-native/verifier/verify_native.py` (L334-363, L452-477, L726-732)
  - `campaigns/shrincs-hybrid/verifier/verify_hybrid.py` (L354-383, L497-522, L799-805)
and `run()` in `Judge.lean` (native L372-376, hybrid L372-376).

Demonstrates three concrete, reproducible defects in `build_challenge()`:
  1. Missing `res.timed_out` check -> reports `VERIFIER_DEPENDENCY_UNAVAILABLE`
     instead of `WALL_LIMIT` (unlike `compile_module`, `run_leanchecker`, `run_judge`,
     `run_comparator`).
  2. Cache-hit path returns `(root / 'done').read_text().strip()` without verifying
     that `Challenge.olean` exists or matches the stored SHA-256 (unlike `cas_verify`),
     so a corrupt/missing cached `Challenge.olean` misclassifies as `ORACLE_REJECT`
     (`judge-challenge`) or `EXIT_NONZERO` (`judge-io`) instead of
     `VERIFIER_DEPENDENCY_UNAVAILABLE` (or `POLICY_VIOLATION`) and permanently poisons
     that cache key.
  3. Non-race `os.rename(tmp, root)` failure (when `root` exists without `done`, or
     rename fails with `EACCES`/`ENOSPC`) discards `tmp` and then calls
     `(root / 'done').read_text()`, raising unhandled `FileNotFoundError` which
     `verify()` turns into generic `EXIT_NONZERO` (`internal`) instead of
     `VERIFIER_DEPENDENCY_UNAVAILABLE` (`challenge`).

Zero upstream code is imported or executed.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
from pathlib import Path


class VerifyFailure(Exception):
    def __init__(self, code: str, key: str, message: str):
        super().__init__(message)
        self.code = code
        self.key = key


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_challenge_model(
    cache_challenges: Path,
    key: str,
    *,
    sim_returncode: int = 0,
    sim_timed_out: bool = False,
    sim_olean_bytes: bytes = b"VALID_CHALLENGE_OLEAN",
    sim_rename_error: bool = False,
    campaign: str = "native",
) -> tuple[Path, str]:
    """Exact model of verify_native.py L334-363 / verify_hybrid.py L354-383."""
    pkg = "ShrincsGolf" if campaign == "native" else "ShrincsHybrid"
    root = cache_challenges / key
    olean = root / "out" / pkg / "Challenge.olean"
    if (root / "done").is_file():
        return olean, (root / "done").read_text().strip()

    tmp = cache_challenges / ".tmp-test"
    (tmp / "src" / pkg).mkdir(parents=True)
    (tmp / "out" / pkg).mkdir(parents=True)
    (tmp / "src" / pkg / "Challenge.lean").write_text("-- challenge\n")

    # Note: build_challenge checks ONLY `if res.returncode != 0:` (no `if res.timed_out:`)
    if sim_returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        raise VerifyFailure(
            "VERIFIER_DEPENDENCY_UNAVAILABLE",
            "challenge",
            "trusted challenge failed to compile",
        )

    (tmp / "out" / pkg / "Challenge.olean").write_bytes(sim_olean_bytes)
    digest = sha256_file(tmp / "out" / pkg / "Challenge.olean")
    (tmp / "done").write_text(digest + "\n")
    try:
        if sim_rename_error:
            raise OSError("simulated rename failure (e.g., EACCES/EXDEV/partial root)")
        os.rename(tmp, root)
    except OSError:
        shutil.rmtree(tmp, ignore_errors=True)
    return olean, (root / "done").read_text().strip()


def run_judge_challenge_step(olean: Path, expected_sha: str) -> str:
    """Exact model of Judge.lean L372-374 + verify_*.py run_judge L473-477/L518-522."""
    try:
        data = olean.read_bytes()
    except OSError as exc:
        # Judge catches IO error -> prints {"ok":false,"errors":["io: ..."]} -> kind == 'io' -> EXIT_NONZERO
        raise VerifyFailure("EXIT_NONZERO", "judge-io", f"io: {exc}")
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected_sha:
        # Judge emits "challenge: compiled ... digest mismatch" -> kind == 'challenge' -> ORACLE_REJECT!
        raise VerifyFailure(
            "ORACLE_REJECT",
            "judge-challenge",
            "challenge: compiled Challenge digest mismatch",
        )
    return "ok"


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        ch_dir = Path(td) / "challenges"
        ch_dir.mkdir()

        # Case 1: Timeout during trusted challenge compilation -> misclassified as VERIFIER_DEPENDENCY_UNAVAILABLE
        # In lean_sandbox.py run_command() (native L299, hybrid L295), timed_out=True sets returncode=-9.
        try:
            build_challenge_model(ch_dir, "k_timeout", sim_returncode=-9, sim_timed_out=True)
            raise AssertionError("expected VerifyFailure")
        except VerifyFailure as exc:
            assert exc.code == "VERIFIER_DEPENDENCY_UNAVAILABLE", exc.code
            assert exc.key == "challenge", exc.key
            print(f"[PASS] Case 1 (timeout misclassification): got {exc.code}/{exc.key} instead of WALL_LIMIT/challenge")

        # Case 2a: Poisoned/corrupted Challenge.olean under existing `done` file
        # build_challenge returns stale digest without checking Challenge.olean;
        # Judge.lean fails with `challenge: ...` which run_judge maps to ORACLE_REJECT (blaming the candidate!).
        olean, digest = build_challenge_model(ch_dir, "k_corrupt", campaign="hybrid")
        assert run_judge_challenge_step(olean, digest) == "ok"
        # Corrupt the cached Challenge.olean on disk
        olean.write_bytes(b"CORRUPTED_OLEAN")
        olean2, digest2 = build_challenge_model(ch_dir, "k_corrupt", campaign="hybrid")
        assert olean2 == olean and digest2 == digest
        try:
            run_judge_challenge_step(olean2, digest2)
            raise AssertionError("expected VerifyFailure")
        except VerifyFailure as exc:
            assert exc.code == "ORACLE_REJECT" and exc.key == "judge-challenge"
            print(f"[PASS] Case 2a (corrupted cached Challenge.olean): build_challenge returned stale digest; run_judge emitted {exc.code}/{exc.key} (blaming candidate)")

        # Case 2b: Missing Challenge.olean under existing `done` file
        olean.unlink()
        olean3, digest3 = build_challenge_model(ch_dir, "k_corrupt", campaign="hybrid")
        try:
            run_judge_challenge_step(olean3, digest3)
            raise AssertionError("expected VerifyFailure")
        except VerifyFailure as exc:
            assert exc.code == "EXIT_NONZERO" and exc.key == "judge-io"
            print(f"[PASS] Case 2b (missing cached Challenge.olean): build_challenge succeeded; run_judge emitted {exc.code}/{exc.key}")

        # Case 3: os.rename fails when `root` has no `done` file -> unhandled FileNotFoundError
        # verify()'s outer except (OSError, ValueError, KeyError, SandboxError) catches FileNotFoundError
        # as EXIT_NONZERO/internal instead of VERIFIER_DEPENDENCY_UNAVAILABLE/challenge.
        (ch_dir / "k_partial").mkdir()
        try:
            build_challenge_model(ch_dir, "k_partial", sim_rename_error=True)
            raise AssertionError("expected FileNotFoundError")
        except FileNotFoundError as exc:
            print(f"[PASS] Case 3 (non-race os.rename failure): escaped as {type(exc).__name__} -> EXIT_NONZERO/internal")

        # Case 4: Negative control — intact cache entry succeeds cleanly
        olean_ok, digest_ok = build_challenge_model(ch_dir, "k_ok", campaign="native")
        assert run_judge_challenge_step(olean_ok, digest_ok) == "ok"
        print("[PASS] Case 4 (negative control): intact cached Challenge.olean verified ok")


if __name__ == "__main__":
    main()
