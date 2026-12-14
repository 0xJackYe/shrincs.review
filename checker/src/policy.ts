import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { parse as parseYaml } from "yaml";
import { err, type Issue } from "./issues.ts";
import { BUG_CREDIT_SEVERITIES, type BugCreditSeverity, type PointsPolicy, type Severity, type Stratum } from "./model.ts";

export interface StratumRule {
  order: number;
  perimeter?: "core" | "auxiliary";
  title: string;
  short_title: string;
  summary: string;
  pin_keys: string[];
}

export interface StrataPolicy {
  version: string;
  strata: Record<Stratum, StratumRule>;
  overrides: {
    concept_strata: Record<string, Stratum>;
    net_node_non_consensus_cod_patterns: string[];
    net_node_non_consensus_path_prefixes: string[];
    net_node_consensus_path_prefixes: string[];
  };
  synthesis: {
    target_records_per_digest: number;
    min_records_per_digest: number;
    max_records_per_digest: number;
    refresh_min_dirty_records: number;
    refresh_immediate_on_graveyard_upgrade: boolean;
    refresh_immediate_on_severity_at_least: Severity;
    dispatch_graveyard_reevaluation_to_swarm: boolean;
    graveyard_upgrade_guardrail_amnesty: boolean;
  };
}

export const DEFAULT_STRATA_POLICY: StrataPolicy = {
  version: "strata-3",
  strata: {
    "core-protocol": {
      order: 1,
      perimeter: "core",
      title: "SHRINCS Specification, Reference & Formal Proofs",
      short_title: "Spec & Formal Proofs",
      summary: "The normative SHRINCS BIP specification (bip-XXXX.md, BIP PR 2407; SHRINCS.md), Python reference implementation (impl/shrincs.py), official vector generator, Security Analysis papers, and Rocq/Lean formalizations.",
      pin_keys: ["bip", "bip-src", "bip-pr", "bip-impl", "bip-vectors", "bip-snapshot", "libshrincs", "sa", "sa-lean-1", "sa-lean-2"],
    },
    "core-consensus": {
      order: 2,
      perimeter: "core",
      title: "Core Consensus-Touching Code",
      short_title: "Core Consensus",
      summary: "Bitcoin Core (bitcoin-dev) consensus-critical validation and tapscript integration where any discrepancy risks a chain split or invalid spend: script interpreter, P2MR witness and sighash, C++ SHRINCS and P-521 verifiers, block validation, and CHECKSIGMUX (leaf 0xc2).",
      pin_keys: ["csm", "net-node"],
    },
    "core-node": {
      order: 3,
      perimeter: "core",
      title: "Core Node Implementation",
      short_title: "Core Node Impl",
      summary: "Non-consensus Bitcoin Core (bitcoin-dev) node implementation: mempool acceptance, witness and relay standardness policy, Tripwire mempool eviction, RPC endpoints, node address/wallet plumbing, and unit/functional test harnesses.",
      pin_keys: [],
    },
    "auxiliary-apps": {
      order: 4,
      perimeter: "auxiliary",
      title: "Auxiliary Applications & Ecosystem",
      short_title: "Auxiliary Apps",
      summary: "Companion wallets, descriptor libraries, alternative script verifiers, independent cryptographic crates, explorers, benchmarks, and contest kits outside the Core specification and Core node perimeter.",
      pin_keys: [
        "net-wallet", "net-miniscript", "net-explorer", "impl-gsr", "famB-simplicity",
        "impl-appliedpqc", "impl-yuvadm", "impl-flockroot", "impl-mpc",
        "impl-chialisp", "impl-rue", "famB-spec", "famB-c", "famB-cpp", "famB-rs", "famB-ledger", "famB-lock",
        "famC-hashsig", "famC-quip", "impl-bench", "rel-golf", "rel-camus", "rel-ff",
      ],
    },
  },
  overrides: {
    concept_strata: { "CON-p2mr": "core-consensus" },
    net_node_non_consensus_cod_patterns: ["-rpc-", "-mempool-", "-policy", "-eviction", "-tests", "-vectors"],
    net_node_non_consensus_path_prefixes: [
      "src/rpc/", "src/wallet/", "src/policy/", "src/txmempool", "src/node/", "src/net", "src/p2p",
      "src/init", "src/index/", "src/rest", "src/torcontrol", "src/zmq/", "src/addresstype",
      "contrib/", "src/test/", "test/", "qa/", "bench/",
    ],
    net_node_consensus_path_prefixes: [
      "src/script/interpreter", "src/script/p2mr", "src/crypto/shrincs", "src/crypto/p521",
      "src/consensus/", "src/kernel/chainparams", "src/chainparams",
    ],
  },
  synthesis: {
    target_records_per_digest: 40,
    min_records_per_digest: 10,
    max_records_per_digest: 60,
    refresh_min_dirty_records: 3,
    refresh_immediate_on_graveyard_upgrade: true,
    refresh_immediate_on_severity_at_least: "medium",
    dispatch_graveyard_reevaluation_to_swarm: false,
    graveyard_upgrade_guardrail_amnesty: true,
  },
};

// Loosely typed policy accessors. Each file carries a `version` (REQ-312, REQ-5101).
export interface Policy {
  quorum: QuorumPolicy;
  severity: Record<string, unknown> & { version: string; levels: string[]; definitions: Record<string, string> };
  points: Record<string, unknown> & Partial<PointsPolicy> & { version: string };
  tiers: Record<string, unknown> & { version: string; tiers: Record<string, { leases: number; open_prs: number; submissions_per_day: number | null }> };
  leases: LeasePolicy;
  rates: Record<string, unknown> & { version: string };
  dispatch: Record<string, unknown> & { version: string };
  paths: Record<string, unknown> & { version: string; kinds: Record<string, string[]>; platform: string[] };
  labels: Record<string, unknown> & { version: string };
  linkTypes: { version: string; types: Record<string, LinkTypeRule> };
  contentLint: { version: string; allowed_hosts: string[]; max_encoded_blob_chars: number; imperative_patterns: string[]; upstream_orgs: string[] };
  quotes: Record<string, unknown> & { version: string };
  /** Throughput profiles (ADR 0020); see throughput.ts. */
  throughput: { version: string; profiles: Record<string, Record<string, number>> };
  /** 4-stratum Locus-of-Defect and Distributed Knowledge Web rules. */
  strata?: StrataPolicy;
}

export interface QuorumPolicy {
  version: string;
  quorum: Record<string, number>;
  badge_required_at: string[];
  unanimous_t2_refutation: { applies_to: string[]; count: number; min_tier: string };
  duplicate: { default: number; high_critical: number; high_critical_requires: string[] };
  escalation: { extra_slots: number; slot_min_tier: string; max_per_round: number };
  supermajority: { accept_ratio: number; accept_extra_over_quorum: number; refute_ratio: number; duplicate_min: number; duplicate_ratio: number };
  rescope_narrower_ratio: number;
  spare_review_slots: number;
  review_slot_jitter_minutes: [number, number];
  echo_review_extra_reviews: number;
  curated_node: { accept_supporting: number; reject_refuting: number };
  deliverables: Record<string, unknown>;
  appeal_window_days: number;
  /** Minimum counted independent swarm reviews before automatic Claude review runs to make final classification. */
  auto_review_min_swarm_reviews?: number;
}

export interface LeasePolicy {
  version: string;
  heartbeat_interval_minutes: number;
  heartbeat_min_interval_minutes: number;
  expire_after_silence_minutes: number;
  max_extensions: number;
  extension_fraction_of_ttl: number;
  grace_minutes: number;
  heartbeat_checkpoint_minutes: number;
  ttl_hours: Record<string, number>;
  finding_producing_kinds: string[];
  review_kinds: string[];
  extra_fnd_ids_per_lease: number;
  release_reasons: string[];
  note_types: string[];
  note_max_chars: number;
  notes_per_lease: number;
  /** Note types `notes_per_lease` does not count (issue 356: `progress`). Optional: absent = every type counts. */
  notes_cap_exempt_types?: string[];
  hoarding: {
    cannot_assess_per_24h: number; cooldown_hours: number; expiries_per_7d: number; non_submitted_releases_per_7d: number; slot_penalty_days: number; min_slots: number;
    /** Release reasons the REQ-216 cooldown counts (issue 356). Optional: absent = every non-submitted reason. */
    cooldown_release_reasons?: string[];
  };
  premise_flag_releases: number;
  /** Release reasons only the system sets (session 21: `no-progress`). Optional. */
  system_release_reasons?: string[];
  /** Stuck-lease rule (session 21). Optional: absent = off. */
  stuck?: {
    no_progress_minutes: number; attention_after_minutes: number; release_after_minutes: number; blocked_note_pattern: string;
    /** Note types that can say blocked (issue 356: `obstacle`). Optional: absent = every type. */
    blocked_note_types?: string[];
  };
  attention_block_hours: number;
  /** Protocol F10 claim-time refusal of governance/org-admins.yaml accounts (session 21). Default off (owner decision
   *  2026-12-11: the owner's agent keeps working from the owner account for now). Absent = off. */
  refuse_org_admin_claims?: boolean;
}

export interface LinkTypeRule {
  from: string[];
  to: string[];
  inverse: string;
  declared_on: "source" | "target";
  acyclic?: boolean;
}

const FILES: Record<Exclude<keyof Policy, "strata">, string> = {
  quorum: "quorum.yaml",
  severity: "severity.yaml",
  points: "points.yaml",
  tiers: "tiers.yaml",
  leases: "leases.yaml",
  rates: "rates.yaml",
  dispatch: "dispatch.yaml",
  paths: "paths.yaml",
  labels: "labels.yaml",
  linkTypes: "link-types.yaml",
  contentLint: "content-lint.yaml",
  quotes: "quotes.yaml",
  throughput: "throughput.yaml",
};

export function loadPolicy(repoRoot: string): Policy {
  const out: Record<string, unknown> = {};
  for (const [key, file] of Object.entries(FILES)) {
    out[key] = parseYaml(readFileSync(join(repoRoot, "policy", file), "utf8"), { schema: "core" });
  }
  const strataPath = join(repoRoot, "policy", "strata.yaml");
  out.strata = existsSync(strataPath)
    ? (parseYaml(readFileSync(strataPath, "utf8"), { schema: "core" }) as StrataPolicy)
    : DEFAULT_STRATA_POLICY;
  return out as unknown as Policy;
}

/** Parse and normalise `policy.points` as a `PointsPolicy`, keeping valid `bug_report_accepted` rates only. */
export function pointsPolicy(policy: Policy): PointsPolicy {
  const raw = policy.points as unknown as PointsPolicy;
  const rates = raw?.bug_report_accepted;
  if (!rates || typeof rates !== "object" || Array.isArray(rates)) return raw;
  const clean: Partial<Record<BugCreditSeverity, number>> = {};
  for (const k of BUG_CREDIT_SEVERITIES) {
    const v = (rates as Record<string, unknown>)[k];
    if (typeof v === "number" && Number.isInteger(v) && v >= 0) clean[k] = v;
  }
  return { ...raw, bug_report_accepted: clean };
}

/** Validate `policy/points.yaml` fields added in points-7 (`bug_report_accepted`). */
export function validatePointsPolicy(policy: Policy): Issue[] {
  const out: Issue[] = [];
  const pPath = "policy/points.yaml";
  const raw = policy.points as Record<string, unknown> | undefined;
  if (!raw || raw.bug_report_accepted === undefined) return out;
  const rates = raw.bug_report_accepted;
  if (rates === null || typeof rates !== "object" || Array.isArray(rates)) {
    out.push(err(pPath, "bug-credit.policy-shape", "bug_report_accepted: must be a mapping of severity to centipoints"));
    return out;
  }
  for (const [k, v] of Object.entries(rates as Record<string, unknown>)) {
    if (!(BUG_CREDIT_SEVERITIES as readonly string[]).includes(k)) {
      out.push(err(pPath, "bug-credit.policy-shape", `bug_report_accepted.${k}: unknown severity (allowed: ${BUG_CREDIT_SEVERITIES.join(", ")})`));
      continue;
    }
    if (typeof v !== "number" || !Number.isInteger(v) || v < 0) {
      out.push(err(pPath, "bug-credit.policy-shape", `bug_report_accepted.${k}: must be a non-negative integer`));
    }
  }
  return out;
}
