#!/usr/bin/env python3
"""Clean-room verifier for SHRINCS-MPC http::serve CRLF vs bare-LF request-line desync.

Models the exact request-line parsing in PIN-R1-impl-mpc
(pGerhart/SHRINCS-MPC @ 431a01456b2376fb9bb0082ba7da2b19af1822e0, node/src/http.rs L57-90):
  - L59: frames header end strictly on b"\r\n\r\n"
  - L70: `String::from_utf8_lossy(&head).lines().next()` splits on bare `\n` (and `\r\n`),
    NOT bare `\r`, and silently replaces invalid UTF-8
  - L71-73: `line.split(' ')` checks only `parts.next().is_some_and(|v| v.starts_with("HTTP/"))`
    without checking exact version (`HTTP/1.0`/`HTTP/1.1`) or `parts.next().is_none()`
"""

from typing import Optional, Tuple


def rust_str_lines_first(text: str) -> str:
    """Exact equivalent of Rust `str::lines().next().unwrap_or("")`."""
    idx = text.find("\n")
    if idx == -1:
        return text
    line = text[:idx]
    if line.endswith("\r"):
        line = line[:-1]
    return line


def mpc_http_serve_parse(raw: bytes) -> Optional[Tuple[str, str]]:
    """Models node/src/http.rs L57-81 baseline."""
    complete = b"\r\n\r\n" in raw and len(raw) <= (1 << 17)
    if not complete:
        return None
    text = raw.decode("utf-8", errors="replace")
    line = rust_str_lines_first(text)
    parts = line.split(" ")
    method = parts[0] if len(parts) >= 1 else ""
    url = parts[1] if len(parts) >= 2 else ""
    ver = parts[2] if len(parts) >= 3 else None
    if ver is None or not ver.startswith("HTTP/"):
        return None
    return (method, url)


def strict_rfc9112_parse(raw: bytes) -> Optional[Tuple[str, str]]:
    """Models strict RFC 9112 §2.2/§3 request-line parsing (and fixed http::serve)."""
    end = raw.find(b"\r\n\r\n")
    if end == -1 or len(raw) > (1 << 17):
        return None
    header_block = raw[:end]
    # Reject bare CR or bare LF anywhere in the header block
    lines = header_block.split(b"\r\n")
    for raw_line in lines:
        if b"\r" in raw_line or b"\n" in raw_line:
            return None
    try:
        req_line = lines[0].decode("ascii")
    except UnicodeDecodeError:
        return None
    parts = req_line.split(" ")
    if len(parts) != 3:
        return None
    method, url, ver = parts
    if ver not in ("HTTP/1.0", "HTTP/1.1"):
        return None
    return (method, url)


def main() -> None:
    cases = [
        (
            "valid_standard_crlf",
            b"POST /sign?msg=deadbeef&ctx= HTTP/1.1\r\nHost: node\r\n\r\n",
            True,
        ),
        (
            "bare_lf_second_line_smuggle",
            b"POST /sign?msg=deadbeef&ctx= HTTP/1.1\nGET /status HTTP/1.1\r\nHost: node\r\n\r\n",
            False,
        ),
        (
            "bare_cr_appended_to_version",
            b"POST /sign?msg=deadbeef&ctx= HTTP/1.1\rX-Proxy: safe\r\nHost: node\r\n\r\n",
            False,
        ),
        (
            "trailing_tokens_after_version",
            b"POST /sign?msg=deadbeef&ctx= HTTP/1.1 /status extra\r\nHost: node\r\n\r\n",
            False,
        ),
        (
            "bogus_http_version_string",
            b"POST /sign?msg=deadbeef&ctx= HTTP/9.9-evil\r\nHost: node\r\n\r\n",
            False,
        ),
    ]

    desync_count = 0
    print("=== REQUEST-LINE PARSER DIFFERENTIAL (http.rs L59-73 vs RFC 9112) ===")
    for name, payload, expected_valid in cases:
        base = mpc_http_serve_parse(payload)
        strict = strict_rfc9112_parse(payload)
        desync = (base is not None) != (strict is not None)
        if desync:
            desync_count += 1
        print(f"  {name}: baseline={base!r}, strict={strict!r}, desync={desync}")
        if expected_valid:
            assert base == ("POST", "/sign?msg=deadbeef&ctx=")
            assert strict == ("POST", "/sign?msg=deadbeef&ctx=")
        else:
            # Baseline accepts all 4 malformed/ambiguous inputs; strict rejects all 4
            assert base == ("POST", "/sign?msg=deadbeef&ctx="), f"expected baseline accept on {name}"
            assert strict is None, f"expected strict reject on {name}"

    print(f"\nTotal parser desyncs reproduced: {desync_count} / {len(cases) - 1} malformed cases")
    assert desync_count == 4
    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
