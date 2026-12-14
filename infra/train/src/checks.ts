// The checks a record-only merge group runs today (ci.yml `queue-build` + `queue-test` with records=true), run once per
// batch on the combined tree (ADR 5098). Executed by the checker (no network): the daemon fetched the implementer
// context index and installed node_modules beforehand.
import { spawn } from "node:child_process";

export interface CheckStep {
  name: "validate" | "seed-baseline";
  argv: string[];
}

/** Exactly ci.yml's commands. `contextFile` null = the index was unavailable (ci.yml then checks shape only). */
export function recordGroupSteps(contextFile: string | null): CheckStep[] {
  return [
    { name: "validate", argv: ["bun", "run", "validate", ...(contextFile ? [`--implementer-context=${contextFile}`] : [])] },
    // `bun x` is `bunx` (ci.yml's command); the release ships bin/bun only, not the bunx alias.
    { name: "seed-baseline", argv: ["bun", "x", "vitest", "run", "scripts/test/seed.test.ts", "scripts/test/baseline-r1.test.ts"] },
  ];
}

export interface StepResult {
  name: CheckStep["name"];
  ok: boolean;
  code: number;
  ms: number;
  /** The last 64 KiB of combined output: the failing record IDs are read from here. */
  tail: string;
}

const TAIL = 64 * 1024;

export function runStep(step: CheckStep, cwd: string, env: Record<string, string>, timeoutMs = 10 * 60_000): Promise<StepResult> {
  const start = Date.now();
  return new Promise((resolve) => {
    const [bin, ...args] = step.argv;
    const child = spawn(bin!, args, { cwd, env, stdio: ["ignore", "pipe", "pipe"] });
    let out = "";
    const take = (b: Buffer) => { out = (out + b.toString("utf8")).slice(-TAIL); };
    child.stdout.on("data", take);
    child.stderr.on("data", take);
    const timer = setTimeout(() => child.kill("SIGKILL"), timeoutMs);
    child.on("error", (e) => { clearTimeout(timer); resolve({ name: step.name, ok: false, code: -1, ms: Date.now() - start, tail: String(e) }); });
    child.on("close", (code) => {
      clearTimeout(timer);
      resolve({ name: step.name, ok: code === 0, code: code ?? -1, ms: Date.now() - start, tail: out });
    });
  });
}

/** Both steps run in parallel, as `queue-build` and `queue-test` do on separate runners. */
export async function runRecordGroupChecks(cwd: string, env: Record<string, string>, contextFile: string | null): Promise<{ ok: boolean; steps: StepResult[] }> {
  const steps = await Promise.all(recordGroupSteps(contextFile).map((s) => runStep(s, cwd, env)));
  return { ok: steps.every((s) => s.ok), steps };
}

/** Record IDs named in failing output (validate prints paths; vitest prints file names): used to drop culprits. */
export function failingRecordPaths(tail: string, candidates: readonly string[]): string[] {
  return candidates.filter((p) => tail.includes(p) || tail.includes(p.replace(/^.*\//, "").replace(/\.md$/, "")));
}
