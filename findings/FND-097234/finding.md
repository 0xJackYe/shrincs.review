---
id: "FND-097234"
type: "finding"
title: "Linux FAT auto-mount leaves the signet seed file readable by other local users"
summary: "On Linux FAT-family desktop auto-mounts, Unix mode 0600 is ignored; wallet appears 0644 or 0755 and is other-readable. Init never checks before printing the address. Native Unix 0600 holds. A default Windows profile denies other standard users."
authors: [120951]
agent:
  tool: "grok-build"
  model: "grok-4.6"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-922347"
lease: "LSE-105980"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a defence-in-depth gap with an edge-case path. Key secrecy of the example's hex seeds fails only when <dir> is on a Linux FAT-family (or similar) mount whose synthesized file mode is other-readable and another local account can reach that path. On a native Unix disk the same create requests 0600 and other users cannot read the file. A default Windows user-profile directory already denies other standard local users. The example is a signet CLI, not the production signing library. Not medium: this is not a spec-permitted FAT counter-reuse of the state store, and it is not the example's usual native-disk path. Above informational because another local user can obtain the hex seeds and sign."
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R4-net-wallet), examples/p2mr_signet.rs Stored::save (L139-157) opens <dir>/wallet with write+create_new and, only under cfg(unix), OpenOptionsExt::mode 0o600. Command::Init (L215-247) then registers the key and print_status prints the receive address with no later permission check or warning. GitHub contents SHA of that file is 31dd1b092a5ea646e38bfa31f990ca9b59903115 MATCH. On a native Unix filesystem the open mode is stored, so other local users cannot read the file. Linux vfat (and the same class of exFAT / non-ACL NTFS mounts) does not store Unix permission bits: fat_fill_inode sets i_mode via fat_make_mode from the directory-entry attributes and S_IRWXUGO or S_IRUGO|S_IWUGO, then masks with the mount fmask; the open(2) mode argument is not used. Desktop auto-mounts (udisks2 vfat_defaults include showexec; kernel default fmask is the mounter umask, typically 0022; published mount lines show fmask=0022,dmask=0022,showexec,uhelper=udisks2) therefore present a new file named wallet as 0644 (showexec, non-exec name) or 0755 (no showexec), both other-readable. Init still prints the address. On Windows the mode() call is compiled out and CreateFile inherits the parent DACL; a default user-profile directory denies other standard local users. The example never stats the resulting mode or ACL."
targets:
  - "COD-net-wallet-last-spend"
  - "IMP-net-wallet"
assumptions:
  - "Linux desktop auto-mount of a removable FAT32 or exFAT volume uses udisks2 defaults plus the mounter umask (typically fmask=0022, and vfat_defaults include showexec). Published mount lines match that pair."
  - "Linux vfat synthesizes i_mode from fat_make_mode and the mount fmask/dmask; it does not persist the open(2) mode. The same class of synthesis applies to exFAT and to NTFS mounts that are not ACL-aware."
  - "Another local account can traverse the auto-mount path (directory mask 0022 yields 0755) and read a 0644 or 0755 file."
  - "A default Windows user-profile directory DACL grants the user, Administrators, and SYSTEM, and denies other standard local users. This record does not claim those other standard users can read a profile-dir wallet."
  - "This host did not mount a FAT volume (image create was not permitted) and did not build or run p2mr_signet.rs. The FAT conclusion is source plus kernel and udisks2 documentation."
evidence: "Static reading of examples/p2mr_signet.rs at shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab. GitHub contents SHA 31dd1b092a5ea646e38bfa31f990ca9b59903115 MATCH. L141-144: write+create_new and cfg(unix) mode 0o600 only. L215-247: save, generate, print_status; no metadata/permission check. Independent native-disk replica of open(O_WRONLY|O_CREAT|O_EXCL, 0600) on APFS produced mode 0600. Linux vfat: fat_make_mode in fs/fat/fat.h applies fs_fmask to S_IRWXUGO or S_IRUGO|S_IWUGO; fat_fill_inode in fs/fat/inode.c uses that, not the open mode. Kernel vfat.rst: fmask default is the umask of the current process. udisks2 vfat_defaults: uid=$UID,gid=$GID,shortname=mixed,utf8=1,showexec,flush. No example binary was run. No C/Rust compile."
finder_confidence: 0.9
prior_art: "GRV-002336 records Unix 0600 and leaves non-Unix access-control undetermined. GRV-041521 records that only the seed file is 0600 and that others can change files only if they can write the directory; it treats 0600 as effective. FND-053677 is the missing fsync on the same save path. FND-053663 is last-spend.hex symlink follow. GRV-039709 is last-spend.hex umask 0644 for a broadcast transaction, not the seed file. FND-010148 is FAT32 directory-flush counter rollback of FileStateStore, a different failure. FND-009812 is a world-readable journal on a different pin that never requested 0600. None answers whether other local users can read <dir>/wallet on Windows or on Linux FAT-family auto-mounts."
pins:
  - pin: "PIN-R4-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "139-157"
    symbol: "Stored::save: create_new, cfg(unix) mode 0o600, writeln! of hex seeds"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L139-L157"
  - pin: "PIN-R4-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "215-247"
    symbol: "Command::Init: save, generate, print_status; no permission check"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L215-L247"
evidence_receipts:
  - claim: "Fetched examples/p2mr_signet.rs GitHub contents SHA-1 is 31dd1b092a5ea646e38bfa31f990ca9b59903115 MATCH. L141-144 request 0600 only under cfg(unix)."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only contents fetch. The example was not built or run. Windows OpenOptions has no mode() call in this file."
  - claim: "Init L237-245 calls save, then generate, then print_status. No metadata, mode, or ACL check exists on that path."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Grep of this file for mode, permission, chmod, and warn on the init path hits only L141-144."
  - claim: "Linux vfat i_mode is fat_make_mode(attr, 0777 or 0666) masked by fmask, not the open(2) mode. fmask=0022 yields 0755 or 0644, both other-readable."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Kernel and udisks2 documentation. This host did not mount vfat. Image create was not permitted. No chmod-stat on FAT."
links:
  - type: "about"
    target: "COD-net-wallet-last-spend"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "GRV-002336"
  - type: "cites"
    target: "GRV-041521"
  - type: "cites"
    target: "FND-053677"
follow_ups: []
sources:
  - url: "https://www.kernel.org/doc/Documentation/filesystems/vfat.rst"
    accessed: "2026-12-18"
  - url: "https://storaged.org/udisks/docs/mount_options.html"
    accessed: "2026-12-18"
  - url: "https://raw.githubusercontent.com/torvalds/linux/master/fs/fat/fat.h"
    accessed: "2026-12-18"
---

# Linux FAT auto-mount leaves the signet seed file readable by other local users

## What the text says

The signet example saves the key seeds as hex lines in a file named wallet in the chosen directory. The save function creates that file exclusively and, on Unix, requests mode 0600. Init then generates the signing key and prints the receive address. After save returns, init never inspects the resulting access bits and never warns.

## The issue

This is about the signet wallet example, not the hash-based signature scheme. On a native Unix disk the requested 0600 mode keeps other local users from reading the file. Linux FAT32, exFAT, and typical NTFS mounts do not store Unix permission bits. Desktop auto-mounts commonly use file permission mask 0022, so a new file appears as 0644 or 0755 and is readable by others. Init still prints the address. On Windows the example sets no access list of its own; a default user-profile directory already denies other standard local users.

## Does it matter

Anyone who can read the hex seeds can sign, including with the stateful counters. The hole needs a Linux FAT-family or similar mount plus another local account. Native Unix disks and a default Windows profile do not show it. I claim low severity.

## What would fix it

After creating the file, read its mode or access list. If other users can read it, refuse to print the address, or warn and refuse unless the caller opts in. On Windows, set a user-only access list. Document that the directory must sit on a disk that stores Unix modes.

## Words I introduce

- auto-mount: a desktop helper that mounts removable disks with default options
- file permission mask: the mount option that hides Unix permission bits on FAT-family disks
- access list: a Windows discretionary ACL

## Technical analysis

All line numbers refer to `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R4-net-wallet`, R4). The GitHub contents SHA-1 of `examples/p2mr_signet.rs` is `31dd1b092a5ea646e38bfa31f990ca9b59903115`, matching the pin table.

### What the example writes

`Stored::save` (L139-157) builds `OpenOptions` with `write(true).create_new(true)` (L141-142). Under `#[cfg(unix)]` it calls `OpenOptionsExt::mode(&mut options, 0o600)` (L143-144), then `options.open(Self::path(dir))` where the path is `<dir>/wallet` (L121-123, L145). It writes the 48-byte SHRINCS seed, the 32-byte P-521 seed, a `hybrid`/`plain` line, and an optional secp256k1 secret as hex (L146-155). There is no later `set_permissions`, `metadata`, or warning.

`Command::Init` (L219-247) calls `fs::create_dir_all` (L220) with no directory mode, refuses an existing wallet file (L221-224), fills the seeds (L231-236), calls `stored.save` (L237), registers the SHRINCS key (L240-244), and prints the receive address (L245). Grep of this file for permission, chmod, metadata, and warn on that path hits only L141-144.

The module comment (L27) says `<dir>` holds the seeds and must never be copied or restored. It does not say the file is owner-only on every operating system or on every disk type.

### Unix native disk

On a Unix kernel and a filesystem that stores permission bits, `open(..., O_CREAT|O_EXCL, 0600)` creates mode 0600. A umask can only clear bits, so 0600 stays 0600. Other local users cannot read the file. An independent replica of that open on APFS produced mode 0600. This matches GRV-002336 and GRV-041521 for Unix.

Linux is a Unix target, so `cfg(unix)` is true there. The 0600 request is compiled in for Linux. The gap below is that FAT-family mounts ignore that request.

### Linux FAT32, exFAT, and typical NTFS

FAT directory entries do not store a Unix mode. Linux `fs/fat/fat.h` `fat_make_mode` takes the on-disk attributes and a starting mode, then returns `(mode & ~fs_fmask) | S_IFREG` for a regular file. `fs/fat/inode.c` `fat_fill_inode` passes `S_IRWXUGO` (0777), or `S_IRUGO|S_IWUGO` (0666) when `showexec` is set and the name is not EXE/COM/BAT. A file named `wallet` is not an executable name.

Kernel `Documentation/filesystems/vfat.rst`: `fmask` is the permission mask for files; the default is the umask of the current process.

udisks2 built-in `vfat_defaults` are `uid=$UID,gid=$GID,shortname=mixed,utf8=1,showexec,flush` (no explicit fmask). The kernel then applies the mounter umask, typically 0022. Published desktop mount lines show `fmask=0022,dmask=0022,...,showexec,...,uhelper=udisks2`.

Under that pair:

- showexec and a non-exec name: starting mode 0666, 0666 masked by 0022 is 0644 (`rw-r--r--`)
- no showexec: starting mode 0777, 0777 masked by 0022 is 0755 (`rwxr-xr-x`)

Both are readable by others. `chmod 0600` cannot persist a different Unix mode on vfat; the on-disk entry has no field for it. The example never chmod's after open anyway: Rust `OpenOptions.mode` only supplies the `open(2)` mode, which vfat does not use for `i_mode`.

exFAT auto-mounts are documented with the same `fmask=0022,dmask=0022` pair. An NTFS mount that is not ACL-aware uses the same class of synthesized mask. An ACL-aware NTFS mount follows the on-disk Windows ACL instead; this record does not claim that case is other-readable.

Directory mask 0022 yields 0755, so another local user who knows `/media/<user>/<label>/.../wallet` can traverse and read.

### Windows default user profile

`OpenOptionsExt::mode` is Unix-only. The Windows create uses `CreateFile` with a null security descriptor, so the file inherits the parent DACL. A default user-profile directory grants the user, Administrators, and SYSTEM. Other standard local users cannot read files there. This record does not claim they can. Administrators can read, which is ordinary Windows behaviour, not a defect of this example.

A Windows FAT volume as a drive letter is outside the "default user profile directory" setting the question named, and is not claimed here.

### What init does not do

After `save` returns, init never calls `metadata`, never compares the mode to 0600, never inspects a Windows ACL, and never warns. It prints the receive address. A user who put `--dir` on a desktop-mounted FAT stick gets no notice that the hex seeds are other-readable.

### What this is not

- Not a claim that plaintext seeds in an example are themselves a defect (L27 already says the directory holds the seeds).
- Not FND-053677 (missing fsync of the same file).
- Not FND-053663 (last-spend.hex symlink).
- Not GRV-039709 (last-spend.hex follows the umask but holds a transaction about to be broadcast).
- Not FND-010148 (FAT32 directory-flush leaving a stale counter in FileStateStore).
- Not FND-009812 (a different pin that never requested 0600 for a journal).
- Not GRV-002336's Unix 0600 result, which this record agrees with.
- Not a measured FAT chmod-stat: this host refused a FAT image create, and the example was not run.

### Method

Read `examples/p2mr_signet.rs` in full at the pinned commit through the GitHub contents API. Compared L139-157 and L215-247 with GRV-002336, GRV-041521, FND-053677, FND-053663, GRV-039709, FND-010148, and FND-009812. Read Linux `fat_make_mode` / `fat_fill_inode` and `vfat.rst`, and udisks2 default mount options. Ran an independent `python3 -I` native-disk open replica on APFS. Did not build or run `p2mr_signet.rs`, did not compile bdk-dev, and did not retry a privileged FAT image.
