#!/usr/bin/env python3
"""Clean-room verification of lean_sandbox.py landrun_shim_script, minimal_env, and bwrap_args defects
in SimsGautam/camus-shrincs-kit at commit dd96cef5daa95d13ab43d02e9665b8ed5e986f7d.

Models the exact logic of lean_sandbox.py using Python stdlib only (no upstream code imported or executed).
"""
from __future__ import annotations

import os
import shlex
import subprocess
import tempfile
from pathlib import Path


def model_minimal_env(toolchain: str, lean_path: list[str], extra_env: dict[str, str]) -> dict[str, str]:
    """Exact model of lean_sandbox.py minimal_env (hybrid L104-119, native L105-120)."""
    env = {
        'PATH': f'{toolchain}/bin:/usr/bin:/bin',
        'LEAN_SYSROOT': toolchain,
        'HOME': '/nonexistent',
        'LEAN_ABORT_ON_PANIC': '1',
    }
    if lean_path:
        env['LEAN_PATH'] = ':'.join(lean_path)
    for key, value in extra_env.items():
        if key in ('LEAN_SYSROOT', 'LEAN_PATH') or '=' in key or '\0' in value:
            raise RuntimeError(f'refusing to override sandbox variable {key!r}')
        env[key] = value
    return env


def model_landrun_shim_parse(argv: list[str]) -> tuple[int, str, str]:
    """Run a clean-room bash script with the exact flag-parsing loop from landrun_shim_script
    (hybrid L311-327, native L315-331), printing the resolved cmd and remaining args instead of execing sandbox-exec."""
    script = """#!/bin/bash
set -euo pipefail
case "${1:-}" in -V|--version) echo "seatbelt-landrun"; exit 0;; esac
while [[ $# -gt 0 ]]; do
  case "$1" in
    --) shift; break ;;
    --ro|--rox|--rw|--rwx|--bind-tcp|--connect-tcp|--log-level|--env) shift 2 ;;
    -*) shift ;;
    *) break ;;
  esac
done
[[ $# -gt 0 ]] || { echo "landrun shim: no command" >&2; exit 2; }
cmd="$1"; shift
printf 'CMD=%s ARGS=%s\\n' "$cmd" "$*"
"""
    with tempfile.NamedTemporaryFile('w', suffix='.sh', delete=False) as tf:
        tf.write(script)
        path = tf.name
    try:
        os.chmod(path, 0o755)
        res = subprocess.run(['/bin/bash', path, *argv], capture_output=True, text=True)
        return res.returncode, res.stdout.strip(), res.stderr.strip()
    finally:
        os.unlink(path)


def model_bwrap_args(toolchain: str, reads: list[str], lean_path: list[str],
                     execs: list[str], writes: list[str]) -> list[str]:
    """Exact model of lean_sandbox.py bwrap_args (hybrid L186-202, native L187-203)."""
    args = ['/usr/bin/bwrap', '--unshare-all', '--unshare-pid', '--die-with-parent', '--new-session',
            '--clearenv', '--dev', '/dev', '--proc', '/proc', '--tmpfs', '/tmp']
    seen = set()
    for path in [toolchain, *reads, *lean_path, *execs]:
        if path not in seen:
            seen.add(path)
            args += ['--ro-bind', path, path]
    for path in writes:
        args += ['--bind', path, path]
    return args


def main() -> None:
    # Defect 1a: landrun_shim_script crashes under set -e when a 2-arg flag appears at the end (no value)
    rc, out, err = model_landrun_shim_parse(['--ro'])
    assert rc != 0 and 'shift' not in out, f'Expected bash shift 2 failure, got rc={rc}'
    print(f'[1a] landrun_shim_script with trailing --ro (1 arg left): rc={rc} (aborts under set -euo pipefail)')

    # Defect 1b: landrun_shim_script drops unrecognized short/long value flags' arguments or misparses --ro=...
    rc2, out2, err2 = model_landrun_shim_parse(['--ro=/tmp/a', '--', '/usr/bin/true'])
    assert rc2 == 0 and out2 == 'CMD=/usr/bin/true ARGS='
    # Short/unlisted option with separate value: e.g. `-l debug /usr/bin/true`
    rc3, out3, err3 = model_landrun_shim_parse(['-l', 'debug', '/usr/bin/true'])
    assert rc3 == 0 and out3 == 'CMD=debug ARGS=/usr/bin/true'
    print(f'[1b] landrun_shim_script with [-l, debug, /usr/bin/true]: {out3!r} (treats value "debug" as command)')

    # Defect 2: minimal_env blocks LEAN_SYSROOT and LEAN_PATH, but permits PATH and LEAN_ABORT_ON_PANIC
    # and allows NUL/empty keys or non-string/weird keys without checking '\0' in key
    env = model_minimal_env('/tc', ['/base'], {'PATH': '/attacker/bin', 'LEAN_ABORT_ON_PANIC': '0'})
    assert env['PATH'] == '/attacker/bin'
    assert env['LEAN_ABORT_ON_PANIC'] == '0'
    print(f'[2a] minimal_env allowed extra_env to override PATH={env["PATH"]!r} and LEAN_ABORT_ON_PANIC={env["LEAN_ABORT_ON_PANIC"]!r}')

    env_nul_key = model_minimal_env('/tc', [], {'BAD\0KEY': 'val'})
    assert 'BAD\0KEY' in env_nul_key
    print(f'[2b] minimal_env accepted NUL byte in key name ("\\0" checked only on value, not key)')

    # Defect 3: bwrap_args deduplicates only read-only binds, not writes, and binds overlapping write after ro-bind
    args = model_bwrap_args(
        toolchain='/cache/toolchain',
        reads=['/work/proj'],
        lean_path=[],
        execs=[],
        writes=['/work/proj/.lake', '/work/proj/.lake'],
    )
    bind_count = sum(1 for a in args if a == '--bind')
    assert bind_count == 2
    print(f'[3] bwrap_args emitted {bind_count} duplicate --bind flags for duplicate writes entry (no seen-set on writes)')

    print('ALL VERIFICATION CHECKS PASSED')


if __name__ == '__main__':
    main()
