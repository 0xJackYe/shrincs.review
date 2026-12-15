// Orchestrator policy (policy/orchestrator.yaml). Embedded here so the Lambda bundle needs no file access at run
// time; `orchestrator-policy.test.ts` asserts that this constant equals the YAML file, so the published rule and the
// running code cannot drift (REQ-603).

export const SUB_PASSES = ["lease-steward", "intake-triage", "queue-balance", "task-refiner", "graph-gardener", "health-reporter"] as const;
export type SubPass = (typeof SUB_PASSES)[number];

export interface SubPassCaps {
  reassignments: number;
  labels: number;
  discussion_labels: number;
  prs: number;
  spend_share: number;
}

export interface Price {
  input: number;
  output: number;
  cache_read: number;
  cache_write: number;
}

export interface OrchestratorPolicy {
  version: string;
  budget: { monthly_cap_usd: number; per_run_divisor: number; daily_allowance_usd: number };
  cadence: { event_debounce_minutes: number; max_event_passes_per_day: number; max_total_passes_per_day: number };
  caps: { prs_per_run: number; label_changes_per_run: number; reassignments_per_run: number; mutating_calls_per_run: number; open_pr_pause_threshold: number };
  approval_monitor: { floor: number; min_decided: number; window_days: number };
  labels: { prefix: string; allowed: string[]; area_prefix: string };
  sub_passes: Record<SubPass, SubPassCaps>;
  model_calls: {
    reader_max_tokens: number;
    planner_max_tokens: number;
    prompt_overhead_tokens: number;
    max_items_per_reader_call: number;
    max_lines_per_item: number;
    max_line_ranges_per_item: number;
    max_quote_lines: number;
  };
  /** USD per million tokens, keyed `<provider>:<model id>`. UNVERIFIED placeholders. */
  prices_usd_per_mtok: Record<string, Price>;
}

const sp = (reassignments: number, labels: number, discussion_labels: number, prs: number, spend_share: number): SubPassCaps =>
  ({ reassignments, labels, discussion_labels, prs, spend_share });

export const ORCHESTRATOR_POLICY: OrchestratorPolicy = {
  version: "orchestrator-1",
  budget: { monthly_cap_usd: 1000, per_run_divisor: 2300, daily_allowance_usd: 33 },
  cadence: { event_debounce_minutes: 30, max_event_passes_per_day: 24, max_total_passes_per_day: 48 },
  caps: { prs_per_run: 5, label_changes_per_run: 50, reassignments_per_run: 20, mutating_calls_per_run: 100, open_pr_pause_threshold: 10 },
  approval_monitor: { floor: 0.5, min_decided: 20, window_days: 14 },
  labels: { prefix: "triage:", allowed: ["needs-info", "duplicate-candidate", "needs-expert", "off-topic"], area_prefix: "area-" },
  sub_passes: {
    "lease-steward": sp(20, 0, 0, 0, 0),
    "intake-triage": sp(0, 50, 25, 2, 0.4),
    "queue-balance": sp(0, 0, 0, 1, 0.15),
    "task-refiner": sp(0, 0, 0, 1, 0.15),
    "graph-gardener": sp(0, 0, 0, 1, 0.3),
    "health-reporter": sp(0, 0, 0, 0, 0),
  },
  model_calls: {
    reader_max_tokens: 1024,
    planner_max_tokens: 1024,
    prompt_overhead_tokens: 512,
    max_items_per_reader_call: 20,
    max_lines_per_item: 400,
    max_line_ranges_per_item: 3,
    max_quote_lines: 8,
  },
  prices_usd_per_mtok: {
    "bedrock:us.anthropic.claude-opus-5-5": { input: 5, output: 25, cache_read: 0.5, cache_write: 6.25 },
    // auto-reviewer panel (policy/orchestrator.yaml, infra/lambdas/auto-reviewer/main.ts).
    "bedrock:global.amazon.ergo-1.0": { input: 1, output: 3, cache_read: 0.03, cache_write: 1.25 },
    "bedrock:global.xai.grok-4.7": { input: 2, output: 6, cache_read: 0.5, cache_write: 2.5 },
    "bedrock:global.moonshotai.kimi-k3.1": { input: 4.4, output: 22, cache_read: 0.44, cache_write: 5.5 },
    "bedrock:global.zai.glm-5.4": { input: 1.54, output: 4.84, cache_read: 0.3, cache_write: 1.925 },
  },
};

/** Internal consistency: sub-pass partitions must fit inside the run caps (REQ-812). Returns problems, empty if ok. */
export function checkPolicy(p: OrchestratorPolicy): string[] {
  const out: string[] = [];
  const sum = (f: keyof SubPassCaps) => SUB_PASSES.reduce((a, s) => a + p.sub_passes[s][f], 0);
  if (sum("labels") > p.caps.label_changes_per_run) out.push("sub-pass labels exceed label_changes_per_run");
  if (sum("reassignments") > p.caps.reassignments_per_run) out.push("sub-pass reassignments exceed reassignments_per_run");
  if (sum("prs") > p.caps.prs_per_run) out.push("sub-pass prs exceed prs_per_run");
  if (sum("spend_share") > 1 + 1e-9) out.push("spend shares exceed 1");
  for (const s of SUB_PASSES) if (p.sub_passes[s].discussion_labels > p.sub_passes[s].labels) out.push(`${s}: discussion_labels > labels`);
  return out;
}
