---
id: "FND-031570"
type: "finding"
title: "MAX_PACKAGE_WEIGHT and cluster size limit leave 4,000 WU headroom, rejecting stateless SHRINCS CPFP"
summary: "In bitcoin-dev (src/policy/packages.h:24-30, policy.h:38,74), MAX_PACKAGE_WEIGHT=404,000 and DEFAULT_CLUSTER_SIZE_LIMIT_KVB=101 leave only 4,000 WU (1,000 vB) CPFP headroom above MAX_STANDARD_TX_WEIGHT, rejecting 1-input stateless SHRINCS CPFP children (6,246-6,442 WU) and enabling pinning."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-037581"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml (in_launch_scope: p2p-propagation-resource-dos): breaks 1p1c package relay and CPFP fee-bumping for stateless/deep-stateful SHRINCS spends and lets counterparties pin shared clusters at 99.5 kvB, blocking SHRINCS CPFP rescue."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, MAX_PACKAGE_WEIGHT = 404,000 (src/policy/packages.h:24-30, enforced in IsWellFormedPackage at packages.cpp:90) and DEFAULT_CLUSTER_SIZE_LIMIT_KVB = 101 (src/policy/policy.h:74, mempool_limits.h:22) provide only 4,000 WU (1,000 vB) of CPFP headroom above MAX_STANDARD_TX_WEIGHT (400,000 WU), which is smaller than a minimal 1-input stateless SHRINCS CPFP child (6,246 WU for 0x01; 6,442 WU for 0x07 hybrid), breaking 1p1c CPFP and enabling cluster pinning."
targets:
  - "COD-net-node-p2mr-policy"
  - "IMP-net-node"
assumptions:
  - "A user attempts 1p1c package relay or CPFP fee-bumping with a stateless or deep-stateful P2MR 0xc2 SHRINCS child transaction against a large parent or 99.5 kvB shared cluster."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/policy/packages.h L24-30, src/policy/packages.cpp L88-93, src/policy/policy.h L38, L74, and src/kernel/mempool_limits.h L22 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for MAX_PACKAGE_WEIGHT, DEFAULT_CLUSTER_SIZE_LIMIT_KVB, cluster_size_vbytes, IsWellFormedPackage, 1p1c, and pinning; zero prior matches for this CPFP headroom defect."
pins: []
links:
  - type: "about"
    target: "COD-net-node-p2mr-policy"
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/policy/packages.h` (lines 24–30) and `src/policy/policy.h` (lines 38, 74), `MAX_PACKAGE_WEIGHT` is `404,000` WU and `DEFAULT_CLUSTER_SIZE_LIMIT_KVB` is `101` kvB (`404,000` WU), providing `4,000` WU (`1,000` vB) of CPFP headroom above `MAX_STANDARD_TX_WEIGHT` (`400,000` WU). `IsWellFormedPackage` (`src/policy/packages.cpp`, line 90) rejects any package whose total weight exceeds `MAX_PACKAGE_WEIGHT`.

## The issue

A minimal 1-input, 1-output CPFP child spending a stateless SHRINCS (`0x01`) output weighs ~6,246 WU (1,562 vB: ~376 WU base + 5,870 WU witness), a hybrid stateless (`0x07`) child weighs ~6,442 WU (1,611 vB), and a stateful SHRINCS child at depth >= 210 exceeds 4,368 WU (1,092 vB). Consequently, `IsWellFormedPackage` rejects legitimate 1p1c CPFP packages whenever the parent exceeds 397,754 WU (or 391,720 WU for a 2-input child), and cluster mempool rejects stateless SHRINCS CPFP children whenever a shared cluster exceeds 99.438 kvB.

## Does it matter

Yes. Stateless and deep-stateful SHRINCS users lose 1p1c package relay and CPFP fee-bumping, and a counterparty in a batched or shared transaction can pin a cluster at 99.5 kvB to block SHRINCS CPFP rescue.

## What would fix it

Increase CPFP headroom in `MAX_PACKAGE_WEIGHT` and `DEFAULT_CLUSTER_SIZE_LIMIT_KVB` (e.g., to >= 408,000–416,000 WU / 102–104 kvB) to accommodate single- and dual-input stateless SHRINCS CPFP children.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `COD-net-node-p2mr-policy`, `IMP-net-node`):
  - `src/policy/packages.h:24-30`, `src/policy/packages.cpp:88-93`: `MAX_PACKAGE_WEIGHT = 404'000`.
  - `src/policy/policy.h:38, 74`, `src/kernel/mempool_limits.h:22`: `MAX_STANDARD_TX_WEIGHT = 400'000`, `DEFAULT_CLUSTER_SIZE_LIMIT_KVB = 101`.

