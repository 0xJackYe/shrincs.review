#!/usr/bin/env python3
"""Clean-room verifier for camus-shrincs-kit macOS comparator sandbox gaps.

Models the exact command-construction and landrun-shim logic in
SimsGautam/camus-shrincs-kit at commit dd96cef5daa95d13ab43d02e9665b8ed5e986f7d:
  - campaigns/shrincs-hybrid/verifier/verify_hybrid.py (L584-616)
  - campaigns/shrincs-native/verifier/verify_native.py (L533-565)
  - campaigns/shrincs-hybrid/verifier/lean_sandbox.py (L139-207, L306-343)
  - campaigns/shrincs-native/verifier/lean_sandbox.py (L140-208, L310-347)

Pure stdlib Python; executes no upstream or contributor code.
"""
from __future__ import annotations

import json
import shlex


SEATBELT = "/usr/bin/sandbox-exec"


def build_darwin_comparator_cmd(
    toolchain: str,
    home: str,
    lean4export: str,
    comparator: str,
    comparator_config: str,
    shim_path: str,
) -> list[str]:
    """Exact replica of verify_hybrid.py L596-608 / verify_native.py L545-557."""
    base_env = {
        "PATH": f"{toolchain}/bin:/usr/bin:/bin",
        "HOME": home,
        "LEAN_SYSROOT": toolchain,
        "COMPARATOR_LEAN4EXPORT": lean4export,
        "LEAN_ABORT_ON_PANIC": "1",
    }
    argv = [f"{toolchain}/bin/lake", "env", comparator, comparator_config]
    merged = {**base_env, "COMPARATOR_LANDRUN": shim_path}
    return ["/usr/bin/env", "-i", *[f"{k}={v}" for k, v in sorted(merged.items())], *argv]


def build_linux_comparator_cmd(
    bwrap: str,
    toolchain: str,
    proj: str,
    lean4export: str,
    landrun: str,
    comparator: str,
    comparator_config: str,
) -> list[str]:
    """Exact replica of verify_hybrid.py L609-613 + lean_sandbox.py L336-343."""
    argv = [f"{toolchain}/bin/lake", "env", comparator, comparator_config]
    bwrap_prefix = [
        bwrap, "--unshare-all", "--unshare-pid", "--die-with-parent",
        "--new-session", "--clearenv", "--dev", "/dev", "--proc", "/proc",
        "--tmpfs", "/tmp", "--chdir", proj,
    ]
    env = {
        "PATH": f"{toolchain}/bin:/usr/bin:/bin",
        "LEAN_SYSROOT": toolchain,
        "HOME": "/nonexistent",
        "LEAN_ABORT_ON_PANIC": "1",
        "COMPARATOR_LEAN4EXPORT": lean4export,
        "COMPARATOR_LANDRUN": landrun,
    }
    env_prefix = ["/usr/bin/env", "-i", *[f"{k}={v}" for k, v in sorted(env.items())]]
    return [*bwrap_prefix, *env_prefix, *argv]


def landrun_shim_parse(args: list[str]) -> tuple[bool, str | None, list[str]]:
    """Exact model of lean_sandbox.py L315-324 bash flag-parsing loop.

    Returns (ok, cmd_or_error, remaining_args).
    Under `set -euo pipefail`, `shift 2` when `$# < 2` exits non-zero (fail).
    """
    i = 0
    n = len(args)
    while i < n:
        tok = args[i]
        if tok == "--":
            i += 1
            break
        if tok in ("--ro", "--rox", "--rw", "--rwx", "--bind-tcp", "--connect-tcp", "--log-level", "--env"):
            if i + 2 > n:
                return (False, f"shift 2 failed on trailing {tok!r} (only {n - i} arg left)", [])
            i += 2
        elif tok.startswith("-"):
            i += 1
        else:
            break
    if i >= n:
        return (False, "landrun shim: no command", [])
    return (True, args[i], args[i + 1 :])


def main() -> None:
    tc = "/cache/toolchain"
    home = "/work/full/home"
    proj = "/work/full/project"
    l4e = "/cache/tools/lean4export"
    cmp_bin = "/cache/tools/comparator"
    cfg = "/repo/verifier/comparator.json"
    shim = "/work/full/seatbelt-landrun"
    landrun = "/cache/tools/landrun/landrun"

    darwin_cmd = build_darwin_comparator_cmd(tc, home, l4e, cmp_bin, cfg, shim)
    linux_cmd = build_linux_comparator_cmd("/usr/bin/bwrap", tc, proj, l4e, landrun, cmp_bin, cfg)

    print("=== 1. Outer sandbox comparison ===")
    print(f"Darwin argv[0]: {darwin_cmd[0]}  (outer sandbox-exec present: {SEATBELT in darwin_cmd})")
    print(f"Linux  argv[0]: {linux_cmd[0]}  (outer bwrap present: {linux_cmd[0] == '/usr/bin/bwrap'})")
    assert darwin_cmd[0] == "/usr/bin/env"
    assert SEATBELT not in darwin_cmd
    assert linux_cmd[0] == "/usr/bin/bwrap"
    assert "--unshare-all" in linux_cmd

    print("\n=== 2. Shim flag-parser edge cases (lean_sandbox.py L315-324) ===")
    cases = [
        ("standard two-token flags", ["--best-effort", "--ro", "/", "--rw", "/dev", "--", "/bin/echo", "ok"]),
        ("unknown flag taking value (no --)", ["--best-effort", "--some-opt", "/tmp/val", "/bin/echo", "ok"]),
        ("equals-form --ro=/", ["--best-effort", "--ro=/", "/bin/echo", "ok"]),
        ("dangling --env without value", ["--env"]),
    ]
    results = {}
    for label, argv in cases:
        ok, cmd_or_err, rest = landrun_shim_parse(argv)
        results[label] = (ok, cmd_or_err, rest)
        print(f"  {label}: ok={ok}, cmd/err={cmd_or_err!r}, rest={rest}")

    # Standard invocation works; unknown flag-with-value misparses value as cmd; dangling --env aborts under set -e.
    assert results["standard two-token flags"] == (True, "/bin/echo", ["ok"])
    assert results["unknown flag taking value (no --)"] == (True, "/tmp/val", ["/bin/echo", "ok"])
    assert results["equals-form --ro=/"][0] is True
    assert results["dangling --env without value"][0] is False

    print("\n=== 3. Fixed Darwin outer-Seatbelt command ===")
    fixed_darwin_cmd = [SEATBELT, "-p", "<fork_profile>", *darwin_cmd]
    print(f"Fixed Darwin argv[0]: {fixed_darwin_cmd[0]}  (outer sandbox-exec present: {SEATBELT in fixed_darwin_cmd})")
    assert fixed_darwin_cmd[0] == SEATBELT

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
