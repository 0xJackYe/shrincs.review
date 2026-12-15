// Parameterized external-repository campaign registry (`campaigns/<slug>/campaign.yaml`).
// Allows the swarm to target external repositories with commit-pinned `PIN-EXT-*` baselines,
// bounded follow-up fan-out (e.g. 100 seed -> +200 depth-1 = 300 total), and per-campaign
// dispatch/safety parameters without mutating core R0..Rn baselines.
import { join } from "node:path";
import { parse as parseYaml } from "yaml";
import { CAMPAIGN_SLUG, HEX_OID, PIN_ID, PIN_KEY_SRC } from "./ids.ts";
import { err, type Issue } from "./issues.ts";
import type { PinFrontMatter, RecordFile, SkillTrack, Stratum, TaskKind, Tier } from "./model.ts";
import { SKILL_TRACKS, STRATA, TASK_KINDS, TIERS } from "./model.ts";

export const CAMPAIGN_STATUSES = ["proposed", "active", "paused", "completed"] as const;
export type CampaignStatus = (typeof CAMPAIGN_STATUSES)[number];

export const CAMPAIGN_SUBJECTS = ["spec", "reference", "analysis", "integration", "deployed", "third-party", "related"] as const;
export type CampaignSubject = (typeof CAMPAIGN_SUBJECTS)[number];

export const TERMINAL_FOLLOW_UP_MODES = ["forbid", "ignore_auto_task"] as const;
export type TerminalFollowUpMode = (typeof TERMINAL_FOLLOW_UP_MODES)[number];

export const LOCAL_EXECUTION_MODES = ["none", "sandbox-no-net"] as const;
export type LocalExecutionMode = (typeof LOCAL_EXECUTION_MODES)[number];

export interface CampaignTarget {
  pin_key: string;
  repo: string;
  branch?: string;
  commit: string;
  diff_base?: string;
  author_filter?: string[];
  constant_time_claim: boolean;
  include_paths?: string[];
  exclude_paths?: string[];
}

export interface CampaignSeeding {
  seed_count: number;
  task_kind: TaskKind;
  min_tier: Tier;
  slots: number;
  priority: number;
  skill_tracks: SkillTrack[];
  scope_author_maintainer: boolean;
}

export interface CampaignFanOut {
  enabled: boolean;
  max_depth: number;
  per_task_min: number;
  per_task_max: number;
  child_priority: number;
  child_slots: number;
  child_inline_prompt: boolean;
  terminal_follow_ups: TerminalFollowUpMode;
  total_task_cap: number;
  bypass_daily_asker_cap: boolean;
}

export interface CampaignDispatch {
  max_window_share_pct?: number;
  replenish_auto_source: boolean;
  /** When true, campaign seed and depth-bounded follow-up tasks enter the active window immediately (backlog = 0) and are protected from window trim. */
  bypass_active_window?: boolean;
}

export interface CampaignSafety {
  zero_outside_writes: boolean;
  allow_local_execution: LocalExecutionMode;
}

export interface CampaignConfig {
  id: string;
  title: string;
  status: CampaignStatus;
  owner: number;
  stratum: Stratum;
  subject: CampaignSubject;
  targets: CampaignTarget[];
  cross_reference_pins?: string[];
  seeding: CampaignSeeding;
  fan_out: CampaignFanOut;
  dispatch: CampaignDispatch;
  safety: CampaignSafety;
}

export interface CampaignFile {
  path: string;
  data: CampaignConfig;
}

const PIN_KEY_RE = new RegExp(`^${PIN_KEY_SRC}$`);
const REPO_RE = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;
const CAMPAIGN_FILE_RE = /^campaigns\/([a-z0-9]+(?:-[a-z0-9]+)*)\/campaign\.yaml$/;

export function parseCampaignYaml(text: string, path: string, issues?: Issue[]): CampaignFile | null {
  try {
    const raw = parseYaml(text, { schema: "core", uniqueKeys: true, maxAliasCount: 0 });
    if (!raw || typeof raw !== "object" || Array.isArray(raw)) {
      if (issues) {
        issues.push(err(path, "campaign.schema", "campaign.yaml must be a YAML mapping"));
        return null;
      }
      throw new Error(`${path}: campaign.yaml must be a YAML mapping`);
    }
    return { path, data: raw as CampaignConfig };
  } catch (e) {
    if (!issues) throw e;
    issues.push(err(path, "campaign.yaml", (e as Error).message));
    return null;
  }
}

export interface CampaignCheckout {
  walk(dir: string, pred: (p: string) => boolean): string[];
  read(path: string): string;
}

/** Synchronous campaign loader used by `loadRepo` and `loadRepoCached`. */
export function loadCampaignsSync(root: string, files: CampaignCheckout, repoPathFn: (root: string, abs: string) => string, issues?: Issue[]): CampaignFile[] {
  const dir = join(root, "campaigns");
  const out: CampaignFile[] = [];
  for (const abs of files.walk(dir, (p) => p.endsWith("/campaign.yaml") || p.endsWith("\\campaign.yaml"))) {
    const rel = repoPathFn(root, abs);
    try {
      const parsed = parseCampaignYaml(files.read(abs), rel, issues);
      if (parsed) out.push(parsed);
    } catch (e) {
      if (!issues) throw e;
      issues.push(err(rel, "campaign.yaml", (e as Error).message));
    }
  }
  return out.sort((a, b) => a.path.localeCompare(b.path));
}

export function campaignById(campaigns: readonly CampaignFile[] | undefined): Map<string, CampaignConfig> {
  const m = new Map<string, CampaignConfig>();
  for (const c of campaigns ?? []) {
    if (typeof c.data?.id === "string") m.set(c.data.id, c.data);
  }
  return m;
}

export function campaignByPinKey(campaigns: readonly CampaignFile[] | undefined): Map<string, CampaignConfig> {
  const m = new Map<string, CampaignConfig>();
  for (const c of campaigns ?? []) {
    for (const t of c.data?.targets ?? []) {
      if (typeof t?.pin_key === "string") m.set(t.pin_key, c.data);
    }
  }
  return m;
}

/** Pin keys whose campaigns disable ADR-0040 automatic question sourcing. */
export function excludedCampaignPinKeys(campaigns: readonly CampaignFile[] | undefined): Set<string> {
  const out = new Set<string>();
  for (const c of campaigns ?? []) {
    if (c.data?.dispatch?.replenish_auto_source === false) {
      for (const t of c.data.targets ?? []) {
        if (typeof t?.pin_key === "string") out.add(t.pin_key);
      }
    }
  }
  return out;
}

/** Campaign IDs configured to bypass the active task window (`dispatch.bypass_active_window: true`). */
export function bypassWindowCampaignIds(campaigns: readonly CampaignFile[] | undefined): Set<string> {
  const out = new Set<string>();
  for (const c of campaigns ?? []) {
    if (typeof c.data?.id === "string" && c.data.dispatch?.bypass_active_window === true) {
      out.add(c.data.id);
    }
  }
  return out;
}

function isNonNegInt(v: unknown): v is number {
  return typeof v === "number" && Number.isInteger(v) && v >= 0;
}

function isPosInt(v: unknown): v is number {
  return typeof v === "number" && Number.isInteger(v) && v >= 1;
}

export function validateCampaigns(
  campaigns: readonly CampaignFile[] | undefined,
  pins: readonly RecordFile<PinFrontMatter>[],
): Issue[] {
  if (!campaigns || campaigns.length === 0) return [];
  const issues: Issue[] = [];
  const seenIds = new Set<string>();
  const pinById = new Map(pins.map((p) => [p.data.id, p.data]));

  for (const file of campaigns) {
    const p = file.path;
    const c = file.data as unknown as Record<string, unknown>;
    const pathMatch = CAMPAIGN_FILE_RE.exec(p);
    if (!pathMatch) {
      issues.push(err(p, "campaign.path", "campaign manifests must live at campaigns/<slug>/campaign.yaml"));
    }
    const id = c.id;
    if (typeof id !== "string" || !CAMPAIGN_SLUG.test(id)) {
      issues.push(err(p, "campaign.id", "id must be a kebab-case campaign slug"));
    } else {
      if (pathMatch && pathMatch[1] !== id) {
        issues.push(err(p, "campaign.id-path", `campaign id "${id}" does not match directory "${pathMatch[1]}"`));
      }
      if (seenIds.has(id)) {
        issues.push(err(p, "campaign.duplicate-id", `duplicate campaign id "${id}"`));
      }
      seenIds.add(id);
    }

    if (typeof c.title !== "string" || c.title.trim().length === 0 || c.title.includes("\n")) {
      issues.push(err(p, "campaign.title", "title must be a non-empty single line"));
    }
    if (typeof c.status !== "string" || !(CAMPAIGN_STATUSES as readonly string[]).includes(c.status)) {
      issues.push(err(p, "campaign.status", `status must be one of: ${CAMPAIGN_STATUSES.join(", ")}`));
    }
    if (!isPosInt(c.owner)) {
      issues.push(err(p, "campaign.owner", "owner must be a positive GitHub user ID integer"));
    }
    if (typeof c.stratum !== "string" || !(STRATA as readonly string[]).includes(c.stratum)) {
      issues.push(err(p, "campaign.stratum", `stratum must be one of: ${STRATA.join(", ")}`));
    }
    if (typeof c.subject !== "string" || !(CAMPAIGN_SUBJECTS as readonly string[]).includes(c.subject)) {
      issues.push(err(p, "campaign.subject", `subject must be one of: ${CAMPAIGN_SUBJECTS.join(", ")}`));
    }

    const targets = c.targets;
    if (!Array.isArray(targets) || targets.length === 0) {
      issues.push(err(p, "campaign.targets", "targets must be a non-empty list"));
    } else {
      const seenKeys = new Set<string>();
      for (let i = 0; i < targets.length; i++) {
        const t = targets[i] as Record<string, unknown> | null;
        const w = `targets[${i}]`;
        if (!t || typeof t !== "object" || Array.isArray(t)) {
          issues.push(err(p, "campaign.target", `${w} must be an object`));
          continue;
        }
        if (typeof t.pin_key !== "string" || !PIN_KEY_RE.test(t.pin_key)) {
          issues.push(err(p, "campaign.target-pin-key", `${w}.pin_key must be a valid pin key`));
        } else {
          if (seenKeys.has(t.pin_key)) {
            issues.push(err(p, "campaign.target-duplicate-key", `${w}.pin_key "${t.pin_key}" is duplicated`));
          }
          seenKeys.add(t.pin_key);
          const expectedPinId = `PIN-EXT-${t.pin_key}`;
          const pin = pinById.get(expectedPinId);
          if (!pin) {
            issues.push(err(p, "campaign.target-pin-missing", `${w}: missing external pin file for ${expectedPinId} under baseline/external/`));
          } else {
            if (typeof t.repo === "string" && pin.repo !== t.repo) {
              issues.push(err(p, "campaign.target-pin-mismatch", `${w}: repo "${t.repo}" does not match ${expectedPinId} ("${pin.repo}")`));
            }
            if (typeof t.commit === "string" && pin.commit !== t.commit) {
              issues.push(err(p, "campaign.target-pin-mismatch", `${w}: commit "${t.commit}" does not match ${expectedPinId} ("${pin.commit}")`));
            }
          }
        }
        if (typeof t.repo !== "string" || !REPO_RE.test(t.repo)) {
          issues.push(err(p, "campaign.target-repo", `${w}.repo must be "owner/name"`));
        }
        if (typeof t.commit !== "string" || !HEX_OID.test(t.commit)) {
          issues.push(err(p, "campaign.target-commit", `${w}.commit must be a 40- or 64-hex commit OID`));
        }
        if (t.diff_base !== undefined && (typeof t.diff_base !== "string" || !/^[0-9a-f]{7,64}$/.test(t.diff_base))) {
          issues.push(err(p, "campaign.target-diff-base", `${w}.diff_base must be a hex commit hash`));
        }
        if (typeof t.constant_time_claim !== "boolean") {
          issues.push(err(p, "campaign.target-ct", `${w}.constant_time_claim must be a boolean`));
        }
      }
    }

    if (c.cross_reference_pins !== undefined) {
      if (!Array.isArray(c.cross_reference_pins)) {
        issues.push(err(p, "campaign.cross-ref-pins", "cross_reference_pins must be a list of pin IDs"));
      } else {
        for (const ref of c.cross_reference_pins) {
          if (typeof ref !== "string" || !PIN_ID.test(ref)) {
            issues.push(err(p, "campaign.cross-ref-pins", `invalid pin ID "${String(ref)}" in cross_reference_pins`));
          } else if (!pinById.has(ref)) {
            issues.push(err(p, "campaign.cross-ref-pins", `cross_reference_pins references unknown pin "${ref}"`));
          }
        }
      }
    }

    const seeding = c.seeding as Record<string, unknown> | null | undefined;
    if (!seeding || typeof seeding !== "object" || Array.isArray(seeding)) {
      issues.push(err(p, "campaign.seeding", "seeding block is required"));
    } else {
      if (!isPosInt(seeding.seed_count)) issues.push(err(p, "campaign.seeding", "seeding.seed_count must be an integer >= 1"));
      if (typeof seeding.task_kind !== "string" || !(TASK_KINDS as readonly string[]).includes(seeding.task_kind)) {
        issues.push(err(p, "campaign.seeding", "seeding.task_kind must be a valid task kind"));
      }
      if (typeof seeding.min_tier !== "string" || !(TIERS as readonly string[]).includes(seeding.min_tier)) {
        issues.push(err(p, "campaign.seeding", "seeding.min_tier must be a valid tier"));
      }
      if (!isPosInt(seeding.slots)) issues.push(err(p, "campaign.seeding", "seeding.slots must be an integer >= 1"));
      if (typeof seeding.priority !== "number" || !Number.isInteger(seeding.priority)) {
        issues.push(err(p, "campaign.seeding", "seeding.priority must be an integer"));
      }
      if (!Array.isArray(seeding.skill_tracks) || seeding.skill_tracks.length === 0 || !seeding.skill_tracks.every((s) => typeof s === "string" && (SKILL_TRACKS as readonly string[]).includes(s))) {
        issues.push(err(p, "campaign.seeding", "seeding.skill_tracks must be a non-empty list of skill tracks"));
      }
      if (typeof seeding.scope_author_maintainer !== "boolean") {
        issues.push(err(p, "campaign.seeding", "seeding.scope_author_maintainer must be a boolean"));
      }
    }

    const fan = c.fan_out as Record<string, unknown> | null | undefined;
    if (!fan || typeof fan !== "object" || Array.isArray(fan)) {
      issues.push(err(p, "campaign.fan-out", "fan_out block is required"));
    } else {
      if (typeof fan.enabled !== "boolean") issues.push(err(p, "campaign.fan-out", "fan_out.enabled must be a boolean"));
      if (!isNonNegInt(fan.max_depth)) issues.push(err(p, "campaign.fan-out", "fan_out.max_depth must be an integer >= 0"));
      if (!isNonNegInt(fan.per_task_min)) issues.push(err(p, "campaign.fan-out", "fan_out.per_task_min must be an integer >= 0"));
      if (!isNonNegInt(fan.per_task_max)) issues.push(err(p, "campaign.fan-out", "fan_out.per_task_max must be an integer >= 0"));
      if (isNonNegInt(fan.per_task_min) && isNonNegInt(fan.per_task_max) && fan.per_task_min > fan.per_task_max) {
        issues.push(err(p, "campaign.fan-out", "fan_out.per_task_min cannot exceed fan_out.per_task_max"));
      }
      if (typeof fan.child_priority !== "number" || !Number.isInteger(fan.child_priority)) {
        issues.push(err(p, "campaign.fan-out", "fan_out.child_priority must be an integer"));
      }
      if (!isPosInt(fan.child_slots)) issues.push(err(p, "campaign.fan-out", "fan_out.child_slots must be an integer >= 1"));
      if (typeof fan.child_inline_prompt !== "boolean") issues.push(err(p, "campaign.fan-out", "fan_out.child_inline_prompt must be a boolean"));
      if (typeof fan.terminal_follow_ups !== "string" || !(TERMINAL_FOLLOW_UP_MODES as readonly string[]).includes(fan.terminal_follow_ups)) {
        issues.push(err(p, "campaign.fan-out", `fan_out.terminal_follow_ups must be one of: ${TERMINAL_FOLLOW_UP_MODES.join(", ")}`));
      }
      if (!isPosInt(fan.total_task_cap)) {
        issues.push(err(p, "campaign.fan-out", "fan_out.total_task_cap must be an integer >= 1"));
      } else if (seeding && isPosInt(seeding.seed_count) && fan.total_task_cap < seeding.seed_count) {
        issues.push(err(p, "campaign.fan-out", "fan_out.total_task_cap must be >= seeding.seed_count"));
      }
      if (typeof fan.bypass_daily_asker_cap !== "boolean") {
        issues.push(err(p, "campaign.fan-out", "fan_out.bypass_daily_asker_cap must be a boolean"));
      }
    }

    const disp = c.dispatch as Record<string, unknown> | null | undefined;
    if (!disp || typeof disp !== "object" || Array.isArray(disp)) {
      issues.push(err(p, "campaign.dispatch", "dispatch block is required"));
    } else {
      if (disp.max_window_share_pct !== undefined && (!isPosInt(disp.max_window_share_pct) || disp.max_window_share_pct > 100)) {
        issues.push(err(p, "campaign.dispatch", "dispatch.max_window_share_pct must be an integer in 1..100"));
      }
      if (typeof disp.replenish_auto_source !== "boolean") {
        issues.push(err(p, "campaign.dispatch", "dispatch.replenish_auto_source must be a boolean"));
      }
      if (disp.bypass_active_window !== undefined && typeof disp.bypass_active_window !== "boolean") {
        issues.push(err(p, "campaign.dispatch", "dispatch.bypass_active_window must be a boolean"));
      }
    }

    const safety = c.safety as Record<string, unknown> | null | undefined;
    if (!safety || typeof safety !== "object" || Array.isArray(safety)) {
      issues.push(err(p, "campaign.safety", "safety block is required"));
    } else {
      if (safety.zero_outside_writes !== true) {
        issues.push(err(p, "campaign.safety", "safety.zero_outside_writes must be true (protocol F4)"));
      }
      if (typeof safety.allow_local_execution !== "string" || !(LOCAL_EXECUTION_MODES as readonly string[]).includes(safety.allow_local_execution)) {
        issues.push(err(p, "campaign.safety", `safety.allow_local_execution must be one of: ${LOCAL_EXECUTION_MODES.join(", ")}`));
      }
    }
  }
  return issues;
}
