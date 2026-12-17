import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { parse } from "yaml";
import type { PinFrontMatter, RecordFile } from "./model.ts";

export type MirrorSyncMode = "pin" | "branch";
export type MirrorScope = "impl" | "spec-only";
export type MirrorPublishMode = "curated" | "issues";

export type MirrorActorTier =
  | "upstream_maintainer"
  | "implementer"
  | "shrincs_maintainer"
  | "trusted"
  | "community";

export type MirrorUsefulness = "useful" | "not-useful" | "needs-info";

export type MirrorDisposition =
  | "confirmed"
  | "already-fixed"
  | "intended-behavior"
  | "noise"
  | "invalid"
  | "needs-repro";

export type MirrorSeveritySignal = "lower" | "higher";

export interface MirrorPatchWriterConfig {
  enabled: boolean;
  test_command?: string;
  /** Optional lightweight command run when a proposal ONLY edits docs/markdown (otherwise docs-only patches skip full compilation). */
  docs_test_command?: string;
  /** Optional per-mirror test timeout in seconds (defaults to 180). */
  test_timeout_sec?: number;
  max_files?: number;
  max_changed_lines?: number;
}

export interface MirrorEntryConfig {
  key: string;
  pin_key: string;
  /** Optional additional pin keys whose findings also route to this mirror (e.g., `bip-impl`, `bip-vectors`, `bip`). */
  extra_pin_keys?: string[];
  /** `"spec-only"` excludes findings targeting external implementations that only cite the spec as reference. */
  scope?: MirrorScope;
  /** `"curated"` lets the 6h sync Lambda reconcile/track while the proposal pipeline publishes consolidated Draft PRs & grouped Decision Issues. */
  publish_mode?: MirrorPublishMode;
  source_repo: string;
  mirror_repo: string;
  enabled: boolean;
  sync_mode?: MirrorSyncMode;
  license_opt_in?: string;
  upstream_maintainers: Array<number | string>;
  trusted_reviewers: Array<number | string>;
  patch_writer?: MirrorPatchWriterConfig;
}

/** Return all unique pin keys routed to a mirror entry (primary `pin_key` first, followed by `extra_pin_keys`). */
export function mirrorPinKeys(entry: MirrorEntryConfig): string[] {
  const keys = [entry.pin_key, ...(entry.extra_pin_keys ?? [])].map((k) => k.trim()).filter(Boolean);
  return [...new Set(keys)];
}

const SPEC_REFERENCE_PINS = new Set(["bip", "bip-src", "bip-impl", "bip-vectors", "sa", "sa-lean-1", "sa-lean-2", "csm"]);
const SPEC_ANALYSIS_COMPANION_PINS = new Set(["sa", "sa-lean-1", "sa-lean-2"]);
const PIN_ID_PREFIX_RE = /^PIN-(?:R\d+|EXT)-/;
const META_REBUTTAL_RE = /\b(?:graveyard record|the prior analysis|prior analysis['’]?s|contradicts graveyard|null-result graveyard|mutation [a-z]\b)\b/i;
const EXTERNAL_IMPL_IN_SPEC_RE =
  /\b(?:wasabi|wabisabi|appliedpqc|shrincs-mpc|hashsigs-rs|bdk-dev|bdk_shrincs|bdk wallet|wallet crate|mpc crate|family b|libshrincs|spec\.v|flockroot|chialisp|rue-shrincs|ledger_shrincs|simplicity|hashcover)\b/i;

export interface MirrorScopeFindingInput {
  pinKeys: readonly string[];
  targets?: readonly string[];
  severity: string;
  findingType?: string;
  misalignment?: boolean;
  title?: string;
  summary?: string;
}

/**
 * Determine whether a live accepted finding genuinely belongs on a given mirror repository.
 *
 * - Excludes internal graveyard/prior-analysis meta rebuttals so maintainers only see real repo findings,
 *   while keeping genuine repo-targeting misalignment findings (unless `exclude_misalignment: true`).
 * - Excludes `informational` + `math` academic parameter notes when `exclude_informational_math` is on.
 * - For `scope: "spec-only"` mirrors (e.g., `shrincsnet/review-shrincs-bip`), rejects any finding that pins,
 *   targets, or describes an external implementation repository even if it cites the BIP as a reference oracle.
 * - For `scope: "impl"` mirrors, requires the finding to pin this mirror and either have no other non-spec
 *   implementation pins or explicitly name this mirror in `targets`.
 */
export function findingBelongsToMirror(
  finding: MirrorScopeFindingInput,
  mirror: MirrorEntryConfig,
  defaults?: Partial<MirrorsDefaults>,
): boolean {
  if (defaults?.exclude_misalignment === true && finding.misalignment) return false;
  if (
    (defaults?.exclude_informational_math ?? true) &&
    finding.severity.toLowerCase() === "informational" &&
    (finding.findingType ?? "").toLowerCase() === "math"
  ) {
    return false;
  }

  const headText = `${finding.title ?? ""} ${(finding.summary ?? "").slice(0, 220)}`;
  if (META_REBUTTAL_RE.test(headText)) return false;

  const mKeys = new Set(mirrorPinKeys(mirror));
  const pins = [...new Set(finding.pinKeys.map((k) => k.replace(PIN_ID_PREFIX_RE, "").trim()).filter(Boolean))];
  if (!pins.some((k) => mKeys.has(k))) return false;

  const targets = (finding.targets ?? []).map((t) => t.trim()).filter(Boolean);

  if (mirror.scope === "spec-only") {
    if (EXTERNAL_IMPL_IN_SPEC_RE.test(headText)) return false;
    const allowedPins = new Set([...mKeys, ...SPEC_ANALYSIS_COMPANION_PINS]);
    if (pins.some((k) => !allowedPins.has(k))) return false;
    const hasExternalImplTarget = targets.some((t) => {
      if (PIN_ID_PREFIX_RE.test(t)) return !allowedPins.has(t.replace(PIN_ID_PREFIX_RE, ""));
      if (/^(?:IMP|COD)-/.test(t)) return !/^(?:IMP|COD)-(?:bip|sa)(?:-|$)/.test(t);
      return false;
    });
    return !hasExternalImplTarget;
  }

  const nonSpecPins = pins.filter((k) => !SPEC_REFERENCE_PINS.has(k));
  if (nonSpecPins.length > 0 && nonSpecPins.every((k) => mKeys.has(k))) return true;
  return targets.some((t) => {
    const cleanPin = t.replace(PIN_ID_PREFIX_RE, "");
    if (mKeys.has(cleanPin)) return true;
    for (const k of mKeys) {
      if (t === `IMP-${k}` || t === `COD-${k}` || t.startsWith(`COD-${k}-`)) return true;
    }
    return false;
  });
}

export interface MirrorsDefaults {
  sync_mode: MirrorSyncMode;
  publish_mode?: MirrorPublishMode;
  publish_states: string[];
  issue_fallback: boolean;
  draft_repro_prs: boolean;
  exclude_misalignment?: boolean;
  exclude_informational_math?: boolean;
  auto_second_look_on: MirrorDisposition[];
  patch_writer: {
    enabled: boolean;
    max_files: number;
    max_changed_lines: number;
  };
}

export interface MirrorsConfig {
  version: number;
  mirror_org: string;
  defaults: MirrorsDefaults;
  mirrors: MirrorEntryConfig[];
}

export interface MirrorConfigIssue {
  key: string;
  rule: string;
  message: string;
}

const RESTRICTED_LICENSES = new Set(["none", "none stated", "noassertion", "agpl-3.0", "agpl-3.0-only", "agpl-3.0-or-later", "unknown"]);
const REPO_RE = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;

export function loadMirrorsConfig(root: string): MirrorsConfig | null {
  const file = join(root, "config", "mirrors.yaml");
  if (!existsSync(file)) return null;
  const raw = parse(readFileSync(file, "utf8")) as Partial<MirrorsConfig> | null;
  if (!raw || typeof raw !== "object") return null;
  const defaults: MirrorsDefaults = {
    sync_mode: raw.defaults?.sync_mode === "branch" ? "branch" : "pin",
    publish_mode: raw.defaults?.publish_mode === "curated" ? "curated" : "issues",
    publish_states: Array.isArray(raw.defaults?.publish_states) ? raw.defaults.publish_states.map(String) : ["accepted"],
    issue_fallback: raw.defaults?.issue_fallback !== false,
    draft_repro_prs: raw.defaults?.draft_repro_prs !== false,
    exclude_misalignment: raw.defaults?.exclude_misalignment === true,
    exclude_informational_math: raw.defaults?.exclude_informational_math !== false,
    auto_second_look_on: Array.isArray(raw.defaults?.auto_second_look_on)
      ? (raw.defaults.auto_second_look_on as MirrorDisposition[])
      : ["invalid", "intended-behavior", "severity-too-high" as MirrorDisposition],
    patch_writer: {
      enabled: raw.defaults?.patch_writer?.enabled === true,
      max_files: typeof raw.defaults?.patch_writer?.max_files === "number" ? raw.defaults.patch_writer.max_files : 12,
      max_changed_lines:
        typeof raw.defaults?.patch_writer?.max_changed_lines === "number" ? raw.defaults.patch_writer.max_changed_lines : 400,
    },
  };
  return {
    version: Number(raw.version ?? 1),
    mirror_org: String(raw.mirror_org ?? "shrincsnet"),
    defaults,
    mirrors: Array.isArray(raw.mirrors)
      ? raw.mirrors.map((m) => {
          const extraPinKeys = Array.isArray(m.extra_pin_keys)
            ? m.extra_pin_keys.map(String).map((s) => s.trim()).filter(Boolean)
            : [];
          return {
            key: String(m.key ?? ""),
            pin_key: String(m.pin_key ?? ""),
            ...(extraPinKeys.length > 0 ? { extra_pin_keys: extraPinKeys } : {}),
            ...(m.scope === "spec-only" || m.scope === "impl" ? { scope: m.scope } : {}),
            ...(m.publish_mode === "curated" || m.publish_mode === "issues" ? { publish_mode: m.publish_mode } : {}),
            source_repo: String(m.source_repo ?? ""),
            mirror_repo: String(m.mirror_repo ?? ""),
            enabled: m.enabled !== false,
            ...(m.sync_mode ? { sync_mode: m.sync_mode } : {}),
            ...(typeof m.license_opt_in === "string" && m.license_opt_in.trim() ? { license_opt_in: m.license_opt_in.trim() } : {}),
            upstream_maintainers: Array.isArray(m.upstream_maintainers) ? m.upstream_maintainers : [],
            trusted_reviewers: Array.isArray(m.trusted_reviewers) ? m.trusted_reviewers : [],
            ...(m.patch_writer ? { patch_writer: m.patch_writer } : {}),
          };
        })
      : [],
  };
}

/**
 * Validate `config/mirrors.yaml` against Protocol F4 (`shrincsnet/*` only), active pins, and license opt-in policy.
 */
export function validateMirrorsConfig(
  cfg: MirrorsConfig,
  pins: readonly RecordFile<PinFrontMatter>[],
  currentBaseline?: string,
): MirrorConfigIssue[] {
  const issues: MirrorConfigIssue[] = [];
  if (cfg.mirror_org !== "shrincsnet") {
    issues.push({
      key: "mirror_org",
      rule: "mirror.f4-org-only",
      message: `mirror_org must be "shrincsnet" (Protocol F4), got "${cfg.mirror_org}"`,
    });
  }

  const activePinsByKey = new Map<string, PinFrontMatter>();
  for (const p of pins) {
    const bl = String(p.data.baseline ?? "");
    if (!currentBaseline || bl === currentBaseline || bl === "EXT" || bl === "external") {
      activePinsByKey.set(p.data.key, p.data);
    }
  }

  const seenKeys = new Set<string>();
  const seenMirrorRepos = new Set<string>();

  for (const m of cfg.mirrors) {
    const key = m.key || "<empty>";
    if (!/^[a-z0-9][a-z0-9-]*$/.test(m.key)) {
      issues.push({ key, rule: "mirror.key-format", message: `invalid mirror key "${m.key}"` });
    }
    if (seenKeys.has(m.key)) {
      issues.push({ key, rule: "mirror.duplicate-key", message: `duplicate mirror key "${m.key}"` });
    }
    seenKeys.add(m.key);

    if (!REPO_RE.test(m.source_repo)) {
      issues.push({ key, rule: "mirror.source-repo", message: `invalid source_repo "${m.source_repo}"` });
    }
    if (!REPO_RE.test(m.mirror_repo) || !m.mirror_repo.toLowerCase().startsWith("shrincsnet/")) {
      issues.push({
        key,
        rule: "mirror.f4-mirror-repo",
        message: `mirror_repo "${m.mirror_repo}" must live inside the shrincsnet organisation (Protocol F4)`,
      });
    }
    if (m.mirror_repo.toLowerCase() === m.source_repo.toLowerCase()) {
      issues.push({
        key,
        rule: "mirror.distinct-repo",
        message: `mirror_repo "${m.mirror_repo}" must be a dedicated clean mirror fork, not the source_repo itself`,
      });
    }
    const lowerMirror = m.mirror_repo.toLowerCase();
    if (seenMirrorRepos.has(lowerMirror)) {
      issues.push({ key, rule: "mirror.duplicate-repo", message: `duplicate mirror_repo "${m.mirror_repo}"` });
    }
    seenMirrorRepos.add(lowerMirror);

    const mode = m.sync_mode ?? cfg.defaults.sync_mode;
    if (mode !== "pin" && mode !== "branch") {
      issues.push({ key, rule: "mirror.sync-mode", message: `invalid sync_mode "${String(mode)}"` });
    }

    const allPinKeys = mirrorPinKeys(m);
    if (allPinKeys.length === 0) {
      issues.push({
        key,
        rule: "mirror.unknown-pin",
        message: `pin_key "${m.pin_key}" not found in active baseline (${currentBaseline ?? "any"}) or external pins`,
      });
      continue;
    }

    for (const pk of allPinKeys) {
      const pin = activePinsByKey.get(pk);
      if (!pin) {
        issues.push({
          key,
          rule: "mirror.unknown-pin",
          message: `pin_key "${pk}" not found in active baseline (${currentBaseline ?? "any"}) or external pins`,
        });
        continue;
      }

      const lic = String(pin.license ?? "unknown").trim().toLowerCase();
      const restricted = RESTRICTED_LICENSES.has(lic) || lic.includes("agpl");
      if (m.enabled && restricted && !m.license_opt_in) {
        issues.push({
          key,
          rule: "mirror.license-opt-in-required",
          message: `pin "${pk}" has license "${pin.license}"; mirroring requires explicit license_opt_in rationale`,
        });
      }
    }
  }

  return issues;
}

export interface ParsedMirrorSignal {
  usefulness: MirrorUsefulness | null;
  disposition: MirrorDisposition | null;
  severity_signal: MirrorSeveritySignal | null;
  triggers_second_look: boolean;
}

/**
 * Normalize GitHub labels + optional comment slash commands into canonical mirror classification signals.
 */
export function parseMirrorSignals(labels: readonly string[], body = ""): ParsedMirrorSignal {
  const set = new Set(labels.map((l) => l.trim().toLowerCase()));
  const text = body.trim();

  // Optional comment slash commands (single-word directives at start of line).
  if (/^\/useful\b/im.test(text)) set.add("useful");
  if (/^\/not-useful\b/im.test(text)) set.add("not-useful");
  if (/^\/intended\b/im.test(text)) set.add("intended-behavior");
  if (/^\/wontfix\b/im.test(text)) set.add("intended-behavior");
  if (/^\/invalid\b/im.test(text)) set.add("invalid");
  if (/^\/fixed\b/im.test(text)) set.add("already-fixed");
  if (/^\/needs-repro\b/im.test(text)) set.add("needs-repro");
  if (/^\/severity-lower\b/im.test(text)) set.add("severity-too-high");
  if (/^\/severity-higher\b/im.test(text)) set.add("severity-too-low");

  let usefulness: MirrorUsefulness | null = null;
  let disposition: MirrorDisposition | null = null;
  let severity_signal: MirrorSeveritySignal | null = null;

  if (set.has("invalid") || set.has("false-positive")) {
    usefulness = "not-useful";
    disposition = "invalid";
  } else if (set.has("intended-behavior") || set.has("wontfix")) {
    usefulness = "not-useful";
    disposition = "intended-behavior";
  } else if (set.has("not-useful") || set.has("noise")) {
    usefulness = "not-useful";
    disposition = "noise";
  } else if (set.has("already-fixed")) {
    usefulness = "useful";
    disposition = "already-fixed";
  } else if (set.has("useful")) {
    usefulness = "useful";
    disposition = "confirmed";
  } else if (set.has("needs-repro") || set.has("needs-info")) {
    usefulness = "needs-info";
    disposition = "needs-repro";
  }

  if (set.has("severity-too-high")) severity_signal = "lower";
  else if (set.has("severity-too-low")) severity_signal = "higher";

  const triggers_second_look =
    disposition === "invalid" ||
    disposition === "intended-behavior" ||
    severity_signal === "lower";

  return { usefulness, disposition, severity_signal, triggers_second_look };
}

/** True when the actor tier has final say over mirror classifications. */
export function isAuthoritativeMirrorTier(tier: MirrorActorTier): boolean {
  return tier === "upstream_maintainer" || tier === "implementer" || tier === "shrincs_maintainer";
}
