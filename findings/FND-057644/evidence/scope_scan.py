#!/usr/bin/env python3
"""Reproduce the textual evidence for FND-057644 (scope of the
no-concurrent-signing rule) from the pinned commit. Stdlib only, read-only.

Pinned commit: SHRINCS/bips 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de
(bip-XXXX.md blob 1269d9fabe800d835f1cec0a09066c6c3a4cb763,
 bip-XXXX/docs/state.md blob 67ab237bca8c7b68ae73153e3ab4020737dc9e9d,
 bip-XXXX/impl/shrincs.py blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b)
"""
import hashlib
import urllib.request

COMMIT = "7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de"
FILES = {
    "bip-XXXX.md": "1269d9fabe800d835f1cec0a09066c6c3a4cb763",
    "bip-XXXX/docs/state.md": "67ab237bca8c7b68ae73153e3ab4020737dc9e9d",
    "bip-XXXX/impl/shrincs.py": "414ed01cf03ab909cc4c3e1e248b890a33d9b04b",
}
BASE = "https://raw.githubusercontent.com/SHRINCS/bips/" + COMMIT + "/"


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main() -> None:
    text = {}
    for path, blob in FILES.items():
        with urllib.request.urlopen(BASE + path, timeout=60) as resp:
            data = resp.read()
        got = git_blob_sha1(data)
        status = "OK" if got == blob else "MISMATCH"
        print(f"blob {path}: {got} expected {blob} [{status}]")
        assert got == blob, path
        text[path] = data.decode("utf-8")

    spec = text["bip-XXXX.md"].splitlines()
    guide = text["bip-XXXX/docs/state.md"].splitlines()

    hits = [(n, line) for n, line in enumerate(spec, 1) if "concurrent" in line.lower()]
    print(f"\n'concurrent' in bip-XXXX.md: {len(hits)} occurrence(s)")
    for n, line in hits:
        print(f"  L{n}: {line}")
    hits = [n for n, line in enumerate(guide, 1) if "concurrent" in line.lower()]
    print(f"'concurrent' in docs/state.md: {len(hits)} occurrence(s) {hits}")

    print("\nquoted lines:")
    for n in (2976, 2979, 2980, 2985, 2986, 2988, 2991, 2995):
        print(f"  bip-XXXX.md L{n}: {spec[n - 1]}")
    for n in (3, 11, 16, 19, 59, 60, 72, 181):
        print(f"  docs/state.md L{n}: {guide[n - 1]}")

    print("\nexpected: exactly one 'concurrent' line in bip-XXXX.md (L2991), zero in docs/state.md,")
    print("L2991 reading '- Implementations must not allow concurrent signing.',")
    print("L2995 opening 'Implementations MUST ensure that a state counter is not modified',")
    print("and docs/state.md L72 requiring the commitment update before creating the signature.")


if __name__ == "__main__":
    main()
