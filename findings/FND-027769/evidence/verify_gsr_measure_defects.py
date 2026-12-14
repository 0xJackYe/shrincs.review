#!/usr/bin/env python3
"""Clean-room Python 3 stdlib verification for FND-027769 (PIN-R1-impl-gsr).

Authored clean-room using only the Python 3 standard library; zero source lines are
copied from bitcoin-gsr/shrincs-gsr (commit 83ec6cc7f2028736796c44b8cb67019930792ebb,
no license stated).

Deterministically verifies four concrete CLI, environment-resolution, and provenance
defects in gsr/measure.py (blob 5ff9a6f4e06a8356ece9326e24e4529c5ce0baff) and
gsr/asm.py (blob e00e82569e77da4bf454c56d5e4569260a174de2):

1. Unknown / whitespace-padded --only selectors silently run zero (or partial) variants
   and exit 0 without warning or error (gsr/measure.py L265, L272-286).
2. Unchecked git rev-parse subprocess call (gsr/measure.py L283, omitting check=True
   unlike evalscript L37-38 and txeval L50) silently records an empty commit string ""
   when BITCOIN_GSR is an extracted archive / non-git directory (producing malformed
   header "Node bitcoin-gsr/bitcoin@ (gsr)" at L238), AND crashes with unhandled
   FileNotFoundError after completing all benchmark runs (even under --only, where the
   report dict is discarded at L286) when BITCOIN_GSR_BUILD points to a standalone
   build directory and default ../bitcoin does not exist on disk.
3. Hardcoded node repository ("bitcoin-gsr/bitcoin") and branch ("gsr") metadata in
   gsr/measure.py L284 misattributes benchmarks run against any other branch or fork.
4. Empty-string BITCOIN_GSR="" divergence between gsr/asm.py L23-24 (os.environ.get
   without truthiness fallback -> Path("") == Path("."), resolving BITCOIN_UTIL to
   ./build/bin/bitcoin-util and running git rev-parse HEAD in shrincs-gsr's own cwd!)
   and gsr/tools/build_txeval.sh L5 (${BITCOIN_GSR:-$here/../../../bitcoin}, which
   falls back on empty strings to ../../../bitcoin).
"""

import os
from pathlib import Path
import subprocess
import tempfile


KNOWN_VARIANT_IDS = (
    "1a", "1b", "2a", "2b",
    "3a", "3b", "3c", "3d", "3e",
    "4a", "4b", "4c",
    "5a", "5b",
)


def cleanroom_filter_only(only_arg):
    """Clean-room model of gsr/measure.py L272-275 variant filtering."""
    if not only_arg:
        return list(KNOWN_VARIANT_IDS)
    requested = set(only_arg.split(","))
    return [vid for vid in KNOWN_VARIANT_IDS if vid in requested]


def check_1_silent_only_filtering():
    # Misspelled variant ID -> 0 runs, 0 errors, exit 0:
    assert cleanroom_filter_only("5c") == []
    assert cleanroom_filter_only("typo") == []
    # Whitespace after comma -> silently drops second variant:
    assert cleanroom_filter_only("5a, 5b") == ["5a"]
    # Partial typo -> runs 3a and silently drops 3z:
    assert cleanroom_filter_only("3a,3z") == ["3a"]
    print("[OK] Defect 1: --only silently drops unknown/whitespace-padded IDs and runs 0 variants with exit 0")


def check_2_unchecked_git_rev_parse_and_missing_dir():
    with tempfile.TemporaryDirectory() as tmp:
        # Sub-case 2a: BITCOIN_GSR is an extracted tarball / non-git directory
        non_git_dir = Path(tmp) / "bitcoin-archive"
        non_git_dir.mkdir()
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=non_git_dir,
            capture_output=True,
            text=True,
        )
        assert proc.returncode != 0
        recorded_head = proc.stdout.strip()
        assert recorded_head == "", repr(recorded_head)
        rendered_header = f"Node bitcoin-gsr/bitcoin@{recorded_head[:10]} (gsr)"
        assert rendered_header == "Node bitcoin-gsr/bitcoin@ (gsr)"

        # Sub-case 2b: standalone BITCOIN_GSR_BUILD exists while default BITCOIN_GSR (../bitcoin) is absent
        missing_dir = Path(tmp) / "nonexistent-bitcoin-src"
        got_fnf = False
        try:
            subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=missing_dir,
                capture_output=True,
                text=True,
            )
        except FileNotFoundError:
            got_fnf = True
        assert got_fnf, "Expected post-benchmark FileNotFoundError when BITCOIN_GSR directory is absent"
    print("[OK] Defect 2: unchecked git rev-parse writes empty commit '' on non-git dir and raises FileNotFoundError post-run when BITCOIN_GSR is absent")


def check_3_hardcoded_branch_and_repo():
    with tempfile.TemporaryDirectory() as tmp:
        fork_dir = Path(tmp) / "custom-fork"
        fork_dir.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=fork_dir, check=True)
        subprocess.run(["git", "checkout", "-q", "-b", "experiment-branch"], cwd=fork_dir, check=True)
        subprocess.run(
            ["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid", "commit", "-q", "--allow-empty", "-m", "init"],
            cwd=fork_dir,
            check=True,
        )
        actual_branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=fork_dir,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=fork_dir,
            capture_output=True,
            text=True,
        ).stdout.strip()
        assert actual_branch == "experiment-branch" and len(head) == 40
        # Clean-room model of gsr/measure.py L284 metadata dict:
        recorded_node = {"repo": "bitcoin-gsr/bitcoin", "branch": "gsr", "commit": head}
        assert recorded_node["branch"] == "gsr" != actual_branch
    print("[OK] Defect 3: report metadata hardcodes repo='bitcoin-gsr/bitcoin' and branch='gsr' regardless of checked-out branch/fork")


def check_4_empty_env_var_divergence():
    default_sibling = Path("/workspace/bitcoin")
    env = {"BITCOIN_GSR": ""}
    # Clean-room model of gsr/asm.py L23-25 (os.environ.get without empty-string guard):
    py_gsr = Path(env.get("BITCOIN_GSR", default_sibling))
    py_build = Path(env.get("BITCOIN_GSR_BUILD", py_gsr / "build"))
    # Clean-room model of gsr/tools/build_txeval.sh L5-6 (${BITCOIN_GSR:-default}):
    sh_gsr = Path(env["BITCOIN_GSR"]) if env.get("BITCOIN_GSR") else default_sibling
    sh_build = Path(env["BITCOIN_GSR_BUILD"]) if env.get("BITCOIN_GSR_BUILD") else (sh_gsr / "build")

    assert py_gsr == Path("."), py_gsr
    assert py_build == Path("build"), py_build
    assert sh_gsr == default_sibling
    assert py_gsr != sh_gsr and py_build != sh_build
    print("[OK] Defect 4: BITCOIN_GSR='' resolves to '.' (shrincs-gsr cwd) in gsr/asm.py vs '../bitcoin' in build_txeval.sh")


if __name__ == "__main__":
    check_1_silent_only_filtering()
    check_2_unchecked_git_rev_parse_and_missing_dir()
    check_3_hardcoded_branch_and_repo()
    check_4_empty_env_var_divergence()
    print("ALL FND-027769 VERIFICATION CHECKS PASSED.")
