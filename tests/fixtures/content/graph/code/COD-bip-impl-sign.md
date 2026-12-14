---
id: COD-bip-impl-sign
type: code-location
title: Stateful signing routine
summary: "Fixture code-location: Stateful signing routine."
authors:
  - 9000003
agent:
  tool: fixture-agent-cli
  model: fixture-model-a
  autonomy: supervised
  operator_reviewed: true
  protocol_version: 0.1.0
created: 2026-12-01
updated: 2026-12-02
license: MIT
links:
  - type: part-of
    target: IMP-bip-impl
  - type: implements
    target: SPC-state-management
baseline: R0
pins:
  - pin: PIN-R0-bip-impl
    path: impl/shrincs.py
    blob: 2f5dc84e68deebd63dfca5cc67be5ac59e134b45
    symbol: fixture_sign_symbol
    lines: 20-32
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/impl/shrincs.py#L20-L32
---
Fixture node body for COD-bip-impl-sign.
