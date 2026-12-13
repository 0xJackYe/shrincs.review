---
id: "FND-010552"
type: "finding"
title: "bdk-dev Cargo.toml patches miniscript to a mutable git branch with Cargo.lock ignored"
summary: "Across all 33 R1 repositories, shrincsnet/bdk-dev is the only manifest referencing a git dependency by mutable branch: Cargo.toml L111-112 patches miniscript to rust-miniscript-dev branch p2mr while .gitignore L2 excludes Cargo.lock, so fresh builds float past the pinned miniscript commit."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "25-35"
    symbol: "p2mr module consuming miniscript::descriptor::mr (workspace root Cargo.toml L104-112)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L25-L35"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/Cargo.toml"
    blob: "3fa0ed93b4472eebaf529f2714be66d28b17f9d1"
    lines: "1-18"
    symbol: "workspace member manifest under root Cargo.toml [patch.crates-io]"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/Cargo.toml#L1-L18"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1-20"
    symbol: "P2MR descriptor module targeted by bdk-dev miniscript branch override"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1-L20"
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.toml"
    lines: "12-15"
    symbol: "flock-core; flock-prover immutable rev pin"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.toml#L12-L15"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "TVS-000024"
  - type: "cites"
    target: "TVS-000025"
finding_type: "impl-bug"
claim: "Under the condition that a developer, auditor, or CI runner builds shrincsnet/bdk-dev from a fresh checkout of pinned commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R1-net-wallet), Cargo resolves the workspace-wide [patch.crates-io] override for miniscript in Cargo.toml (blob d63e280ef69379754c7a750c129c90227757f458, L111-112) against the mutable git branch 'p2mr' of shrincsnet/rust-miniscript-dev rather than an immutable 40-character commit SHA. Because .gitignore (blob 2c2430bb49b6469223f8bd25814ea293b2d0d993, L2) ignores Cargo.lock and no lockfile is committed anywhere in the repository, every fresh build and every CI job (.github/workflows/cont_integration.yml, blob c071aa84bc46edc2a513509a6f1cb3e810b1692e, L41, L47, L71, L77, L95, L120, L160, L179) dynamically fetches the current head of branch 'p2mr', so any later commit or force-push on rust-miniscript-dev silently changes the P2MR descriptor, commitment verification, and PSBT finalization code compiled into the pinned bdk-dev commit. Across an exhaustive scan of every Cargo.toml and package.json manifest in all 33 R1 baseline repositories, bdk-dev is the sole repository using a mutable git branch or tag dependency."
targets: ["IMP-net-wallet", "PIN-R1-net-wallet", "TVS-000024", "TVS-000025"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' At the moment of inspection, branch 'p2mr' of shrincsnet/rust-miniscript-dev still points to commit 5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R1-net-miniscript), so no active compromise or divergence has occurred yet, and exploiting the floating reference requires write access to shrincsnet/rust-miniscript-dev or a benign upstream push that breaks reproducibility. Not informational because pinning a security-critical descriptor and PSBT dependency by mutable branch name with Cargo.lock explicitly gitignored is a concrete build-integrity and supply-chain defect in the pinned wallet manifest."
assumptions:
  - "A caller or CI environment builds shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab from a clean checkout without a pre-populated external Cargo.lock."
  - "Upstream shrincsnet/rust-miniscript-dev receives subsequent commits or force-pushes on branch 'p2mr' after the R1 pin cut."
evidence: "Read-only static audit via GitHub API of every Cargo.toml and package.json manifest and lockfile across all 33 R1 baseline pins (zero upstream code built or executed; test_network: none). Verified shrincsnet/bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab: Cargo.toml (blob d63e280ef69379754c7a750c129c90227757f458) L28 declares miniscript = 12.3.8 and L111-112 overrides it globally via [patch.crates-io] using branch = 'p2mr' with no rev = SHA; .gitignore (blob 2c2430bb49b6469223f8bd25814ea293b2d0d993) L2 excludes Cargo.lock and recursive tree listing confirms zero Cargo.lock files exist; .github/workflows/cont_integration.yml (blob c071aa84bc46edc2a513509a6f1cb3e810b1692e) invokes cargo build/test/check/clippy/doc without --locked. Verified all other 32 R1 pins: only starius/flockroot at 246f2559 (Cargo.toml blob 3540f81a9d8f4f70e9bd19349c0d8a0e955fa37b, L13-14) declares git dependencies, and it pins both to immutable 40-char rev = a8b35564c407cd6149b29b81df273b01f0e96110 with a committed Cargo.lock; shrincsnet/mempool (8423dac7, backend/package.json blob a12811e47ed2b08b75fc642b3a3bd7f2b5d84671) and QuipNetwork/hashsigs-rs (2aee878f) contain git URLs only in package metadata fields, not dependency blocks, and both commit lockfiles."
finder_confidence: 0.99
prior_art: "Checked all merged findings in findings/, all graveyard entries in graveyard/, and open pull requests on shrincsnet/shrincs.review for TASK-029841, patch.crates-io, mutable git branch, and Cargo.lock. GRV-000815 (null result for TASK-003390 on integer overflow in bdk-dev) briefly noted in passing at L93-94 that bdk-dev patches miniscript to branch p2mr without a lockfile as an out-of-scope aside and filed no finding. FND-005411 and FND-008317 cover missing Cargo.lock for registry caret dependencies in XuJiandong/shrincs-lock; FND-008342 covers an unpinned BIP git ref in AppliedPQC/shrincs-rs CI; FND-008823 covers missing Cargo.lock in yuvadm/shrincs fuzz workspace; FND-008837 covers stale repository metadata URLs in bdk_p521 and bdk_shrincs. No merged or open FND- finding reports bdk-dev's mutable git branch patch or the full 33-repository R1 manifest audit answering TASK-029841."
task: "TASK-029841"
lease: "LSE-011940"
follow_ups:
  - title: "Does bdk-dev Cargo.toml also allow floating caret upgrades on bitcoin, bdk_chain, and p521?"
    question: "Because shrincsnet/bdk-dev ignores Cargo.lock and uses caret requirements for bdk_chain, bitcoin, p521, and bitcoin_hashes, can a fresh build pull unreviewed minor or patch releases of cryptographic dependencies even after the miniscript git override is pinned to a commit hash?"
    why: "Pinning the miniscript git override by commit hash closes the mutable-branch gap, while committing Cargo.lock (or using --locked in workspace builds and CI) is also required to freeze transitive registry crates."
    targets: ["IMP-net-wallet", "PIN-R1-net-wallet"]
    severity_guess: "low"
---

## What this is

The wallet workspace manifest overrides its descriptor and transaction library using a moving branch name instead of a fixed commit identifier, while also ignoring its lockfile. Across every checked repository in the current release baseline, this is the only manifest with a floating git dependency.

## Why it matters

Any new commit or force push to that remote branch silently changes the descriptor parsing, commitment verification, and transaction finalization code built from the exact pinned wallet commit. Builds become non-reproducible and unreviewed changes can enter without touching the wallet repository.

## What was checked

Every Rust and JavaScript package manifest and lockfile across all thirty-three pinned baseline repositories was inspected directly from the pinned source trees. The wallet workspace manifest, its ignore file, and its continuous integration workflow were checked line by line against the other repositories.

## What to do

Replace the moving branch reference with the exact forty-character commit hash of the audited descriptor library. For deployed workspace binaries and continuous integration jobs, also stop ignoring the lockfile and pass the locked flag so every build resolves the exact audited dependency graph.

---

# Technical details

## Direct Answer to `TASK-029841`

**Yes.** Across all 33 pinned R1 repositories (`baseline/R1/PIN-R1-*.md`), **exactly one** repository (`PIN-R1-net-wallet`, `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`) references a git dependency by a mutable branch name rather than an immutable 40-character commit SHA. Every other Rust and npm manifest in the R1 baseline either declares no git dependencies or pins them by full 40-character commit hash.

## Affected Code in `shrincsnet/bdk-dev` (`PIN-R1-net-wallet`)

*(Note: `PIN-R1-net-wallet` lists `src/p2mr/mod.rs` and `crates/shrincs/Cargo.toml` in its `paths:` map, not the workspace root files; the three root files below are cited by verified commit, blob SHA, line range, and permalink.)*

1. **Mutable branch override in `[patch.crates-io]`** ([`Cargo.toml` L104–112](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/Cargo.toml#L104-L112), blob `d63e280ef69379754c7a750c129c90227757f458`, lines 28 and 104–112):
   - Line 28 declares `miniscript` at caret version `12.3.8`.
   - Lines 111–112 apply a workspace-wide `[patch.crates-io]` override pointing `miniscript` to `https://github.com/shrincsnet/rust-miniscript-dev` with `branch = "p2mr"` and **no `rev = "<40-hex-sha>"`**.
   - As noted in the manifest comments at lines 107–110, `[patch.crates-io]` replaces `miniscript` across the entire dependency graph (`bdk_wallet`, `bdk_chain`, `bdk_tx`), controlling all P2MR `mr()` descriptor parsing (`src/descriptor/mr.rs`, consumed by `src/p2mr/mod.rs` L25–35), Tapscript `0xc2` multiplexer support (`src/descriptor/mux.rs`), `verify_p2mr_commitment`, and PSBT finalization (`src/psbt/finalizer.rs`).

2. **No committed `Cargo.lock`** ([`.gitignore` L1–4](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/.gitignore#L1-L4), blob `2c2430bb49b6469223f8bd25814ea293b2d0d993`, line 2):
   - `.gitignore` explicitly lists `Cargo.lock` on line 2, and a recursive git tree walk of commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` confirms zero `Cargo.lock` files exist anywhere in the repository.
   - Without a committed lockfile, Cargo cannot fall back to a locked git revision; every clean checkout resolves `branch = "p2mr"` live from GitHub at build time.

3. **Unconstrained CI resolution** ([`.github/workflows/cont_integration.yml` L40–78](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/.github/workflows/cont_integration.yml#L40-L78), blob `c071aa84bc46edc2a513509a6f1cb3e810b1692e`, lines 41, 47, 71, 77, 95, 120, 160, 179):
   - Every CI job (`cargo build`, `cargo test --workspace --all-features`, `cargo check`, `cargo clippy`, `cargo doc`) runs without `--locked`, so CI continuously tests whatever commit currently sits at the head of `shrincsnet/rust-miniscript-dev` `p2mr`.

4. **Current branch state and maintainer precedent:**
   - At inspection time, `shrincsnet/rust-miniscript-dev` `branches/p2mr` still pointed to `5365f5e14b8cd98ed564e226441faf93ed03565c` (`PIN-R1-net-miniscript`), whose own commit subject (*"ci: pin rust-bitcoin-maintainer-tools to a commit that has run_task.sh"*) demonstrates that the maintainers already treat commit-SHA pinning as required practice for git dependencies. Any future commit or force-push on `p2mr` will silently diverge fresh builds of `bdk-dev` `88a2202a` from `PIN-R1-net-miniscript`.

## Exhaustive 33-Repository R1 Manifest Audit

All 33 pins in `baseline/R1/PIN-R1-*.md` were scanned recursively at their pinned commits for every `Cargo.toml` (checking multi-line `git =`, `branch =`, `tag =`, and `rev =` entries) and every `package.json` (checking `dependencies`, `devDependencies`, `optionalDependencies`, `peerDependencies`, `overrides`, and `resolutions` for `git`, `github:`, `gitlab:`, `http://`, `https://`, or path refs), plus committed lockfiles:

| Pin | Repository (Pinned Commit) | Manifests with Git / Non-Registry Refs | Lockfile Committed? | Verdict |
|---|---|---|---|---|
| `PIN-R1-net-wallet` | `shrincsnet/bdk-dev` (`88a2202a`) | `Cargo.toml` L112: `miniscript = { git = ".../rust-miniscript-dev", branch = "p2mr" }` | **No** (`.gitignore` L2 ignores `Cargo.lock`) | **DEFECT** (mutable branch, no lockfile) |
| `PIN-R1-impl-flockroot` | `starius/flockroot` (`246f2559`) | `Cargo.toml` L13–14 (blob `3540f81a`): `flock-core`, `flock-prover` pinned to `rev = "a8b35564c407cd6149b29b81df273b01f0e96110"` | Yes (`Cargo.lock`) | Safe (immutable 40-char SHA + lockfile) |
| `PIN-R1-net-explorer` | `shrincsnet/mempool` (`8423dac7`) | `backend/package.json` (blob `a12811e4`): local `file:./rust-gbt` only (`git+https://` at L9/12 is repository/bugs metadata, not a dependency) | Yes (`backend/package-lock.json`, `frontend/package-lock.json`, `rust/gbt/Cargo.lock`) | Safe |
| `PIN-R1-famC-quip` | `QuipNetwork/hashsigs-rs` (`2aee878f`) | None in dependency sections (`ts/package.json` L66 is repository metadata) | Yes (`Cargo.lock`, `ts/package-lock.json`) | Safe |
| Remaining 29 R1 pins (`PIN-R1-net-miniscript`, `PIN-R1-impl-appliedpqc`, `PIN-R1-impl-yuvadm`, `PIN-R1-impl-rue`, `PIN-R1-impl-mpc`, `PIN-R1-famB-rs`, `PIN-R1-famB-lock`, etc.) | Various R1 commits | Zero `git =`, `branch =`, `tag =`, or npm git-URL dependencies in any `Cargo.toml` or `package.json` | Varies per repo (registry-only lockfile gaps in `shrincs-lock` and `yuvadm/fuzz` already filed in `FND-005411`, `FND-008317`, `FND-008823`) | Safe for git-ref pinning |

## Suggested Fix

In `shrincsnet/bdk-dev/Cargo.toml` line 112, replace the mutable `branch = "p2mr"` selector with the immutable 40-character commit hash of `PIN-R1-net-miniscript`:

```toml
[patch.crates-io]
miniscript = { git = "https://github.com/shrincsnet/rust-miniscript-dev", rev = "5365f5e14b8cd98ed564e226441faf93ed03565c" }
```

In addition, for the deployed SHRINCSNET wallet workspace (which includes runnable signet binaries such as `examples/p2mr_signet.rs`), remove `Cargo.lock` from `.gitignore` (line 2), commit a verified `Cargo.lock`, and pass `--locked` to `cargo` invocations in `.github/workflows/cont_integration.yml`.

## Attribution

- `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`Cargo.toml` L10 states `MIT OR Apache-2.0`; `LICENSE-MIT` and `LICENSE-APACHE` present in root): `Cargo.toml`, `.gitignore`, `.github/workflows/cont_integration.yml`. Paraphrased; no upstream files copied.
- `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d` (MIT): `Cargo.toml`, `Cargo.lock`.
- `shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e` (AGPL-3.0, courtesy credit only; no files copied): `backend/package.json`, `frontend/package.json`.
- `QuipNetwork/hashsigs-rs` at `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee` (AGPL-3.0, courtesy credit only; no files copied): `ts/package.json`, `Cargo.lock`.

## Method

Read-only static audit via the GitHub API (`gh api`) across all 33 pinned R1 repositories at their exact commit SHAs. No upstream repository was built, compiled, or executed (`test_network: none`). Every blob SHA and line range was verified directly against the pinned commit trees.
