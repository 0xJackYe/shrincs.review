#!/usr/bin/env python3
"""Clean-room verification of cache_tools.py base-image verification gaps in camus-shrincs-kit.

Models the exact logic of:
  - campaigns/shrincs-native/verifier/cache_tools.py (L131-164, L201-219, L236-266)
  - campaigns/shrincs-hybrid/verifier/cache_tools.py (L131-164, L201-219, L236-266)
at commit dd96cef5daa95d13ab43d02e9665b8ed5e986f7d without importing or executing upstream code.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path

MODULE_SUFFIXES = ('.olean', '.olean.server', '.olean.private', '.ilean')
IR_SUFFIXES = ('.ir', '.ir.sig')
COPY_SUFFIXES = MODULE_SUFFIXES + IR_SUFFIXES
BASE_MANIFEST = 'base-manifest.json'


class CacheError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def artifact_kind(name: str) -> str | None:
    for suffix in sorted(COPY_SUFFIXES, key=len, reverse=True):
        if name.endswith(suffix):
            return suffix
    return None


def module_name_of(rel: str) -> str:
    kind = artifact_kind(rel)
    if kind is None:
        raise CacheError(f'not a module artifact: {rel}')
    return rel[:-len(kind)].replace('/', '.')


def scan(base: Path) -> dict[str, str]:
    """Mirrors cache_tools.py scan() (L131-139)."""
    out: dict[str, str] = {}
    for dirpath, _, names in os.walk(base):
        for name in names:
            if artifact_kind(name) is None:
                continue
            p = Path(dirpath) / name
            out[p.relative_to(base).as_posix()] = sha256_file(p)
    return out


def digest_of(entries: dict[str, str], suffixes: tuple[str, ...]) -> str:
    """Mirrors cache_tools.py digest_of() (L142-147)."""
    h = hashlib.sha256()
    for rel in sorted(entries):
        if artifact_kind(rel) in suffixes:
            h.update(f'{rel}\0{entries[rel]}\n'.encode())
    return h.hexdigest()


def write_manifest(base: Path) -> dict:
    """Mirrors cache_tools.py write_manifest() (L150-164)."""
    entries = scan(base)
    modules: dict[str, dict] = {}
    for rel, digest in entries.items():
        mod = module_name_of(rel)
        modules.setdefault(mod, {})[artifact_kind(rel)] = {
            'path': rel,
            'sha256': digest,
            'bytes': (base / rel).stat().st_size,
        }
    manifest = {
        'schemaVersion': 1,
        'baseImageDigest': digest_of(entries, MODULE_SUFFIXES),
        'baseIrDigest': digest_of(entries, IR_SUFFIXES),
        'modules': {m: modules[m] for m in sorted(modules)},
    }
    (base / BASE_MANIFEST).write_text(json.dumps(manifest, indent=1, sort_keys=True) + '\n')
    return manifest


def verify_base(base: Path, expected_digest: str, full: bool = True) -> dict:
    """Mirrors cache_tools.py verify_base() (L201-219)."""
    manifest_path = base / BASE_MANIFEST
    if not manifest_path.is_file():
        raise CacheError('base image has no manifest')
    manifest = json.loads(manifest_path.read_text())
    if manifest.get('baseImageDigest') != expected_digest:
        raise CacheError('baseImageDigest mismatch')
    if full:
        entries = scan(base)
        if digest_of(entries, MODULE_SUFFIXES) != expected_digest:
            raise CacheError('base image contents do not match baseImageDigest')
        if digest_of(entries, IR_SUFFIXES) != manifest.get('baseIrDigest'):
            raise CacheError('base IR contents do not match the manifest')
    st = os.stat(base)
    if st.st_mode & (stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH):
        raise CacheError('base image root is writable')
    return manifest


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        base = root / 'base_ro'
        sub = base / 'ShrincsNative'
        sub.mkdir(parents=True)
        (sub / 'Interfaces.olean').write_bytes(b'clean-olean-bytes')
        (sub / 'Interfaces.ir').write_bytes(b'clean-ir-bytes')
        manifest = write_manifest(base)
        pinned = manifest['baseImageDigest']

        # Case 1: Default startup check (full=False) accepts completely modified/deleted .olean
        (sub / 'Interfaces.olean').write_bytes(b'TAMPERED-OLEAN-BYTES')
        os.chmod(base, 0o555)
        verify_base(base, pinned, full=False)
        print('[1] verify_base(full=False) accepted tampered Interfaces.olean when base-manifest.json digest matched')

        # Restore clean .olean for full=True checks
        os.chmod(base, 0o755)
        (sub / 'Interfaces.olean').write_bytes(b'clean-olean-bytes')

        # Case 2: full=True ignores forged base-manifest.json modules table (used by Judge.lean)
        tampered_manifest = json.loads((base / BASE_MANIFEST).read_text())
        tampered_manifest['modules']['ShrincsNative.Interfaces']['.olean']['bytes'] = 999999
        tampered_manifest['modules']['ShrincsNative.Injected'] = {
            '.olean': {'path': 'ShrincsNative/Injected.olean', 'sha256': '0' * 64, 'bytes': 1}
        }
        (base / BASE_MANIFEST).write_text(json.dumps(tampered_manifest))

        # Case 3: full=True ignores writable child dir/file and symlinked artifact
        ext = root / 'external.olean'
        ext.write_bytes(b'clean-olean-bytes')
        (sub / 'Interfaces.olean').unlink()
        (sub / 'Interfaces.olean').symlink_to(ext)
        os.chmod(sub, 0o755)  # child directory remains writable
        os.chmod(ext, 0o644)  # symlink target remains writable

        # Case 4: full=True ignores extra non-allowlisted files inside base_ro
        (base / 'unexpected_extra.so').write_bytes(b'unlisted-payload')

        # Freeze ONLY the top-level base directory (0555)
        os.chmod(base, 0o555)
        res = verify_base(base, pinned, full=True)
        assert res['modules']['ShrincsNative.Interfaces']['.olean']['bytes'] == 999999
        assert (sub / 'Interfaces.olean').is_symlink()
        assert bool(os.stat(sub).st_mode & stat.S_IWUSR)
        assert (base / 'unexpected_extra.so').is_file()
        print('[2] verify_base(full=True) accepted forged manifest modules table (bytes=999999, injected module)')
        print('[3] verify_base(full=True) accepted symlinked .olean and writable child directory (0755)')
        print('[4] verify_base(full=True) accepted unlisted extra file unexpected_extra.so inside base_ro')

        # Cleanup permissions so TemporaryDirectory can remove base_ro
        os.chmod(base, 0o755)
        print('ALL VERIFICATION CHECKS PASSED')


if __name__ == '__main__':
    main()
