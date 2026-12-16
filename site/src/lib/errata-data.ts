// Site-bound singleton over `data.ts` for `/errata/` and `/implementers/` Astro pages.
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import type { PinRef } from "@shrincs/checker";
import { CONTENT_ROOT } from "./config.ts";
import {
  activeBaselinePins,
  backlinks,
  findings,
  fixStatus,
  implementerEntriesFor,
  outgoing,
  proofStatus,
  repo,
  snapshotTime,
} from "./data.ts";
import { readingNotes } from "./reading-notes.ts";
import { isPrimaryShard, isSampledBuild } from "./route-partition.ts";
import {
  buildErrataIndex,
  sampleErrataPins,
  type ErrataFindingInput,
  type PinErrata,
  type SpecVersionsDoc,
} from "./errata.ts";

function loadSpecVersions(): SpecVersionsDoc | null {
  const svPath = join(CONTENT_ROOT, "baseline", repo.baselineCurrent, "spec-versions.json");
  if (!existsSync(svPath)) return null;
  try {
    return JSON.parse(readFileSync(svPath, "utf8")) as SpecVersionsDoc;
  } catch {
    return null;
  }
}

const activePins = activeBaselinePins().map((p) => p.data);
const errataFindings: ErrataFindingInput[] = findings
  .filter((f) => f.source === "repo" && f.bundle)
  .map((f) => {
    const fd = f.bundle!.finding.data;
    const note = readingNotes.get(f.id);
    const des = f.outcome?.designation;
    const isPendingState = ["in-review", "contested", "escalated-review", "maintainer-decision", "reopened"].includes(f.state);
    const provisional = isPendingState && Boolean(des && des.effect === "provisional" && !des.confirmed);
    return {
      id: f.id,
      title: f.title,
      finding_type: f.finding_type,
      state: f.state,
      claimed: f.claimed,
      verified: f.verified,
      provisional,
      summary: fd.summary,
      claim: fd.claim,
      plainTitle: note?.plainTitle,
      plainSummary: note?.sections.issue ?? note?.sections.says,
      pins: (fd.pins ?? []) as PinRef[],
      targets: f.targets,
      evidence: f.bundle!.evidence,
      created: String(fd.created ?? ""),
      updated: String(fd.updated ?? fd.created ?? ""),
    };
  });

export const errataIndex = buildErrataIndex({
  repo,
  activePins,
  findings: errataFindings,
  specVersions: loadSpecVersions(),
  outgoing,
  backlinks,
  implementerEntriesFor,
  fixStatus,
  proofStatus: (id) => {
    const st = proofStatus(id);
    if (!st) return null;
    return {
      label: st.formallyAccepted
        ? "verified"
        : st.proverVerification === "verified"
          ? "prover-verified"
          : st.statementReviews,
    };
  },
});

export const errataList = errataIndex.list;
export const errataByPin = errataIndex.byPin;
export const implementerDossiers = errataIndex.dossiers;
export const errataGeneratedAt = snapshotTime;

/**
 * Shared O(1) sharded static-paths helper for `/errata/[pin]*`:
 * - Returns `[]` on non-primary shards (`!isPrimaryShard()`).
 * - Samples up to 4 stratified pins under `SITE_SAMPLE_ROUTES=1`.
 */
export function errataStaticPins(): PinErrata[] {
  if (!isPrimaryShard()) return [];
  return isSampledBuild ? sampleErrataPins(errataList) : errataList;
}
