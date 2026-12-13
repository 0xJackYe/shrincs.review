#!/usr/bin/env python3
"""Clean-room stdlib-only reproduction for FND-006026.

Reproduces three verifier defects in Layr-Labs/shrincs.golf at commit
248bc2094066e6566975fd8dfd486af571b9af6d:

1. Head-only `LOG_CAP = 4 MiB` stdout truncation in `verifier/verify.py` (lines 31,
   142-148, 236-240, blob ead7062e11cc0bd7745d1b18a6461ba9374df337) false-rejects
   valid submissions: `run_checked` keeps only the first 4,194,304 bytes of combined
   `lake env comparator` stdout/stderr and discards the tail (appending
   `\\n[output truncated]\\n`), after which line 236 requires
   `exit_code == 0 and 'Your solution is okay!' in log.read_text(...)`. Because
   `comparator` prints `'Your solution is okay!'` at the very end after compiling up
   to 1,000 Lean modules / 32 MiB of source, any valid build emitting >= 4 MiB of
   compiler/info output before the final verdict line is deterministically marked
   `status = 'rejected'` despite `exit_code == 0`.

2. String-literal-blind `strip_comments` in `verifier/check_submission.py` (lines 25-50,
   55, 150-157, blob 637415c7a4844c55c794ffa015e5e547d0171b29): `imports()` runs
   `strip_comments(source)` over the entire Lean file without tracking string literals
   (`"..."`), raw string literals (`r#"..."#`), or character literals (`'...'`). Valid
   Lean 4 files containing `"/-"` or `"-- ... /-"` inside string literals anywhere in
   the module body raise `ValueError('unclosed block comment')` (false-rejecting valid
   Lean submissions) or desynchronize comment nesting across subsequent lines.

3. Sandbox/property bugs in `verifier/verify.py` `linux_command` (lines 88-114) and
   `verifier/linux_exec.py` (lines 28-30, blob ef7845e31dddb6261dbbc8806a99f692484eade4):
   (a) `ProtectSystem=strict` is used without `ProtectHome=`, leaving the entire
   unprivileged operator `$HOME` (`~/.ssh`, `~/.config/gh`, `~/.aws`, `~/.netrc`)
   readable throughout untrusted Lean elaboration (`lake build` inside `comparator`);
   and (b) `ReadWritePaths={project / ".lake"}` and `InaccessiblePaths=` join raw
   unquoted paths with spaces, so any `--work` or `--hide` directory containing spaces
   is split by `systemd-run -p` into malformed/relative tokens.
"""
from __future__ import annotations

from pathlib import Path

LOG_CAP = 4 * 1024 * 1024  # 4,194,304 bytes


def simulate_run_checked_and_verdict(chunks: list[bytes], exit_code: int = 0) -> tuple[str, bool, bytes]:
    """Clean-room behavioral replica of verify.py lines 128-148 and 236-240."""
    buf = bytearray()
    kept = 0
    truncated = False
    for chunk in chunks:
        if kept < LOG_CAP:
            take = chunk[:LOG_CAP - kept]
            buf.extend(take)
            kept += len(take)
        if kept >= LOG_CAP:
            truncated = True
    if truncated:
        buf.extend(b"\n[output truncated]\n")
    log_text = bytes(buf).decode("utf-8", errors="replace")
    if exit_code == 0 and "Your solution is okay!" in log_text:
        return "verified", truncated, bytes(buf)[-80:]
    return "rejected", truncated, bytes(buf)[-80:]


def strip_comments_pinned(source: str) -> str:
    """Clean-room behavioral replica of check_submission.py lines 25-50."""
    out = []
    i = depth = 0
    while i < len(source):
        if source.startswith("/-", i):
            depth += 1
            out.append(" ")
            i += 2
        elif depth and source.startswith("-/", i):
            depth -= 1
            out.append(" ")
            i += 2
        elif depth:
            if source[i] == "\n":
                out.append("\n")
            i += 1
        elif source.startswith("--", i):
            end = source.find("\n", i)
            i = len(source) if end == -1 else end
        else:
            out.append(source[i])
            i += 1
    if depth:
        raise ValueError("unclosed block comment")
    return "".join(out)


def strip_comments_lean_aware(source: str) -> str:
    """Reference Lean 4 lexer-aware comment stripper tracking strings, raw strings, and char literals."""
    out = []
    i = depth = 0
    n = len(source)
    while i < n:
        if depth == 0 and source[i] == '"':
            out.append(source[i])
            i += 1
            while i < n:
                out.append(source[i])
                if source[i] == "\\" and i + 1 < n:
                    i += 1
                    out.append(source[i])
                elif source[i] == '"':
                    i += 1
                    break
                i += 1
        elif depth == 0 and source[i] == "r" and i + 1 < n and source[i + 1] in ('#', '"'):
            j = i + 1
            hashes = 0
            while j < n and source[j] == "#":
                hashes += 1
                j += 1
            if j < n and source[j] == '"':
                close_tok = '"' + ("#" * hashes)
                end = source.find(close_tok, j + 1)
                end_pos = n if end == -1 else end + len(close_tok)
                out.append(source[i:end_pos])
                i = end_pos
            else:
                out.append(source[i])
                i += 1
        elif source.startswith("/-", i):
            depth += 1
            out.append(" ")
            i += 2
        elif depth and source.startswith("-/", i):
            depth -= 1
            out.append(" ")
            i += 2
        elif depth:
            if source[i] == "\n":
                out.append("\n")
            i += 1
        elif source.startswith("--", i):
            end = source.find("\n", i)
            i = n if end == -1 else end
        else:
            out.append(source[i])
            i += 1
    if depth:
        raise ValueError("unclosed block comment")
    return "".join(out)


def build_systemd_path_props_pinned(project: Path, hidden: list[Path]) -> dict[str, str]:
    """Clean-room replica of verify.py lines 92-95."""
    return {
        "ProtectSystem": "strict",
        "ProtectHome": "<OMITTED>",
        "ReadWritePaths": f"{project.as_posix()}/.lake",
        "InaccessiblePaths": " ".join(f"-{p.as_posix()}" for p in [Path("/etc/ots"), Path("/etc/sig-golf"), *hidden]),
    }


def parse_systemd_space_separated_paths(value: str) -> list[tuple[bool, str]]:
    """Models systemd's whitespace-delimited path-list parser (unquoted tokens, optional '-' prefix)."""
    tokens = []
    for raw_tok in value.split():
        optional = raw_tok.startswith("-")
        path_str = raw_tok[1:] if optional else raw_tok
        tokens.append((optional, path_str))
    return tokens


def main() -> None:
    # 1. LOG_CAP head-only truncation false-rejects valid exit_code=0 comparator run
    under_cap_chunks = [b"info: compiling module\n" * 1000, b"Your solution is okay!\n"]
    st_ok, trunc_ok, _ = simulate_run_checked_and_verdict(under_cap_chunks, exit_code=0)
    assert st_ok == "verified" and not trunc_ok

    # Valid build producing 4 MiB of Lean info diagnostics before final comparator verdict
    over_cap_chunks = [b"A" * (64 * 1024) for _ in range(64)] + [b"Your solution is okay!\n"]
    st_false_rej, trunc_over, tail = simulate_run_checked_and_verdict(over_cap_chunks, exit_code=0)
    assert st_false_rej == "rejected" and trunc_over and b"Your solution is okay!" not in tail
    print(f"[1] LOG_CAP=4MiB test: under-cap -> {st_ok}; >=4MiB build + exit_code=0 -> {st_false_rej} (tail={tail!r})")

    # 2. String-literal-blind strip_comments false-rejects valid Lean 4 modules
    valid_lean_cases = [
        ("string_open_block", 'import ShrincsGolf\ndef tag : String := "/- not a comment"\n'),
        ("multiline_string_dash_then_block", 'import ShrincsGolf\ndef msg : String := "-- line 1\n/- line 2"\n'),
        ("raw_string_open_block", 'import ShrincsGolf\ndef raw : String := r#"/- raw string"#\n'),
    ]
    false_rejections = 0
    for name, src in valid_lean_cases:
        cleaned = strip_comments_lean_aware(src)
        assert "import ShrincsGolf" in cleaned
        try:
            strip_comments_pinned(src)
        except ValueError as exc:
            assert str(exc) == "unclosed block comment"
            false_rejections += 1
            print(f"[2] Valid Lean 4 module '{name}': check_submission.strip_comments raised ValueError('{exc}')")
    assert false_rejections == len(valid_lean_cases)

    # 3. systemd property generation on paths with spaces + omitted ProtectHome
    work = Path("/tmp/sig verify job")
    props = build_systemd_path_props_pinned(work / "project", [work / "source", Path("/srv/secret dir")])
    rw_tokens = parse_systemd_space_separated_paths(props["ReadWritePaths"])
    inacc_tokens = parse_systemd_space_separated_paths(props["InaccessiblePaths"])
    assert props["ProtectHome"] == "<OMITTED>"
    assert any(not p.startswith("/") for _, p in rw_tokens)
    assert any(not p.startswith("/") for _, p in inacc_tokens)
    print(f"[3] systemd unquoted path splitting: ReadWritePaths tokens={rw_tokens}, InaccessiblePaths tokens={inacc_tokens}")


if __name__ == "__main__":
    main()
