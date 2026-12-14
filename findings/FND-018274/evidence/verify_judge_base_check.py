#!/usr/bin/env python3
"""
Clean-room verification of the Judge.lean base-module verification gap in
SimsGautam/camus-shrincs-kit at commit dd96cef5daa95d13ab43d02e9665b8ed5e986f7d.

Models Judge.lean's manifestModules + loadModule (hybrid L234-297, native L232-295)
against cache_tools.py's write_manifest (L150-164) and verify_base (L201-219),
and demonstrates that:
  1. Judge.lean checks only file byteSize (never SHA-256) for every base module
     loaded from baseRoot, even though base-manifest.json stores per-artifact
     SHA-256 digests and Judge.lean already implements Sha256.hex (L42-117).
  2. Judge.lean never checks base-manifest.json's own integrity or compares
     baseImageDigest against any pinned digest, and never checks sysrootLib
     modules (e.g., Init, Std, Lean) against any digest or size.
  3. An equal-length byte modification to a base .olean file passes Judge.lean's
     loadModule check (byteSize == size) while failing cache_tools.verify_base.
"""

import hashlib
import json
import tempfile
from pathlib import Path


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_base_manifest(base: Path) -> dict:
    """Mirrors cache_tools.py write_manifest (L150-164)."""
    modules = {}
    entries = {}
    for p in sorted(base.rglob("*.olean")):
        rel = p.relative_to(base).as_posix()
        digest = sha256_file(p)
        entries[rel] = digest
        mod = rel[: -len(".olean")].replace("/", ".")
        modules.setdefault(mod, {})[".olean"] = {
            "path": rel,
            "sha256": digest,
            "bytes": p.stat().st_size,
        }
    h = hashlib.sha256()
    for rel in sorted(entries):
        h.update(f"{rel}\0{entries[rel]}\n".encode())
    manifest = {
        "schemaVersion": 1,
        "baseImageDigest": h.hexdigest(),
        "baseIrDigest": hashlib.sha256().hexdigest(),
        "modules": {m: modules[m] for m in sorted(modules)},
    }
    (base / "base-manifest.json").write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n"
    )
    return manifest


def judge_manifest_modules(manifest: dict) -> dict[str, list[tuple[str, int]]]:
    """Mirrors Judge.lean manifestModules (hybrid L234-244, native L232-242):
    reads ONLY 'bytes' and discards 'sha256' and 'baseImageDigest'."""
    out = {}
    for mod, parts in manifest["modules"].items():
        arr = []
        for kind, info in parts.items():
            arr.append((kind, int(info["bytes"])))
        out[mod] = arr
    return out


def judge_check_base_module(
    base_root: Path, manifest_map: dict, mod: str
) -> tuple[bool, str]:
    """Mirrors Judge.lean loadModule base branch (hybrid L283-290, native L281-288)."""
    if mod not in manifest_map:
        return False, f"resolve: base module {mod} is not in the base manifest"
    for kind, expected_size in manifest_map[mod]:
        ext = kind[1:]
        f = base_root / (mod.replace(".", "/") + "." + ext)
        actual_size = f.stat().st_size
        if actual_size != expected_size:
            return False, f"digest: base artifact {f} size differs from the base manifest"
    return True, "ok"


def cache_tools_verify_base(base_root: Path, pinned_digest: str) -> tuple[bool, str]:
    """Mirrors cache_tools.py verify_base(full=True) (L201-215)."""
    manifest = json.loads((base_root / "base-manifest.json").read_text())
    if manifest.get("baseImageDigest") != pinned_digest:
        return False, "baseImageDigest mismatch"
    entries = {}
    for p in sorted(base_root.rglob("*.olean")):
        rel = p.relative_to(base_root).as_posix()
        entries[rel] = sha256_file(p)
    h = hashlib.sha256()
    for rel in sorted(entries):
        h.update(f"{rel}\0{entries[rel]}\n".encode())
    if h.hexdigest() != pinned_digest:
        return False, "base image contents do not match baseImageDigest"
    return True, "ok"


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        base = Path(td) / "base_ro"
        (base / "ShrincsHybrid").mkdir(parents=True)
        sec_olean = base / "ShrincsHybrid" / "SecurityGame.olean"
        original_bytes = b"LEAN_OLEAN_TRUSTED_SECURITY_GAME_PAYLOAD_V1"
        sec_olean.write_bytes(original_bytes)

        manifest = write_base_manifest(base)
        pinned_digest = manifest["baseImageDigest"]
        orig_sha = manifest["modules"]["ShrincsHybrid.SecurityGame"][".olean"]["sha256"]
        orig_len = manifest["modules"]["ShrincsHybrid.SecurityGame"][".olean"]["bytes"]

        mmap = judge_manifest_modules(manifest)
        j_ok0, j_msg0 = judge_check_base_module(base, mmap, "ShrincsHybrid.SecurityGame")
        c_ok0, c_msg0 = cache_tools_verify_base(base, pinned_digest)
        assert j_ok0 and c_ok0

        tampered_bytes = b"LEAN_OLEAN_TAMPERED_SECURITY_GAME_PAYLOAD_!"
        assert len(tampered_bytes) == len(original_bytes) == orig_len
        sec_olean.write_bytes(tampered_bytes)
        new_sha = sha256_file(sec_olean)
        assert new_sha != orig_sha

        j_ok1, j_msg1 = judge_check_base_module(base, mmap, "ShrincsHybrid.SecurityGame")
        c_ok1, c_msg1 = cache_tools_verify_base(base, pinned_digest)

        print(f"Original .olean: len={orig_len}, sha256={orig_sha[:16]}...")
        print(f"Tampered .olean: len={len(tampered_bytes)}, sha256={new_sha[:16]}...")
        print(f"Baseline:        judge={j_ok0} ({j_msg0}) | verify_base={c_ok0} ({c_msg0})")
        print(f"After same-len:  judge={j_ok1} ({j_msg1}) | verify_base={c_ok1} ({c_msg1})")
        assert j_ok1 is True
        assert c_ok1 is False
        print("VERIFIED: Judge.lean accepts equal-length tampered base .olean.")


if __name__ == "__main__":
    main()
