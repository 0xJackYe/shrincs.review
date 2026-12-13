import { readFileSync } from "node:fs";
import { join } from "node:path";
import { parse as parseYaml } from "yaml";

// Loosely typed policy accessors. Each file carries a `version` (REQ-312, REQ-5101).
export interface Policy {
  quorum: QuorumPolicy;
  severity: Record<string, unknown> & { version: string; levels: string[]; definitions: Record<string, string> };
  points: Record<string, unknown> & { version: string };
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

const FILES: Record<keyof Policy, string> = {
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
  return out as unknown as Policy;
}
