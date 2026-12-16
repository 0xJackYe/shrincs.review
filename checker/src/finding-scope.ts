// Mission-scope gate for incoming finding PRs (`presubmit` and `shrincs-gate`).
// Rejects out-of-scope `bitcoin-qt` / desktop Qt GUI findings, unpinned `IMP-net-node` (`pins: []`) findings,
// generic upstream Bitcoin Core / legacy `CWallet` findings without a concrete SHRINCS, P2MR, CHECKSIGMUX (`0xc2`),
// P-521, or Tripwire upgrade impact, and findings targeting excluded inventory-only / related-work-only pins,
// while leaving `validate` on merged historical `main` records untouched.
import { parseFrontMatter } from "./frontmatter.ts";
import { err, type Issue } from "./issues.ts";
import { classifyRecordMission } from "./knowledge-web.ts";
import type { PointsPolicy } from "./model.ts";
import { DEFAULT_EXCLUDED_PIN_KEYS, type Policy } from "./policy.ts";
import type { BranchInfo, PrFile } from "./pr.ts";

const FINDING_MD_RE = /^findings\/FND-[^/]+\/finding\.md$/;
const PIN_ID_PREFIX_RE = /^PIN-(?:R\d+|EXT)-/;
const NET_NODE_REF_RE = /^(?:IMP-net-node|PIN-[A-Za-z0-9_-]+-net-node|COD-net-node-.+)$/;
const NET_WALLET_TARGET_RE = /^(?:IMP-net-wallet|COD-net-wallet-.+)$/;

/**
 * Strip `shrincsnet/<repo>` and `shrincs.review` references so repository boilerplate such as
 * `"In shrincsnet/bitcoin-dev..."` or `"Searched shrincs.review..."` never false-matches `"shrincs"`.
 */
export function stripOrgNames(s: string): string {
  return s.replace(/shrincsnet\/[A-Za-z0-9_.-]+|shrincs\.review/gi, "");
}

/**
 * Terms and identifiers establishing a concrete nexus to the Bitcoin SHRINCS upgrade:
 * SHRINCS, libshrincs, P2MR, `0xc2`/`0xc4` leaves, P-521, Tripwire, BIP 360, CHECKSIGMUX, WOTS+C/TW, FORS,
 * FXMSS/BXMSS/UXMSS/XMSS, SLH-DSA/SPHINCS, `H_grind`, `SCRIPT_VERIFY_P2MR`, witness v2, or PQC.
 */
export const HAS_SHRINCS_UPGRADE_NEXUS_RE =
  /(?:libshrincs|shrincs(?!net)|p2mr|tripwire|checksigmux|secp521r1|p521|signetblocktime)|(?:^|[^A-Za-z0-9])(?:0xc2|0xc4|p-?521|bip[-_ ]?360|pk_mux|multi_mux|pk_mr|wots(?:\+c|\+tw|[-_]tw)?|fors|f?xmss|bxmss|uxmss|slh[-_ ]?dsa|sphincs\+?|h_grind|script_verify_p2mr|witness[-_ ]v2|pqc)(?:$|[^A-Za-z0-9])/i;

/** Pinned `shrincsnet/bitcoin-dev` paths dedicated to the SHRINCS / P2MR / P-521 upgrade. */
export const PINNED_SHRINCS_UPGRADE_PATH_RE = /^(?:src\/crypto\/(?:shrincs|p521)|src\/script\/p2mr|doc\/p2mr-pqc)/i;

const QT_GUI_PIN_PATH_RE = /^(?:src\/qt\/|src\/gui\/)|\.ui$/i;

const QT_GUI_TEXT_RE =
  /(?:^|[\s"'`([/_:-])(?:src\/qt\/|src\/gui\/)|(?:^|[\s"'`([/_:-])(?:bitcoin-qt|QDialog|QWidget|QMainWindow|QMessageBox|PSBTOperationsDialog|WalletModel|ClientModel|OptionsModel|BitcoinGUI|GUIUtil|SendCoinsDialog|ReceiveCoinsDialog|CoinControlDialog|TransactionTableModel|AddressTableModel|RecentRequestsTableModel|SignVerifyMessageDialog|OpenURIDialog|RPCConsole|FreespaceChecker)(?:$|[\s"'`)\].?!,:;/_*&-])/i;

interface PinEntry {
  pin?: string;
  path?: string;
  symbol?: string;
}

interface LinkEntry {
  type?: string;
  target?: string;
}

function normalizePinPath(p: string | undefined): string {
  return (p ?? "").trim().replace(/^\.?\//, "");
}

function extractPins(raw: unknown): PinEntry[] {
  if (!Array.isArray(raw)) return [];
  const out: PinEntry[] = [];
  for (const item of raw) {
    if (!item || typeof item !== "object" || Array.isArray(item)) continue;
    const obj = item as Record<string, unknown>;
    out.push({
      pin: typeof obj.pin === "string" ? obj.pin : undefined,
      path: typeof obj.path === "string" ? obj.path : undefined,
      symbol: typeof obj.symbol === "string" ? obj.symbol : undefined,
    });
  }
  return out;
}

function extractLinks(raw: unknown): LinkEntry[] {
  if (!Array.isArray(raw)) return [];
  const out: LinkEntry[] = [];
  for (const item of raw) {
    if (!item || typeof item !== "object" || Array.isArray(item)) continue;
    const obj = item as Record<string, unknown>;
    out.push({
      type: typeof obj.type === "string" ? obj.type : undefined,
      target: typeof obj.target === "string" ? obj.target : undefined,
    });
  }
  return out;
}

function resolveExcludedPinKeys(policy?: Policy): Set<string> {
  const fromStrata = policy?.strata?.inventory_only_pin_keys;
  const dispatchReplenish = (policy?.dispatch as { replenish?: { excluded_pin_keys?: unknown } } | undefined)?.replenish;
  const fromDispatch = Array.isArray(dispatchReplenish?.excluded_pin_keys)
    ? dispatchReplenish.excluded_pin_keys.filter((k): k is string => typeof k === "string" && k.length > 0)
    : undefined;
  if (fromStrata === undefined && fromDispatch === undefined) {
    return new Set<string>(DEFAULT_EXCLUDED_PIN_KEYS);
  }
  const keys = new Set<string>(fromStrata ?? []);
  if (fromDispatch) {
    for (const k of fromDispatch) keys.add(k);
  }
  return keys;
}

function pinKeyFromPinId(pinId: string | undefined): string | null {
  if (!pinId || !PIN_ID_PREFIX_RE.test(pinId)) return null;
  const key = pinId.replace(PIN_ID_PREFIX_RE, "");
  return key.length > 0 ? key : null;
}

function matchExcludedPinKey(rawKey: string, excludedPins: ReadonlySet<string>): string | null {
  if (excludedPins.has(rawKey)) return rawKey;
  const lower = rawKey.toLowerCase();
  for (const key of excludedPins) {
    if (key.toLowerCase() === lower) return key;
  }
  return null;
}

function excludedKeyFromTarget(target: string, excludedPins: ReadonlySet<string>): string | null {
  const fromPin = pinKeyFromPinId(target);
  if (fromPin) return matchExcludedPinKey(fromPin, excludedPins);
  if (target.startsWith("IMP-")) {
    return matchExcludedPinKey(target.slice(4), excludedPins);
  }
  if (target.startsWith("COD-") || target.startsWith("SPC-")) {
    const restLower = target.slice(4).toLowerCase();
    for (const key of excludedPins) {
      const keyLower = key.toLowerCase();
      if (restLower === keyLower || restLower.startsWith(`${keyLower}-`)) return key;
      if (keyLower.startsWith("impl-")) {
        const shortLower = keyLower.slice(5);
        if (shortLower.length > 0 && (restLower === shortLower || restLower.startsWith(`${shortLower}-`))) {
          return key;
        }
      }
    }
  }
  return null;
}

/** Check one parsed `finding.md` front-matter object against the mission-scope rules. */
export function checkFindingRecordScope(
  filePath: string,
  data: Record<string, unknown>,
  opts: { branch?: BranchInfo; body?: string; policy?: Policy; amendment?: boolean } = {},
): Issue[] {
  if (opts.branch?.kind === "maintainer") return [];
  const targets = Array.isArray(data.targets) ? data.targets.filter((t): t is string => typeof t === "string") : [];
  const pins = extractPins(data.pins);
  const links = extractLinks(data.links);
  const task = typeof data.task === "string" ? data.task : "";
  const effectiveTask = task || (opts.branch?.task ?? "");
  const title = typeof data.title === "string" ? data.title : "";
  const summary = typeof data.summary === "string" ? data.summary : "";
  const claim = typeof data.claim === "string" ? data.claim : "";

  const issues: Issue[] = [];

  // Rule A: Hard reject `bitcoin-qt` / desktop Qt GUI findings.
  const hasQtPinPath = pins.some((p) => {
    const norm = normalizePinPath(p.path);
    return norm.length > 0 && QT_GUI_PIN_PATH_RE.test(norm);
  });
  const hasQtText = [title, summary, claim, ...pins.map((p) => p.symbol ?? "")].some(
    (s) => s.length > 0 && QT_GUI_TEXT_RE.test(s),
  );
  if (hasQtPinPath || hasQtText) {
    issues.push(
      err(
        filePath,
        "finding.out-of-scope-qt",
        "desktop Qt / GUI components (src/qt/, bitcoin-qt, WalletModel, QDialog) are out of scope for the Bitcoin SHRINCS upgrade audit",
      ),
    );
  }

  // Rule B: Reject unpinned `IMP-net-node` findings and generic non-SHRINCS `net-node` (`bitcoin-dev`) findings.
  const allRefs = [...targets, ...links.map((l) => l.target ?? ""), ...pins.map((p) => p.pin ?? "")];
  const referencesNetNode = allRefs.some((r) => NET_NODE_REF_RE.test(r));
  const targetsNetWallet = targets.some((t) => NET_WALLET_TARGET_RE.test(t));
  if (referencesNetNode && !targetsNetWallet) {
    const proseNexus = HAS_SHRINCS_UPGRADE_NEXUS_RE.test(stripOrgNames(`${title} ${summary} ${claim}`));
    const onlyNetNodeTargets = targets.length > 0 && targets.every((t) => NET_NODE_REF_RE.test(t));
    const hasConcretePinPath = pins.some((p) => {
      const norm = normalizePinPath(p.path);
      if (norm.length === 0) return false;
      if (onlyNetNodeTargets && p.pin && !/^PIN-[A-Za-z0-9_-]+-net-node$/.test(p.pin)) return false;
      return true;
    });

    if (targets.includes("IMP-net-node") && !hasConcretePinPath && (effectiveTask === "unsolicited-finding" || !proseNexus)) {
      issues.push(
        err(
          filePath,
          "finding.net-node-pin-required",
          "findings targeting IMP-net-node must cite at least one concrete PIN-*-net-node file path in frontmatter `pins:` (empty `pins: []` is not permitted)",
        ),
      );
    }

    const hasPinnedUpgradePath = pins.some((p) => PINNED_SHRINCS_UPGRADE_PATH_RE.test(normalizePinPath(p.path)));
    const fullNexusText = stripOrgNames(
      [title, summary, claim, ...targets, ...pins.map((p) => `${p.path ?? ""} ${p.symbol ?? ""}`)].join(" "),
    );
    if (!hasPinnedUpgradePath && !HAS_SHRINCS_UPGRADE_NEXUS_RE.test(fullNexusText)) {
      issues.push(
        err(
          filePath,
          "finding.out-of-scope-generic-node",
          "generic upstream Bitcoin Core / CWallet findings without a concrete SHRINCS, P2MR, CHECKSIGMUX (0xc2), P-521, or Tripwire upgrade impact are out of scope",
        ),
      );
    }
  }

  // Rule C: Reject findings scoped to excluded inventory-only / related-work-only pins
  // (unified with `policy/dispatch.yaml` `replenish.excluded_pin_keys` and `policy/strata.yaml` `inventory_only_pin_keys`).
  // Cross-comparisons that target an in-scope spec/code node and also pin an in-scope repository remain allowed.
  // Amendments to a finding already on the base branch are exempt, so merged records can still be corrected.
  const excludedPins = resolveExcludedPinKeys(opts.policy);
  const concretePinKeys = pins
    .map((p) => pinKeyFromPinId(p.pin))
    .filter((k): k is string => k !== null);
  const excludedPinHits = concretePinKeys
    .map((k) => matchExcludedPinKey(k, excludedPins))
    .filter((k): k is string => k !== null);
  const inScopePinHits = concretePinKeys.filter((k) => matchExcludedPinKey(k, excludedPins) === null);
  const excludedTargetHits = targets
    .map((t) => excludedKeyFromTarget(t, excludedPins))
    .filter((k): k is string => k !== null);
  const allPinsExcluded = concretePinKeys.length > 0 && inScopePinHits.length === 0;
  if (!opts.amendment && (allPinsExcluded || excludedTargetHits.length > 0)) {
    const matchedKeys = [...new Set([...excludedPinHits, ...excludedTargetHits])].sort();
    issues.push(
      err(
        filePath,
        "finding.out-of-scope-excluded-pin",
        `pins/targets [${matchedKeys.join(", ")}] are inventory-only or related-work-only repos outside active SHRINCS review scope`,
      ),
    );
  }

  // Rule U1: Reject unsolicited informational findings targeting external/inventory-only software
  // while keeping core-protocol, core-consensus, core-node, and core-libraries (bdk-dev, rust-miniscript-dev) allowed (#47003).
  // Amendments are exempt, so an author can still correct a merged finding or lower it to informational.
  if (!opts.amendment && effectiveTask === "unsolicited-finding") {
    const claimedSeverity = typeof data.claimed_severity === "string" ? data.claimed_severity : "";
    const findingType = typeof data.finding_type === "string" ? data.finding_type : "";

    if (claimedSeverity === "informational") {
      const validPins = pins
        .filter((p): p is { pin: string; path?: string; symbol?: string } => typeof p.pin === "string" && p.pin.length > 0)
        .map((p) => ({ pin: p.pin, path: p.path ?? "", ...(p.symbol ? { symbol: p.symbol } : {}) }));
      const validLinks = links
        .filter((l): l is { type?: string; target: string } => typeof l.target === "string" && l.target.length > 0)
        .map((l) => ({ type: l.type ?? "about", target: l.target }));
      const cls = classifyRecordMission(
        {
          id: typeof data.id === "string" ? data.id : undefined,
          targets,
          pins: validPins,
          links: validLinks,
          findingType: findingType || undefined,
          title,
          summary,
          claim,
        },
        undefined,
        opts.policy?.strata,
        opts.policy?.points as Partial<PointsPolicy> | undefined,
      );
      if (cls.missionTier === "auxiliary-apps" || cls.missionTier === "inventory-only") {
        issues.push(
          err(
            filePath,
            "finding.unsolicited-aux-informational",
            "unsolicited informational findings targeting external/inventory-only ecosystem software are out of scope; submit low+ findings or use assigned tasks",
          ),
        );
      }
    }
  }

  return issues;
}

/** Whether a parsed `finding.md` front-matter object violates the Qt/GUI, `net-node`, excluded-pin, or unsolicited mission-scope rules. */
export function isQtOrGenericNodeOutOfScope(
  data: Record<string, unknown>,
  opts: { branch?: BranchInfo; policy?: Policy } = {},
): boolean {
  return checkFindingRecordScope("<finding>", data, opts).length > 0;
}

/**
 * PR-level mission-scope check for added or modified `findings/FND-<id>/finding.md` files.
 * Rules C (excluded pins) and U1 (unsolicited informational) apply to new files only: a `modified` finding is already on the base branch.
 * Maintainer PRs (`m/<slug>`) bypass this check; malformed front matter is left to schema validation.
 */
export function checkFindingMissionScope(
  contents: Record<string, string>,
  files: PrFile[],
  policy: Policy,
  opts: { branch?: BranchInfo } = {},
): Issue[] {
  if (opts.branch?.kind === "maintainer") return [];
  const out: Issue[] = [];
  const seen = new Set<string>();
  for (const f of files) {
    if (f.status === "removed" || !FINDING_MD_RE.test(f.path) || seen.has(f.path)) continue;
    seen.add(f.path);
    const text = contents[f.path];
    if (text === undefined) continue;
    let parsed: { data: Record<string, unknown>; body: string };
    try {
      parsed = parseFrontMatter(text, f.path);
    } catch {
      continue;
    }
    out.push(...checkFindingRecordScope(f.path, parsed.data, {
      branch: opts.branch, body: parsed.body, policy, amendment: f.status === "modified",
    }));
  }
  return out;
}
