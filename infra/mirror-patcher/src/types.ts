/**
 * Shared types for the curated mirror proposal & Draft PR consolidation pipeline
 * (modeled after the `Rob1Ham/shrincs-bip` screening -> proposal branch -> verification -> dossier workflow).
 */
export type TriageBucket = "draft_pr" | "decision_issue" | "dossier_only";

export interface EnrichedMirrorFinding {
  findingId: string;
  mirrorKey: string;
  pinKey: string;
  title: string;
  severity: string;
  findingType: string;
  summary: string;
  theIssue?: string;
  doesItMatter?: string;
  whatWouldFixIt?: string;
  supportingReviews: number;
  pinnedPaths: Array<{ path: string; lines?: string; symbol?: string }>;
  reviewState?: string;
  reviewNeeded?: boolean;
  reviewNeededReason?: string;
}

export interface ProposalPlan {
  slug: string;
  bucket: TriageBucket;
  title: string;
  question: string;
  summary: string;
  findingIds: string[];
  severity: string;
  findingType: string;
  targetFiles: string[];
  editPlan?: string;
  rationale: string;
}

export interface ScreenedFindingEntry {
  findingId: string;
  severity: string;
  findingType: string;
  bucket: TriageBucket;
  proposalSlug: string | null;
  reason: string;
}

export interface TriageManifest {
  mirrorKey: string;
  mirrorRepo: string;
  sourceRepo: string;
  pinnedCommit: string;
  generatedAt: string;
  proposals: ProposalPlan[];
  screened: ScreenedFindingEntry[];
}

export interface FileEdit {
  path: string;
  /** Exact existing snippet to replace (omit when creating a brand-new file with `createContent`). */
  target?: string;
  replacement?: string;
  /** Full contents when creating a new file (e.g., a new unit test file). */
  createContent?: string;
}

export interface ChangeNote {
  file: string;
  reason: string;
  findingIds: string[];
}

export interface PatchSynthesisOutput {
  edits: FileEdit[];
  changeNotes: ChangeNote[];
  commitTitle: string;
  commitBody: string;
  checksNote?: string;
}

export interface VerifiedProposal {
  plan: ProposalPlan;
  branch: string;
  unifiedDiff: string;
  filesChanged: string[];
  addedLines: number;
  removedLines: number;
  commitMessage: string;
  changeNotes: ChangeNote[];
  testCommand: string;
  testPassed: boolean;
  testSummary: string;
}

export interface CombinedCompatibilityResult {
  checkedBranches: string[];
  cleanMerge: boolean;
  conflictingBranches: string[];
  changedFiles: string[];
  detail: string;
}

export type LlmCompleteFn = (opts: {
  system: string;
  prompt: string;
  maxTokens?: number;
  temperature?: number;
}) => Promise<string>;
