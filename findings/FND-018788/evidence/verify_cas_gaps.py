#!/usr/bin/env python3
"""Clean-room stdlib verification for FND-018788.

Verifies the CAS entry validation gaps in SimsGautam/camus-shrincs-kit
(commit dd96cef5daa95d13ab43d02e9665b8ed5e986f7d) across both campaigns:
- campaigns/shrincs-hybrid/verifier/verify_hybrid.py (cas_verify L168-179,
  link_cas_slot L303-307, verify L709-713, L729-733)
- campaigns/shrincs-native/verifier/verify_native.py (cas_verify L146-157,
  link_cas_slot L283-287, verify L652-656, L672-676)

No upstream code is imported or executed (protocol F2).
"""
import hashlib
import json
import os
import tempfile
from pathlib import Path

ALLOWED_OUTPUTS = ('.olean', '.ilean')
FORBIDDEN_EXTRAS = ('.olean.server', '.olean.private', '.ir', '.ir.sig')


def rel_path(mod: str) -> str:
    return mod.replace('.', '/')


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cas_verify_model(cas_root: Path, key: str, entry: dict) -> None:
    """Faithful model of cas_verify() in verify_hybrid.py and verify_native.py."""
    root = cas_root / key
    for mod, info in entry['modules'].items():
        for ext in ALLOWED_OUTPUTS:
            f = root / (rel_path(mod) + ext)
            if not f.is_file() or sha256_file(f) != info[ext]:
                raise RuntimeError(
                    f'CAS entry {key[:12]} module {mod}{ext} does not match its digest'
                )
        for extra in FORBIDDEN_EXTRAS:
            if (root / (rel_path(mod) + extra)).exists():
                raise RuntimeError(f'CAS entry {key[:12]} has {mod}{extra}')


def link_cas_slot_model(cas_root: Path, key: str, entry: dict, view: Path) -> None:
    """Faithful model of link_cas_slot() + expose() in verify_hybrid.py and verify_native.py."""
    root = cas_root / key
    for mod in entry['modules']:
        for ext in ALLOWED_OUTPUTS:
            src = root / (rel_path(mod) + ext)
            dst = view / (rel_path(mod) + ext)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        cas_root = td / 'cas'
        key = 'a' * 64
        entry_dir = cas_root / key
        (entry_dir / 'Candidate').mkdir(parents=True)

        # Legitimate compiled module in slot 'codec'
        legit_o = b'LEGIT_CODEC_OLEAN'
        legit_i = b'LEGIT_CODEC_ILEAN'
        (entry_dir / 'Candidate' / 'Codec.olean').write_bytes(legit_o)
        (entry_dir / 'Candidate' / 'Codec.ilean').write_bytes(legit_i)

        # (1) Symlinked artifact pointing outside CAS root
        outside_o = td / 'outside.olean'
        outside_i = td / 'outside.ilean'
        outside_o.write_bytes(b'OUTSIDE_OLEAN_BYTES')
        outside_i.write_bytes(b'OUTSIDE_ILEAN_BYTES')
        (entry_dir / 'Candidate' / 'Injected.olean').symlink_to(outside_o)
        (entry_dir / 'Candidate' / 'Injected.ilean').symlink_to(outside_i)

        # (2) Unlisted forbidden .ir artifact in CAS directory
        (entry_dir / 'Candidate' / 'Sneaky.ir').write_bytes(b'UNLISTED_IR')

        # (3) Module key with leading dot -> rel_path() yields an absolute path
        abs_mod = str(td / 'outside').replace('/', '.')
        assert rel_path(abs_mod).startswith('/')
        assert (entry_dir / (rel_path(abs_mod) + '.olean')) == outside_o

        # (4) Forged entry.json metadata (wrong schemaVersion, slot, key, seamDigest,
        #     plus extra unlisted module Candidate.Injected and absolute-path module)
        entry = {
            'schemaVersion': 999,
            'slot': 'wrong_slot',
            'key': '0' * 64,
            'seamDigest': 'f' * 64,
            'modules': {
                'Candidate.Codec': {
                    '.olean': hashlib.sha256(legit_o).hexdigest(),
                    '.ilean': hashlib.sha256(legit_i).hexdigest(),
                },
                'Candidate.Injected': {
                    '.olean': hashlib.sha256(b'OUTSIDE_OLEAN_BYTES').hexdigest(),
                    '.ilean': hashlib.sha256(b'OUTSIDE_ILEAN_BYTES').hexdigest(),
                },
                abs_mod: {
                    '.olean': hashlib.sha256(b'OUTSIDE_OLEAN_BYTES').hexdigest(),
                    '.ilean': hashlib.sha256(b'OUTSIDE_ILEAN_BYTES').hexdigest(),
                },
            },
        }

        # cas_verify_model accepts all four anomalies without error
        cas_verify_model(cas_root, key, entry)
        print('[1] cas_verify accepted forged metadata, symlink, unlisted .ir, and leading-dot absolute module path')

        # link_cas_slot exposes Candidate.Injected into view/ even though job_desc only declares Candidate.Codec
        view = td / 'view'
        entry_rel_only = dict(
            entry,
            modules={k: v for k, v in entry['modules'].items() if not k.startswith('.')},
        )
        link_cas_slot_model(cas_root, key, entry_rel_only, view)
        exposed = (view / 'Candidate' / 'Injected.olean').exists()
        assert exposed
        print(f'[2] link_cas_slot exposed unlisted Candidate.Injected.olean into view/: {exposed}')

        # Missing expected module from job_desc['slots'][slot]['modules'] is not caught by cas_verify
        # and instead triggers KeyError during module_specs assembly (verify_hybrid.py L731 / verify_native.py L674)
        job_expected = ['Candidate.Codec', 'Candidate.Codec.Helper']
        missing_exc = None
        try:
            for mod in job_expected:
                _ = entry['modules'][mod]['.olean']
        except KeyError as exc:
            missing_exc = exc
        assert isinstance(missing_exc, KeyError)
        print(f'[3] Missing expected module undetected by cas_verify -> later KeyError: {missing_exc!r}')

        print('ALL VERIFICATION CHECKS PASSED')


if __name__ == '__main__':
    main()
