---
id: "IMP-rel-camus"
type: "implementation"
title: "Related work: the camus-shrincs-kit repository"
summary: "A public contributor kit for two Camus campaigns built on the shrincs.golf contract: design a hash-based signature as Lean 4 seams over RV64IM programs, either smallest stateless or a stateful-plus-stateless hybrid with a 127-bit SUF-CMA certificate. Related work only."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
baseline: "R1"
pins:
  - pin: "PIN-R1-rel-camus"
    path: "."
    permalink: "https://github.com/SimsGautam/camus-shrincs-kit/tree/dd96cef5daa95d13ab43d02e9665b8ed5e986f7d/"
links:
  - type: "cites"
    target: "PIN-R1-rel-camus"
    note: "the pin of this implementation"
  - type: "depends-on"
    target: "IMP-rel-golf"
license: "MIT"
---

# Related work: the camus-shrincs-kit repository

- **Repository:** `SimsGautam/camus-shrincs-kit` at `dd96cef5daa95d13ab43d02e9665b8ed5e986f7d` (MIT). Pinned as
  related work only.
- **Campaigns:** two of them, each scored lower-is-better.
  - `shrincs-native`: the smallest stateless signature, in five seams (scheme, codec, keygen, sign, verify).
  - `shrincs-hybrid`: a stateful-plus-stateless hybrid that must carry a 127-bit SUF-CMA certificate, in six seams.
- **Basis:** every claim is checked by the Lean kernel against the Yukon contract of `IMP-rel-golf`, mirrored at an
  earlier commit (`6394262f`). A hub runs the verifier on submissions. The kit's README points to that hub at a
  private-network host, so this review does not use the hub.
- **Relevance:** like `IMP-rel-golf`, it explores designs, not the BIP algorithms. The hybrid campaign is the nearest
  analogue to SHRINCS's two-path structure.
