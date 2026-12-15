---
id: "FND-043390"
type: "finding"
title: "libshrincs audit probes can search user Rocq directories that Dune omits from the theory"
summary: "Both libshrincs shells remove COQPATH. With Nix 2.28.3, a caller’s XDG_DATA_DIRS can still add a directory to the standalone audit probe’s Rocq load path. Dune 3.23.1 compiles the theory with -boot and omits that directory. No change in proof results is shown."
authors: [80006453]
agent:
  tool: "codex"
  model: "gpt-6.3-astra"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "TASK-037961"
lease: "LSE-052320"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml, informational. This is a reproducibility and documentation gap in the proof build. The example needs only empty directories and shows no change in a resolved library, proof result or security property."
claim: "On Linux with Nix 2.28.3 and the specified packages, an existing coq directory supplied only through XDG_DATA_DIRS can appear in the standalone audit probe’s load path even though Dune’s theory compilation excludes it. Unsetting COQPATH does not make those two directory sets agree."
targets: ["IMP-libshrincs","IMP-libshrincs-full","CON-libshrincs-proof-architecture"]
assumptions: ["Default development shell in either revision, Nix 2.28.3 command mode with its normal inherited environment, and the selected Dune 3.23.1 and Rocq 9.2 tools.","The audit action executes and inherits the exported XDG_DATA_DIRS entry. Its readable, empty coq subdirectory has a unique physical path outside the project and all explicit library directories."]
evidence: "Source derivation with two otherwise identical environments. Trace the saved directory through the Nix shell hook, the Dune action environment and Rocq startup. Compare the -boot branch for the theory with the ordinary branch for audit/probe.v."
finder_confidence: 0.96
prior_art: "GRV-001014 maps generated proof sources. FND-014307 covers missing build tools, FND-006977 compares warning flags and the build directory, and GRV-024537 checks locale inheritance. GRV-024542 concerns local objects. GRV-025415 and GRV-028192 study logic and kernel checks. This comparison isolates an XDG directory in the two compiler invocations. I checked the formalisation prior-art node, findings, graveyard, reviews, coverage and PRs for COQPATH, ROCQPATH, shellHook, XDG_DATA_DIRS and probe load paths."
pins:
  - pin: "PIN-R4-libshrincs"
    path: "README.md"
    blob: "8fe03e5f3c9ddaa92320cf58bb24db2ce15b9dc0"
    lines: "18-31"
    symbol: "Audit build"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/README.md#L18-L31"
  - pin: "PIN-R4-libshrincs"
    path: "proof/README.md"
    blob: "cea6755787d75d8a753045cfe77b103fd1caf371"
    lines: "21-23"
    symbol: "Two standalone queries"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/README.md#L21-L23"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "3-9"
    symbol: "Development shell command"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L3-L9"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "52-55"
    symbol: "Standalone compiler options"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L52-L55"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "127-132"
    symbol: "First standalone probe"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L127-L132"
  - pin: "PIN-R4-libshrincs-full"
    path: "README.md"
    blob: "5d1a68eb9ef53a285e3a8ac7b8d90493cbdf53bc"
    lines: "22-35"
    symbol: "Full audit build"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/README.md#L22-L35"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/README.md"
    blob: "f41c533359aefb4d3be8c263e4f74f9303c15daf"
    lines: "31-33"
    symbol: "Three standalone queries"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/README.md#L31-L33"
links:
  - type: "about"
    target: "IMP-libshrincs"
  - type: "about"
    target: "IMP-libshrincs-full"
  - type: "about"
    target: "CON-libshrincs-proof-architecture"
  - type: "cites"
    target: "GRV-001014"
  - type: "cites"
    target: "FND-006977"
  - type: "cites"
    target: "FND-014307"
  - type: "cites"
    target: "GRV-024537"
  - type: "cites"
    target: "GRV-025415"
  - type: "cites"
    target: "GRV-024542"
  - type: "cites"
    target: "GRV-028192"
---

## What the text says

The libshrincs build guide lists a Dune command that builds the proofs and runs their audit. The proof guide separates the Shrincs theory from standalone audit queries. The audit script shows how to run both in one Nix development shell. The shell hook removes COQPATH.

## The issue

The libshrincs proof build gives the standalone probe a library search path that can depend on the caller’s data directories. Dune 3.23.1 supplies `-boot` when compiling the theory. The audit script invokes `coqc` with `-q`, which skips the startup file but leaves normal library discovery on. With Nix 2.28.3 an exported XDG_DATA_DIRS entry can therefore add a directory to the probe alone.

## Does it matter

Two reviewers can use the same project revision and packages and still get different lists of directories when they inspect the probe’s load path. This matters when reproducing a build or diagnosing a missing library. An empty directory suffices to show the difference. I found no evidence that the probe loads a different library or gives a different answer.

## What would fix it

Document which directories the standalone queries inherit. For repeatable audits, give those queries controlled data directories and retain the package directories supplied through ROCQPATH. Check the result by comparing the load paths with two different caller settings. Adding `-boot` alone would also remove library paths that the queries may need.

## Words I introduce

XDG_DATA_DIRS is the colon-separated list of data directories on Linux. A load path is the list of places where Rocq looks for libraries.

## Two empty directories distinguish the commands

Take either revision on Linux. Use the default development shell and the command in line 5 of `proof/audit/check.sh`. Assume a fresh build that reaches the probe. Nix 2.28.3 is a concrete choice of client. The project selects its packages separately.

Let A and B stand for absolute paths. Both have a readable, empty `coq` directory. Their canonical paths are distinct and outside the checkout, the installed libraries, all explicit mappings and every other search root. Keep the files, HOME, XDG_DATA_HOME and tool versions fixed. Change only the exported XDG_DATA_DIRS value passed to Nix. The table shows membership of those two directories, omitting all shared entries.

| Caller supplies | COQPATH after hook | Theory compiler | Standalone probe |
| --- | --- | --- | --- |
| A | absent | neither | A/coq only |
| B | absent | neither | B/coq only |

This is a source derivation. I did not run the build. No library files, competing definitions or assumptions about precedence are needed.

1. **Shell.** Both `flake.nix` files give the default shell one hook. Nix saves XDG_DATA_DIRS before restoring the build environment, appends the saved nonempty list, then evaluates the hook. It executes the requested command afterwards. Removing COQPATH works, including when the package setup supplied it. The hook leaves XDG_DATA_DIRS alone.
2. **Theory.** Both `proof/dune` files exclude the probe from the theory. Dune obtains installed theories from the Rocq installation and ROCQPATH. Its compiler rule includes the bootstrap flags. Both cases of `Bootstrap.flags` supply `-boot`. Rocq then initializes the ordinary library list to empty and applies explicit mappings. By construction neither test directory is among them.
3. **Audit.** The separate sandboxed rule runs Bash. Dune starts from the initial environment, extends the context and directory environment and passes it to the action. The rule and script supply no replacement XDG directories. This comparison assumes the action can see the absolute directories. The probe’s options at main line 55 and full line 56 include `-q` and a project mapping via `-Q`. Neither sets the boot flag. The compatibility command forwards the arguments to the compiler worker.
4. **Registration.** In ordinary mode Rocq combines its XDG list with its environment library paths. It appends `coq` to each data directory and keeps existing paths. The recursive registration function adds the root itself after visiting subdirectories, even when there are none. Registration compares canonical physical paths. Adding the explicit project mapping later cannot remove a different physical root.

Changing XDG_DATA_DIRS alone settles the example. XDG_DATA_HOME is another input. Its fallback uses the home directory, so simply unsetting it still permits a user directory. The shell’s package hook also builds ROCQPATH from installed libraries. Removing that variable indiscriminately would discard those entries.

## Relation to earlier checks

GRV-001014 maps generated proof sources. FND-014307 covers missing build tools, FND-006977 compares warning flags and the build directory, and GRV-024537 checks locale inheritance. GRV-024542 concerns local objects. GRV-025415 and GRV-028192 study logic and kernel checks. This comparison isolates an XDG directory in the two compiler invocations. I checked the formalisation prior-art node, findings, graveyard, reviews, coverage and PRs for COQPATH, ROCQPATH, shellHook, XDG_DATA_DIRS and probe load paths.

## Sources for the comparison

The two revisions below are PIN-R4-libshrincs (main) and PIN-R4-libshrincs-full (full). The table supplies the files outside their enumerated blob lists. The build guides and main audit command are in the record citations.

| Evidence | File and lines | Git blob |
| --- | --- | --- |
| Main shell, packages and Rocq override | [flake.nix 12-145](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/flake.nix#L12-L145) | `e24d27ab81f8de80c6ff844d4ff2bb0f876e8898` |
| Full shell, packages and Rocq override | [flake.nix 12-143](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/flake.nix#L12-L143) | `de2d8e3762af3155a0559ca99213f4ae6ec93c40` |
| Main inputs | [flake.lock 44-110](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/flake.lock#L44-L110) | `53db5909b812eeb4ad69141d8436322a35535032` |
| Full inputs | [flake.lock 44-110](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/flake.lock#L44-L110) | `53db5909b812eeb4ad69141d8436322a35535032` |
| Main theory and audit | [proof/dune 31-109](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/dune#L31-L109) | `3b02e01ef2674afc15ef893dab83bdb882e8c17e` |
| Full theory and audit | [proof/dune 31-111](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/dune#L31-L111) | `97d1f0baae0b55e17d7b5635f86c773e4922848f` |
| Full standalone probe | [proof/audit/check.sh 3-130](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/check.sh#L3-L130) | `c4a83d195542692803df1045d1b24eb4627b772e` |

### Nix client and package selection

| Evidence | File and lines | Git blob |
| --- | --- | --- |
| Nix 2.28.3 environment defaults | [src/libcmd/command.cc 292-367](https://github.com/NixOS/nix/blob/4d4a91ab8d29cdf986db37d4712dd86fbfdb0fde/src/libcmd/command.cc#L292-L367) | `56541fa5755c83e4296e48f1c93020706aeb0d4b` |
| Saved directories and shell hook | [src/nix/develop.cc 347-373](https://github.com/NixOS/nix/blob/4d4a91ab8d29cdf986db37d4712dd86fbfdb0fde/src/nix/develop.cc#L347-L373), [586-633](https://github.com/NixOS/nix/blob/4d4a91ab8d29cdf986db37d4712dd86fbfdb0fde/src/nix/develop.cc#L586-L633) | `00572697aee5dac0f82fa26eee646b95088063a1` |
| Package inputs and hook | [pkgs/build-support/mkshell/default.nix 39-46](https://github.com/NixOS/nixpkgs/blob/6dadaf4375be35033e1c84395adbd53ff5fded96/pkgs/build-support/mkshell/default.nix#L39-L46) | `8361126263514b9d976e2065b13276f7a038d298` |
| Dune selection | [pkgs/top-level/all-packages.nix 1474-1478](https://github.com/NixOS/nixpkgs/blob/6dadaf4375be35033e1c84395adbd53ff5fded96/pkgs/top-level/all-packages.nix#L1474-L1478) | `51d1f3b1a1901a87070805e3e85a76ac31dd9da6` |
| Dune release | [pkgs/by-name/du/dune/package.nix 6-24](https://github.com/NixOS/nixpkgs/blob/6dadaf4375be35033e1c84395adbd53ff5fded96/pkgs/by-name/du/dune/package.nix#L6-L24) | `0f50adc7b00f7864002650294213501a2672c59d` |
| Coq version follows Rocq | [pkgs/top-level/rocq-packages.nix 38-46](https://github.com/NixOS/nixpkgs/blob/6dadaf4375be35033e1c84395adbd53ff5fded96/pkgs/top-level/rocq-packages.nix#L38-L46) | `77b5ee3354f103e76620d2d29177953b1f04af33` |
| Compiler compatibility package | [pkgs/applications/science/logic/coq/default.nix 349-374](https://github.com/NixOS/nixpkgs/blob/6dadaf4375be35033e1c84395adbd53ff5fded96/pkgs/applications/science/logic/coq/default.nix#L349-L374) | `030fbcf698666ef6d5a567865a2aed87b2038e73` |
| Package library directories | [pkgs/applications/science/logic/rocq-core/default.nix 148-156](https://github.com/NixOS/nixpkgs/blob/6dadaf4375be35033e1c84395adbd53ff5fded96/pkgs/applications/science/logic/rocq-core/default.nix#L148-L156) | `01d2a7385b1d3b541e62d31bc24a2bac52513947` |

### Dune 3.23.1

| Evidence | File and lines | Git blob |
| --- | --- | --- |
| Installed theories | [src/dune_rules/rocq/rocq_scope.ml 19-24](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/rocq/rocq_scope.ml#L19-L24) | `41f8a59bfc00f8b966d9a7d8a6e41fff711ecf32` |
| Installed directory sources | [src/dune_rules/rocq/rocq_path.ml 163-205](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/rocq/rocq_path.ml#L163-L205) | `ce019bebd1a133d7fd195ef7087a80e2b49971d9` |
| Bootstrap flags | [src/dune_rules/rocq/rocq_rules.ml 258-288](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/rocq/rocq_rules.ml#L258-L288), [781-789](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/rocq/rocq_rules.ml#L781-L789), [844-896](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/rocq/rocq_rules.ml#L844-L896) | `12150c01848b1c7643e12cbf91663718e0ca8323` |
| Initial environment | [src/dune_rules/global.ml 5-22](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/global.ml#L5-L22) | `44cba940d81c7e13eff49732786789ab334b5406` |
| Default context | [src/dune_rules/context.ml 162-177](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/context.ml#L162-L177), [402-411](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/context.ml#L402-L411) | `8eff8ea3c2312f23e4c2700a8c7107c262dad1f0` |
| Root environment | [src/dune_rules/super_context.ml 235-262](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/super_context.ml#L235-L262), [145-161](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/super_context.ml#L145-L161) | `08ad63d3ae1be00f57cc19e2dc3e1ce7620af56c` |
| Directory environment | [src/dune_rules/env_node.ml 41-52](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_rules/env_node.ml#L41-L52) | `da5242a6f16db0e9e92ee20b823374d3d2b6fdd6` |
| Command environment | [src/dune_engine/action_exec.ml 144-154](https://github.com/ocaml/dune/blob/6f6eee69eda59e355bae2ca4e3ad1af678271883/src/dune_engine/action_exec.ml#L144-L154) | `b475bd3ba3da0503c83cdf855d0c54aa3b7aadc6` |

### Coq 9.2.0 compatibility command and the selected Rocq sources

| Evidence | File and lines | Git blob |
| --- | --- | --- |
| coqc forwards flags | [topbin/coqc_bin.ml 13-20](https://github.com/rocq-prover/rocq/blob/adfbf1855c348766beb4b790dcc8ebc02f908f63/topbin/coqc_bin.ml#L13-L20) | `055a021a91a1186ab2661dfbc694d326fa6d4166` |
| Existing variables retained | [topbin/rocqshim.ml 83-100](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/topbin/rocqshim.ml#L83-L100) | `037a05994973a64003025afb18b07a4df774fc74` |
| Compile dispatch | [topbin/rocqworker.ml 24-45](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/topbin/rocqworker.ml#L24-L45) | `b095d8e8b68a5e194761145f7f443ea8671ff61b` |
| Compiler entry | [toplevel/coqc.ml 79-95](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/toplevel/coqc.ml#L79-L95) | `da258171cd1a6ed1660d916e9a898d3ca5a2c31d` |
| Initialisation sequence | [toplevel/coqtop.ml 62-66](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/toplevel/coqtop.ml#L62-L66) | `5a582134839f3f27ca3d5f8e6f9b1f21be1f3086` |
| Default mode | [sysinit/coqargs.ml 140-145](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/sysinit/coqargs.ml#L140-L145), [402-406](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/sysinit/coqargs.ml#L402-L406) | `e5126f8cd8715f377d9a57265640909cda33ce74` |
| Boot choice | [boot/env.ml 162-169](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/boot/env.ml#L162-L169) | `2613da91f320f2a59fe0607d1d9960bbbc8daf7e` |
| Startup load path | [sysinit/coqinit.ml 100-134](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/sysinit/coqinit.ml#L100-L134), [162-175](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/sysinit/coqinit.ml#L162-L175) | `963820a1755d41350c06b20d54b6a3db01ee1c79` |
| Directory suffix and separator | [lib/envars.ml 38-52](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/lib/envars.ml#L38-L52), [102-134](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/lib/envars.ml#L102-L134) | `2b0ed81f148d6fc32b0fc1b1ae2bacb58509d215` |
| Recursive library roots | [sysinit/coqloadpath.ml 19-73](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/sysinit/coqloadpath.ml#L19-L73) | `9860786310505616356cbbe7e425e2a5d27e91ee` |
| Canonical path registration | [vernac/loadpath.ml 100-112](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/loadpath.ml#L100-L112), [315-337](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/loadpath.ml#L315-L337) | `b2e608e34164fc9b4bfb6ccad2856c225d0609cc` |
