# Cross-Finding Lenses, Question Templates & Ranking Rubric

Reference companion for [SKILL.md](../SKILL.md). Load only when synthesizing or scoring candidate
questions from a `finding_web` result.

## The Six Cross-Finding Lenses

| # | Lens | Signal in `finding_web` | High-Value Question Pattern |
| - | ---- | ----------------------- | --------------------------- |
| 1 | **Compositional Interaction** | Two+ findings in the same `clusters.components` or `clusters.by_pin_path` file | "When `<condition from FND-A>` occurs alongside `<code path / transition from FND-B>` in `<file/function>`, does `<invariant>` still hold, or can `<undesired state>` persist?" |
| 2 | **Broken-Invariant Intersection** | `inspiration_signals.boundary_invariants` with `pin_overlap: true` or shared anchor with a `medium+` finding | "The verified invariant on `<component>` assumed `<condition from boundary_tested>`. Given `<confirmed discrepancy behavior>` on the same code path, does `<invariant>` still hold when `<boundary>` is crossed?" |
| 3 | **Sibling-Component Transfer** | `inspiration_signals.unprobed_neighbors` connected to a multi-finding anchor in `clusters.by_anchor` | "In `<neighbor file/spec section>`, does `<analogous parser/signer/verifier check>` enforce `<rule that failed in sibling cluster>`, or does it exhibit the same `<boundary/canonicality/state>` discrepancy under `<input>`?" |
| 4 | **Cross-Stratum Drift** | `inspiration_signals.cross_stratum_bridges` spanning `core-protocol` / `core-consensus` / `core-node` / `auxiliary-apps` | "When `<spec or consensus rule>` behaves as `<confirmed behavior>` under `<edge case>`, does `<node mempool / reference wallet / BDK / Miniscript path>` handle the same input identically, or can consensus and relay/wallet state diverge?" |
| 5 | **Clustered Brittle Assumption** | Shared `assumptions` or `inspiration_signals.shared_themes` across 2+ findings | "Multiple edge cases on `<component>` depend on `<shared assumption>`. After `<crash / backup restore / reorg / RBF retry / concurrent call>`, which code path enforces `<assumption>`, and what happens if it is violated?" |
| 6 | **Hub Generalization** | Narrow `low`/`medium` finding on a hot `by_anchor` or `by_pin_path` hub | "Does `<narrow discrepancy in function X>` also occur across `<alternative key type / witness version / stateless fallback / batch path>` in `<module>`, and what bound or check prevents it?" |

## Ranking Rubric (Score 1–5 per axis; sort by total)

1. **Expected Impact (1–5):**
   - **5:** Core consensus divergence, signature soundness/one-time-key safety, or silent fund loss.
   - **4:** Core node resource exhaustion, mempool/consensus policy split, or reference wallet state corruption.
   - **3:** Spec-vs-implementation mismatch in deployed wallets/descriptors (`bdk-dev`, `rust-miniscript-dev`) or formal proof premise gap.
   - **2:** Edge-case ambiguity, test-vector gap, or auxiliary library bug.
   - **1:** Cosmetic or low-consequence documentation drift.
2. **Evidence Grounding (1–5):**
   - **5:** Explicitly links 2+ confirmed findings (or confirmed finding + `GRV-*` invariant) on the same pinned file/symbol or direct graph edge, verified via Tier-2 deep read.
   - **3–4:** Grounded in a concrete cluster/neighbor edge with clear file/section reference.
   - **1–2:** Speculative analogy without concrete code/spec path overlap (avoid submitting).
3. **Novelty (1–5):**
   - **5:** `duplicate_check` returns no close match; probes an untested boundary or compositional path.
   - **3–4:** Distinct boundary/condition from prior checks on the same anchor.
   - **1–2:** Rewording of an existing open task, follow-up, or settled null result (**drop**).

## Anti-Patterns to Reject Before Submitting

- **Single-finding rehash:** Asking whether an already-accepted finding is still broken without a
  new boundary, caller, composition, or sibling target.
- **Unbounded open-ended asks:** "Are there other bugs in FXMSS?" — always narrow to a specific
  code path, transition, invariant, and settling test/calculation/proof.
- **Leaked project IDs:** Putting `FND-000123`, `GRV-000456`, `SPC-state`, or `PIN-R3-net-node`
  inside `title` or `question` (the Task API rejects project IDs in sourced questions; keep them in
  `targets` and in your internal brief's `inspired_by` field).
- **Guardrail-tripwire wording:** Using "exploit", "weaponize", "attacker", "vulnerability",
  "steal funds", or "DoS attack" instead of "specification discrepancy", "arbitrary-input caller",
  "invariant violation", "unauthorized spend", or "resource-bound exceedance".
- **Context bloat:** Dumping 30+ full `finding.md` bodies into context instead of using `finding_web`
  compact cards and selective Tier-2 reads.

## Worked Example (Conformant Format)

- **Lens:** Broken-Invariant Intersection + Cross-Stratum Drift
- **Inspired by (internal brief only):** `FND-000123` (counter advance before fsync in signer) + `GRV-000456` (rollback check assuming atomic metadata write)
- **Targets:** `["COD-net-node-wallet-shrincs", "SPC-state"]`
- **Title:** `Stateful leaf counter persistence when wallet signing aborts before database flush`
- **Question:** `In the Bitcoin Core reference wallet SHRINCS signing path, if a process crash occurs between constructing a stateful signature and flushing the updated leaf counter to wallet storage, does the reload path detect the potentially emitted leaf index or fall back to stateless signing as required by the state management section of SHRINCS.md? Name the exact storage write order and recovery check.`
- **Why:** `If counter persistence is not strictly ordered before signature release across crash recovery, a restarted wallet could reuse a one-time stateful leaf index.`
