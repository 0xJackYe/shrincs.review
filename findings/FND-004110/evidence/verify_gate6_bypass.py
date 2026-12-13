#!/usr/bin/env python3
"""
Clean-room verification of the libshrincs Gate 6 public import boundary bypass.

Models:
  1. Rocq 9.2 `Loadpath.expand_path` / `locate_qualified_library` with `root = Some Shrincs`
     (remix7531/rocq commit e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2,
      vernac/loadpath.ml L143-169, L248-264; vernac/synterp.ml L312-322).
  2. The `Shrincs` theory load path (`-Q . Shrincs`, recursive) from
     SHRINCS/libshrincs commit e33b4a62a686330f68b043e1c75ff70deeb8db71 (proof/dune L8-33).
  3. The command normalization and `imports_internal_module` check from
     proof/audit/declarations.awk (blob f892433550476735600e45881ef055e6a5f79fbe, L8-50).

No upstream scripts or Rocq binaries are executed.
"""

from __future__ import annotations
import re
import sys

# All 86 modules compiled into the Shrincs theory (6 top-level + 4 generated clight + 76 internal).
TOP_LEVEL_MODULES = [
    "Shrincs.contracts",
    "Shrincs.games",
    "Shrincs.schemes",
    "Shrincs.sha256",
    "Shrincs.spec",
    "Shrincs.theorem",
]

GENERATED_CLIGHT_MODULES = [
    "Shrincs.clight.util",
    "Shrincs.clight.sha256",
    "Shrincs.clight.thash",
    "Shrincs.clight.wots",
]

INTERNAL_MODULES = [
    "Shrincs.internal.common.bytes",
    "Shrincs.internal.ssprove.hash",
    "Shrincs.internal.ssprove.lib.chain.core",
    "Shrincs.internal.ssprove.lib.chain.ud",
    "Shrincs.internal.ssprove.lib.games.prf_derive",
    "Shrincs.internal.ssprove.lib.prelude",
    "Shrincs.internal.ssprove.lib.toolkit.hop_tactics",
    "Shrincs.internal.ssprove.lib.toolkit.relational_rules",
    "Shrincs.internal.ssprove.lib.toolkit.sample_seq",
    "Shrincs.internal.ssprove.shape",
    "Shrincs.internal.ssprove.wots.analysis",
    "Shrincs.internal.ssprove.wots.bound.chain_pre",
    "Shrincs.internal.ssprove.wots.bound.chain_tcr",
    "Shrincs.internal.ssprove.wots.bound.compress",
    "Shrincs.internal.ssprove.wots.bound.grind",
    "Shrincs.internal.ssprove.wots.bound.prf",
    "Shrincs.internal.ssprove.wots.games",
    "Shrincs.internal.ssprove.wots.hop.chain_common",
    "Shrincs.internal.ssprove.wots.hop.chain_pre",
    "Shrincs.internal.ssprove.wots.hop.chain_tcr",
    "Shrincs.internal.ssprove.wots.hop.compress",
    "Shrincs.internal.ssprove.wots.hop.grind",
    "Shrincs.internal.ssprove.wots.hop.intermediates",
    "Shrincs.internal.ssprove.wots.hop.prf",
    "Shrincs.internal.ssprove.wots.hop.ud",
    "Shrincs.internal.ssprove.wots.instance",
    "Shrincs.internal.ssprove.wots.kots_link",
    "Shrincs.internal.ssprove.wots.params",
    "Shrincs.internal.ssprove.wots.scheme",
    "Shrincs.internal.ssprove.wots.security",
    "Shrincs.internal.ssprove.wots.theorem",
    "Shrincs.internal.vst.link",
    "Shrincs.internal.vst.sha256.bridge",
    "Shrincs.internal.vst.sha256.clone",
    "Shrincs.internal.vst.sha256.contract",
    "Shrincs.internal.vst.sha256.correct",
    "Shrincs.internal.vst.sha256.sync",
    "Shrincs.internal.vst.sha256.tables",
    "Shrincs.internal.vst.sha256.verif.compress_blocks",
    "Shrincs.internal.vst.sha256.verif.compress_words",
    "Shrincs.internal.vst.sha256.verif.load_be32",
    "Shrincs.internal.vst.sha256.verif.logical",
    "Shrincs.internal.vst.sha256.verif.parse",
    "Shrincs.internal.vst.sha256.verif.sha256",
    "Shrincs.internal.vst.sha256.verif.store_be32",
    "Shrincs.internal.vst.sha256.vsu",
    "Shrincs.internal.vst.shape",
    "Shrincs.internal.vst.support.base",
    "Shrincs.internal.vst.support.contract.buffer",
    "Shrincs.internal.vst.support.contract.gprog",
    "Shrincs.internal.vst.support.contract.helpers",
    "Shrincs.internal.vst.support.contract.trusted",
    "Shrincs.internal.vst.support.repr.int32",
    "Shrincs.internal.vst.support.repr.seqlist",
    "Shrincs.internal.vst.support.repr.words",
    "Shrincs.internal.vst.support.settings",
    "Shrincs.internal.vst.support.theory.values",
    "Shrincs.internal.vst.thash.body_shrincs_adrs_pack",
    "Shrincs.internal.vst.thash.body_shrincs_thash",
    "Shrincs.internal.vst.thash.component",
    "Shrincs.internal.vst.util.body_shrincs_memcpy",
    "Shrincs.internal.vst.util.body_shrincs_memset",
    "Shrincs.internal.vst.util.body_shrincs_panic",
    "Shrincs.internal.vst.util.component",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_base_2b",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_chain_iter",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_f",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_grind_to_constant_sum",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_h_grind",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_map_digest",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_prf",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_pubkey_from_sig",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_pubkey_gen",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_sign",
    "Shrincs.internal.vst.wots.body_shrincs_wots_c_t_sf",
    "Shrincs.internal.vst.wots.component",
]

ALL_MODULES = TOP_LEVEL_MODULES + GENERATED_CLIGHT_MODULES + INTERNAL_MODULES


def build_loadpath(modules: list[str]) -> dict[tuple[str, ...], set[str]]:
    """Map each logical directory tuple (e.g. ('Shrincs','internal','vst')) to its module basenames."""
    lp: dict[tuple[str, ...], set[str]] = {}
    for mod in modules:
        parts = tuple(mod.split("."))
        dirpath, base = parts[:-1], parts[-1]
        lp.setdefault(dirpath, set()).add(base)
    return lp


def locate_with_root(
    lp: dict[tuple[str, ...], set[str]],
    root: tuple[str, ...],
    qid: str,
) -> list[str]:
    """
    Model Rocq 9.2 `Loadpath.locate_qualified_library ~root qid` (vernac/loadpath.ml L143-169, L248-264).
    Under `root = Some root`, `expand_path` tests:
      - exact match: `lg == root + dir` (highest priority: `full_local`)
      - otherwise: `is_dirpath_prefix_of root lg && is_dirpath_suffix_of dir (drop_dirpath_prefix root lg)`
        regardless of `path_implicit` (`-Q` vs `-R`).
    Note: in `library/libnames.ml`, dirpaths are stored reversed; `is_dirpath_prefix_of` checks
    leading prefix segments of the logical path and `is_dirpath_suffix_of` checks trailing suffix segments.
    """
    parts = tuple(qid.split("."))
    dir_parts, base = parts[:-1], parts[-1]
    exact_path = root + dir_parts

    full_matches = []
    other_matches = []
    for lg, bases in lp.items():
        if base not in bases:
            continue
        if lg == exact_path:
            full_matches.append(".".join(lg + (base,)))
        elif len(lg) >= len(root) and lg[: len(root)] == root:
            rem = lg[len(root) :]
            if len(dir_parts) == 0 or (len(rem) >= len(dir_parts) and rem[-len(dir_parts) :] == dir_parts):
                other_matches.append(".".join(lg + (base,)))

    if full_matches:
        return sorted(full_matches)
    return sorted(other_matches)


def gate6_imports_internal_module(command_text: str) -> bool:
    """Clean-room model of `imports_internal_module` in proof/audit/declarations.awk L8-23."""
    text = re.sub(r"\s+", " ", command_text).strip()
    prefix = ""
    if re.match(r"^From [^ ]+ Require ", text):
        parts = text.split(" ")
        prefix = parts[1] + "."
        text = re.sub(r"^From [^ ]+ Require ", "", text)
    elif re.match(r"^(Require|Import|Export) ", text):
        text = re.sub(r"^[A-Za-z]+ ", "", text)
    else:
        return False
    text = re.sub(r"^(Import|Export) ", "", text)
    for mod in text.split(" "):
        if re.match(r"^Shrincs[.]internal([.]|$)", prefix + mod):
            return True
    return False


def main() -> int:
    lp = build_loadpath(ALL_MODULES)
    assert len(INTERNAL_MODULES) == 76, f"expected 76 internal modules, got {len(INTERNAL_MODULES)}"
    assert len(ALL_MODULES) == 86, f"expected 86 total modules, got {len(ALL_MODULES)}"

    # Sanity check: explicit `From Shrincs Require Import internal.<rest>` IS caught by gate 6.
    assert gate6_imports_internal_module("From Shrincs Require Import internal.common.bytes") is True

    subpath_bypasses = []
    bare_bypasses = []
    bare_ambiguous = []

    for mod in INTERNAL_MODULES:
        # Strip leading "Shrincs.internal." to form the suffix subpath (e.g. "common.bytes", "vst.link").
        subpath = mod.removeprefix("Shrincs.internal.")
        cmd_sub = f"From Shrincs Require Import {subpath}"
        resolved_sub = locate_with_root(lp, ("Shrincs",), subpath)
        caught_sub = gate6_imports_internal_module(cmd_sub)
        if resolved_sub == [mod] and not caught_sub:
            subpath_bypasses.append((cmd_sub, mod))

        # Test bare module basename (e.g. "From Shrincs Require Import link").
        base = mod.split(".")[-1]
        cmd_bare = f"From Shrincs Require Import {base}"
        resolved_bare = locate_with_root(lp, ("Shrincs",), base)
        caught_bare = gate6_imports_internal_module(cmd_bare)
        if resolved_bare == [mod] and not caught_bare:
            bare_bypasses.append((cmd_bare, mod))
        else:
            bare_ambiguous.append((base, resolved_bare))

    print(f"Total Shrincs theory modules modeled: {len(ALL_MODULES)} (76 internal, 6 top-level, 4 generated clight)")
    print(f"Subpath bypasses (`From Shrincs Require Import <subpath>`): {len(subpath_bypasses)} / {len(INTERNAL_MODULES)}")
    print(f"Bare-name bypasses (`From Shrincs Require Import <base>`):  {len(bare_bypasses)} / {len(INTERNAL_MODULES)}")
    print("Representative subpath bypasses:")
    for cmd, target in subpath_bypasses[:5]:
        print(f"  {cmd}.  -> resolves uniquely to {target} (gate 6 rejected: False)")

    assert len(subpath_bypasses) == 76, f"expected 76/76 subpath bypasses, got {len(subpath_bypasses)}"
    return 0


if __name__ == "__main__":
    sys.exit(main())
