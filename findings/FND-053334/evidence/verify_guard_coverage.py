#!/usr/bin/env python3
"""Verify two systematic guard-coverage gaps in SHRINCS/libshrincs@8d3798fe proof/audit/guards.v:
1. Six of seven ROM seed-reveal oracles (smtcr_rom.GETPP, smpre_rom.PGETPP, stcrp_rom.SGETPP,
   stcrp_option_rom.SGETPP, tcrx_rom.XGETPP, dspr_rom.DGETPP) have zero guard pins anywhere in
   proof/audit/guards.v or proof/internal/ssprove/rom/guard/*.v, and itsr_rom.ICHECK has no forward
   itsr_done_loc := true / guard_then pin (unlike smud_rom.UGETPP and all non-ROM counterparts).
2. smud.SMUD_game's EVAL oracle (proof/games.v L335-346) has zero guard pins anywhere in
   proof/audit/guards.v or proof/internal/ssprove/lib/guard/smud.v (the sole game with an EVAL
   oracle lacking any EVAL pin).

Usage:
  python3 verify_guard_coverage.py /path/to/libshrincs-full
"""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path

EXPECTED_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"
EXPECTED_BLOBS = {
    "proof/games.v": "d2114609fc00094a2eab11cf29e8e3a1cfc6be03",
    "proof/schemes.v": "aace82b5f5212531a8e1a7fa1ea01a98eb7cc055",
    "proof/audit/guards.v": "d1cd70ec774e94acb6dda5dfe27b1408d6df20bb",
    "proof/README.md": "f41c533359aefb4d3be8c263e4f74f9303c15daf",
    "proof/internal/ssprove/lib/guard/smud.v": "e774dc718ddef9e38b5a5ff2238e6b41405f8827",
    "proof/internal/ssprove/rom/guard/smtcr.v": "67193833ad7501f0a2606b682118c50b99c6398c",
    "proof/internal/ssprove/rom/guard/smpre.v": "a67597cf37d4d32280453064a78e96f173cea4e9",
    "proof/internal/ssprove/rom/guard/stcrp_rom.v": "3d9c542e1edb61ce45e106dd12bbc6f9b5871804",
    "proof/internal/ssprove/rom/guard/stcrp_option_rom.v": "943768b4e23852c3d5a6fb4d234c0fdb45edba57",
    "proof/internal/ssprove/rom/guard/tcrx.v": "5ec633cb28e798ad17936b47fb09e2e050ef8012",
    "proof/internal/ssprove/rom/guard/dspr.v": "d2f8772c77fe5c4aae6cb7b6e555ceffacbe3c51",
    "proof/internal/ssprove/rom/guard/itsr.v": "bf1617b658b0469690eed19c54b8a4ae39333382",
    "proof/internal/ssprove/rom/guard/smud.v": "20a7696a066becd0c1a54fd8192a89c986e847c9",
}


def git_blob_sha1(path: Path) -> str:
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def strip_comments(src: str) -> str:
    out, depth, i, n = [], 0, 0, len(src)
    while i < n:
        if i + 1 < n and src[i : i + 2] == "(*":
            depth += 1
            i += 2
        elif i + 1 < n and src[i : i + 2] == "*)" and depth > 0:
            depth -= 1
            i += 2
        elif depth == 0:
            out.append(src[i])
            i += 1
        else:
            if src[i] == "\n":
                out.append("\n")
            i += 1
    return "".join(out)


def extract_checks(guards_clean: str) -> list[tuple[int, str]]:
    checks = []
    for m in re.finditer(r"(?:^|\n)Check\s+(.*?)\.\s*(?=\n|$)", guards_clean, re.S):
        line = guards_clean[: m.start()].count("\n") + 1
        checks.append((line, m.group(1)))
    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="Path to SHRINCS/libshrincs checkout at 8d3798fe")
    args = parser.parse_args()
    repo: Path = args.repo

    if (repo / ".git").exists():
        head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
        assert head == EXPECTED_COMMIT, f"HEAD mismatch: {head} != {EXPECTED_COMMIT}"
        print(f"[PASS] git HEAD == {head}")

    for rel, expected_sha in EXPECTED_BLOBS.items():
        actual_sha = git_blob_sha1(repo / rel)
        assert actual_sha == expected_sha, f"Blob mismatch for {rel}: {actual_sha} != {expected_sha}"
    print(f"[PASS] All {len(EXPECTED_BLOBS)} pinned/cited file git blob SHA-1s verified.")

    games_lines = (repo / "proof/games.v").read_text(encoding="utf-8").splitlines()
    guards_src = (repo / "proof/audit/guards.v").read_text(encoding="utf-8")
    guards_clean = strip_comments(guards_src)
    checks = extract_checks(guards_clean)
    print(f"[INFO] Extracted {len(checks)} Check pins from proof/audit/guards.v")

    # 1. Verify reveal oracles in games.v and zero guard pins across 6 ROM games + control smud_rom
    rom_reveal_specs = [
        ("smtcr_rom.SMTCR_rom", "GETPP", 1597, 1600, "tcr_rev_loc := true", "proof/internal/ssprove/rom/guard/smtcr.v", False),
        ("smpre_rom.SMPRE_rom", "PGETPP", 1699, 1702, "pre_rev_loc := true", "proof/internal/ssprove/rom/guard/smpre.v", False),
        ("stcrp_rom.STCRP_rom", "SGETPP", 2000, 2003, "smtcr.tcr_rev_loc := true", "proof/internal/ssprove/rom/guard/stcrp_rom.v", False),
        ("stcrp_option_rom.STCRP_option_rom", "SGETPP", 2225, 2228, "smtcr.tcr_rev_loc := true", "proof/internal/ssprove/rom/guard/stcrp_option_rom.v", False),
        ("tcrx_rom.TCRX_rom", "XGETPP", 2326, 2329, "tcrx_rev_loc := true", "proof/internal/ssprove/rom/guard/tcrx.v", False),
        ("dspr_rom.DSPR_rom", "DGETPP", 2575, 2578, "dspr.revealed_loc := true", "proof/internal/ssprove/rom/guard/dspr.v", False),
        ("smud_rom.SMUD_rom", "UGETPP", 1813, 1816, "ud_rev_loc := true", "proof/internal/ssprove/rom/guard/smud.v", True),
    ]

    rom_section = "\n".join(guards_clean.splitlines()[4097:])  # L4098..end (Rom_pins onward)
    for game, op, l1, l2, flag_write, guard_file, expect_pinned in rom_reveal_specs:
        snippet = "\n".join(games_lines[l1 - 1 : l2])
        assert op in snippet and flag_write in snippet, f"{game} snippet mismatch at L{l1}-{l2}"
        # Check guards.v ROM section for any Check referencing this game/op
        mod_short = game.split(".")[0]
        matching_checks = [
            ln for ln, body in checks
            if ln >= 4098 and (game in body or mod_short in body) and re.search(rf"\b{op}\b", body)
        ]
        guard_text = strip_comments((repo / guard_file).read_text(encoding="utf-8"))
        in_guard_file = bool(re.search(rf"\b{op}\b", guard_text))
        if expect_pinned:
            assert matching_checks and in_guard_file, f"Control {game}.{op} expected pinned"
            print(f"[PASS] Control {game}.{op} (games.v L{l1}-{l2}): PINNED in guards.v lines {matching_checks} & {guard_file}.")
        else:
            assert not matching_checks and not in_guard_file, f"Unexpected pin on {game}.{op}: {matching_checks}"
            print(f"[PASS] Gap 1 ({game}.{op}, games.v L{l1}-{l2}, `{flag_write}`): 0 pins in guards.v and {guard_file}.")

    # Verify dspr_rom.DGETPP also has `#assert ~~ done` unpinned while rom/guard/dspr.v forward-pins done_loc
    dspr_dgetpp = "\n".join(games_lines[2574:2578])
    assert "#assert ~~ done" in dspr_dgetpp
    dspr_guard = strip_comments((repo / "proof/internal/ssprove/rom/guard/dspr.v").read_text(encoding="utf-8"))
    assert "set_heap h dspr.done_loc true" in dspr_guard and "set_heap h dspr.revealed_loc true" not in dspr_guard
    print("[PASS] Gap 1 detail: dspr_rom.DGETPP also checks `#assert ~~ done` (unpinned) while rom/guard/dspr.v forward-pins `dspr.done_loc` but not `dspr.revealed_loc`.")

    # Verify itsr_rom.ICHECK reverse-only vs non-ROM itsr guard_then control
    itsr_rom_icheck = "\n".join(games_lines[2438:2448])
    assert "#put itsr_done_loc := true" in itsr_rom_icheck
    itsr_rom_guard = strip_comments((repo / "proof/internal/ssprove/rom/guard/itsr.v").read_text(encoding="utf-8"))
    assert "guard_then" not in itsr_rom_guard and "set_heap h itsr_done_loc true" not in itsr_rom_guard
    itsr_lib_guard = strip_comments((repo / "proof/internal/ssprove/lib/guard/itsr.v").read_text(encoding="utf-8"))
    assert "guard_then" in itsr_lib_guard and "itsr_query_after_check_abort" in itsr_lib_guard
    print("[PASS] Gap 1b (itsr_rom.ITSR_rom.ICHECK, games.v L2439-2448): 0 forward `itsr_done_loc := true` or `guard_then` pins in rom/guard/itsr.v (contrast lib/guard/itsr.v `itsr_query_after_check_abort`).")

    # Verify ALL 7 non-ROM counterparts pin their reveal oracles in guards.v
    non_rom_controls = [
        ("smpre.SMPRE_game", "PGETPP"),
        ("smtcr.SMTCR_game", "GETPP"),
        ("smud.SMUD_game", "UGETPP"),
        ("stcrp.STCRP_game", "SGETPP"),
        ("stcrp_option.STCRP_option_game", "SGETPP"),
        ("tcrx.TCRX_game", "XGETPP"),
        ("dspr.DSPR_game", "DGETPP"),
    ]
    for game, op in non_rom_controls:
        hits = [ln for ln, body in checks if game in body and re.search(rf"\b{op}\b", body)]
        assert hits, f"Non-ROM control {game}.{op} missing"
    print(f"[PASS] All 7/7 non-ROM counterparts pin their reveal oracles in proof/audit/guards.v.")

    # 2. Verify smud.SMUD_game EVAL oracle has 0 pins anywhere in guards.v or lib/guard/smud.v
    smud_eval = "\n".join(games_lines[334:346])
    assert "[ EVAL ]" in smud_eval and "#assert ~~ (target_class t)" in smud_eval
    smud_checks = [(ln, body) for ln, body in checks if "SMUD_game" in body]
    assert len(smud_checks) == 5, f"Expected 5 SMUD_game checks, found {len(smud_checks)}"
    smud_eval_checks = [ln for ln, body in smud_checks if re.search(r"\bEVAL\b", body)]
    assert not smud_eval_checks, f"Unexpected SMUD_game EVAL pin: {smud_eval_checks}"
    smud_guard_text = strip_comments((repo / "proof/internal/ssprove/lib/guard/smud.v").read_text(encoding="utf-8"))
    assert not re.search(r"\bEVAL\b", smud_guard_text)
    print(f"[PASS] Gap 2 (smud.SMUD_game.EVAL, games.v L335-346): 5 SMUD_game Check pins in guards.v, 0 mention EVAL; 0 EVAL lemmas in lib/guard/smud.v.")

    # Verify EVERY OTHER game in games.v with an EVAL oracle has an EVAL pin in guards.v
    eval_siblings = [
        "smpre.SMPRE_game",
        "smtcr.SMTCR_game",
        "stcrp_option.STCRP_option_game",
        "tcrx.TCRX_game",
        "dspr.DSPR_game",
        "dspr_rom.DSPR_rom",
        "smpre_rom.SMPRE_rom",
        "smtcr_rom.SMTCR_rom",
        "smud_rom.SMUD_rom",
        "tcrx_rom.TCRX_rom",
        "stcrp_option_rom.STCRP_option_rom",
    ]
    for game in eval_siblings:
        hits = [ln for ln, body in checks if game in body and re.search(r"\bEVAL\b", body)]
        assert hits, f"Sibling EVAL pin missing for {game}"
    print(f"[PASS] All {len(eval_siblings)}/{len(eval_siblings)} sibling games defining EVAL have EVAL pins in proof/audit/guards.v (including smud_rom.SMUD_rom).")

    print("\nALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
