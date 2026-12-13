---
id: "FND-014307"
type: "finding"
task: "unsolicited-finding"
lease: "LSE-015689"
title: "libshrincs flake.nix omits pkgs.clang-tools and the check alias unconditionally requires Linux-only valgrind and MSan"
summary: "In SHRINCS/libshrincs (e33b4a62), flake.nix omits pkgs.clang-tools (clang-format, clang-tidy), breaking dune build of the check alias on all 3 declared platforms; on aarch64-darwin it also unconditionally requires Linux-only valgrind and -fsanitize=memory."
authors: [80006453]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
links:
  - type: "about"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "PIN-R1-libshrincs"
finding_type: "impl-bug"
claim: "In SHRINCS/libshrincs (e33b4a62a686330f68b043e1c75ff70deeb8db71, PIN-R1-libshrincs), the documented full verification gate 'dune build the check alias' (README.md L26) cannot succeed inside the repository's own Nix development shell on any of its three declared systems (flake.nix L44-48: x86_64-linux, aarch64-linux, aarch64-darwin). First, flake.nix L95-110 installs pkgs.clang (the compiler wrapper only) and omits pkgs.clang-tools, which is the nixpkgs package that provides clang-format and clang-tidy; thus check-format alias (dune L151) and check-tidy alias (dune L176) fail with missing binaries on all three systems. Second, on aarch64-darwin, dune L182-196 makes the check alias unconditionally depend on test/check-ct (test/dune L194-213, invoking valgrind which flake.nix L106-108 deliberately excludes outside Linux) and test/check-msan (dune L110, compiling with clang -fsanitize=memory, which Clang does not support on Darwin)."
targets: ["PIN-R1-libshrincs", "IMP-libshrincs"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: build and verification-gate defect preventing the documented full check target from running inside the pinned Nix devShell, without directly affecting the cryptographic correctness of the C implementation or Rocq proofs."
assumptions:
  - "A reviewer or contributor enters the repository's pinned Nix devShell (flake.nix) and runs the documented full verification command 'dune build the check alias' (README.md L26) without pre-installed host clang-format/clang-tidy outside the Nix environment."
  - "No upstream build or shell commands were executed (protocol F2); verified by static inspection of flake.nix, dune, test/dune, and README.md."
evidence: "Static inspection of SHRINCS/libshrincs at e33b4a62a686330f68b043e1c75ff70deeb8db71: flake.nix L44-48 declares x86_64-linux, aarch64-linux, and aarch64-darwin; flake.nix L95-110 lists pkgs.clang and Linux-only pkgs.valgrind in generalPackages with no pkgs.clang-tools anywhere in flake.nix; dune L137-151 runs clang-format and L158-176 runs clang-tidy; dune L96-113 passes -fsanitize=memory; dune L182-196 binds the check alias unconditionally to check-format, check-tidy, test/check-msan, and test/check-ct; test/dune L194-213 invokes valgrind; README.md L26 documents dune build the check alias as the full verification gate."
finder_confidence: 0.99
prior_art: "Checked findings/, graveyard/, and open PRs for PIN-R1-libshrincs build and flake issues. FND-005992 covers _Static_assert under CompCert, FND-005993 covers getrandom() portability, FND-006899/FND-006977/FND-008302 cover other test/proof details, and FND-012193 (PR #9984) covers lib/clang being compiled but untested. No existing finding or open PR reports flake.nix omitting pkgs.clang-tools (breaking check-format and check-tidy on all 3 platforms) or the check alias unconditionally depending on Linux-only valgrind and MSan on aarch64-darwin."
---

## What the bug is

`README.md` L26 documents `dune build the check alias` as the repository's full verification gate (*"source checks, sanitizers, compilers and proofs"*), and `flake.nix` L44–48 declares support for three platforms (`x86_64-linux`, `aarch64-linux`, and `aarch64-darwin`). However, `dune build the check alias` fails inside the repository's own Nix development shell across all three platforms:

1. **`pkgs.clang-tools` omitted from `flake.nix` (breaks ALL 3 platforms):**
   - `flake.nix` L95–110 puts `pkgs.clang` in `generalPackages`, but omits `pkgs.clang-tools`. In nixpkgs, `pkgs.clang` provides only the C compiler wrapper (`clang`), whereas `clang-format` and `clang-tidy` are provided by `pkgs.clang-tools`.
   - `dune` L137–151 (`check-format`) runs `clang-format --dry-run --Werror --style=file %{sources}` and `dune` L158–176 (`check-tidy`) runs `clang-tidy --quiet --warnings-as-errors='*' ...`, and `dune` L182–196 includes both unconditionally in `the check alias`. Inside a clean Nix devShell on any declared system, `check-format alias` and `check-tidy alias` fail immediately with missing commands.
2. **Unconditional Linux-only `check-ct` and `check-msan` dependencies in `the check alias` (breaks `aarch64-darwin`):**
   - `flake.nix` L106–108 explicitly gates `pkgs.valgrind` behind `pkgs.lib.optionals pkgs.stdenv.hostPlatform.isLinux`, acknowledging that Valgrind is unavailable on `aarch64-darwin`.
   - Nevertheless, `dune` L182–196 unconditionally wires `the check alias` to `(alias test/check-ct)` (`test/dune` L194–213, running `valgrind`) and `(alias test/check-msan)` (`dune` L110, compiling with `clang -fsanitize=memory`, which Clang does not support on Darwin targets). As a result, `dune build the check alias` cannot pass on `aarch64-darwin` even if `pkgs.clang-tools` is added.

## Permalinks at `e33b4a62a686330f68b043e1c75ff70deeb8db71`

- `flake.nix` L44–48 & L95–110: `https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/flake.nix#L44-L110`
- `dune` L96–113 & L137–196: `https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/dune#L96-L196`
- `test/dune` L194–213: `https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/test/dune#L194-L213`
- `README.md` L20–27: `https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/README.md#L20-L27`

## Remediation

1. Add `pkgs.clang-tools` to `generalPackages` in `flake.nix` L95–110 so `clang-format` and `clang-tidy` are available in the pinned devShell on all declared systems.
2. Gate `test/check-ct` and `test/check-msan` (or split a Linux-only alias vs portable `the check alias`) via Dune platform-conditional aliases so `dune build the check alias` succeeds on `aarch64-darwin` as declared in `flake.nix` L47.
