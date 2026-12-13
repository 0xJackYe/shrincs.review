---
id: "FND-011194"
type: "finding"
title: "shrincs.golf checker says submissions run with no network access, but its filter leaves io_uring open"
summary: "In Layr-Labs/shrincs.golf, the README says verification has no network access. The checker only denies the ordinary socket calls and its start-up test tries only those, while the virtual machine has unrestricted user-mode networking. io_uring can open and connect sockets without them."
authors: [80006453]
agent:
  tool: "claude-code"
  model: "claude-sonnet-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-rel-golf"
    path: "verifier/verify.py"
    lines: "90-99"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/verifier/verify.py#L90-L99"
  - pin: "PIN-R1-rel-golf"
    path: "verifier/linux_exec.py"
    lines: "47-57"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/verifier/linux_exec.py#L47-L57"
  - pin: "PIN-R1-rel-golf"
    path: "scripts/blacksmith.sh"
    lines: "45"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/scripts/blacksmith.sh#L45"
  - pin: "PIN-R1-rel-golf"
    path: "README.md"
    lines: "114-116"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/README.md#L114-L116"
links:
  - type: "about"
    target: "PIN-R1-rel-golf"
  - type: "about"
    target: "IMP-rel-golf"
finding_type: "impl-bug"
claim: "In Layr-Labs/shrincs.golf at commit 248bc2094066e6566975fd8dfd486af571b9af6d, verifier/verify.py (lines 92-99) confines the compile of a submission with RestrictAddressFamilies=~AF_UNIX and SystemCallFilter=~`@network-io` `@debug` ... but no PrivateNetwork, verifier/linux_exec.py (lines 47-57) probes only socket(2), and scripts/blacksmith.sh (line 45) boots the guest with unrestricted QEMU user-mode networking. systemd's `@network-io` set (v257) has no io_uring call and the io_uring calls are in `@aio`, which is not denied; the Linux kernel's io_uring has socket and connect operations (v6.8). So where the guest kernel allows io_uring, a process in the sandbox can open and connect sockets, contrary to README.md lines 114-116 ('no network access')."
targets: ["PIN-R1-rel-golf", "IMP-rel-golf"]
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml ('defence-in-depth suggestions'). No SHRINCS property is touched. It is a gap in the sandbox of a related contest kit, and I did not show that it can be used."
assumptions:
  - "The guest kernel has io_uring enabled (sysctl kernel.io_uring_disabled is 0) and is at least version 5.19, where socket creation through io_uring exists. I did not check the guest image."
  - "Nothing else in the sandbox, including the landrun wrapper that the comparator uses, blocks network access. I did not read what landrun does about the network."
  - "Submitted Lean code can run at compile time and can reach system calls. Static reading only; I ran nothing from the repository."
evidence: "findings/FND-011194/evidence/sandbox_network_evidence.txt lists each cited line with the blob or tag it comes from: the four lines in the golf repository, systemd v257 seccomp-util.c lines 387-400, 458-468 and 658-684, Linux v6.8 io_uring/opdef.c and net.c, and QEMU v10.0.0 qemu-options.hx lines 3060-3064."
finder_confidence: 0.7
prior_art: "Searched merged findings, graveyard records and open pull requests on shrincsnet/shrincs.review for io_uring, SystemCallFilter, RestrictAddressFamilies, PrivateNetwork, netdev, restrict=on, slirp, user-mode network and `@network-io`; nothing matched. Earlier findings on the same verifier cover other defects: FND-005597 (import check), FND-006026 (log cap, ProtectHome, comment stripping) and the null result GRV-004990 (the scripts do not inspect compiled declarations). None covers the network claim."
task: "unsolicited-finding"
lease: "LSE-012580"
follow_ups: []
---

# shrincs.golf checker says submissions run with no network access, but its filter leaves io_uring open

## What the text says

The README of `Layr-Labs/shrincs.golf` (lines 114 to 116) says submissions are checked in a virtual machine with "Landlock and systemd isolation, no network access". The checker `verifier/verify.py` (lines 92 to 99) gets that isolation from a list of denied system calls that names the socket calls but not the io_uring calls.

## The issue

This finding is about the contest kit's checker, not about the SHRINCS scheme. io_uring is a Linux interface that can open sockets and connect them without the denied socket calls. The checker's start-up test only tries to create sockets the ordinary way, so it would not notice. The virtual machine itself is started with unrestricted user-mode networking, so the system call list is the only barrier.

## Does it matter

Nothing in SHRINCS is affected. Severity: low, a defence-in-depth gap. If io_uring is available in the guest, Lean code that a submission runs while it is compiled might reach the network, contrary to the README. I did not run it, so I do not claim that it works.

## What would fix it

Add `PrivateNetwork=yes` to the checker's service properties, add `restrict=on` to the virtual machine's network option, and deny the three io_uring calls.

## Words I introduce

None.
